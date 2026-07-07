# Harnais d'évaluation (spec §5.4)

C'est ce qui rend le projet sérieux — à ne pas traiter comme une case à cocher.

## Jeu de référence (livrable semaine 2)

- 30 CV réels anonymisés (PDF/DOCX/scans, mix FR/EN/AR)
- 5 fiches de poste
- Classements de référence faits par un recruteur humain

À placer dans `evals/golden_set/` (non versionné dans git — données personnelles,
voir `.gitignore` et spec §7 sur la conformité RGPD/2004-63).

## Évals à implémenter

| Éval | Cible | Fichier |
|---|---|---|
| Précision parseur (champ par champ) | ≥ 90% sur noms, dates, intitulés, compétences | `test_parser_accuracy.py` |
| Corrélation de rang scoring (Spearman) | ≥ 0.75 vs classement recruteur | `test_scoring_correlation.py` |
| Cohérence scoring (3 passages/CV) | écart-type < 5 points / 100 | `test_scoring_consistency.py` |
| Sonde de biais | scores identiques sous permutation nom/genre | `test_bias_probe.py` |
| Taux de parsing réussi | ≥ 95% sans erreur bloquante | `test_parser_success_rate.py` |

## Exécution

```bash
make evals
```

Les résultats s'ajoutent à `/evals/reports/` (horodatés) et sont montrés à la démo hebdo.
