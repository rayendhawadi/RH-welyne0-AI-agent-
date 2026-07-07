"""
Passerelle LLM (spec §5.1). Tout agent DOIT appeler cette passerelle plutôt que
d'attaquer un fournisseur directement.

Responsabilités :
  - routage par profil de tâche (extract -> 8B rapide, judge -> 70B, chat -> 70B)
  - retries + chaîne de repli : Groq -> Gemini -> Mistral -> Ollama
  - budget de rate-limit par agent
  - journalisation tokens & latence vers Langfuse
  - temperature=0 et seed fixe pour tout ce qui est scoré ou stocké
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

import httpx

DEFAULT_SEED = 42


class TaskProfile(StrEnum):
    EXTRACT = "extract"  # petit modèle 8B rapide (A3 parsing en volume)
    JUDGE = "judge"  # 70B / gpt-oss-120b (A4 scoring — température 0 obligatoire)
    CHAT = "chat"  # 70B (A5 pré-qualification, A8 Q&R onboarding)


@dataclass
class LLMResponse:
    content: str
    model: str
    provider: str
    latency_ms: float
    prompt_tokens: int | None = None
    completion_tokens: int | None = None


class ProviderError(Exception):
    pass


class LLMGateway:
    """
    Chaîne de repli : Groq -> Gemini -> Mistral -> Ollama.
    Un seul point d'entrée : `complete()`. Voir README du worker pour l'usage dans un noeud LangGraph.
    """

    MODEL_BY_PROFILE = {
        TaskProfile.EXTRACT: os.environ.get("MODEL_EXTRACT", "llama-3.1-8b-instant"),
        TaskProfile.JUDGE: os.environ.get("MODEL_JUDGE", "llama-3.3-70b-versatile"),
        TaskProfile.CHAT: os.environ.get("MODEL_JUDGE", "llama-3.3-70b-versatile"),
    }

    def __init__(self, langfuse_client: Any | None = None) -> None:
        self.groq_key = os.environ.get("GROQ_API_KEY")
        self.gemini_key = os.environ.get("GEMINI_API_KEY")
        self.mistral_key = os.environ.get("MISTRAL_API_KEY")
        self.ollama_url = os.environ.get("OLLAMA_BASE_URL", "http://ollama:11434")
        self.langfuse = langfuse_client  # injecté ; None en dev si non configuré

    def complete(
        self,
        *,
        system: str,
        user: str,
        profile: TaskProfile,
        json_mode: bool = False,
        deterministic: bool = True,
        seed: int = DEFAULT_SEED,
        max_retries: int = 3,
    ) -> LLMResponse:
        """
        Point d'entrée unique pour tout appel LLM.
        `deterministic=True` (défaut) force temperature=0 + seed fixe — obligatoire
        pour tout ce qui alimente scores/ScoreCard (spec §5.1, §6/A4).
        """
        temperature = 0.0 if deterministic else 0.7
        model = self.MODEL_BY_PROFILE[profile]

        providers = [
            ("groq", self._call_groq, self.groq_key),
            ("gemini", self._call_gemini, self.gemini_key),
            ("mistral", self._call_mistral, self.mistral_key),
            ("ollama", self._call_ollama, "local"),  # toujours dispo en dev hors-ligne
        ]

        last_error: Exception | None = None
        for provider_name, call_fn, key in providers:
            if not key:
                continue
            for attempt in range(max_retries):
                try:
                    start = time.monotonic()
                    result = call_fn(
                        system=system,
                        user=user,
                        model=model,
                        temperature=temperature,
                        seed=seed,
                        json_mode=json_mode,
                    )
                    result.latency_ms = (time.monotonic() - start) * 1000
                    self._log_to_langfuse(result, profile)
                    return result
                except httpx.HTTPStatusError as e:
                    last_error = e
                    if e.response.status_code == 429:
                        # Rate-limité : backoff exponentiel puis on tente le fournisseur suivant
                        time.sleep(2**attempt)
                        continue
                    break  # autre erreur HTTP -> on passe au fournisseur suivant
                except Exception as e:  # noqa: BLE001 — on veut basculer sur tout échec
                    last_error = e
                    time.sleep(2**attempt)

        raise ProviderError(
            f"Tous les fournisseurs LLM ont échoué pour le profil {profile}: {last_error}"
        )

    # --- Implémentations par fournisseur ------------------------------------
    # NOTE Phase 0 : squelettes. Les corps réels (payloads spécifiques à chaque
    # API) seront complétés en Phase 1 avec A3/A4. La forme de l'interface
    # (LLMResponse) ne doit pas changer pour ne pas casser les agents appelants.

    def _call_groq(self, *, system, user, model, temperature, seed, json_mode) -> LLMResponse:
        with httpx.Client(timeout=30) as client:
            resp = client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.groq_key}"},
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    "temperature": temperature,
                    "seed": seed,
                    **({"response_format": {"type": "json_object"}} if json_mode else {}),
                },
            )
            resp.raise_for_status()
            data = resp.json()
            return LLMResponse(
                content=data["choices"][0]["message"]["content"],
                model=model,
                provider="groq",
                latency_ms=0,
                prompt_tokens=data.get("usage", {}).get("prompt_tokens"),
                completion_tokens=data.get("usage", {}).get("completion_tokens"),
            )

    def _call_gemini(self, *, system, user, model, temperature, seed, json_mode) -> LLMResponse:
        raise NotImplementedError("Repli Gemini — à implémenter en Phase 1 si Groq est insuffisant")

    def _call_mistral(self, *, system, user, model, temperature, seed, json_mode) -> LLMResponse:
        raise NotImplementedError("Repli Mistral — à implémenter en Phase 1 si Groq est insuffisant")

    def _call_ollama(self, *, system, user, model, temperature, seed, json_mode) -> LLMResponse:
        raise NotImplementedError("Repli Ollama local — pour dev hors-ligne (Phase 1)")

    def _log_to_langfuse(self, result: LLMResponse, profile: TaskProfile) -> None:
        if self.langfuse is None:
            return
        # TODO (Phase 1) : self.langfuse.trace(...) — chaque bug doit lier une trace (spec §5.4)
