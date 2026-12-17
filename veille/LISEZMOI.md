# Veille de la Gazette du mage

Lecture automatique, sans LLM, des flux d'actualité de référence (`sources.json`) par GitHub Actions
(`.github/workflows/veille.yml`, toutes les heures de 5 h 17 à 16 h 17 UTC). Le condensé est publié sur la
branche **`veille`** (un seul commit, remplacé à chaque passage) : `veille/derniere.json` (éléments complets),
`veille/derniere.md` (titres et liens), `veille/etat.md` (état de chaque source).

La session de la Gazette le lit en un appel : `python3 gazette.py veille` (outil rangé dans le dossier du projet,
`annonces/gazettes/gazette.py`). Ajouter ou retirer une source : modifier `sources.json` (types `rss`, `crossref`,
`html`). Test hors réseau : `python3 -I veille/tests/test_veille.py`.

Ces fichiers ne concernent pas le bot : le lanceur les télécharge sur Infomaniak, mais le bot ne les lit pas.
