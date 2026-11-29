# Lot focus-marque — le focus gardé quand `details.json` arrive en mode marque

*Maintainer's working notes, in French: brief of the batch that keeps the focus when details.json arrives in brand mode.*

Ligne : AL-94 de `dev/registre.md`, lancée par Romain le 29/11 à 19 h 54. Correctif (vX.Y.Z) : la page change pour le visiteur (fragment de type `patch`). Relecture : ciblée Sonnet.

## Constat (29/11, lot garde-attente)

`details.json` (forces et faiblesses des fiches) est lu quand le navigateur est libre, ou dès qu'une carte est dépliée ou la recherche utilisée (`det` de `site-src/app.js`). À son arrivée en mode marque (`BM`), `det` appelle `update(false)`, qui redessine la liste et la bannière de la marque ; `keepFocus` ne rend le focus qu'à un contrôle repéré par un attribut `data-*` (`FKEYS`), si bien que le titre de la marque (`#bn-h`), qui a le focus après `brandMode`, le perd au profit de `<body>`. Reproduit hors de toute attente du second bloc : page chargée, ligne « marque » de « Par où commencer » cliquée à 390 px, `details.json` retenu puis relâché (`dev/lots/focus-marque/essai.py`, résultat : `bn-h` avant, `(body)` après). Les cas 2 et 3 du contrôle de l'attente retiennent `details.json` pour ne pas voir ce défaut (`scripts/check_site.py`, `wait_case`).

## Objet

1. La correction dans `site-src/app.js` : après l'arrivée de `details.json`, le focus reste où il était (titre de la marque, et tout élément de la liste qui l'avait), et la place sur la page ne bouge pas.
2. Un cas de `scripts/check_site.py` qui le garde : mode marque ouvert avant l'arrivée de `details.json`, puis `details.json` relâché, focus et place vérifiés ; sa ligne dans `MAINTENANCE.md` (section Render). Les cas 2 et 3 de l'attente peuvent alors cesser de retenir `details.json` (à trancher dans le lot, selon ce que l'étalon montre).

## Cas à couvrir (résultat attendu)

1. Ligne « marque » de « Par où commencer » cliquée, 390 px : focus sur `#bn-h` après l'arrivée de `details.json`.
2. Bouton « tout sur <marque> » d'une carte, et marque choisie dans la carte des marques de l'Observatoire : même résultat.
3. Arrivée par une adresse de marque (`#q=COBI`), focus posé par le visiteur sur un lien d'une carte de la liste : focus gardé sur ce lien.
4. Place sur la page (`scrollY`) inchangée à 2 px près à l'arrivée de `details.json`, à 390 et 1440 px.
5. Forces et faiblesses de la bannière remplies à l'arrivée (`fillD`), comme aujourd'hui.
6. À vérifier aussi : une recherche en cours quand `details.json` arrive (`det` reconstruit l'index et refait la recherche, `setQuery` puis `update(false)`) : même perte de focus sur un lien d'une carte des résultats ? Si oui, dans le lot.

## Étalon et critère (écrits avant le travail)

- Étalon : le nouveau cas échoue sur `main` (v4.13 et la #69) et passe après la correction ; le contrôle de l'attente (`check_site.py --wait-only`) et la passe complète restent verts ; l'étalon de l'attente (`dev/lots/garde-attente/etalon.py`) reste vert.
- Constats corrigés dans le lot : ceux qui touchent un cas ci-dessus, l'étalon, ou une régression (focus, place, contenu de la bannière, durée de Render) ; les autres suivent l'étape 3 de la clôture de `passation`.

## Pièces

- `dev/lots/focus-marque/essai.py` : reproduction du 29/11 (serveur local, `details.json` retenu par Playwright, focus lu avant et après).
- Machinerie de retenue de `details.json` et des pages : `scripts/check_site.py` (`wait_context`, `held_goto`, `wait_case`) ; cahier `dev/lots/garde-attente.md`.

## Mesures

À remplir.
