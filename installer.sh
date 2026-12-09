#!/bin/sh
# Installation unique de la mise à jour automatique du magicien fougueux sur le serveur Node.js d'Infomaniak.
# À lancer dans la Console SSH du site Node.js :
#   J=VOTRE_JETON_GITHUB; curl -fsSL -H "Authorization: Bearer $J" -H "Accept: application/vnd.github.raw" \
#     https://api.github.com/repos/lazonelibre1-alt/magicien-fougueux/contents/installer.sh | sh -s "$J"
# Effet : remplace lanceur.js par celui du dépôt et ajoute MAJ_DEPOT / MAJ_JETON au fichier .env.
# Rien d'autre n'est touché (jeton Discord, composants installés, mémoire du quiz).
set -e
JETON="$1"
DEPOT="${2:-lazonelibre1-alt/magicien-fougueux}"
API="${MAJ_API:-https://api.github.com}"
RACINE="${3:-$HOME}"
if [ -z "$JETON" ]; then echo "ERREUR : jeton GitHub absent."; exit 1; fi

# Dossier du site : celui qui contient à la fois lanceur.js et bot.py
DOSSIERS=$(find "$RACINE" -maxdepth 6 -name lanceur.js -not -path '*/node_modules/*' -not -path '*/logicien/*' 2>/dev/null | while read -r f; do
  d=$(dirname "$f"); [ -f "$d/bot.py" ] && echo "$d"; done)
NB=$(printf '%s\n' "$DOSSIERS" | grep -c . || true)
if [ "$NB" -ne 1 ]; then
  echo "ERREUR : $NB dossier(s) du bot trouvé(s) sous $RACINE :"; printf '%s\n' "$DOSSIERS"
  echo "Relancez en ajoutant le chemin voulu à la fin de la commande : sh -s \"\$J\" $DEPOT /chemin/du/dossier"
  exit 1
fi
cd "$DOSSIERS"
echo "Dossier du bot : $DOSSIERS"

curl -fsS -H "Authorization: Bearer $JETON" -H "Accept: application/vnd.github.raw" \
  "$API/repos/$DEPOT/contents/lanceur.js" -o lanceur.js.nouveau || { echo "ERREUR : téléchargement refusé (jeton ou nom du dépôt ?)"; rm -f lanceur.js.nouveau; exit 1; }
grep -q "verifierMaj" lanceur.js.nouveau || { echo "ERREUR : lanceur.js reçu incomplet"; rm -f lanceur.js.nouveau; exit 1; }
[ -f lanceur.js ] && cp lanceur.js lanceur.js.ancien
mv lanceur.js.nouveau lanceur.js

touch .env
grep -v '^MAJ_' .env > .env.nouveau || true
printf 'MAJ_DEPOT=%s\nMAJ_JETON=%s\n' "$DEPOT" "$JETON" >> .env.nouveau
mv .env.nouveau .env
chmod 600 .env
grep -q '^DISCORD_TOKEN=' .env && echo "Jeton Discord : conservé." || echo "ATTENTION : DISCORD_TOKEN absent de .env"
echo "Installation terminée. Dans le Manager Infomaniak, cliquez sur Run (ou redémarrez le site)."
echo "La console affichera « mise à jour (démarrage) vers … » puis « version » du bot."
