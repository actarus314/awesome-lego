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

## Mesures

À remplir.
