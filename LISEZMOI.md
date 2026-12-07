# Le magicien fougueux

Bot de La Zone Libre qui ajoute des réactions aux messages contenant certains mots-clés et, pour les règles qui le prévoient, y répond par un court texte (version 4.2, 2026-11-29).

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| `bot.py` | Le programme. |
| `mots_cles.json` | Les règles (mots-clés, réactions, réponses, probabilités, délais, salons). Relu automatiquement à chaque modification, sans redémarrer le bot. |
| `requirements.txt` | Dépendances : discord.py 2.6.4 et python-dotenv 1.0.1. |
| `.env.exemple` | Modèle du fichier qui contiendra le jeton. |
| `lancer-windows.bat`, `lancer-mac-linux.sh` | Lancement en double-clic : le premier lancement crée l'environnement et installe les dépendances ; le bot est relancé automatiquement après un arrêt inattendu. |
| `journaux/` | Créé au premier lancement : `magicien.log` (journal tournant, 5 × 2 Mo) et `declenchements.csv` (une ligne par réaction posée ou réponse envoyée, à ouvrir dans un tableur). |

## 1. Préparer l'application sur le portail développeur

Sur <https://discord.com/developers/applications>, ouvrez l'application actuelle (CM Bot) :

1. **General Information** : changez le nom en « Le magicien fougueux » et, si vous le souhaitez, l'icône.
2. **Bot** : changez le nom d'utilisateur et l'avatar ; vérifiez que **Message Content Intent** est activé.
3. Le bot est déjà sur le serveur. Il lui faut au minimum, dans les salons concernés : *Voir les salons*, *Lire l'historique des messages*, *Ajouter des réactions* et, pour les réponses textuelles, *Envoyer des messages* (et *Envoyer des messages dans les fils* si les fils sont concernés). Sans cette dernière permission, le bot continue de réagir dans le salon mais n'y écrit plus pendant une heure.

## 2. Installer et lancer (Windows)

1. Extrayez le zip : clic droit sur `magicien-fougueux.zip`, *Extraire tout…*.
2. Dans le dossier extrait, double-cliquez sur `lancer-windows.bat`. Il fait tout lui-même :
   - installe Python 3.12 s'il est absent (via winget, l'installeur intégré à Windows 10 et 11) ;
   - installe les composants du bot (une à deux minutes, la première fois seulement) ;
   - demande le jeton du bot (portail développeur, onglet **Bot**, *Reset Token*) : collez-le d'un clic droit puis Entrée ; il est enregistré dans `.env` ;
   - lance le bot et le relance s'il s'arrête sur une erreur.
3. Les fois suivantes, le double-clic lance directement le bot.

Sous macOS ou Linux : copiez `.env.exemple` en `.env`, renseignez le jeton, puis lancez `./lancer-mac-linux.sh`.

Pour un premier essai sans risque, mettez `SIMULATION=1` dans `.env` (Bloc-notes) : le bot journalise ce qu'il ferait sans rien poser ni écrire. Repassez à `0` ensuite.

La console affiche « Connecté en tant que … » puis le nombre de règles chargées. Le bot fonctionne tant que la fenêtre reste ouverte et la machine allumée.

## Ce que la fenêtre doit afficher

```
… magicien : Le magicien fougueux, version 4.2 (chemin du fichier bot.py lancé)
… magicien : 66 règle(s) active(s) chargée(s) depuis mots_cles.json
… magicien : Connecté en tant que …
… magicien : Serveur « La Zone Libre » : le bot voit N salon(s) sur M.
… magicien :   Sans droit d'écrire ou de lire l'historique (…) : #salon, …
… magicien : Prêt. Chaque message lu s'affichera ci-dessous (ligne « Lu dans … »).
… magicien : Lu dans #général (David) : « Napoléon » -> réactions : aucune ; réponse : J'ai connu : Napoléon
… magicien : « J'ai connu : Napoléon » : réponse dans #général : J'ai très bien connu Napoléon. …
```

Si le numéro de version n'est pas le bon, c'est qu'un ancien `bot.py` est lancé (fichier téléchargé enregistré sous `bot (1).py`, par exemple). Le bot n'agit que dans les salons qu'il voit : pour l'étendre, donnez à son rôle *Voir les salons*, *Envoyer des messages*, *Lire l'historique des messages* et *Ajouter des réactions*.

