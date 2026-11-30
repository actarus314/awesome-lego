# Lot vitesse-fine — les deux pistes de l'essai Lighthouse et DevTools

*Maintainer's working notes, in French: brief of the batch that tries the two leads of the Lighthouse and DevTools trial.*

Lignes : AL-98, AL-99 de `dev/registre.md`, lancées par Romain le 30/11 à 13 h 11 (« Fais ce lot vitesse maintenant »). Correctif (vX.Y.Z) si un changement est gardé (fragment de type `patch`, rien de visible). Relecture : ciblée Sonnet.

## Objet

1. AL-99 : le texte des scripts de la page (`site-src/app.js`, `site-src/header.js`) est inséré tel quel par `scripts/build.py`, commentaires et blancs compris.
2. AL-98 : au démarrage sur téléphone, `barH` lit `offsetHeight` de la barre juste après le déplacement des blocs et force une mise en page (31 ms sous trace, téléphone lent).

## Décision ouverte (Romain, 30/11 à 13 h 11)

Romain propose de retirer la règle des 10 % (`MAINTENANCE.md`, Speed, décision du 24/11) et de la remplacer par « on ne fait que si l'on ne perd pas ailleurs ». Contre-proposition soumise : gain déterministe (octets, requêtes, éléments) gardé s'il est strictement meilleur sans perte de temps au-delà du bruit ; gain de temps gardé si sa médiane dépasse l'écart entre passages alternés (9 au moins de chaque), sans perte ailleurs au-delà de ce même écart ; ni dépendance ni complexité nouvelle pour un gain de quelques millisecondes. Ce qui se garde attend sa réponse ; le travail et les mesures n'en dépendent pas.

## Mesures préalables (30/11, site construit à `main` 4194478)

- Octets compressés (gzip 6, comme `scripts/measure_speed.py`) : page entière 164181 o ; `app.js` avec ses chaînes 31312 o, 26795 o sans commentaires ni blancs (terser `--comments false`), 24695 o compressé et raccourci (terser `--compress --mangle`) ; `header.js` 2018 o, 1649 o, 1568 o. Gain : 4.9 KB à 7.1 KB, soit 3 à 4 % de la page, environ 25 à 35 ms à 1.6 Mbit/s.
- Coût : terser à la construction mettrait Node dans Pages, Version et Preview, qui n'en ont pas (Check l'a).

## Étalon et critère

Pour chaque variante : octets compressés de la page (exacts) ; `scripts/measure_speed.py` en passages alternés avec `main` (9 au moins de chaque) : premier écran et liste à 390 et 1440 px, décalages, tâche la plus longue et temps bloqué, puis repos, focus et recherche. Une variante qui change le texte servi passe aussi `python3 scripts/check_site.py` (avec et sans `--dejavu`) et les deux étalons des lots garde-attente et focus-marque.

## Mesures (30/11, 13 h 20 à 14 h 05)

Variantes, toutes construites depuis `main` à 293231d : `base` (le site tel quel) ; `min` (chaque script inline passé par terser `--comments false`, mesure seulement, CSP non recalculée) ; `barh` (`layout` lit la barre après le premier affichage : `requestAnimationFrame(()=>setTimeout(barH))`). `scripts/measure_speed.py --runs 3`, trois tours alternés (base, min, barh puis min, barh, base deux fois), 9 passages par variante et par page ; médiane et quartiles des passages, en ms (décalages : score) :

```
mesure                  n |                  base |                   min |                  barh | écart base (Q1-Q3)
en first                9 |     918 [  878- 1092] |     901 [  854- 1054] |     913 [  882-  954] | 214
en list                 9 |    1268 [ 1236- 1349] |    1247 [ 1210- 1386] |    1230 [ 1216- 1256] | 112
en longest              9 |     227 [  178-  338] |     212 [  173-  334] |     173 [  158-  210] | 161
en blocking             9 |     207 [  158-  360] |     242 [  132-  396] |     154 [  122-  215] | 202
en shift                9 |       0 [    0-    0] |       0 [    0-    0] |       0 [    0-    0] | 0
en quiet                9 |       0 [    0-    0] |       0 [    0-    0] |       0 [    0-    0] | 0
en focus                9 |       0 [    0-    0] |       0 [    0-    0] |       0 [    0-    0] | 0
en search               9 |       0 [    0-   74] |       0 [    0-   56] |       0 [    0-   60] | 74
en 1440 first           9 |    1014 [  964- 1137] |     946 [  906-  985] |     966 [  941-  988] | 172
en 1440 list            9 |    1344 [ 1276- 1595] |    1266 [ 1245- 1300] |    1261 [ 1236- 1300] | 318
en 1440 shift           9 |       0 [    0-    0] |       0 [    0-    0] |       0 [    0-    0] | 0
fr first                9 |     920 [  909-  993] |     899 [  880-  939] |     911 [  893-  964] | 84
fr list                 9 |    1276 [ 1264- 1356] |    1256 [ 1216- 1289] |    1286 [ 1241- 1315] | 92
fr longest              9 |     205 [  192-  268] |     224 [  200-  252] |     198 [  170-  220] | 76
fr blocking             9 |     213 [  166-  268] |     210 [  178-  252] |     182 [  147-  212] | 102
fr shift                9 |       0 [    0-    0] |       0 [    0-    0] |       0 [    0-    0] | 0
fr quiet                9 |       0 [    0-    0] |       0 [    0-    0] |       0 [    0-    0] | 0
fr focus                9 |       0 [    0-    0] |       0 [    0-    0] |       0 [    0-    0] | 0
fr search               9 |       0 [    0-   25] |       0 [    0-   84] |       0 [    0-   26] | 25
fr 1440 first           9 |     972 [  940- 1086] |     952 [  920- 1018] |     966 [  936- 1034] | 146
fr 1440 list            9 |    1307 [ 1284- 1373] |    1303 [ 1257- 1316] |    1341 [ 1283- 1421] | 90
fr 1440 shift           9 |       0 [    0-    0] |       0 [    0-    0] |       0 [    0-    0] | 0
```

- Octets compressés : `min` gagne 5046 o (accueil anglais) et 5088 o (français), environ 3 % de la page. Commentaires seuls retirés par une règle Python sans outil (lignes `//` entières et commentaires `  // ` de fin de ligne) : 4191 o sur `app.js` ; le programme reste le même (sortie de terser `-b --comments false` identique avant et après).
- Temps : aucune différence ne dépasse l'écart entre quartiles de `base`. `barh` abaisse la tâche la plus longue et le temps bloqué sur les deux pages (médianes 227 → 173 et 207 → 154 ms en anglais, 205 → 198 et 213 → 182 ms en français), dans le bruit ; `min` abaisse premier écran et liste de 1 à 7 %, dans le bruit ; aucune perte au-delà du bruit pour l'une ou l'autre.
