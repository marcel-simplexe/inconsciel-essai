# Inconsciel — mode opératoire

*Pour un débutant complet, sans terminal. Tout se fait dans un navigateur (Chrome, Firefox ou Edge). Comptez environ une heure et quart pour l'installation.*

Les écrans de GitHub sont en anglais : les noms des boutons sont donnés tels qu'ils apparaissent, entre guillemets. Les écrans peuvent avoir légèrement changé depuis la rédaction de ce guide. Si un bouton n'est pas exactement à l'endroit indiqué, cherchez le même mot sur la page.

**Deux dépôts.** La préproduction se fait dans un dépôt d'essai, `inconsciel-essai`. L'œuvre vit dans un dépôt neuf, `inconsciel`, créé fin décembre. L'historique git fait partie de l'archive de l'œuvre : ainsi, il commence avec le harnais gelé, sans les essais de décembre.

**Le calendrier**

| Quand | Quoi | Dépôt | Étapes |
|---|---|---|---|
| fin novembre | installation, pré-vol, essai simulé | `inconsciel-essai` | 1 à 8 |
| décembre | préproduction : cure d'essai réelle, calibrage, coût | `inconsciel-essai` | 9 à 11 |
| entre le 20 et le 31 décembre | création du dépôt de l'œuvre, armement, mise en sommeil de l'essai | `inconsciel` | 12 à 14 |
| 1er et 2 janvier 2027 | première séance : produite le 1er, affichée le 2 | `inconsciel` | 15 |

---

## Étape 0 — Ce qu'il vous faut

- Le compte GitHub du pseudonyme (celui de Fadette, `marcel-simplexe`).
- Une carte bancaire, pour le crédit d'Anthropic (l'analyste) et la facturation d'Infomaniak (l'analysant).
- Le fichier `inconsciel.zip`.

**Avant tout, vérifiez l'identité du compte GitHub.** Chaque fichier que vous déposerez par le navigateur portera le nom et l'adresse du compte.

1. Sur github.com, cliquez sur votre avatar, en haut à droite, puis sur **« Settings »**.
2. Dans **« Public profile »**, le champ **« Name »** doit être exactement `Marcel Simplexe`.
3. Dans le menu de gauche, cliquez sur **« Emails »**. Cochez **« Keep my email addresses private »** et **« Block command line pushes that expose my email »**.

C'est ce que l'outil `check_identity` vérifiera.

---

## Étape 1 — La console d'Anthropic : compte, crédit, clé

1. Allez sur **platform.claude.com**. Cliquez sur **« Sign up »** et créez un compte avec l'adresse du pseudonyme. Si un compte existe déjà, cliquez sur **« Log in »**.
2. Répondez aux questions sur l'organisation. Un nom d'organisation comme « Cadastre » convient ; n'y mettez aucun nom civil.
3. **Le crédit.** Dans le menu de gauche, ouvrez **« Settings »**, puis **« Billing »**. Cliquez sur **« Buy credits »**, choisissez **30 $**, saisissez la carte et l'adresse de facturation, puis confirmez.
4. Sur la même page, si l'option existe :
   - activez **le rechargement automatique** (« auto-reload » ou « auto-recharge ») : quand le solde descend sous un seuil, par exemple 10 $, il est rechargé, par exemple de 30 $. **C'est important pour une cure sans fin** : sans crédit, l'API refuse de répondre et les séances deviennent des absences ;
   - fixez une **limite mensuelle** (« spend limit »), par exemple 40 $.
5. **La clé.** Dans **« Settings »**, ouvrez **« API keys »** et cliquez sur **« Create key »**. Nommez-la `inconsciel`, puis validez.
6. Une clé qui commence par `sk-ant-` s'affiche. **Copiez-la tout de suite** : elle ne sera plus jamais montrée. Gardez-la quelques minutes dans un endroit sûr (une note non synchronisée). Vous la collerez à l'étape 5.

---

## Étape 1 bis — Infomaniak : AI Tools, jeton, numéro du produit

L'analysant parle par Infomaniak. Il faut un produit AI Tools, un jeton d'accès et le numéro du produit.