## Pour que le bot ne s'arrête pas

- Le bot ne fonctionne que si la fenêtre noire reste ouverte : la fermer l'arrête.
- S'il s'arrête pour une autre raison (coupure Internet, erreur), `lancer-windows.bat` le relance après 15 secondes. Seule une erreur de configuration (jeton refusé, réglage Discord manquant) l'arrête pour de bon, avec un message qui dit quoi corriger.
- Tant qu'il tourne, il empêche Windows de se mettre en veille automatiquement (l'écran peut s'éteindre). Cela n'empêche ni une mise en veille manuelle, ni la fermeture du capot d'un portable. Pour désactiver ce blocage : `ANTI_VEILLE=0` dans `.env`.
- Chaque arrêt est noté avec sa cause : `journaux\arrets.log` (heure et code) et `journaux\magicien.log` (détail).

## Vidéos

Une règle peut joindre une vidéo à sa réponse : clé `"video": "videos/nom.mp4"`. Livrées : `videos/electrocution.mp4` (gros mots) et `videos/sort_en_l_air.mp4` (souveraineté). Un bot peut envoyer jusqu'à 10 Mo par fichier sur un serveur sans boost, sans Nitro. Le bot a besoin de la permission *Joindre des fichiers* ; sans elle, ou si le fichier manque ou dépasse la limite, il répond sans la vidéo et le signale dans la fenêtre.

## Quiz (mardi et vendredi, un par salon)

Depuis la version 4.3, le mage publie un sondage Discord le **mardi et le vendredi** dans cinq salons, chacun avec sa propre banque de questions (`quiz.json`, clé `rubrique`), ouvert 46 heures. Heures de Paris :

| Salon | Heure | Rubrique | Questions |
|---|---|---|---|
| #💹économie | 13 h | `economie` | 33 (pensée économique, macro, micro, histoire économique, monnaie, économétrie) |
| #🏛général | 15 h | `general` | 46 (« Qui a dit ? », sophismes, logique, « Qui ai-je très bien connu ? ») |
| #🎭arts_culture_jeux | 16 h 30 | `arts` | 31 (peinture, sculpture, architecture, musique, littérature, cinéma, jeux) |
| #👥société_humanités_histoire | 17 h 30 | `societe` | 32 (sociologie, anthropologie, histoire, science politique, linguistique, psychologie sociale, démographie) |
| #🏥santé-sciences | 20 h | `sciences` | 34 (médecine, épidémiologie, biologie, génétique, neurosciences, physique, chimie, astronomie, mathématiques) |

Heures choisies d'après l'activité de chaque salon sur 90 jours. L'ordre des réponses est tiré au hasard. À la clôture, le mage répond au sondage avec la bonne réponse, son explication, sa source et le taux de réussite. Dans un salon, aucune question n'est reposée avant que toute la rubrique l'ait été ; le thème change d'un jour à l'autre. Toutes les questions sont relisibles dans `quiz-relecture.md`.

