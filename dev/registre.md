# Awesome LEGO — registre d'avancement

*Maintainer's working notes, in French: what is left to do, check, decide or watch.*

Seul registre de ce qui reste à faire, à vérifier, à décider ou à surveiller pour l'annuaire (skill `passation`) ; contexte : `dev/contexte.md`. Une ligne ne disparaît jamais : `fait vX.Y`, `abandonné : raison` ou `fusionné → ID` ; à la clôture d'un lot, les lignes closes descendent dans `dev/registre-clos.md`. Identifiants `AL-n` : 1 à 47 reprennent l'ancienne liste « Ouvert » (projet claude.ai) ; AL-57 à AL-64 viennent de l'audit Opus du 26/11 (34 constats : 18 corrigés dans la #28, 15 rangés ici, 1 écarté : Scorecard à chaque poussée sur `main`, sans coût d'attente). Mis à jour le 30/11/2026 à 14 h 46 (v4.13.1 en ligne ; lot vitesse-fine en demande #73, prête, en attente de la fusion de Romain ; règle de vitesse du 30/11, amendée).

Priorités : P0 sécurité ou perte, P1 fausse une décision, P2 fiabilité, P3 confort, P4 à l'occasion, V veille. Exécutant : C (Claude), CC (Claude dans le Chrome de Romain), R (Romain), RM (revue mensuelle planifiée).

## Carte des fichiers

| Fichiers | Rôle |
|---|---|
| `data/`, `site-src/`, `scripts/`, `tests/`, `.github/`, `CHANGELOG.md`, `VERSION`, `MAINTENANCE.md`, `contributing.md`, `CLAUDE.md`, `passation.conf`, `dev/contexte.md`, `dev/registre.md`, `dev/consigne-revue.md` | source |
| `README.md`, `full-list.md`, `media/`, `package-lock.json` | détail : générés ou verrouillés (README, liste, images, verrou npm) ; les logos et icônes de `media/` sont des sources |
| `dev/registre-clos.md`, `dev/lots/` | détail : lignes closes, cahiers des lots |
| `fuzz/`, `.clusterfuzzlite/` | source : cibles, graines et dictionnaires du fuzzing hebdomadaire, construction de ClusterFuzzLite |
| `changes/` | source : fragments des demandes fusionnées (type et entrée), assemblés puis supprimés par le workflow Version |
| `dev/outils/` | source : copies des outils de la skill `outils-versionnement`, remplacées à chaque reprise |
| `LICENSE`, `LICENSE-CODE.md`, `LICENSES/`, `REUSE.toml`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `.editorconfig`, `.gitignore`, `package.json`, `.npmrc`, `renovate.json` | source : licences, règles du dépôt, configuration (`.npmrc` : délai de 3 jours tenu par npm) |

## Lots

| Lot | Items | Fichiers | Prérequis | Statut |
|---|---|---|---|---|
| notes-dev | AL-48, AL-67 | `dev/`, `passation.conf`, `CLAUDE.md`, `REUSE.toml` | — | fait 26/11 : demande #29 fusionnée par Romain à 23 h 26 ; arrivé : `dev/contexte.md`, `passation.conf` ; depuis : `dev/outils/passation.sh` lit les versions à trois chiffres (#57, 27/11) |
| gardes-fous | AL-50 | `scripts/hygiene.py`, `scripts/check_site.py`, `scripts/tidy.py`, `tests/`, `.github/workflows/check.yml`, `.github/workflows/render.yml`, `.github/workflows/tidy.yml`, `MAINTENANCE.md` | — | fait 27/11 : `dev/lots/gardes-fous.md` ; demande #31 fusionnée par Romain à 01 h 03 (d63bc99, sans numéro de version) ; arrivé : `dev/contexte.md` ; depuis : Render annule seulement sur une demande, pas sur `main` (#59, 27/11) |
| entretien | AL-22, AL-46, AL-57, AL-59, AL-60, AL-61, AL-62, AL-64 | `scripts/`, `site-src/`, `data/SCHEMA.md`, `.github/workflows/fixes.yml` | — | fait v4.5 : demande #35 fusionnée par Romain le 27/11 à 03 h 25 (47ddb7b) ; AL-59 abandonné, AL-46 laissé en veille |
| vitesse | AL-58 | `site-src/app.js` | — | fait v4.5 : même demande #35 |
| publication | AL-49, AL-51, AL-63 | `.github/workflows/`, `scripts/changes.py`, `renovate.json`, `CLAUDE.md` | — | fait 27/11 : `dev/lots/publication.md` ; demande #34 fusionnée par Romain à 03 h 42 (b4e0a0f, sans numéro : fragment `none`) ; variante sans écriture directe sur `main`, dépassée par publication-2 (AL-80 : depuis #57, l'application écrit sur `main`, exception du ruleset du 27/11) ; arrivé : `dev/contexte.md` ; AL-63 fait par #42 |
| rangement | AL-69 | `contributing.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `renovate.json` | accord de Romain ; après publication | abandonné : décision de Romain le 27/11 à 01 h 18 (gain faible) ; cahier `dev/lots/rangement.md` gardé |
| publication-2 | AL-80 | `.github/workflows/version.yml`, `pages.yml`, `preview.yml`, `release.yml`, `render.yml`, `fixes.yml`, `check.yml`, `scripts/changes.py`, `scripts/previews.py`, `scripts/build.py`, `MAINTENANCE.md`, `CLAUDE.md`, `contributing.md` | publication | fait v4.10 : `dev/lots/publication-2.md` ; essai réel du 28/11 (#60, v4.10 écrite par Version à 00 h 31) ; suite : AL-83 |
| acces-machines | AL-81 | `scripts/build.py`, `scripts/hygiene.py`, `site-src/index.html`, `site-src/about.html`, `site-src/footer.html`, `site-src/strings.json`, `site-src/style.css`, `tests/`, `MAINTENANCE.md` | — | fait v4.10 : `dev/lots/acces-machines.md` (demande #60 fusionnée par Romain le 28/11 à 00 h 31, v4.10 en ligne à 00 h 32) |
| a-propos | AL-84, AL-85 | `site-src/about.*`, `site-src/style.css`, `scripts/build.py`, `scripts/previews.py`, `.github/workflows/preview.yml`, `contributing.md`, `tests/`, `MAINTENANCE.md` | — | fait v4.11 : demande #61 fusionnée par Romain le 28/11 à 21 h 52 ; aperçus par commit : #62 à #64 ; suite : AL-86 |
| contributions | AL-87, AL-88, AL-91 | `.github/workflows/intake.yml`, `scripts/intake.py`, `scripts/suggestions.py`, `tests/test_intake.py`, `tests/test_suggestions.py`, `tests/budgets.json`, `MAINTENANCE.md`, `contributing.md`, `site-src/about.json`, `dev/consigne-revue.md`, `dev/lots/contributions.md`, `changes/` | — | reste : AL-88 (réponse au #65, sur l'accord de Romain) ; demande #67 fusionnée, v4.12 : `dev/lots/contributions.md` |
| premier-ecran | AL-82 | `scripts/build.py`, `scripts/measure_speed.py`, `scripts/hygiene.py`, `site-src/index.html`, `site-src/app.js`, `site-src/style.css`, `tests/test_build.py`, `tests/css-states.txt`, `MAINTENANCE.md`, `changes/` | — | fait v4.13 : demande #68 fusionnée par Romain le 29/11 à 17 h 38 ; `dev/lots/premier-ecran.md` ; suite : AL-93 |
| garde-attente | AL-93 | `scripts/check_site.py`, `tests/`, `MAINTENANCE.md`, `changes/` | — | fait 29/11 : demande #69 fusionnée par Romain à 19 h 41 (fragment `none`, cité par la prochaine version) ; `dev/lots/garde-attente.md` ; arrivé : `dev/contexte.md` ; suite : AL-94 |
| focus-marque | AL-94 | `site-src/app.js`, `scripts/check_site.py`, `MAINTENANCE.md`, `changes/`, `dev/lots/focus-marque/`, `dev/lots/garde-attente/etalon.py` | — | fait v4.13.1 : demande #70 fusionnée par Romain le 29/11 à 22 h 53 ; `dev/lots/focus-marque.md` ; suite : AL-96 |
| vitesse-fine | AL-98, AL-99 | `site-src/app.js`, `scripts/build.py`, `scripts/measure_speed.py`, `tests/test_build.py`, `MAINTENANCE.md`, `changes/` | — | reste : fusion de la #73 par Romain (prête le 30/11 à 14 h 45, fragment `patch`) ; puis « fait » et la version écrite par Version ; `dev/lots/vitesse-fine.md` |

## Gestes et décisions de Romain

| ID | P | Objet | Exécutant | Lot | Statut |
|---|---|---|---|---|---|
| AL-99 | P4 | Scripts de la page (`site-src/app.js`, `site-src/header.js`) servis sans minification, insérés tels quels par `scripts/build.py` ; Lighthouse 13.6.0 estime le gain à 2.4 KB pour un script inline (30/11, audit « Minify JavaScript ») ; terser est déjà dans le dépôt (`scripts/vendor.py`) | C | vitesse-fine | ouverte : faite dans la demande #73 (lot vitesse-fine, gardée selon la règle de vitesse du 30/11) ; close à la fusion |
| AL-98 | P4 | Au démarrage sur téléphone, `barH` (`site-src/app.js`, hauteur de la barre lue par `offsetHeight` après le déplacement des blocs) force une mise en page : 31 ms au téléphone lent sous trace, `ttShow` 6 ms ; économie estimée nulle par l'outil (la mise en page aurait lieu avant le premier affichage), non mesurée par `scripts/measure_speed.py` (essai de `chrome-devtools-mcp`, 30/11, diagnostic `ForcedReflow`) | C | vitesse-fine | ouverte : faite dans la demande #73 (lot vitesse-fine, gardée selon la règle de vitesse du 30/11) ; close à la fusion |
| AL-97 | P4 | Changement de langue après avoir ouvert le bloc « more » d'un mode marque et défilé dedans : le bloc revient fermé, la carte repère est dans un bloc fermé, la place est perdue (page en bas) ; même chose sur `main` avant la #70 (contre-vérification du lot focus-marque, 29/11) | C | — | ouverte : si un usage le montre |
| AL-88 | P3 | Ticket #65 (BrickGPT, guide de préparation d'une photo, proposé par son mainteneur) traité à la main, pas à pas | C, puis R pour la réponse publique | contributions | ouverte : étiquette posée ; contrôles de Romain (22 h 24) faits : exploitant non publié, fonctionnement non établi, pas redondant ; « il manque de quoi trancher » proposé, réponse rédigée (`dev/lots/contributions.md`, « Ticket #65 ») ; à poster sur l'accord de Romain, ticket laissé ouvert |
| AL-86 | P3 | Même audit pour l'annuaire et l'Observatoire (forme, texte, mode sombre, petit écran comparé à la version publiée de 320 à 390 px) | C, puis R | — | ouverte : rapport du 28/11 dans la conversation, rien de modifié |
| AL-83 | P3 | Reporter dans `harnais` (sources des skills) les modifications publiées sur claude.ai le 27/11 : numérotation à trois niveaux et modèle C dans `document-versionne`, `passation`, `outils-versionnement`, `vue-avancement` ; `audit-depot`, pas encore dans `harnais` | Claude Code sur l'ordinateur de Romain, quand il reprend `harnais` | — | ouverte : préparé dans `harnais/import cowork/skills-2026-11-27/` (`LISEZMOI.md`, `reporter.sh` : fusion à trois voies depuis la publication `882522d`, à refaire sur la version en ligne du moment ; essai du 27/11 : 3 fichiers en conflit) |
| AL-53 | P3 | Alertes Scorecard : Branch-Protection (#12) écartée par Romain ; CII-Best-Practices (#19) fermée seule en « Fixed » par Scorecard le 27/11 (badge « passing », 5/10) ; Maintained (#17) se ferme seule quand le dépôt a 90 jours (vers le 21/02/2027) | C | — | ouverte : relire l'onglet Sécurité après le 21/02/2027 (lu le 27/11 à 05 h 33 : #17 seule ouverte) |
| AL-19 | P2 | Ticket « Broken links » #10 : essai à blanc du 26/11 (jeton Globalping actif, 28 liens sur 29 relus) : 9 cassés de partout, dont la page Lidl de Playtive Clippys ajoutée en v4.0 (404), l'article du Manila Times (source de Brickseum, v3.2), le flux de nifeliz, un PDF du Bundesgerichtshof, toy-links.com/mouldking, mocbrickland.com, bricksinbits.com | R | — | ouverte : ticket #10 toujours ouvert (lu le 27/11 à 05 h 16) ; le relire après Links du mercredi 02/12/2026 |
| AL-77 | P4 | Badges du README (OpenSSF Best Practices, OpenSSF Scorecard, REUSE), demande de Romain du 27/11 à 05 h 32 ; dépôt inscrit sur api.reuse.software à 05 h 39 (courriel général, vérifié par Romain) | C | — | ouverte : badges OpenSSF dans la ligne du titre, à droite (demande de Romain à 07 h 16 : #50, fusionnée à 14 h 44), en ligne avec la v4.8 (fusionnée par Romain à 14 h 52, 03f446f), versions courtes de shields.io ; REUSE encore « uninitialised » à 14 h 45, plus de 9 heures après l'inscription : écrire à reuse@lists.fsfe.org s'il n'a pas bougé le 28/11 (cas semblable en mai 2023, réparé chez eux) ; badge REUSE à ajouter dans une demande à part quand `https://api.reuse.software/status/github.com/actarus314/awesome-lego` dira « compliant » |

## À l'occasion

| ID | P | Objet | Exécutant | Lot | Statut |
|---|---|---|---|---|---|
| AL-46 | P4 | Mineurs laissés par les relectures de la v4.0 : cercles de « Dernier signe de vie » petits au doigt, libellés des chiffres à 1.5 px du bord à 320 px, graphique entre 480 et 640 px, survol d'onglet sur l'en-tête des aperçus, lien de catégorie gris, `:has()` avant Firefox 121, étiquettes `pt` et `es`, `#` vide du bouton de langue de la page À propos | C | — | ouverte : si un usage le montre |

## À décider

| ID | P | Objet | Exécutant | Lot | Statut |
|---|---|---|---|---|---|

## Revue mensuelle

Lignes que la revue du 5 lit et traite (consigne : `dev/consigne-revue.md`) ; la conversation qui suit sa fusion met leur statut à jour.

| ID | P | Objet | Exécutant | Lot | Statut |
|---|---|---|---|---|---|
| AL-92 | P4 | BrickGPT de Carnegie Mellon (modèles de briques stables et constructibles depuis un texte ; code MIT `github.com/AvaLovelace1/BrickGPT`, démonstration sur Hugging Face) : fiche possible dans `data/tools.toml`, groupe `open-source` ; homonyme de brickgpt.online (ticket #65), à distinguer dans le texte (trouvé le 28/11) | RM | — | ouverte |
| AL-75 | P4 | Brick Fan Event : sa récurrence porte des dates (« next dates 20 and 21 Mar 2027 in Charlotte ») à côté de « Next edition: 6 Feb 2027 » : texte qui se périme (relecture de #35) | RM | — | ouverte |
| AL-05 | P3 | Données laissées à la revue mensuelle (régimes, French'Brick IDF, steine-kanal, confiance basse, TechLUG, abonnés divergents, paliers Patreon, publicités, BrickFair et Brickworld au 03/04/2027, sources à deux dates, Vanha Palikka et Latericius illisibles, r/legostorage, Brickfall, Brick Budget, LEGO Certified Professionals 19/22/27, Japan Brickfest, dates Fan CoLab d'Océanie et d'Asie, tailles Arctic Shift, `last_activity` de r/lego) | RM | — | ouverte : revue du 05/12/2026 |
| AL-06 | P3 | Filière : indépendance des sources comptée par site ; 16 marques sans fabricant établi (IAMBRICK, JAKI, INSOON, Stone Heap, Build Army sans fabricant déclaré) ; Eikee fondée en 2022 ou 2024 | RM | — | ouverte |
| AL-13 | P3 | Coordonnées non publiées à la source ; courriels de LEGOLAND Shanghai et du Discovery Centre de Hong Kong trop longs pour 320 px | RM | — | ouverte |
| AL-18 | P3 | Relectures à la source : Brick Haus, Coffee & Bricks Limburg, Brickjournal, Brick Train Awards, prix sans mention des taxes, `ships_to_france` de 9 boutiques, `brands` de 10 fiches, 3 adresses en http, notes de fiabilité rédigées comme des étapes, statuts déclarés divergents, Steingemachtes | RM | — | ouverte |
| AL-24 | P4 | Reddit illisible même par les navigateurs : rangs des sous-reddits sur les chiffres d'Arctic Shift | RM | — | ouverte |
| AL-38 | P3 | Public enfant, suites : chaînes YouTube françaises et allemandes, magazines Blue Ocean France et Immediate Media, Snapology et autres illisibles, réseaux polonais non lus, LEGO League (fiche en 2027), Discovery Centres sans fiche propre, 13 marques sans fiche qui les cite | RM | — | ouverte |

## Veille

| ID | P | Objet | Signal pour agir | Qui regarde | Statut |
|---|---|---|---|---|---|
| AL-95 | V | Contrôles de l'attente dans Render (#69) : décidés par Claude le 29/11 (lot garde-attente, AL-93) ; risques : un cas instable sur un exécuteur chargé (constat qui apparaît et disparaît), quelques secondes de plus par passage ; porteurs : `scripts/check_site.py` (`waiting`, `wait_case`, `PLANT`, et les 4 cas `LATER` de la #70) | un constat « wait for the second data block » ou « stopped » sans changement de la page, ou Render au-delà de 3 min (AL-45) ; retour : retirer la ligne `jobs += [(waiting, …)]` de `scripts/check_site.py`, ou annuler le commit de la #69 | C à chaque demande | ouverte : sur `main` depuis le 29/11 (#69) ; 92 et 131 s sur les passages de la #69 ; job Render de la #70 (4 cas de plus) : 167, 158 et 145 s |
| AL-76 | V | Maintenance hebdomadaire du verrou npm (#42) : le délai de 3 jours est tenu par npm, Renovate n'en vérifie rien ; si le npm de l'application hébergée ignorait `min-release-age`, le verrou serait construit sans délai et sans alerte (relecture de #42) | première demande « Lock file maintenance » (lundi avant 04:00) : âge de chaque version changée contrôlé par script, toutes à 3 jours au moins ; un correctif de sécurité npm bloqué 3 jours (procédure : `MAINTENANCE.md`, Renovate) ; retour : retirer `lockFileMaintenance`, `constraints` et `.npmrc` | C | ouverte : premier passage attendu le lundi 30/11 |
| AL-73 | V | Fuzzing hebdomadaire (ClusterFuzzLite, Atheris) des fonctions qui lisent des pages et flux tiers : décision de Romain du 27/11 à 03 h 17 ; coût visé : nul sur les demandes, une séance bornée par semaine | un plantage trouvé (le corriger avec un test qui le rejoue) ; une séance au-delà de sa durée ; retour : retirer le workflow et `.clusterfuzzlite/` | C | ouverte : en place depuis le 27/11 (#39 ; actions de ClusterFuzzLite ajoutées par Claude à la liste des actions autorisées, dans le Chrome de Romain, à 04 h 42) ; premier passage mesuré à 04 h 42 : 12 min 25 s (construction 1 min 53 s, fuzzing 10 min), un plantage trouvé (`autofix.moved` rendait `http://::`, corrigé dans #41) ; à revoir si une séance dépasse 20 min ou échoue deux jeudis de suite sans trouvaille réelle |
| AL-71 | V | Gardes-fous mécaniques (#31) : décidés par Claude le 26/11 sur la demande de Romain ; risques : un faux positif qui bloque Check sur une demande saine, un Tidy qui ouvre une demande chaque semaine ; porteurs : `scripts/hygiene.py`, `scripts/check_site.py`, `.github/workflows/tidy.yml`, `tests/css-states.txt`, `tests/vulture-allow.py`, `tests/budgets.json` | un constat d'un garde-fou que la correction ne justifie pas (le nommer dans la liste blanche du contrôle), ou un Tidy les lundis 30/11 et 07/12 qui ne se vide pas après fusion ; retour : annuler d63bc99, ou retirer l'étape « Mechanical guards » de `check.yml` | C à chaque demande, R pour Tidy | ouverte : premier Tidy le 30/11 |
| AL-03 | V | Tendances dans l'Observatoire ; changements de statut dans le flux | deux fenêtres de 90 jours dans `history` | C, à la conversation qui suit le 23/05/2027 | ouverte : échéance 23/05/2027 |
| AL-14 | V | Lecture d'activité en parallèle | un rapport mensuel qui diverge | C, à la lecture du rapport du 4 | ouverte |
| AL-35 | V | Renovate et les verrous Python (`pip-compile`) | première demande de Renovate sur un outil Python : verrou recompilé avec empreintes, sinon recompilation par une session | R (la demande arrive chez lui), puis C | ouverte |
| AL-43 | V | Revue mensuelle et page À propos | la demande du 05/12 dit « about page unchanged » ou ce qui a changé ; avec #34, elle dépose un fragment au lieu de monter `VERSION` (consigne recopiée dans la tâche le 27/11 à 02 h 58, avec un repli devenu inutile) | R à la lecture, C ensuite | ouverte : échéance 05/12/2026 |
| AL-45 | V | Render accéléré (#26) : décidé par Claude le 26/11 (demande de Romain) ; risque : constats instables sous la charge de plusieurs navigateurs | un Render au-delà de 3 min, un constat qui apparaît et disparaît sans changement du site, un avertissement de quota de cache ; retour : `--jobs 1` dans `render.yml`, ou annuler a298cc2 | C à chaque demande | ouverte : 107 à 149 s sur les 7 derniers passages réussis de demandes (lu le 27/11 à 05 h 16), sous le seuil de 3 min ; 125 à 172 s (passages) sur les demandes du 29/11, #70 comprise ; 201 s au premier passage de la #73 (30/11), au-delà du seuil : à revoir sur les passages suivants |
| AL-65 | V | Check annule le passage précédent d'une même demande (v4.3) : décidé par Claude le 26/11 ; risque : le contrôle requis affiché « annulé » sur un ancien commit | une demande bloquée par un contrôle annulé ; retour : retirer `concurrency` de `check.yml` | C à chaque demande | ouverte : en place depuis la v4.3 (26/11, 23 h 04) |
| AL-01 | V | Exécutions planifiées (clos le 25/11 : en retard d'environ 10 h, jamais sautées pour Pages, Links et Data fixes ; Data report, Workflow audit et Scorecard pas encore vus en planifié) | une exécution planifiée sautée (ligne « Watch the scheduled runs » de `MAINTENANCE.md`) ; premier Data report le 04/12 | C | ouverte : vérifier le 04/12/2026 |
| AL-40 | V | Contact par GitHub seul (Romain, 25/11) | des visiteurs qui disent ne pas pouvoir écrire faute de compte | R | ouverte |

## Clos

Les lignes closes sont dans `dev/registre-clos.md`.
