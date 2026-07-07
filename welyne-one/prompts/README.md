# Registre de prompts

Convention (spec §5.3) : `/prompts/<agent>/<nom>@vN.md`

Règles :
- Un changement de prompt = une nouvelle version (`@v2`, `@v3`, ...), jamais une édition en place.
- Chaque nouvelle version doit être accompagnée d'un run d'éval (`make evals` dans `/evals`).
- Au démarrage de l'API, ces fichiers sont synchronisés vers la table `prompt_versions`
  (TODO Phase 1 : script de sync, ex. `api/app/core/prompt_sync.py`).
- Toute sortie LLM stockée en base porte `(model, prompt_version)` pour la traçabilité.

## Agents et leurs prompts (à peupler au fil des phases)

- `a1/` — génération JobSpec, variantes par canal
- `a3/` — extraction CandidateProfile
- `a4/` — grille de scoring (voir `scoring_grid@v1.md`)
- `a5/` — génération de questions de pré-qualification
- `a7/` — personnalisation des emplacements de templates
- `a8/` — RAG Q&R onboarding