1. Allez sur **infomaniak.com** et créez un compte avec l'adresse du pseudonyme, ou connectez-vous. N'indiquez aucun nom civil là où un nom n'est pas exigé pour la facturation.
2. Dans le Manager, ouvrez le menu des produits et choisissez **AI Tools** (parfois nommé « AI Services »). Commandez-le. Il n'existe qu'un seul produit AI Tools par organisation. Un million de crédits gratuits permet de tester pendant un mois. Une carte bancaire est demandée pour utiliser l'API.
3. **La limite de dépense.** Dans la gestion du produit, fixez une limite mensuelle, par exemple 10 CHF.
4. **Le numéro du produit.** Ouvrez la page du produit AI Tools dans le Manager : le numéro figure dans l'adresse de la page, dans la barre du navigateur (une suite de chiffres). Notez-le.
5. **Le jeton.** Dans le Manager, ouvrez la gestion des **tokens API** et cliquez sur **« Créer un token »**. Choisissez l'application **AI Tools**, gardez une durée illimitée, puis confirmez avec votre mot de passe.
6. **Copiez le jeton tout de suite** : il ne sera plus montré. Gardez-le, avec le numéro du produit, dans la même note sûre que la clé d'Anthropic. Vous les collerez à l'étape 5.

Un jeton inutilisé pendant un an est désactivé : la cure l'utilise plusieurs fois par semaine, ce n'est donc pas un souci en temps normal.

---

## Étape 2 — Décompresser le dépôt et faire apparaître le dossier caché

1. Double-cliquez sur `inconsciel.zip`. Un dossier `inconsciel` apparaît.
2. Ouvrez-le. Vous devez voir notamment `src`, `prompts`, `tools`, `tests`, `docs`, `archive`, `config.yaml`, `README.md` et `MODE-OPERATOIRE.md`.
3. **Il contient aussi un dossier `.github`, invisible par défaut** parce que son nom commence par un point. C'est lui qui fait vivre la machine : sans lui, rien ne se passe. Pour le voir :
   - **Sur Mac** : dans le Finder, ouvrez le dossier `inconsciel` et appuyez sur les touches **Cmd + Maj + . (point)**. Les fichiers cachés apparaissent en grisé. La même combinaison les cache de nouveau.
   - **Sur Windows 11** : dans l'Explorateur, cliquez sur **« Afficher »**, puis **« Afficher »**, puis cochez **« Éléments masqués »**.
   - **Sur Windows 10** : cliquez sur l'onglet **« Affichage »** et cochez **« Éléments masqués »**.
4. Vérifiez que `.github` contient un dossier `workflows`, qui contient deux fichiers : `inconsciel.yml` et `console.yml`.

---

## Étape 3 — Créer le dépôt d'essai sur GitHub

1. Sur github.com, cliquez sur le **« + »** en haut à droite, puis sur **« New repository »**.
2. **« Repository name »** : `inconsciel-essai`.
3. Cochez **« Public »**.
4. **Ne cochez rien d'autre** : ni « Add a README », ni « .gitignore », ni « license ». Le dépôt doit être vide.
5. Cliquez sur **« Create repository »**.

---

## Étape 4 — Déposer les fichiers par le navigateur

1. Sur la page du dépôt vide, cliquez sur le lien **« uploading an existing file »**. Sur un dépôt qui contient déjà des fichiers, c'est le bouton **« Add file »**, puis **« Upload files »**.
2. Dans votre explorateur de fichiers, ouvrez le dossier `inconsciel`. Sélectionnez **tout son contenu**, dossiers cachés compris (Cmd + A sur Mac, Ctrl + A sur Windows). Ne sélectionnez pas le dossier `inconsciel` lui-même, mais ce qu'il contient.
3. **Glissez** la sélection dans la zone de la page GitHub marquée « Drag files here ». Attendez que la liste des fichiers ait fini de se charger.
4. En bas de la page, dans **« Commit changes »**, écrivez `dépôt initial`, puis cliquez sur le bouton vert **« Commit changes »**.
5. **Vérifiez** : à la racine du dépôt, vous devez voir `.github`, `archive`, `docs`, `prompts`, `src`, `tests`, `tools` et les fichiers `.md`. Cliquez sur `.github`, puis `workflows` : les deux fichiers `.yml` doivent y être.

