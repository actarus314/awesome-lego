# Lot premier-ecran — le premier écran de l'accueil montré à l'arrivée

*Maintainer's working notes, in French: brief of the first-screen batch.*

Ligne : AL-82 de `dev/registre.md`, réorientée par Romain le 29/11 à 13 h 25 (« réoriente AL-82 vers le premier écran ») ; elle visait d'abord la liste rendue à l'avance (mesure du 27/11 dans `dev/lots/acces-machines.md`). Version mineure. Relecture : ciblée Sonnet, captures à 320, 390, 1440 et 5120 px.

## Constat (29/11, mesures sur une copie du site)

- La liste commence à 1930 px du haut sur un téléphone de 390 px et à 1970 px sur un portable de 1440 px : elle n'est dans aucun premier écran (844, 900 ou 1440 px de haut). Gagner sur elle ne se voit pas à l'arrivée.
- Le premier écran (date de vérification, quatre chiffres, barre de recherche, « Par où commencer ») est caché par `style.css` (`html:not(.ready) #view-dir>:not(.hero)`) jusqu'à ce que `app.js` ait tourné, et `app.js` est en bas de la page, après les données (≈ 600 ko, 163 ko compressés) : en 4G lente, l'écran reste vide sous le titre jusque vers 1.5 s, puis tout paraît d'un coup. Les icônes de l'en-tête (réglages, thème) attendent aussi : `header.js` est après les données.
- Prototype (copie de `site/`, rien de commité) : ces éléments relevés après chargement et écrits dans la page paraissent vers 0.34 s au lieu de ≈ 1.5 s. Défauts du prototype : la mise en page saute à l'arrivée du script sur téléphone (`layout()` de `app.js` déplace « Par où commencer » et cache le titre « Annuaire »), et « Par où commencer » dépend du pays du visiteur (`VC` de `app.js`).

## Voies comparées

- **Retenue : la construction écrit le premier écran** (`scripts/build.py`), comme elle écrit déjà les textes `data-t` (`static_texts`) : date, chiffres, compte, texte d'aide de la recherche, « Par où commencer » pour le pays par défaut de la page (`fr/` : France ; `en/` : aucun pays, le classement mondial), et la mise en page de départ égale à celle que `app.js` posera, par feuille de style pour chaque largeur ; `header.js` monte juste après l'en-tête. La logique est écrite deux fois (Python et `app.js`) : Check compare, pour chaque page et son pays par défaut, ce que la construction écrit et ce que le script dessine, et échoue au premier écart.
- Écartée : séparer les données (un bloc léger pour le premier écran avant `app.js`, le reste après) : une seule logique, mais `app.js` coupé en deux temps, refonte large ; gain borné par le bloc léger.
- Écartée : rendre le premier écran par un navigateur pendant la construction : un navigateur dans chaque construction (Version, Pages, aperçus, Check).
- Écartée : la liste à l'avance (AL-82 d'origine) : hors du premier écran, page +59 %, recherche utilisable +0.7 s.

## Étalon et critère (écrits avant le travail)

- Mesure nouvelle dans `scripts/measure_speed.py` : **premier écran**, l'instant de la navigation après lequel l'image du premier écran ne change plus (capture vidéo du navigateur, au pixel près), et le **décalage de mise en page** (somme des `layout-shift`) jusqu'à 2 s après la liste ; à 390 px comme aujourd'hui, et à 1440 px.
- Gardé si le premier écran gagne 10 % au moins sur la plus lente des deux pages (règle du 24/11, `MAINTENANCE.md`, « la mesure qu'il vise »), sans perte de plus de 10 % sur la liste, l'attente, la prise de focus et la première recherche, et sans décalage de mise en page plus grand qu'avant.
- Constats corrigés dans le lot : ceux qui touchent le premier écran, l'étalon, ou une régression (mise en page qui saute, texte ou lien faux, accessibilité) ; les autres suivent l'étape 3 de la clôture de `passation`.

## Mesures

Avant (`main` à 10da71c, v4.12, 5 passages, 4G lente, processeur ×4) : à remplir.

## Limites connues

- Un visiteur d'un autre pays que celui de la page voit les lignes de « Par où commencer » changer à l'arrivée du script.
