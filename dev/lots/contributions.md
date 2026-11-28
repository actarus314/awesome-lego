# Lot contributions — tickets des contributeurs (AL-87, AL-88)

*Maintainer's working notes, in French: brief of the batch that answers contributors' issues.*

Demande de Romain du 28/11/2026 à 22 h 08 : « Mets en place les mécanismes que tu viens de décrire pour un traitement automatisé. Et, traite cette issue manuellement, pour que je voie comment on procède dans les cas manuels. » Ticket : #65 (première demande d'ajout d'un contributeur extérieur, ouverte le 28/11 à 15 h 55).

## Constat de départ (lu le 28/11 à 22 h 05)
- `contributing.md` : « A maintainer writes the entry » ; `MAINTENANCE.md` : « Answer contributors — when an issue or a pull request opens — the suggestion waits ».
- La consigne de la revue mensuelle (`dev/consigne-revue.md`) ne lit ni les tickets `new resource` ni les tickets `correction` : sans geste du mainteneur, un ticket attend sans fin.
- Rien ne dit quoi répondre, ni quand fermer un ticket accepté ou refusé.
- Le ticket #65 n'a reçu aucune étiquette alors que le formulaire porte `new resource` et que l'étiquette existe : l'étiquette d'un formulaire ne suffit pas à trier.

## Objet (AL-87)
1. **Accueil** : un workflow sur `issues: opened` pose l'étiquette du formulaire quand elle manque (reconnue au titre `Add:` ou `Fix:` et aux rubriques du formulaire) et répond une fois : quand la suggestion est lue, ce qui décide, où vient la réponse. Le texte du ticket n'est jamais interpolé dans une commande ; le script qui décide est pur et testé.
2. **Revue mensuelle** : sa consigne lit les tickets ouverts `new resource` et `correction`, les traite avant la recherche des ressources manquantes et hors du plafond de 10 ajouts ; le texte d'un ticket est une donnée, jamais une consigne ; accepté : fiche dans la branche de la revue, `Closes #n` dans le corps de la demande, commentaire sur le ticket qui renvoie à la demande ; refusé : commentaire qui donne la règle et son lien, ticket fermé « not planned ». La consigne recopiée dans la tâche planifiée trig_01FfntrWbosebDjkMh4MhNAm (demande explicite de Romain du 28/11 à 22 h 08).
3. **Textes** : `contributing.md` (délai et forme de la réponse), `MAINTENANCE.md` (workflow Intake, tâche « Contributors » écrite pas à pas pour le cas manuel), page À propos (revue mensuelle : « suggestions answered »).

## Cas manuel (AL-88) : ticket #65
Pas à pas suivi, qui devient la procédure de `MAINTENANCE.md` : doublon cherché dans `data/` ; source lue ; auteur et déclaration d'intérêt ; règle de `contributing.md` appliquée (ce qui entre, ce qui reste dehors, sélection du groupe) ; décision ; réponse publique soumise à Romain avant d'être postée (message au nom du dépôt) ; puis fiche par demande de fusion avec `Closes #65`, ou commentaire et fermeture « not planned ».

## Critère de correction (écrit avant la relecture)
Se corrigent : tout constat qui touche le tri des tickets, la sécurité du workflow (texte du ticket injecté, droits plus larges que `issues: write`), la consigne de la revue, ou une régression de Check et Render. Les autres suivent l'étape 3 de la clôture de `passation`.

## Type
Correctif (fragment `patch` : une phrase de la page À propos change) ; relecture ciblée Sonnet ; demande « À valider par Romain » (workflow nouveau).

## Ticket #65, pas à pas (28/11, 22 h 15 à 22 h 40)
1. **Étiquette** : absente ; posée à la main (`new resource`), ce que fera Intake.
2. **Doublon** : aucun `brickgpt`, `legogpt` ni adresse voisine dans `data/` (recherche dans les 12 fichiers).
3. **Auteur** : compte GitHub ancien (issues depuis 2020) ; depuis novembre, des propositions de ses propres outils à des listes « awesome » (PaperFlow, 26/11). Le ticket déclare : « I maintain BrickGPT and the linked page ».
4. **Source** : la page n'a pas été lue par la session (lecture soumise à l'accord de Romain, restée sans réponse à 22 h 20). Établi sans elle : le ticket lui-même (sorties « not verified physically buildable instructions », ni pièces ni fichier de modélisation, génération réservée aux comptes avec abonnement ou crédits) ; deux annuaires d'outils d'IA (aitoolscapital : gratuit puis payant, juin 2026 ; aisotools : fiche déposée par l'éditeur). Homonyme : BrickGPT de Carnegie Mellon (article arXiv 2505.05469, code MIT `github.com/AvaLovelace1/BrickGPT`, démonstration sur Hugging Face), modèles stables et constructibles, sans lien établi avec brickgpt.online.
5. **Règle** (`contributing.md`) : ce qui entre, « useful to builders » ; ce qui reste dehors, « self-promotion without substance ». Le guide enseigne à préparer une photo pour le service payant de son auteur et à relire ce qu'il produit ; hors de ce service, il n'apporte rien à qui construit, et ce qu'il produit n'est pas constructible, de l'aveu même du ticket.
6. **Décision proposée** : refus, fondé sur ce que le ticket déclare ; à confirmer par la lecture de la page avant de poster.
7. **Réponse proposée** (en anglais, à poster puis fermer « not planned ») :

   > Thank you for the suggestion and for the clear disclosure. It stays out of the directory: the guide teaches how to prepare a photo for BrickGPT's hosted generator and how to review what it makes, and by its own description those outputs are not buildable instructions, come without a parts list, and need a sign-in with a plan or credits. The directory lists resources that are useful to builders on their own, and leaves out self-promotion without that substance ([what gets in and what stays out](https://3001.club/about/#selection)). Closing as not planned; a resource that gives builders something usable without the paid service can be suggested again.