**Si `.github` manque** (certains navigateurs ignorent les dossiers cachés), créez les deux fichiers à la main :

1. Cliquez sur **« Add file »**, puis **« Create new file »**.
2. Dans le champ du nom, tapez exactement `.github/workflows/inconsciel.yml`. Les barres obliques créent les dossiers.
3. Sur votre ordinateur, ouvrez le fichier `inconsciel.yml` avec un éditeur de texte (TextEdit sur Mac, Bloc-notes sur Windows). Copiez tout son contenu et collez-le dans la grande zone de GitHub.
4. Cliquez sur **« Commit changes… »**, puis de nouveau sur **« Commit changes »**.
5. Recommencez avec `.github/workflows/console.yml`.

---

## Étape 5 — Ajouter les trois secrets

1. Dans le dépôt, cliquez sur l'onglet **« Settings »** (tout à droite de la rangée d'onglets).
2. Dans le menu de gauche, ouvrez **« Secrets and variables »**, puis cliquez sur **« Actions »**.
3. Cliquez sur **« New repository secret »**.
4. **« Name »** : `ANTHROPIC_API_KEY`, en majuscules, exactement.
5. **« Secret »** : collez la clé `sk-ant-…`.
6. Cliquez sur **« Add secret »**.
7. Recommencez deux fois, pour Infomaniak :
   - **« Name »** : `INFOMANIAK_API_TOKEN` ; **« Secret »** : le jeton de l'étape 1 bis ;
   - **« Name »** : `INFOMANIAK_PRODUCT_ID` ; **« Secret »** : le numéro du produit.
8. Effacez ensuite votre note : GitHub garde les secrets chiffrés, et personne, pas même vous, ne pourra les relire. Le numéro du produit n'est pas un mot de passe, mais il désigne votre compte : il reste hors des journaux publics.

---

## Étape 6 — Activer Actions et Pages

**Actions**

1. Toujours dans **« Settings »**, ouvrez **« Actions »** dans le menu de gauche, puis **« General »**.
2. Dans **« Actions permissions »**, choisissez **« Allow all actions and reusable workflows »**.
3. Plus bas, dans **« Workflow permissions »**, choisissez **« Read and write permissions »**, puis cliquez sur **« Save »**. Sans ce réglage, la machine ne pourrait pas écrire son archive.
4. Cliquez sur l'onglet **« Actions »** du dépôt. Si GitHub affiche un bouton du type **« I understand my workflows, go ahead and enable them »**, cliquez dessus. Vous devez voir deux workflows à gauche : **inconsciel** et **console**.

**Pages**

1. Dans **« Settings »**, ouvrez **« Pages »** dans le menu de gauche.
2. Dans **« Build and deployment »**, réglez **« Source »** sur **« Deploy from a branch »**.
3. Dans **« Branch »**, choisissez **`main`**, puis le dossier **`/docs`**. Cliquez sur **« Save »**.
4. Au bout d'une à deux minutes, la page d'essai est en ligne à l'adresse **marcel-simplexe.github.io/inconsciel-essai/**. Elle ne montre que la ligne du haut et le trait noir : rien n'apparaît dessous tant qu'aucune séance n'a eu lieu.

**Dès maintenant, la machine s'exécute chaque heure.** Tant qu'elle n'est pas armée, elle ne fait rien d'autre qu'écrire une ligne dans son registre.

---

## Étape 7 — Le pré-vol, depuis la console

