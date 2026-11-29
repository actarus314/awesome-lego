# Lot garde-attente — la seconde d'attente du second bloc de données, gardée par Check

*Maintainer's working notes, in French: brief of the batch that guards the wait for the second data block.*

Ligne : AL-93 de `dev/registre.md`, lancée par Romain le 29/11 à 17 h 41. Pas de version : le lot ne change que les contrôles (fragment de type `none`). Relecture : ciblée Sonnet.

## Contexte

Depuis la v4.13 (lot premier-ecran, `dev/lots/premier-ecran.md`, demande #68), la page d'accueil porte ses données en deux blocs : `data`, puis `app.js`, qui dessine le premier écran, puis `late` en fin de page (champs `PAGE_LATE`, `PAGE_LATE_TEXTS` de `scripts/build.py`). Pendant la seconde où `late` n'est pas arrivé, la liste est vide ; une action du visiteur qui a besoin des cartes est mise en attente (`PEND` de `site-src/app.js`), faite à l'arrivée par `late()`, et remplacée par toute recherche, tout filtre ou tout changement de vue faits ensuite (`update0`, `show`) ; l'arrivée de `details.json` la garde ; une arrivée par `#entry=<id>` garde son adresse pendant l'attente ; le pied de page de l'accueil reste caché jusqu'à `late` (classe `late` de `<html>`, `style.css`).

`scripts/check_site.py` ne voit que l'état final : la relecture et les deux contre-vérifications du lot premier-ecran ont trouvé six défauts de cette seconde que seul un serveur qui retient le bloc montrait.

## Objet

Un état de `scripts/check_site.py` (et sa ligne dans `MAINTENANCE.md`, section Check ou Render selon le workflow qui le lance) qui sert la page en retenant le bloc `late`, joue les gestes pendant l'attente et vérifie l'état après son arrivée, et une calibration qui prouve qu'il voit un défaut planté.

## Pièces

- `dev/lots/garde-attente/attente.py` : essai de la session du 29/11 (serveur qui retient `late` 3 s et `details.json` 1.5 s ; cas A à F et décalages D) ; point de départ, pas un modèle de style (le dépôt a ses règles : `scripts/hygiene.py`, ruff, vulture).
- `dev/lots/garde-attente/equiv.py` : étalon de correction du lot premier-ecran (page finale identique entre deux sites construits) ; à garder comme outil de lot, hors de Check.

## Cas à couvrir (résultat attendu ; 1 à 6 et 9 mesurés par `attente.py` le 29/11, 7 et 8 relevés par les relectures du lot premier-ecran)

1. Fiche de « Par où commencer » cliquée, puis puce de catégorie, pendant l'attente : adresse `#cat=<catégorie>`, compte filtré, aucune fiche ouverte.
2. Ligne « marque » cliquée pendant l'attente, 390 px : défilement jusqu'à l'annuaire, focus sur le titre de marque (`#bn-h`), adresse `#q=<marque>`.
3. Ligne « tout » d'une catégorie cliquée pendant l'attente, 390 px : défilement jusqu'à l'annuaire, adresse `#cat=<catégorie>`.
4. Arrivée par `#entry=<id>` : pendant l'attente, `location.hash` et le lien de langue portent `#entry=<id>` ; après, la fiche ouverte.
5. Adresse de marque (`#q=COBI`), `details.json` arrivé pendant l'attente, fiche cliquée avant : après, la fiche ouverte.
6. Fiche cliquée puis onglet Observatoire pendant l'attente : après, `#observatory`, annuaire caché.
7. Recherche tapée pendant l'attente : cherchée à l'arrivée (compte filtré, résumé compris dans l'index).
8. Changement de langue pendant l'attente puis retour : la place gardée revient.
9. Décalage de mise en page nul jusqu'à 2 s après la liste, à 390x844, 1440x900, 1440x2200 et 3840x2160.

## Étalon et critère (écrits avant le travail)

- Étalon : le nouvel état passe sur v4.13 (`main`), et échoue, chacun avec son message, sur chacun des défauts réintroduits un à un dans une copie : `PEND=null` retiré de `update0`, `PEND=null` retiré de `show`, garde de `PEND` retirée de `det`, `setURL` retiré de l'attente d'`openEntry`, `html:not(.late) #top~footer` rendu à `html:not(.ready) footer`.
- Durée ajoutée à Check : mesurée, à dire dans la demande ; l'attente retenue la plus courte qui reste sûre.
- Constats corrigés dans le lot : ceux qui touchent un cas ci-dessus, l'étalon, ou une régression de Check (durée, faux positif) ; les autres suivent l'étape 3 de la clôture de `passation`.

## Mesures

À remplir.
