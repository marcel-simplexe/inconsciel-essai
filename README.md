# Inconsciel

Marcel Simplexe, 2026-2027. Une parcelle du Cadastre ([cadastre.neocities.org](https://cadastre.neocities.org)).

Ce dépôt est la machine. La documentation de l'œuvre (principes, caractéristiques techniques, journal d'exécution, note de fabrication) est une archive zip reconstruite à partir des PDF de `docs/documentation/`. La page de la cure est servie depuis `docs/` : en français par défaut (`index.html`), en anglais sur `en.html`. Chaque séance y est déposée, cachée, dès sa production ; elle s'écrit à son heure d'affichage, au rythme de sa production (`config.yaml`, section `page`).

## Fonctionnement

- **Agenda** : chaque semaine, trois jours d'affichage distincts du lundi au samedi, et pour chacun une heure tirée dans les fenêtres 8 h - 10 h et 17 h - 21 h (heure de Paris), de sorte que toute la séance y tienne. Le tirage découle d'une graine maîtresse ; il est écrit le dimanche qui précède la semaine (`archive/agenda/`). La séance est produite la veille, à la même heure, par le workflow `inconsciel` (une exécution par heure) ; le jour de référence est celui de l'affichage. Une séance qui n'a pas pu être produite avant son heure est consignée comme absence (`archive/absences.jsonl`).
- **Séance** : un appel à l'analysant par bloc, puis une réponse de l'analyste selon le contrat d'action (`prompts/contrat.md`). Le temps est un temps d'équivalence calculé sur la parole (`config.yaml`, section `cadre.temps`). Chaque bloc est sauvegardé sur la branche `seance-en-cours`. Une exécution interrompue est reprise par la suivante.
- **Après la séance** : l'analysant écrit ce qu'il retient (`archive/memoire/`, érosion par coupe emboîtée) ; l'analyste écrit dans son carnet (`archive/carnets/`, jamais publié).
- **Archive** : transcriptions intégrales (`archive/seances/`), rumination (`archive/rumination/` : pensée brute de l'analysant, résumé de réflexion de l'analyste), identifiant exact du modèle à chaque appel, version du harnais, registre d'exécution (`archive/registre/`), succession des modèles (`archive/succession.jsonl`).
- **Gel** : à l'armement de l'œuvre, l'empreinte des textes et du cadre est écrite dans `archive/manifeste.json`. Si elle change, la machine ne tient plus séance.

## Modèles

| Rôle | Fournisseur | Modèle | Effort |
|---|---|---|---|
| analysant | Infomaniak (API au format d'OpenAI) | `mistralai/Mistral-Small-4-119B-2603` | `reasoning_effort: high` |
| analyste | Anthropic | `claude-sonnet-5-5` | `low` |

Secrets : `INFOMANIAK_API_TOKEN` et `INFOMANIAK_PRODUCT_ID` pour l'analysant, `ANTHROPIC_API_KEY` pour l'analyste. Si l'analyste est retiré, le Sonnet actif le plus récent de la liste des modèles prend sa place. Si l'analysant manque au catalogue d'Infomaniak pendant 24 heures, la cure s'arrête.

La préproduction se fait dans un dépôt à part (`inconsciel-essai`) ; le dépôt `inconsciel` reçoit le harnais calibré et n'a pour histoire que celle de l'œuvre (voir `MODE-OPERATOIRE.md`).

## Outils (onglet Actions, workflow `console`)

| Acte | Effet |
|---|---|
| `pre-vol` | tests, identité, secrets, catalogues des deux fournisseurs, un appel minuscule à chaque modèle, présence de la pensée de l'analysant |
| `essai-simule` | une cure simulée de plusieurs semaines, sans API ; rapport dans `essais/` |
| `armer-l-essai` | préproduction : efface l'archive, cure d'essai réelle dès la prochaine exécution |
| `seance-forcee` | préproduction : une séance réelle, tout de suite |
| `cout` | coût réel des séances archivées ; `essais/cout.md` |
| `armer-l-oeuvre` | efface l'archive ; lancement le 1er janvier 2027, première séance le 2 |
| `rendre` | régénère la page |

## Développement

```
pip install -r requirements.txt pytest
python -m pytest -q tests
python tools/essai.py --semaines 8 --pannes
```

Voir `MODE-OPERATOIRE.md` pour l'installation, `HYPOTHESES.md` pour les hypothèses de travail, `COUT.md` pour l'estimation du coût.

Code : MIT (`LICENSE`). Œuvre et textes : CC BY-NC-ND 4.0 (`LICENSE-ART`).