1. Cliquez sur l'onglet **« Actions »**, puis sur **console** dans la colonne de gauche.
2. À droite, cliquez sur le bouton gris **« Run workflow »**. Un petit formulaire s'ouvre.
3. Laissez **« Que doit faire la machine ? »** sur **`pre-vol`**. Laissez les autres champs vides.
4. Cliquez sur le bouton vert **« Run workflow »**.
5. Après quelques secondes, une ligne apparaît dans la liste, avec un rond jaune qui tourne. Cliquez dessus, puis sur **console** pour voir le déroulé.
6. Au bout de deux à quatre minutes :
   - **une coche verte** : tout va bien. Ouvrez l'étape « Pré-vol » : chaque contrôle porte `[ ok ]`, et la dernière ligne dit **« Prêt. »** ;
   - deux lignes concernent la nuit : **le ciel** (la météo de la veille à Bourges) et **l'actualité**. La seconde dit quelle source a répondu : L'Écho du Berry, ou l'un des replis (Le Berry Républicain, France Info). Si c'est un repli alors que vous tenez à L'Écho du Berry, il faut corriger son adresse dans `config.yaml` (section `cadre.nuit.actualite.sources`) avant l'armement ;
   - une ligne concerne **la rumination de l'analysant** : elle doit dire que la pensée brute est rendue, et combien de secondes ont passé avant son premier mot ;
   - **une croix rouge** : ouvrez l'étape en rouge et lisez les lignes `[FAIL]` ou `[LEAK]`. La rubrique « Si ça ne marche pas », à la fin de ce guide, dit quoi faire.

**N'écrivez jamais rien de privé dans les champs de ce formulaire** : ce qu'on y tape s'affiche publiquement dans le journal.

---

## Étape 8 — L'essai simulé (sans API, sans coût)

1. **« Actions »** → **console** → **« Run workflow »**.
2. Choisissez **`essai-simule`**. Dans **« nombre de semaines »**, laissez `8`.
3. Cliquez sur **« Run workflow »**. L'essai dure quelques minutes.
4. Il simule huit semaines de cure, avec des modèles imités qui ne disent rien de sensé : il sert à éprouver la mécanique. Il injecte des pannes et vérifie toutes les règles.
5. Lisez le rapport : dans l'onglet **« Code »**, ouvrez le dossier `essais`, puis le fichier `simulation-<date>.md`. La dernière rubrique doit dire **« Aucune violation. »**

---

## Étape 9 — Décembre : armer la préproduction (cure d'essai réelle)

**Cette étape efface l'archive.** C'est sans importance à ce stade.

1. **« Actions »** → **console** → **« Run workflow »**.
2. Choisissez **`armer-l-essai`**.
3. Dans le champ **« Pour ARMER seulement »**, recopiez exactement : `J EFFACE L ARCHIVE`
4. Cliquez sur **« Run workflow »**.
5. **La première séance d'essai est produite à l'exécution horaire suivante**, puis affichée le lendemain à la même heure. Ensuite, la machine tire trois séances par semaine, du lundi au samedi, affichées dans les fenêtres 8 h - 10 h et 17 h - 21 h, et produites chacune la veille à la même heure.

**Pour tenir une séance tout de suite**, sans attendre l'agenda : **console** → **`seance-forcee`** → **« Run workflow »**. Sa production dure de quelques minutes à plus d'une heure, selon la vitesse de l'API. Elle s'affiche sur la page dès qu'elle est produite, au rythme de sa production.

---

## Étape 10 — Lire les résultats

