# Estimation du coût

*Établie le 20 novembre 2026, révisée le 23 novembre 2026 : l'analysant passe à Mistral Small 4, servi par Infomaniak ; l'analyste reste Sonnet 5.5 chez Anthropic. Tarifs hors taxes relevés ce jour-là. À vérifier pendant l'essai de décembre avec l'acte `cout` de la console, qui calcule le coût réel d'après l'usage renvoyé par chaque API.*

## Tarifs (par million de jetons, hors taxes)

| Modèle | Devise | Entrée | Sortie | Écriture en cache | Lecture en cache |
|---|---|---|---|---|---|
| Mistral Small 4 (analysant, Infomaniak) | CHF | 0,20 | 0,75 | — | — |
| Sonnet 5.5 (analyste, Anthropic) | USD | 2 | 10 | 2,50 | 0,10 |

Infomaniak n'annonce pas de remise de cache : tout le contexte de l'analysant est facturé à chaque appel, au prix plein de l'entrée. Ce prix reste bas. Chez les deux fournisseurs, la réflexion est facturée comme de la sortie.

## Hypothèses du calcul

- Une séance de 25 minutes en moyenne, soit environ 3 200 mots entendus, en 40 blocs.
- L'analysant (Mistral Small 4, réflexion activée) : de 2 000 à 12 000 jetons d'entrée par bloc selon l'avancée de la séance, et de 1 000 à 2 000 jetons de sortie, pensée comprise. La longueur de la pensée de Mistral en mode « high » n'est pas connue avant l'essai.
- L'analyste (Sonnet, effort faible) : environ 500 jetons de sortie par réponse. Son contexte (doctrine, conduite, carnet en cours, séance) fait 10 000 à 25 000 jetons, presque entièrement lus depuis le cache.
- Deux appels après la séance : ce que l'analysant retient (Infomaniak), le carnet (Anthropic).

## Estimation

| | Par séance |
|---|---|
| Analysant (40 blocs) | ~0,10 à 0,15 CHF |
| Analyste (40 réponses) | ~0,30 $ |
| Mémoire et carnet | ~0,01 CHF + ~0,05 $ |
| **Total** | **~0,35 $ + ~0,13 CHF** |

- **Un mois (environ 13 séances) coûte autour de 5 $ + 2 CHF, soit 6 à 7 € environ,** contre une dizaine de dollars avec Opus comme analysant. Le poste principal est désormais l'analyste.
- **L'essai de décembre** coûte entre 5 et 15 €, répartis entre les deux fournisseurs. Le million de crédits offert par Infomaniak au départ en couvre une partie.
- GitHub Actions et GitHub Pages sont gratuits pour un dépôt public. Les exécutions horaires sans séance n'appellent aucune API.

## Ce qui ferait monter le coût

- Une pensée de Mistral plus longue que prévu : en mode « high », sa verbosité peut être importante. Elle reste bon marché, mais elle allonge l'attente avant le premier mot.
- Des blocs très courts : plus de blocs, donc plus d'appels, pour la même durée.
- Le carnet de l'analyste à son plus plein (11 000 mots) : son coût reste faible, car il est lu depuis le cache.

Je conseille 20 $ de crédit chez Anthropic avec rechargement automatique, et une limite de dépense chez Infomaniak (voir MODE-OPERATOIRE.md, étapes 1 et 1 bis).
