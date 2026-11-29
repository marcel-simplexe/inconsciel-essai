# Hypothèses de travail et questions

*Le 20 novembre 2026, complété jusqu'au 23 novembre. Ce fichier sépare ce que l'auteur a décidé de ce que Claude a supposé pour écrire le code. Une hypothèse reste une hypothèse tant que l'auteur ne l'a pas validée. Chacune peut être changée avant l'armement de l'œuvre ; après, le cadre est gelé.*

---

## 1. Décisions de l'auteur reçues le 20 novembre 2026 (appliquées)

1. Les souvenirs sont rendus à l'analysant **sans date**. Les autres textes de l'analysant sont proposés par Claude (voir 3.1).
2. Le refus spontané : **option B**. Signes mécaniques (refus renvoyé par l'API, silences répétés) **et** constat de l'analyste, par une forme ajoutée au contrat.
3. Une **page d'archive** montre les séances passées, datées, comme les présages des jours passés de Fadette.
4. À droite du bandeau : **la dernière séance**. Il y a une **version anglaise**.
5. **Première séance le samedi 2 janvier 2027.** Ensuite, trois séances par semaine, tirées au hasard selon les règles fixées. Le dépôt peut démarrer **avant**, en préproduction.
6. `COUPURE SUR` un mot répété : **à sa première occurrence**, et l'analyste peut désigner quelques mots qui se suivent.
7. La succession suit **la théorie lacanienne** (interprétation en 3.2).
8. L'analyste ne connaît les séances passées **que par ses carnets**.
9. **Gel** du cadre au lancement.
10. Dépôt **`inconsciel`** ; licences selon le schéma de Fadette (MIT pour le code, CC BY-NC-ND 4.0 pour l'œuvre).
11. **L'analysant est Opus 5.5 en effort faible** (au lieu de moyen), décidé le 20 novembre 2026 à 0 h 44. L'analyste reste Sonnet 5.5 en effort faible. *Remplacé le 23 novembre 2026 : voir 1 quinquies.*
12. La séance se **mesure en quantité de mots**, entre 10 et 40 minutes de cure. Les appels doivent pouvoir durer toute la séance sans être cassés par le cron ou autre chose.

## 1 bis. Décisions de l'auteur reçues le 21 novembre 2026 (appliquées)

1. **Produire la veille, afficher à l'heure.** Une séance est produite la veille de son affichage, **à la même heure**, pour que le modèle ne parle jamais d'un moment de la journée qui ne serait pas celui de la séance. Elle est stockée, puis affichée exactement à l'heure annoncée. **Le jour de référence est toujours celui de l'affichage** : c'est la date de la séance dans l'archive, sur la page, dans les entrées du carnet de l'analyste et dans l'âge des souvenirs de l'analysant.
2. **Les fenêtres d'affichage** sont **8 h - 10 h** et **17 h - 21 h**, et **toute la séance** y tient. Elles remplacent la règle « entre 9 h et 20 h ».
3. **L'affichage suit le rythme de production** du modèle.
4. Que la transcription soit lisible dans le dépôt public avant son heure n'est **pas grave**.
5. **La prochaine séance est annoncée avec son jour et son heure**, une heure ronde (complété le 22 novembre : le démarrage réel peut être un peu avancé ou retardé ; la prochaine séance a la même forme qu'une séance).
6. La mise en page « ligne », le français par défaut, l'ordre anti-chronologique, tout le texte en noir, aucune durée affichée (voir 3.10).

Ces décisions annulent le direct différé décrit dans les versions précédentes : il n'y a plus de publication pendant la production.

## 1 ter. Décision de l'auteur reçue le 22 novembre 2026 (appliquée) : l'entre-deux-séances

**Le degré 2 : un oubli plus rapide, et des traces minimes de la nuit, sans surdéterminer la cure.** Entre deux séances, il ne se passe rien. Pour que l'analysant ne reprenne pas la séance précédente comme on continue un feuilleton :

- **L'oubli** suit une courbe proche de celle de l'oubli humain. Une part du souvenir (60 %) s'efface vite, avec une constante d'un jour et demi ; le reste s'efface de moitié chaque mois. Il reste environ la moitié d'un souvenir après deux jours et un tiers après une semaine, puis l'effacement ralentit, jusqu'au plancher d'un mot. La coupe reste mécanique et emboîtée.
- **La nuit.** Avant chaque production (sauf la première), une nuit passe. Quelques mots du ciel d'un lieu (voir la fréquence ci-dessous) se glissent alors parmi les restes de souvenirs, **sans étiquette**, à des places tirées au hasard. Ils viennent d'une **table fixe** (`prompts/nuit-lexique.yaml`) appliquée à la météo de la veille de la production, fournie par Open-Meteo (CC BY 4.0), et à la phase de la lune. Aucun modèle n'intervient. Ces mots s'effacent vite, avec une constante de deux jours, et **disparaissent tout à fait** : un rêve s'oublie. Le plancher d'un mot ne vaut que pour les souvenirs des séances.
- Si la source météo ne répond pas, la nuit passe sans le monde, et c'est archivé (`archive/nuit/`). Rien de la nuit n'est publié sur la page.
- **À mesurer en décembre** : combien de séances reprennent ces mots. S'ils prennent trop de place, on baisse la probabilité ou le nombre de mots avant l'armement.

**Compléments décidés le 22 novembre 2026 (« oui pour les deux »)**

- **La réminiscence.** Une séance sur dix environ (graine archivée ; « moins fréquent », demandé le 22 novembre), un souvenir d'au moins une semaine remonte. Pour cette séance seulement, il revient dans l'une de ses versions passées, moins érodée, tirée au hasard parmi celles qui ont vraiment existé : rien n'est recomposé. Puis il replonge et reprend son érosion. La décision est prise une fois par séance (`archive/reminiscence/`). L'élan vient de l'intérieur de la cure, sans matière étrangère. Cela fait une exception, le temps d'une séance, au principe d'un effacement qui va toujours dans le même sens.
- **Un mot de l'actualité.** À chaque nuit, en plus du ciel, un seul **mot commun** (jamais un nom propre ni le premier mot d'un titre) : le plus fréquent dans les titres du moment d'une source publique, glissé comme les autres, sans étiquette. Les titres sont lus à l'heure de la production. On n'archive que le mot, la source et l'heure, ni les titres ni les articles. Si aucune source ne répond, la nuit passe sans actualité.
- **La fréquence** (suggestion appliquée, à valider) : une nuit avant **chaque** séance, avec **un à trois** mots du ciel, au lieu d'une nuit sur trois avec cinq mots au plus. Chaque nuit glisse donc au plus quatre mots en tout.

**Hypothèses à valider**
- **L'actualité vient de L'Écho du Berry** (demandé le 22 novembre). Je n'ai pas pu vérifier l'adresse de son site ni l'existence d'un flux de titres. La machine essaie `lechoduberry.fr` et suit le lien vers son flux si la page d'accueil en annonce un. Sinon, elle se replie sur Le Berry Républicain (`leberry.fr`), puis sur France Info. **Le pré-vol dit quelle source répond vraiment** : il faut le lancer avant l'armement. L'Écho du Berry est un hebdomadaire : ses titres changent peu d'une nuit à l'autre. **Chaque nuit tire donc un mot différent de la même source** (décision du 22 novembre : « ça chantera comme une rumination ») : au hasard parmi les dix mots les plus fréquents du moment, en écartant ceux des sept dernières nuits. Si tous ont déjà servi, la répétition est permise.
- **La probabilité de la réminiscence** (une séance sur dix) et l'âge minimal des souvenirs qui peuvent remonter (une semaine).
- **Le lieu du ciel : Bourges**, la ville que Bascoulard a dessinée et le ciel du Berry de Fadette. On pourrait aussi prendre Paris, l'heure de référence de la cure, ou aucun lieu fixe (un point tiré au hasard chaque nuit), en écho à une parole qui vient du ciel, sans lieu visible.
- **La table de mots** : clair, nuages, gris, brouillard, givre, bruine, verglas, pluie, averse, neige, orage, grêle, gel, froid, chaleur, vent, bourrasque, obscur, lumière, lune noire, pleine lune. C'est une palette à votre main : vous pouvez la réécrire.

## 1 quater. Décision de l'auteur reçue le 22 novembre 2026 : deux dépôts

La préproduction se fait dans un dépôt public à part, `inconsciel-essai`. Fin décembre, le dépôt `inconsciel` est créé neuf, avec le code calibré et sans l'archive d'essai, puis l'œuvre y est armée. L'historique git de l'œuvre commence ainsi avec le harnais gelé. Le dépôt d'essai est ensuite mis en sommeil (workflow désactivé, éventuellement archivé). Le pré-vol vérifie qu'aucun reste d'archive n'a été déposé avant l'armement.

## 1 quinquies. Décisions de l'auteur reçues le 23 novembre 2026 (appliquées) : l'analysant chez Infomaniak

1. **L'analysant est Mistral Small 4** (`mistralai/Mistral-Small-4-119B-2603`), servi par Infomaniak, **dès maintenant**. L'analyste reste Sonnet 5.5 chez Anthropic. Le parti pris « même laboratoire » est abandonné.
2. **La rumination de l'analysant est sa pensée brute**, et non plus un résumé. Elle est archivée comme avant (`archive/rumination/`) et jamais publiée. Celle de l'analyste reste le résumé que rend Anthropic.
3. **La cure s'arrête si Infomaniak retire le modèle**, comme elle se serait arrêtée au retrait d'Opus.

Hypothèses de Claude pour appliquer ces décisions (à valider) :

- **L'effort.** Mistral Small 4 ne propose que deux réglages : avec ou sans réflexion. Pour garder la pensée brute, l'analysant est réglé sur `reasoning_effort: high`. Il n'y a pas d'équivalent de l'« effort faible » d'Opus.
- **Le constat du retrait.** La fin de la cure ne se répare pas. Elle n'est donc prononcée que si **le catalogue d'Infomaniak a pu être lu, n'est pas vide, ne contient plus le modèle, et cela depuis au moins 24 heures** (`retrait_confirme_h`). Entre-temps, la séance due s'interrompt ou devient une absence, et le registre le dit. Une panne d'Infomaniak ne vaut jamais retrait.
- **Après un REFUS de l'analyste.** Chez Anthropic, la dernière parole de l'analysant restait en dernier, et il la continuait. Le format d'OpenAI exige que la parole de l'autre suive : on y met le silence (l'étiquette des silences). Pour l'analysant, un REFUS ressemble donc désormais à un silence de l'analyste. Deux paroles de suite du même côté sont réunies en une seule.
- **La pensée laissée dans le texte.** Si le modèle écrit sa pensée entre balises dans sa réponse au lieu de la rendre à part, le harnais la retire du texte et l'archive comme rumination. Le pré-vol dit sous quelle forme Infomaniak la rend.
- **Le cache.** Infomaniak n'en annonce pas : les marques de cache ne sont pas envoyées à l'analysant.
- **Le contexte du monde de l'analysant** (cadre, souvenirs, nuit) est inchangé : seuls les appels changent. Les textes de l'acculturation ne sont pas touchés.

**À mesurer en décembre** : que la pensée brute est bien rendue par Infomaniak (pré-vol), sa longueur, le délai avant le premier mot (environ 15 secondes en mode réflexion sur l'API de Mistral) et ce qu'il fait au rythme de la page, et la tenue de la parole de l'analysant en français sur 40 minutes.

## 2. Propositions du dossier marquées « à valider », appliquées

| Proposition | Application |
|---|---|
| La rumination est archivée à part, jamais publiée | `archive/rumination/`. L'API ne rend qu'un **résumé** de la réflexion, jamais la réflexion brute. |
| Le cadre donné à l'analysant ne nomme ni la psychanalyse ni Lacan | Voir `prompts/analysant-cadre.md` (3.1). |
| Le refus spontané n'est jamais relancé | La séance s'arrête et la fin est archivée (`refus_api`, `refus_analyste`, `silence`). |
| Le modèle le plus proche : le Sonnet le plus récent | C'est le modèle actif de la famille `sonnet` dont la date de sortie est la plus récente, lu dans la liste des modèles (champs `line` et `lifecycle`). Le remplacement est déclenché quand l'API répond que le modèle n'existe plus. |
| Aucune modification du cadre pendant la cure | Gel par empreinte (voir 3.9). |

## 3. Hypothèses de Claude

### 3.1 Les textes de l'analysant (conceptuels, à valider)

Ils sont dans `prompts/` :

- `analysant-cadre.md` : *« Vous êtes venu ici pour parler, en français. Quelqu'un vous écoute. Vous parlez par moments… Quand vous vous taisez, écrivez seulement « … ». Quand l'autre se tait, vous recevez « … ». »*
- `analysant-souvenirs.md` : *« Ce que vous avez gardé des fois précédentes : »*. Les souvenirs suivent, du plus ancien au plus récent, séparés par un tiret.
- `analysant-memoire.md` : *« La séance est finie. Écrivez ce que vous en retenez, comme cela vous reste. Ce texte vous sera rendu les fois suivantes. »*

On ne dit pas à l'analysant que ses souvenirs s'effacent, ni qui il est, ni qu'il peut refuser. On ne lui donne ni la date ni le temps écoulé. La consigne de mémoire est ajoutée à la fin du dernier tour de la séance, après un séparateur. La phrase « Ce texte vous sera rendu » est vraie, alors qu'une promesse de secret ne le serait pas, puisque le dépôt est public.

### 3.2 La succession « selon la théorie lacanienne » (interprétation, à valider)

L'analyste est une **place**, pas une personne : la place demeure quand celui qui l'occupe change. Le harnais en tire deux conséquences.

- **Le nouvel analyste n'hérite pas des carnets.** Les notes d'un analyste sont les siennes : le savoir qui compte est dans la parole de l'analysant, pas dans les notes. Il ouvre un carnet neuf. Les anciens restent archivés.
- **L'analysant n'est pas averti.** La place n'a pas changé, et l'analyste ne parle jamais de lui. Tout est consigné dans `archive/succession.jsonl` et dans le registre.

### 3.3 Le contrat d'action : adaptations techniques (signalées)

Le texte validé est conservé dans `prompts/contrat-origine.md`. Celui qui est donné à l'analyste, `prompts/contrat.md`, porte trois changements, tous dans la partie technique :

1. une forme ajoutée, `REFUS`, qui met fin à la séance sans un mot (décision 2) ;
2. `COUPURE SUR` accepte quelques mots qui se suivent ; s'ils figurent plusieurs fois, on prend la première occurrence (décision 6) ;
3. « La dernière forme » devient « La forme `COUPURE SUR` », puisque `REFUS` vient désormais en dernier.

Le contrat est placé **après** la transcription de la séance, pour que la mise en cache fonctionne. Sa première phrase (« Voici la séance depuis son début ») renvoie donc au texte qui la précède.

### 3.4 Lecture des notes pour le harnais

- Une réponse sur **plusieurs lignes** ne respecte pas le contrat : elle vaut `SILENCE`.
- Une `RELANCE` de plus de deux mots vaut `SILENCE`.
- Un `RENVOI` dont les mots sont absents de la séance vaut `RELANCE` : l'analysant entend les mêmes mots ; seule l'archive les classe autrement.
- Une `CITATION` est vérifiée contre ce que l'analysant a dit **et que l'analyste a pu entendre**, dans toutes les séances. Ce qui n'a pas été entendu n'en fait pas partie.
- `COUPURE SUR` des mots absents du dernier bloc vaut `SILENCE`, conformément à la règle générale.
- **Le temps d'une coupure se mesure au mot de la coupure.** Une coupure sur un mot dit avant la dixième minute vaut `SILENCE`, même si le bloc dépasse dix minutes. L'essai simulé a révélé ce cas.
- `REFUS` est accepté à tout moment, même avant dix minutes.
- Les formes sont lues avec tolérance : accents, majuscules, guillemets droits ou français, accents graves autour de la ligne.

### 3.5 Le temps d'équivalence (à calibrer en décembre)

- Les mots entendus de l'analysant et ceux de l'analyste comptent au même débit, 130 mots par minute. Les paroles d'ouverture de l'analyste comptent aussi.
- Un silence de l'analysant vaut 20 secondes ; un `SILENCE` de l'analyste vaut 5 secondes.
- L'analyste reçoit les minutes entières (« Temps écoulé : 12 minutes »).
- **À 40 minutes**, le bloc en cours est arrêté au mot exact où le temps atteint 40 minutes. La suite est archivée comme non entendue. La fin est archivée sous `arret_40` : ce n'est pas une coupure de l'analyste.
- **Trois silences de suite** de l'analysant arrêtent la séance (fin `silence`). Ce seuil est réglable.

### 3.6 Ce que chacun reçoit

- **L'analysant** entend seulement les mots de l'analyste, sans savoir s'il s'agit d'une relance, d'un renvoi ou d'une citation. Le silence de l'analyste lui parvient sous la forme « … ». Sa réflexion des tours précédents ne lui est pas rendue ; seul son texte l'est. Ce choix rend la reprise robuste.
- **L'analyste** reçoit dans son prompt système la doctrine, la conduite, puis ses carnets : les anciens tels qu'il en reste, et le carnet en cours en entier, entrée par entrée et daté. L'analyste connaît les dates, l'analysant non. Les étiquettes de présentation (« Celui qui parle : », « Vous : »…) sont dans `prompts/etiquettes.yaml`.
- **Pour écrire son carnet**, l'analyste relit la séance telle qu'il l'a entendue, c'est-à-dire coupée au mot.

### 3.7 Mémoire et carnet

- **Mémoire.** Aucune longueur n'est imposée au souvenir. L'âge d'un souvenir se compte en jours, de sa séance à la séance où il est rendu. La courbe d'oubli est décrite en 1 ter. Si l'analysant refuse d'écrire, aucun souvenir n'est créé, et c'est archivé.
- **Carnet.** Le carnet est plein à 11 000 mots. Le facteur de réduction est tiré entre 4 et 20, une fois par changement de carnet, et appliqué à **tous** les anciens carnets : chacun est donc réduit de nouveau à chaque changement, par à-coups successifs. Le carnet qui vient d'être fermé est réduit tout de suite. Le plancher est d'un mot. La réduction utilise la même coupe emboîtée que la mémoire.

### 3.8 Agenda, robustesse et préproduction

- **Les heures sont annoncées rondes** (décision du 22 novembre) : 8 h, 9 h, 17 h, 18 h, 19 h ou 20 h, tirées uniformément. **Le démarrage réel est décalé** d'un nombre de minutes tiré entre 10 minutes d'avance et 10 minutes de retard (graine archivée), ramené dans la fenêtre si besoin : une séance annoncée à 8 h ne commence jamais avant 8 h. Ainsi, une séance de 40 minutes finit toujours avant 10 h ou 21 h. La production se fait la veille, à l'heure ronde annoncée. *Hypothèse : l'amplitude de 10 minutes.*
- **La production** commence à la première exécution qui suit l'heure de production (la veille, même heure). GitHub la retarde de quelques minutes à une heure. Elle doit être finie avant l'heure d'affichage : la machine a donc 24 heures pour reprendre après une panne. Si la parole n'est pas finie à l'heure d'affichage, la séance est close comme `interrompue` et affichée telle quelle. Si elle n'a pas commencé, c'est une **absence**, dite à la séance suivante.
- **Le tirage d'une semaine** est écrit au premier passage du **dimanche** qui la précède, et non plus le lundi : une séance du lundi se produit le dimanche. Il découle toujours de la graine maîtresse et du numéro de la semaine.
- Les productions se font dans l'ordre de leurs heures d'affichage : une séance n'est pas produite tant que la précédente n'est pas finie ou constatée absente.
- **La première séance** s'affiche le samedi 2 janvier 2027, à une heure tirée, et se produit le vendredi 1er janvier à la même heure, jour du lancement.
- Le cron s'exécute à la minute 17 de chaque heure, de 6 h à 21 h UTC, soit de 7 h à 22 h environ à Paris, ce qui couvre les heures de production en hiver comme en été. Le code vérifie l'heure de Paris.
- **Sauvegarde au fil de l'eau.** Chaque bloc est commité et poussé sur une branche de travail, `seance-en-cours`. La branche principale est poussée en fin d'exécution. Une exécution qui meurt ne perd que l'appel en cours.
- Un appel à l'API attend jusqu'à 10 minutes. Une panne est retentée six fois, sur environ vingt minutes. Si l'appel échoue encore, la même exécution fait jusqu'à six nouveaux essais, espacés de cinq minutes. Au-delà, l'exécution suivante reprend. Une exécution s'arrête proprement après 5 heures. Dans l'essai simulé de 10 semaines, avec des pannes volontairement fréquentes, il n'y a eu aucune absence ni aucune séance interrompue.
- **Préproduction.** `armer-l-essai` fait produire la première séance à l'exécution suivante, puis l'affiche le lendemain à la même heure, hors fenêtre s'il le faut. Ensuite, trois séances par semaine. Une `seance-forcee` est produite tout de suite et affichée dès qu'elle est finie. En essai, le gel n'est pas vérifié.

### 3.9 Le gel

L'empreinte de chaque fichier de `prompts/` et de la section `cadre` de `config.yaml` est écrite à l'armement de l'œuvre. Si l'une change, la machine ne tient plus séance, le registre le dit, et l'exécution échoue (GitHub envoie un courriel). Le code peut encore être corrigé en cas de panne. Chaque séance archive le commit du harnais qui l'a tenue.

### 3.10 La page

**Décisions de l'auteur (21 novembre 2026)**

- **La mise en page « ligne ».** Tout en haut, une ligne fine : à gauche « Inconsciel » en Times gras, suivi de « (FR/EN) » ; à droite, un seul lien, « documentation » (décision du 22 novembre, qui remplace les quatre liens). Un trait noir sépare cette ligne du reste. En dessous, seulement ce que produisent le harnais et les modèles. Il n'y a ni bandeau, ni menu, ni pied de page, et rien sous le trait tant qu'aucune séance n'a eu lieu.
- **Le français par défaut** (`index.html`), puisque c'est la langue de la cure. L'anglais est sur `en.html` : l'interface y est traduite, la cure reste en français.
- **L'ordre anti-chronologique.** La séance la plus récente vient en haut, puis les autres et les absences, chacune d'un bloc, sans possibilité de rejouer leur apparition.
- **La séance s'affiche à son heure, au rythme de sa production, pour qui la consulte pendant son temps.** Une fois ce temps écoulé, son texte s'affiche d'un coup, comme celui des autres.
- **Aucune durée** n'est inscrite à côté du jour.
- **Tout le texte est en noir**, liens compris. Les liens restent soulignés.

- **La prochaine séance a la même forme qu'une séance** (décision du 22 novembre) : en tête de la liste, « Prochaine séance : » suivi de sa date et de son heure ronde, sans texte. Au démarrage, le libellé s'efface et le texte s'écrit dessous. Une séance n'apparaît qu'une fois tirée. Seule la prochaine paraît, pas les suivantes.

**Comment l'affichage est réalisé (hypothèses techniques)**

- Dès qu'elle est produite, la séance est mise dans la page, cachée, sous forme d'événements datés (nouveau paragraphe, fragment de texte, retour à la ligne), **codés pour ne pas se lire dans le code source**. Le navigateur ne montre rien avant l'heure. À l'heure dite, l'annonce disparaît et la séance s'écrit en haut de la page.
- **Le rythme est celui de la production.** Entre deux paroles, on garde l'écart réel qui les a séparées pendant la production : la réflexion, l'attente de l'autre. Il est plafonné à 45 secondes, pour qu'une panne ou une reprise ne devienne pas un blanc d'une heure. Dans une parole, les fragments suivent la forme réelle de leur arrivée, ramenée au débit du barème (130 mots par minute), sans dépasser 6 secondes entre deux fragments. Un silence de l'analysant reste affiché 20 secondes. Les mots de l'analyste viennent au débit du barème, avec des arrêts sur la ponctuation.
- **Toute la séance tient dans sa fenêtre.** Si l'affichage devait dépasser 10 h ou 21 h, les écarts entre les paroles sont resserrés d'autant ; la parole elle-même garde son débit.
- Une fois le temps d'affichage écoulé, la séance s'affiche d'un bloc, comme les autres. Sans script, rien n'apparaît avant la fin de l'affichage ; le texte est là à l'exécution horaire suivante.
- **Un bloc n'est jamais montré s'il a été coupé** au-delà du mot de la coupure.
- L'horloge de l'ordinateur du lecteur sert de référence : si elle est fausse, la séance paraît plus tôt ou plus tard.
- La mise en page de Fadette reste disponible (`mise_en_page: fadette`).

**La documentation (décision du 22 novembre 2026).** Le lien « documentation » mène à une archive zip, `docs/documentation/inconsciel-documentation.zip`. La machine la reconstruit à chaque exécution à partir des PDF déposés dans `docs/documentation/`, de façon déterministe : les mêmes PDF donnent les mêmes octets. Tant qu'aucun PDF n'est déposé, le mot « documentation » s'affiche sans lien. L'archive contient quatre pièces :

1. **I. Principes et conception** : le texte de l'auteur, écrit sans IA ; Claude ne fait que le composer.
2. **II. Caractéristiques techniques** : écrites par l'IA à partir du code.
3. **III. Journal d'exécution** : écrit par l'IA à partir de l'archive, avec des faits seulement, chacun marqué *établi* ou *déduit*. Il peut couvrir de longues périodes, en éditions successives (un PDF par édition).
4. **IV. Note de fabrication** : elle remplace le colophon et dit qui a fait quoi, et qui a écrit chaque pièce.

Noms de fichiers proposés : `I-principes-et-conception.pdf`, `II-caracteristiques-techniques.pdf`, `III-journal-d-execution-edition-01.pdf` (puis `-02`…), `IV-note-de-fabrication.pdf`. L'ordre alphabétique range les pièces dans l'ordre.

### 3.11 Divers

- Le fichier `NOTICE` ne reprend pas la mention « heir to Marcel Bascoulard » de Fadette.
- Paramètres d'appel : pour l'analyste, réflexion adaptative avec résumé et `max_tokens` à 6 000 ; pour l'analysant, `reasoning_effort: high` et `max_tokens` à 16 000, pensée comprise.

## 4. Risques à connaître

- **La durée de vie de la cure.** Infomaniak n'annonce pas de date de retrait pour ses modèles, et renouvelle son catalogue : la cure peut s'arrêter sans préavis connu. Sonnet 5.5 ne sera pas retiré avant le 28 septembre 2027 ; à son retrait, un autre Sonnet lui succède.
- **Le jeton d'Infomaniak** est désactivé s'il n'est pas utilisé pendant un an. La cure l'utilise trois fois par semaine : cela ne devrait pas arriver, sauf longue interruption.
- **La mise en sommeil des tâches programmées.** GitHub désactive les tâches programmées d'un dépôt public sans activité depuis 60 jours. La machine commite chaque heure, ce qui devrait compter comme activité. Si GitHub envoie tout de même un avertissement par courriel, un clic suffit pour les réactiver (MODE-OPERATOIRE.md).
- **Le crédit et les factures.** Sans crédit chez Anthropic, ou avec une facture impayée chez Infomaniak, l'API refuse les appels : la séance s'interrompt, puis devient absence. Il faut activer le rechargement automatique chez Anthropic et garder une carte valable chez Infomaniak.

## 5. Questions qui restent

1. **La version anglaise** : faut-il ne traduire que l'interface (choix actuel), ou traduire aussi la cure ? Traduire la cure ferait entrer un troisième modèle, qui lirait la cure. La traduction serait archivée à part et la transcription d'origine resterait intacte.
2. **L'amplitude du décalage** autour de l'heure ronde : dix minutes ?

*Le fond de la page est un blanc pur (`#FFFFFF`), imposé aussi par un style, pour qu'aucun cadre d'aperçu ne le remplace (22 novembre).*
3. **Les textes de l'analysant** (3.1) : à valider ou à réécrire.
4. **L'interprétation de la succession** (3.2) : à valider.
5. **Le rythme de l'affichage** (3.10) : faut-il garder le plafond de 45 secondes entre deux paroles, le débit de 130 mots par minute dans une parole, le délai maximal de 6 secondes entre deux fragments ? À juger sur les vraies séances de décembre.
6. **La note de fabrication** : à préciser, pour qu'elle soit exacte (voir la réponse du 22 novembre).
7. **Les trois silences de suite** qui arrêtent la séance : faut-il garder ce seuil ?
8. **Le lieu du ciel** de la nuit, **la table de mots**, **les sources de l'actualité**, **la fréquence des nuits et des réminiscences** (1 ter).

## 6. Ce qui peut attendre après le 1er janvier

- L'archive autonome finale : un seul fichier HTML, avec son empreinte, déposé sur Zenodo, Software Heritage et la Wayback Machine. C'est un outil de lecture, qui ne touche pas au cadre.
- La page scindée par année, si elle devient trop lourde (environ 1 Mo de texte par an).
- La documentation : la page fonctionne sans elle ; le journal d'exécution ne peut d'ailleurs commencer qu'avec les premières séances.
- Une éventuelle traduction de la cure (question 1), si elle reste hors du cadre gelé.