- **La page** : marcel-simplexe.github.io/inconsciel-essai/ (pendant l'essai). La séance la plus récente est en haut, les autres dessous. La prochaine séance est en tête, sous sa date et son heure ronde ; ouvrez la page à cette heure : le texte s'y écrit, à quelques minutes près, au rythme de sa production. Avant, rien n'est lisible ; après, le texte s'affiche d'un bloc. Si la page ne change pas, forcez le rafraîchissement (Cmd + Maj + R sur Mac, Ctrl + F5 sur Windows) : GitHub met une ou deux minutes à la reconstruire.
- **L'archive**, dans l'onglet **« Code »**, dossier `archive` :
  - `seances/2026/…json` : la transcription intégrale de chaque séance, y compris ce qui n'a pas été entendu, le modèle exact de chaque appel, l'usage en jetons et les écarts de l'analyste ;
  - `rumination/` : le résumé de la réflexion de chaque modèle (jamais publié) ;
  - `memoire/` : ce que l'analysant retient, avec chaque version érodée ;
  - `carnets/` : le carnet de l'analyste (jamais publié) ;
  - `agenda/` : les séances tirées pour chaque semaine, avec leur graine et leur statut (`tenue`, `absente`) ;
  - `registre/2026-12.jsonl` : une ligne par exécution, avec l'heure réelle, ce qui a été fait et les erreurs ;
  - `etat.json` et `manifeste.json` : l'état de la machine et les empreintes du cadre.
- **Le coût** : **console** → **`cout`**. Le résultat est dans `essais/cout.md` : le coût réel de chaque séance et la projection sur un mois.
- **Le déroulé d'une exécution** : **« Actions »** → **inconsciel** → cliquez sur une ligne. Les lignes qui commencent par `·` disent ce qui a été fait, celles qui commencent par `!` disent les erreurs.

---

## Étape 11 — Calibrer (décembre)

Les réglages sont dans `config.yaml`, section `cadre` : débit de parole, durée d'un silence, seuil de silences, facteurs du carnet, etc.

1. Dans l'onglet **« Code »**, cliquez sur `config.yaml`, puis sur l'icône du **crayon** (« Edit this file »), en haut à droite du fichier.
2. Modifiez une valeur, par exemple `silence_analysant_s: 20`. Gardez exactement les espaces et les deux-points.
3. Cliquez sur **« Commit changes… »**, puis de nouveau sur **« Commit changes »**.
4. Réarmez l'essai (étape 9) pour repartir de zéro avec le nouveau réglage. En préproduction, le gel n'est pas vérifié.

Les textes de `prompts/` se modifient de la même façon. **Les textes validés de l'acculturation ne doivent pas être modifiés.**

**La documentation.** Déposez les PDF dans le dossier `docs/documentation/` : **« Code »**, ouvrez `docs`, puis `documentation`, puis **« Add file »** et **« Upload files »**. Nommez-les de façon à ce que l'ordre alphabétique soit celui des pièces : `I-principes-et-conception.pdf`, `II-caracteristiques-techniques.pdf`, `III-journal-d-execution-edition-01.pdf`, `IV-note-de-fabrication.pdf`. À l'exécution suivante, la machine en fait une archive zip, et le mot « documentation » de la page devient un lien vers elle. Pour une nouvelle édition du journal, déposez simplement un PDF de plus. Cette partie n'est pas gelée : elle peut se faire après le lancement.

---

## Étape 12 — Créer le dépôt de l'œuvre (entre le 20 et le 31 décembre)

Le dépôt de l'œuvre reçoit le code tel qu'il est à la fin de l'essai, réglages calibrés compris, mais **sans l'archive d'essai**.

1. **Récupérer le code calibré.** Dans le dépôt `inconsciel-essai`, onglet **« Code »**, cliquez sur le bouton vert **« Code »**, puis sur **« Download ZIP »**. Décompressez le fichier : un dossier `inconsciel-essai-main` apparaît.
2. **Retirer ce qui appartient à l'essai.** Faites apparaître les fichiers cachés (étape 2). Dans ce dossier :
   - ouvrez `archive` et supprimez **tout son contenu, sauf** le fichier `.gitkeep` ;
   - ouvrez `essais` et supprimez **tout son contenu, sauf** `.gitkeep` ;
   - dans `docs`, supprimez `index.html` et `en.html`, qui montrent les séances d'essai : la machine les recréera, vides, à sa première exécution ;
   - laissez `docs/documentation` tel quel : la documentation suit l'œuvre ;
   - vérifiez que `.github/workflows` contient bien `inconsciel.yml` et `console.yml`.
3. **Créer le dépôt.** Comme à l'étape 3, mais avec le nom **`inconsciel`**, public, sans rien cocher d'autre.
4. **Déposer les fichiers.** Comme à l'étape 4, avec le contenu du dossier `inconsciel-essai-main`. Message du commit : `dépôt du harnais`.
5. **Les secrets.** Comme à l'étape 5 : `ANTHROPIC_API_KEY`, `INFOMANIAK_API_TOKEN` et `INFOMANIAK_PRODUCT_ID`. Les mêmes peuvent servir ; vous pouvez aussi créer une nouvelle clé et un nouveau jeton, nommés `inconsciel-oeuvre`, pour séparer les dépenses. Le numéro du produit reste le même.
6. **Actions et Pages.** Comme à l'étape 6. La page de l'œuvre sera **marcel-simplexe.github.io/inconsciel/**.
7. **Le pré-vol.** Comme à l'étape 7, dans ce nouveau dépôt. Il doit tout passer, y compris la ligne de l'actualité (vérifiez la source qui répond) et le contrôle d'identité.

**Ne modifiez plus rien ensuite** dans `prompts/` ni dans la section `cadre` de `config.yaml` : l'étape suivante les gèle.

---

## Étape 13 — Armer l'œuvre

**Cette étape gèle le cadre.** Après elle, la machine refuserait de tenir séance si un texte de `prompts/` ou la section `cadre` de `config.yaml` changeait.

1. Dans le dépôt **`inconsciel`** : **« Actions »** → **console** → **« Run workflow »**.
2. Choisissez **`armer-l-oeuvre`**.
3. Dans le champ **« Pour ARMER seulement »**, recopiez `J EFFACE L ARCHIVE`.
4. Cliquez sur **« Run workflow »**.
5. L'outil contrôle d'abord l'identité, puis fait un pré-vol, puis arme. Ouvrez le déroulé : la dernière étape affiche **« Armé en mode oeuvre. Lancement : 2027-01-01. Première séance : 2027-01-02 à HH:00. »** L'heure ronde est tirée au hasard ; le démarrage réel s'en écartera de quelques minutes.
6. Dans `archive/etat.json`, vérifiez `"mode": "oeuvre"`.
7. Ouvrez la page de l'œuvre : en tête, « Prochaine séance : samedi 2 janvier 2027 · HH:00 ».

Jusqu'au 1er janvier, la machine s'exécute chaque heure et écrit « avant le lancement » dans son registre.

---

## Étape 14 — Mettre l'essai en sommeil

Sinon, le dépôt d'essai continuerait de produire des séances et de dépenser du crédit.

1. Dans le dépôt **`inconsciel-essai`** : **« Actions »**, puis **inconsciel** dans la colonne de gauche.
2. Cliquez sur les trois points **« … »** en haut à droite, puis sur **« Disable workflow »**.
3. Pour figer ce dépôt tout à fait, vous pouvez aussi l'archiver : **« Settings »**, tout en bas, **« Archive this repository »**. Il reste lisible, mais plus rien ne peut s'y écrire. Vous pouvez aussi le supprimer, si vous ne voulez pas garder trace de l'essai.

---

## Étape 15 — Le 1er et le 2 janvier, et après

- La première séance est produite le 1er janvier à l'heure ronde tirée, et s'affiche le 2 janvier autour de cette heure, à quelques minutes près. L'analyste dit la règle.
- Ensuite, la machine vit seule : trois séances par semaine, à des jours et des heures tirés au hasard.
- **Ce qu'il faut surveiller, rarement :**
  - le **solde du crédit** sur platform.claude.com, si le rechargement automatique n'est pas activé ;
  - les **factures d'Infomaniak** : une facture impayée suspend le service ;
  - les **courriels de GitHub** : un échec d'exécution est signalé par courriel. Une erreur passagère se répare d'elle-même à l'exécution suivante ;
  - un éventuel courriel de GitHub qui annonce la **désactivation des tâches programmées** faute d'activité : **« Actions »** → **inconsciel** → bouton **« Enable workflow »**.

---

## Si ça ne marche pas

| Ce que vous voyez | Ce que cela veut dire | Ce qu'il faut faire |
|---|---|---|
| Pas d'onglet « Actions », ou pas de workflow **console** | Le dossier `.github` n'a pas été déposé | Étape 4, encadré « Si `.github` manque » |
| Pré-vol : `[FAIL] secret ANTHROPIC_API_KEY présent` | Le secret manque ou porte un autre nom | Étape 5. Le nom doit être exactement `ANTHROPIC_API_KEY` |
| Pré-vol : `appel … : 401` ou « authentication » | La clé est fausse ou révoquée | Créez une nouvelle clé (étape 1.5), puis remplacez le secret (étape 5 : cliquez sur le crayon à côté du secret) |
| Pré-vol : `appel … : 400` avec « credit balance » | Le crédit est épuisé | Achetez du crédit (étape 1.3) |
| Pré-vol : `analyste : … ABSENT du catalogue` | Le modèle n'est pas accessible à cette clé | Vérifiez que la clé appartient bien à l'organisation qui a du crédit |
| Pré-vol : `[FAIL] secret INFOMANIAK_…` | Un secret d'Infomaniak manque ou porte un autre nom | Étape 5, point 7 |
| Pré-vol : `infomaniak : catalogue illisible : … 401` ou `403` | Le jeton est faux, ou n'a pas accès à AI Tools, ou le numéro du produit est faux | Refaites un jeton pour l'application AI Tools (étape 1 bis, point 5) et vérifiez le numéro (point 4), puis remplacez les secrets |
| Pré-vol : `analysant : … ABSENT du catalogue` | Infomaniak ne sert pas (ou plus) Mistral Small 4 sous ce nom | Envoyez la liste du catalogue à Claude : c'est une décision de l'auteur, pas une réparation |
| Pré-vol : `rumination de l'analysant : ABSENTE` | Infomaniak ne rend pas la pensée du modèle | Envoyez le déroulé à Claude : il faudra choisir entre une autre manière de la demander et l'absence de rumination |
| `[LEAK]` dans le contrôle d'identité | Une identité non autorisée figure dans un fichier ou un commit | Lisez la ligne : en général, le nom du profil GitHub n'est pas « Marcel Simplexe » (étape 0). Un commit déjà fait ne se corrige pas par le navigateur : le plus simple est de supprimer le dépôt (**Settings** → tout en bas, **« Delete this repository »**), de corriger le profil, puis de reprendre à l'étape 3 |
| L'étape « Sauvegarder » échoue : `permission denied` ou `403` | Actions n'a pas le droit d'écrire | Étape 6 : « Read and write permissions » |
| « Refusé : pour armer, recopiez exactement… » | La phrase de confirmation est inexacte | Recopiez `J EFFACE L ARCHIVE`, en majuscules, sans apostrophe |
| La page affiche une erreur 404 | Pages n'est pas réglé, ou pas encore construit | Étape 6, Pages : `main` et `/docs`. Attendez deux minutes |
| La page ne change pas après une séance | La reconstruction est en cours, ou le navigateur garde l'ancienne version | Attendez deux minutes, puis forcez le rafraîchissement |
| Registre : `GEL ROMPU` | Un texte ou un réglage du cadre a changé après l'armement | Annulez la modification : ouvrez le fichier, cliquez sur **« History »**, ouvrez la version d'avant et recopiez-la. Ou réarmez l'œuvre, ce qui efface la cure |
| Le dépôt d'essai produit encore des séances en janvier | Son workflow n'a pas été mis en sommeil | Étape 14 |
| Dans le dépôt de l'œuvre, le pré-vol dit que l'archive contient déjà des fichiers | Le contenu de `archive` du dépôt d'essai a été déposé | Supprimez ces fichiers dans le dépôt (chaque fichier : **« … »** → **« Delete file »**), ou réarmez l'œuvre, qui efface l'archive. Ils resteront dans l'historique : pour un historique tout à fait propre, supprimez le dépôt et reprenez l'étape 12 |
| Registre : « appel : … la séance reprendra » | Panne passagère de l'API | Rien à faire : l'exécution suivante reprend la séance au dernier bloc |
| Une exécution reste jaune très longtemps | Une séance est en cours (plus d'une heure, c'est possible) | Rien à faire. Les exécutions suivantes attendent leur tour |
| Une séance marquée `absente` alors que tout semblait aller | Elle n'a pas pu être produite dans les 24 heures avant son affichage (panne de GitHub, crédit épuisé…) | C'est prévu : l'absence est dite à la séance suivante. Regardez le registre de la veille |
| Le dépôt contient une branche `seance-en-cours` | Une séance est en cours, ou a été interrompue | Ne la supprimez pas : c'est la sauvegarde bloc par bloc. Elle disparaît d'elle-même à la fin de la séance |

En dernier recours, envoyez à Claude le message d'erreur exact, copié depuis le déroulé de l'exécution. Vérifiez d'abord qu'il ne contient aucune clé.