- Réglages : `options.quiz` dans `mots_cles.json` : `actif`, `fuseau` (« Europe/Paris » : les heures restent celles de Paris même si le serveur est réglé en UTC), `duree_heures`, `commande`, `jours` (par ex. `["mardi", "vendredi"]` ; liste vide ou absente : chaque jour), et la liste `salons` (`salon_id`, `heure`, `rubrique`, facultativement `jours`, `duree_heures` et `actif`). Pour ajouter un salon, ajoutez une ligne et des questions de sa rubrique.
- Les modérateurs (permission *Gérer les messages*) peuvent taper `!quiz` dans un salon pour y lancer aussitôt une question de sa rubrique (de #général dans les autres salons). Le quiz programmé du jour n'en est pas affecté.
- Permissions requises dans chaque salon : *Voir le salon*, *Envoyer des messages*, *Créer des sondages*, *Lire l'historique des messages*. Le bilan du démarrage les vérifie salon par salon. Au 29 novembre 2026, le bot les a dans les cinq salons.
- `quiz_etat.json` garde la mémoire des questions posées et des sondages en cours : ne pas le supprimer (le supprimer remet les cycles à zéro). Le fichier de la version 4.0 est repris tel quel.
- Si le bot est arrêté à l'heure d'un quiz, celui-ci part à la reprise, dans les trois heures ; au-delà, il est sauté ce jour-là.

## Concours : `!classement`

Un modérateur (permission *Gérer les messages*) tape `!classement` dans un salon : le mage y publie le classement des membres ayant donné le plus de bonnes réponses aux quiz du concours (10 places ; les ex aequo partagent le même rang, ceux qui dépassent la 10e place sont résumés en une ligne).

- Décompte : chaque sondage du mage publié entre `debut` et `fin` (dates de Paris, fin incluse) dans les salons du quiz, une fois clos. La bonne réponse est retrouvée dans `quiz.json` d'après le texte de la question ; les membres qui l'ont choisie sont lus dans la liste des votants que Discord tient pour chaque réponse. Les bots ne comptent pas. Un sondage encore ouvert est signalé et compté à sa clôture.
- Aucun fichier d'état : le décompte se refait à chaque commande à partir des salons, donc rien ne se perd lors d'une mise à jour du bot.
- Réglages : `options.concours` dans `mots_cles.json` : `actif`, `debut`, `fin` (AAAA-MM-JJ), `commande`, `places`. Livré : du 8 au 31 décembre 2026.
- Le nom affiché est le nom global du compte Discord (le bot ne charge pas la liste des membres, donc pas les pseudos de serveur).

## Définitions : « mage » suivi d'un mot

Écrivez « mage » puis le mot voulu : « mage liberté », « mage pomme de terre », « le mage aporie ». Formes explicites aussi comprises : « mage, définition de liberté ? », « mage définis sérendipité ». Le mage répond au message avec les trois premiers sens de la page du Wiktionnaire (section Français), la nature de chaque sens, le nombre de sens restants, le lien de la page et celui du Larousse.

- Source : le Wiktionnaire, par son interface publique (API MediaWiki), contenu sous licence CC BY-SA. Le Larousse n'a pas d'interface publique et ses conditions interdisent l'extraction : le mage donne seulement le lien de sa page.
- « mage » suivi d'un mot qui n'est pas dans le Wiktionnaire (« le mage tu es là ») n'est pas pris pour une demande : le message suit les règles ordinaires. Avec « définition », le mage répond qu'il ne connaît pas le mot. Les politesses (« mage merci », « mage bonjour ») ne déclenchent pas de recherche.
- Chaque mot n'est cherché qu'une fois par 24 heures (mémoire du bot). Si le Wiktionnaire ne répond pas en 8 secondes, le mage le dit et donne le lien du Larousse.
- Réglages : `options.definition` dans `mots_cles.json` (`actif`, `max_sens`).
- Essai réel sans Discord, depuis le dossier du bot : `python bot.py --definir liberté` (sous Windows : `.venv\Scripts\python bot.py --definir liberté`).

## 3. Modifier les mots-clés

Éditez `mots_cles.json` ; les changements sont pris en compte au message suivant.

- `mots` : mots entiers ; accents et majuscules ignorés. Un `*` final accepte toute terminaison : `philosoph*` couvre philosophie, philosophe, philosophique.
- `regex` : expressions régulières, appliquées au texte mis en minuscules et sans accents.
- `reactions` : émojis Unicode (`"🦉"`) ou émojis du serveur sous la forme `"<:nom:identifiant>"`. Facultatif si la règle a des réponses.
- `reponses` : liste de phrases ; une seule est tirée au hasard à chaque déclenchement. `{auteur}` est remplacé par le nom affiché du membre (sans le notifier), `{salon}` par le nom du salon. 2 000 caractères au plus par phrase (limite de Discord).
- `probabilite_reponse` : comme `probabilite`, mais pour les réponses (les deux tirages sont indépendants).
- `delai_reponse_secondes` : temps minimal entre deux réponses d'une même règle dans un salon (900 s par défaut).
- `repondre_au_message` : `true` = réponse citant le message, sans notifier l'auteur ; `false` = simple message dans le salon.
- Une seule réponse par message : si plusieurs règles conviennent, la première dans l'ordre du fichier l'emporte. Placez donc les règles à réponse en tête.
- `probabilite` : 1 = toujours ; 0.3 = environ une fois sur trois.
- `delai_salon_secondes` : temps minimal entre deux déclenchements d'une même règle dans un salon (évite l'avalanche pendant un débat animé).
- `salons` / `salons_exclus` : identifiants de salons (mode développeur de Discord, clic droit sur le salon, *Copier l'identifiant*).
- `actif: false` désactive une règle sans l'effacer.
- `options.reactions_max_par_message` plafonne le nombre total de réactions sur un message.

Un fichier mal formé est signalé dans la console et les règles précédentes restent en vigueur ; une règle isolée fautive est ignorée sans bloquer les autres.

Pour tester vos règles sans lancer le bot ni fournir de jeton :

```
.venv/bin/python bot.py --verifier "Une phrase d'essai sur la philosophie"
```

(sous Windows : `.venv\Scripts\python bot.py --verifier "…"`). Le résultat indique les règles qui se déclencheraient, probabilités mises de côté.

## 4. Garde-fous anti-spam et limites de débit

Dans la configuration livrée, les limites d'apparition sont désactivées (probabilités à 1, délais et plafonds à 0 ; 0 signifie « aucune limite »), sauf pour deux règles depuis la version 4.3 :

| Règle | Réponses (texte et vidéo) | Réactions |
|---|---|---|
| Magie noire : insultes dures | au plus 3 par jour sur tout le serveur, et 1 par heure dans un même salon | à chaque insulte |
| Magie ancestrale : souveraineté | au plus 1 par jour sur tout le serveur | à chaque occurrence |

Clé de règle `reponses_max_par_jour` (jour de Paris ; le compte repart de zéro si le bot redémarre). Quand une règle a atteint son plafond, le message peut encore recevoir la réponse d'une autre règle (un personnage cité, par exemple). Restent actifs partout : une réponse au plus par message, et l'exclusion des messages de bots (aucune boucle possible). Les valeurs ci-dessous sont celles à remettre pour réactiver un garde-fou.

Réglables dans `options` de `mots_cles.json` :

| Option | Défaut | Effet |
|---|---|---|
| `reactions_max_par_message` | 3 | Nombre maximal d'émojis posés sur un même message. |
| `delai_salon_secondes` | 60 | Une même règle ne se redéclenche pas dans le même salon avant ce délai (réglable règle par règle). |
| `delai_auteur_secondes` | 5 | Un même membre ne déclenche le bot qu'une fois par intervalle : neutralise la répétition volontaire de mots-clés. |
| `reactions_max_par_minute` | 30 | Plafond global, tous salons confondus. |
| `delai_reponse_secondes` | 900 | Délai par défaut entre deux réponses d'une même règle dans un salon. |
| `reponses_max_par_heure` | 20 | Plafond global de réponses textuelles, tous salons confondus. |
| `probabilite_reponse` | 1 | Probabilité par défaut d'une réponse. |
| `repondre_au_message` | true | Mode de réponse par défaut. |
| `pause_avant_reponse_secondes` | 2 | Courte attente avant d'écrire. |
| `pseudo` | Mage fougueux | Nom affiché du bot sur le serveur, appliqué à chaque démarrage (permission *Changer le pseudo* requise). |
| `journal_detaille` | true | Une ligne « Lu dans … » par message lu, avec la décision prise. `false` pour alléger la fenêtre. |
| `salons_exclus` | arrivées-départs, sanctions, règlement | Salons où le bot ne réagit jamais. |

Côté Discord : la bibliothèque discord.py gère d'elle-même les réponses 429 (limites de débit) ; le bot espace en outre ses réactions de 0,35 s. Un salon où la permission est refusée est mis en quarantaine une heure, et un émoji inconnu est écarté jusqu'à correction du fichier : on évite ainsi d'accumuler des requêtes invalides, que Discord sanctionne par un blocage temporaire au-delà de 10 000 en 10 minutes (documentation développeur, *Rate Limits — Invalid Request Limit*). Les liens, mentions, émojis personnalisés et blocs de code sont ignorés lors de la recherche de mots-clés. Le bot ignore les messages des autres bots et des webhooks, ce qui exclut toute boucle de réponses entre bots. Il ne demande que les intentions nécessaires (serveurs, messages, contenu des messages) et ne garde aucun message en mémoire.

## Hébergement

Le bot doit rester connecté en permanence à la passerelle de Discord. Trois solutions : votre ordinateur (gratuit, s'arrête quand il s'éteint), un Raspberry Pi allumé en continu, ou un petit serveur privé virtuel loué.
