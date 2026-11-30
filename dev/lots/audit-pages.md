# Lot audit-pages — l'annuaire et l'Observatoire passés à la grille de la page À propos

*Maintainer's working notes, in French: brief of the batch that reviews the form of the directory and the Observatory, with the small-screen rule of the about pages.*

Lignes : AL-86, AL-46 et AL-97 de `dev/registre.md`, lancées par Romain le 30/11 à 15 h 45 (« Lance AL86 et les "à l'occasion" »). Mineur (vX.Y) pour chaque page qui change de forme (fragment de type `minor`). Relecture : ciblée Sonnet, avec captures, par demande.

## Méthode (décisions de Romain du 28/11, `dev/lots/a-propos.md`)

- **Une demande par page**, l'annuaire d'abord, l'Observatoire ensuite : les deux touchent `site-src/style.css` et `site-src/app.js`, et une branche part de `main`, jamais d'une branche non fusionnée.
- **Des variantes quand il y a un choix à faire**, un commit chacune avec sa ligne `Preview-compare:` (`CLAUDE.md`) ; Romain choisit sur l'aperçu, la variante écartée est retirée avant la fusion.
- **Petit écran conçu à part** : chaque bloc a sa forme sur téléphone (une autre forme si besoin, pas une version plus petite), comparée à la version publiée de 320 à 390 px, élément par élément ; aucune régression sur téléphone pour un gain sur grand écran. Le téléphone de l'annuaire est déjà bien conçu (« Par où commencer » compacté, carte repliée) : le garder.
- **Mode sombre** : le texte reste sur le fond ; ce qui se lit d'un coup d'œil ou se manipule (tableau, plaque, encarts) reprend un fond de carte, pour se détacher comme aujourd'hui.
- **Ce qui « fait généré »** (critique de Romain sur l'ancienne page À propos, 28/11) se retire : marques de gabarit répétées partout.
- **Vitesse** : un changement qui touche le premier écran suit la règle de vitesse (`MAINTENANCE.md`, Speed, décision du 30/11).

## Audit du 28/11 (rapport rendu dans la conversation, sans modification ; à revérifier sur la v4.13.2 avant de proposer, le premier écran a changé depuis, #68)

Annuaire :
1. Marques de gabarit de l'ancienne page À propos : une barre jaune sur chaque titre ; des étiquettes en majuscules à chasse fixe partout (tuiles de chiffres, filtres, mentions sur les cartes) ; une ligne de date avec un point médian.
2. Sur grand écran, environ 1700 px avant la première fiche : les onze tuiles, la carte du monde, les filtres. Piste : replier la carte aussi sur grand écran, ou la déplacer.
3. À 1280 px, les onze tuiles laissent une case vide.

Observatoire (la page qui fait le moins « générée », grâce à de vrais graphiques : nuage en échelle logarithmique, frise des derniers signes de vie, tableau de chaleur) :
4. La page n'a pas d'ouverture.
5. « Fabricant non établi » forme un mur de 19 noms en couleur d'accent.
6. Les en-têtes en majuscules sont coupés sur téléphone (« BOU-TIQUES »).
7. Sur téléphone, les étiquettes du nuage se chevauchent (Canada, Italie, France).

## Lignes « à l'occasion » jointes

- AL-46, mineurs des relectures de la v4.0, chacun dans la demande de sa page : cercles de « Dernier signe de vie » petits au doigt, graphique entre 480 et 640 px (Observatoire) ; libellés des chiffres à 1.5 px du bord à 320 px, lien de catégorie gris, `:has()` avant Firefox 121, étiquettes `pt` et `es` (annuaire, à situer) ; survol d'onglet sur l'en-tête des aperçus (`scripts/previews.py`) ; `#` vide du bouton de langue de la page À propos. Un point qui ne se reproduit plus sur la v4.13.2 se clôt comme tel.
- AL-97 : changement de langue après avoir ouvert le bloc « more » d'un mode marque et défilé dedans : le bloc revient fermé, la carte repère est dans un bloc fermé, la place est perdue (`placeBack`, `site-src/app.js` ; même chose avant la #70). Avec la demande de l'annuaire.

## Étalon et critère (à écrire avant le travail)

Captures avant et après de chaque bloc touché, à 320, 390 et 1280 px, clair et sombre ; `python3 scripts/check_site.py` avec et sans `--dejavu` ; les étalons des lots garde-attente et focus-marque si `site-src/app.js` change ; `scripts/measure_speed.py` selon la règle de vitesse si le premier écran change. Critère de correction des relectures : à écrire ici avant la première relecture.

## Mesures

À remplir.
