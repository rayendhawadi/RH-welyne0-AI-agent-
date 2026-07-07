# Welyne One — Agent IA RH

Plateforme de recrutement multi-agents : publication d'offre → parsing CV → scoring →
pré-qualification → planification d'entretiens → onboarding.

Spécification complète : voir `docs/spec.pdf` (à ajouter par l'équipe).

## Stack

- **Backend** : FastAPI (Python 3.11+), SQLAlchemy 2, Alembic, Celery, Redis
- **Agents** : LangChain + LangGraph, checkpointer Postgres
- **LLM** : API Groq (gratuit) avec repli Gemini → Mistral → Ollama
- **DB** : PostgreSQL 16 + pgvector
- **Frontend** : Next.js 15 + Tailwind + shadcn/ui
- **Observabilité** : Langfuse (auto-hébergé)

## Démarrage rapide

```bash
cp .env.example .env
# Remplir au moins GROQ_API_KEY et JWT_SECRET dans .env
docker compose up --build
```

- API : http://localhost:8000/docs (Swagger)
- Dashboard : http://localhost:3000
- Langfuse : http://localhost:3001

## Structure du repo

```
welyne-one/
├── api/                # FastAPI : routes, modèles, schémas, migrations
│   ├── app/
│   │   ├── core/       # config, DB, sécurité
│   │   ├── models/     # SQLAlchemy (tables du §4 de la spec)
│   │   ├── schemas/    # Pydantic (JobSpec, CandidateProfile, ScoreCard)
│   │   └── api/routes/ # endpoints REST
│   └── alembic/        # migrations
├── worker/             # Celery + graphes LangGraph (agents A0-A9)
│   ├── llm_gateway/    # passerelle LLM avec repli multi-fournisseurs
│   └── graphs/         # A0 orchestrateur + sous-agents
├── prompts/            # /prompts/<agent>/<nom>@vN.md (registre versionné)
├── evals/              # harnais d'évaluation (§5.4)
├── dashboard/          # Next.js (dashboard recruteur + portail candidat)
└── .github/workflows/  # CI
```

## Méthodes de travail (non négociables — voir spec §8.2)

- Trunk-based, petites PRs, revue par un autre stagiaire sous 24h, CI verte avant merge.
- Démo du vendredi sur données réelles.
- Tout écart de stack → documenté dans `DECISIONS.md`.
- Les prompts ne changent que par nouvelle version (`@vN`) + run d'éval. Jamais d'édition en place.
- Définition du "fini" : code + test + migration + trace Langfuse + ligne de doc dans ce README.

## État d'avancement

- [x] Phase 0 — scaffold repo, Docker Compose, CI, squelette auth, hello-world passerelle LLM
- [ ] Phase 1 (sem 2-4) — A3 parsing CV + A4 scoring + dashboard minimal + A0 v1
- [ ] Phase 2 (sem 5-6) — A1 création d'offre + A7 communications + porte HITL
- [ ] Phase 3 (sem 7-9) — A5 pré-qualification + A6 planification
- [ ] Phase 4 (sem 10-12) — A2 sourcing + A8 onboarding + A9 reporting + durcissement
