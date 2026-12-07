"""Le magicien fougueux : réactions et réponses automatiques sur mots-clés pour La Zone Libre.

Le bot reste connecté à la passerelle (Gateway) de Discord, lit chaque nouveau
message et, lorsqu'un mot-clé de mots_cles.json y figure, y ajoute une ou
plusieurs réactions et, le cas échéant, y répond par un court texte. Le fichier de règles est relu automatiquement dès
qu'il est modifié : inutile de redémarrer le bot pour changer les mots-clés.

Version 2 (2026-11-27)
- garde-fous anti-spam : délai par salon et par règle, délai par auteur,
  plafond global de réactions par minute (seau à jetons), plafond par message ;
- respect des limites de débit : réactions envoyées une à une avec un court
  intervalle, mise en quarantaine des salons interdits (403) et des émojis
  inconnus pour ne pas accumuler de requêtes invalides ;
- journalisation : console + fichier tournant journaux/magicien.log, et
  journal statistique journaux/declenchements.csv (une ligne par déclenchement) ;
- mode simulation (SIMULATION=1) : le bot journalise sans réagir ;
- vérification hors ligne des règles : python bot.py --verifier "texte".

Version 4.3 (2026-12-07)
- volume réduit : plafond quotidien de réponses par règle (« reponses_max_par_jour », jour du fuseau
  options.quiz.fuseau, compté sur tout le serveur) ; les réactions restent posées quand le plafond est atteint ;
- quiz : jours de publication (options.quiz.jours, par ex. ["mardi", "vendredi"] ; absent = chaque jour),
  réglables aussi salon par salon ;
- quiz_etat.json absent au démarrage (nouvel envoi du bot sur le serveur) : état reconstitué d'après les
  sondages du mage présents dans les salons (questions posées, dernier jour, sondages ouverts à révéler) ;
- concours : « !classement » (modérateurs) compte, pour chaque membre, les bonnes réponses aux sondages
  du mage clos entre options.concours.debut et options.concours.fin, d'après la liste des votants
  que Discord tient pour chaque réponse ; aucun fichier d'état : le décompte se refait à partir des salons.

Version 4.2 (2026-11-29)
- définitions : « mage pomme », « mage, définition de pomme ? », « mage définis liberté » → le mage répond
  par les premiers sens du Wiktionnaire (API MediaWiki, licence CC BY-SA), avec le lien de la page et
  celui du Larousse (qui n'a pas d'interface publique) ; options.definition (actif, max_sens) ;
  une demande implicite qui n'est pas un mot (« mage tu es là ») suit les règles ordinaires ;
  essai réel hors Discord : python bot.py --definir pomme.

Version 4.1 (2026-11-29)
- un quiz quotidien par salon : options.quiz.salons (salon, heure, rubrique) ; chaque salon tire ses
  questions de sa propre rubrique de quiz.json (général, santé-sciences, économie, société, arts) ;
- état du quiz tenu par rubrique et par salon (l'ancien quiz_etat.json est repris automatiquement) ;
- « !quiz » publie la question de la rubrique du salon où la commande est tapée ;
- accès au fichier d'état sérialisé (verrou) : commande et publication programmée ne s'écrasent plus ;
- heures du quiz exprimées dans le fuseau options.quiz.fuseau (« Europe/Paris ») et non plus dans celui
  de la machine : un serveur réglé en UTC publie quand même à l'heure de Paris (paquet tzdata ajouté).

Version 4.0 (2026-11-29)
- vidéos : clé « video » par règle (chemin d'un MP4 du dossier du bot), jointe à la réponse ;
- quiz quotidien : sondage natif de Discord publié chaque jour à heure fixe dans un salon
  (options « quiz » de mots_cles.json, questions dans quiz.json), bonne réponse révélée
  à la clôture avec explication, source et taux de réussite ; commande « !quiz » pour
  les modérateurs (permission « Gérer les messages ») ; état conservé dans quiz_etat.json.

Version 3.5 (2026-11-28)
- liste de gros mots étendue (français et anglais courant, variantes, pluriels, lettres répétées) ;
- Windows : mise en veille automatique bloquée tant que le bot tourne (ANTI_VEILLE=0 pour l'autoriser) ;
- tout arrêt est journalisé avec sa cause ; le script de lancement relance le bot dans tous les cas
  sauf erreur de configuration (jeton, intention).

Version 3.4 (2026-11-28)
- pseudo du bot sur le serveur fixé au démarrage (option « pseudo », par défaut « Mage fougueux ») ;
- limitations d'apparition désactivées dans mots_cles.json (probabilités à 1, délais et plafonds
  à 0 ; 0 signifie « aucune limite ») ; restent : une réponse par message, bots ignorés.

Version 3.3 (2026-11-28) : revue complète et banc d'essai sur de vrais objets discord.py 2.6.4.
- délais réservés avant tout envoi (deux messages simultanés ne déclenchent plus deux fois) ;
- délais de réponse conservés lors du rechargement de mots_cles.json ;
- apostrophe typographique (’) traitée comme l'apostrophe droite ;
- bilan des permissions au démarrage ; numéro de version affiché.

Version 3.1 (2026-11-28) : journal détaillé (une ligne par message lu et la décision prise ;
option « journal_detaille »), repli sur message simple si la réponse citée est refusée.

Version 3 (2026-11-28)
- réponses textuelles : clé « reponses » par règle (une phrase tirée au hasard),
  envoyées en réponse au message (sans notifier l'auteur) ou dans le salon ;
- garde-fous propres aux réponses, plus stricts que pour les réactions : délai
  par salon et par règle, probabilité distincte, une réponse au plus par
  message, plafond global par heure ;
- variables dans les réponses : {auteur} (nom affiché, sans mention) et {salon} ;
- une règle peut ne comporter que des réactions, que des réponses, ou les deux.
"""

from __future__ import annotations

import asyncio
import csv
import json
import logging
import os
import random
import re
import sys
import time
import unicodedata
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path

VERSION = "4.3"
DOSSIER = Path(__file__).resolve().parent
FICHIER_REGLES = DOSSIER / "mots_cles.json"
DOSSIER_JOURNAUX = DOSSIER / "journaux"
FICHIER_QUIZ = DOSSIER / "quiz.json"
FICHIER_ETAT_QUIZ = DOSSIER / "quiz_etat.json"
SIGNATURE = "Le mage de la Zone Libre a parlé."

log = logging.getLogger("magicien")


# --------------------------------------------------------------------------
# Journalisation
# --------------------------------------------------------------------------

def configurer_journaux(niveau: str = "INFO") -> None:
    DOSSIER_JOURNAUX.mkdir(exist_ok=True)
    fmt = logging.Formatter("%(asctime)s %(levelname)-7s %(name)s : %(message)s", "%Y-%m-%d %H:%M:%S")
    console = logging.StreamHandler()
    console.setFormatter(fmt)
    fichier = RotatingFileHandler(
        DOSSIER_JOURNAUX / "magicien.log", maxBytes=2_000_000, backupCount=5, encoding="utf-8"
    )
    fichier.setFormatter(fmt)
    racine = logging.getLogger()
    racine.handlers[:] = [console, fichier]
    racine.setLevel(getattr(logging, niveau.upper(), logging.INFO))
    # discord.py est bavard en DEBUG ; on le garde à INFO sauf demande expresse.
    logging.getLogger("discord").setLevel(logging.INFO if niveau.upper() != "DEBUG" else logging.DEBUG)


class JournalCSV:
    """Une ligne par déclenchement : exploitable dans un tableur ou le tableau de bord."""

    ENTETE = ["horodatage_utc", "regle", "salon_id", "salon", "auteur_id", "message_id", "reactions", "simulation",
              "reponse"]

    def __init__(self, chemin: Path) -> None:
        self.chemin = chemin
        if chemin.exists():
            # fichier créé par la version 2 : on ajoute la colonne « reponse » à l'en-tête
            try:
                lignes = chemin.read_text(encoding="utf-8").splitlines(keepends=True)
                if lignes and "reponse" not in lignes[0]:
                    lignes[0] = lignes[0].rstrip("\r\n") + ",reponse\r\n"
                    chemin.write_text("".join(lignes), encoding="utf-8")
            except OSError:
                pass
        else:
            with chemin.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(self.ENTETE)

    def ecrire(self, *valeurs) -> None:
        try:
            with self.chemin.open("a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(valeurs)
        except OSError as err:  # disque plein, fichier ouvert ailleurs…
            log.warning("Écriture impossible dans %s : %s", self.chemin.name, err)


# --------------------------------------------------------------------------
# Règles
# --------------------------------------------------------------------------

URL = re.compile(r"https?://\S+|<a?:\w+:\d+>|<[@#][!&]?\d+>")  # liens, émojis et mentions
CODE = re.compile(r"```.*?```|`[^`]*`", re.S)


def normaliser(texte: str) -> str:
    """Minuscules, sans accents, sans liens ni blocs de code : « Économie » devient « economie »."""
    texte = URL.sub(" ", CODE.sub(" ", texte)).replace("\u2019", "'").replace("\u02bc", "'")
    decompose = unicodedata.normalize("NFD", texte.casefold())
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


@dataclass
class Regle:
    nom: str
    motif: re.Pattern
    reactions: list[str]
    probabilite: float = 1.0
    delai_salon: int = 0                      # secondes entre deux déclenchements par salon
    salons: set[int] = field(default_factory=set)          # vide = tous les salons
    salons_exclus: set[int] = field(default_factory=set)
    derniers: dict[int, float] = field(default_factory=dict)
    # réponses textuelles
    reponses: list[str] = field(default_factory=list)
    probabilite_reponse: float = 1.0
    delai_reponse: int = 0                    # secondes entre deux réponses de cette règle par salon
    repondre_au_message: bool = True          # True : réponse citée ; False : simple message dans le salon
    video: Path | None = None                 # vidéo jointe à la réponse (chemin absolu)
    derniers_reponse: dict[int, float] = field(default_factory=dict)
    max_par_jour: int = 0                     # réponses de cette règle par jour, tous salons confondus (0 = illimité)
    compte_jour: list = field(default_factory=lambda: ["", 0])  # [jour AAAA-MM-JJ, réponses ce jour-là]

    def correspond(self, salon: int, parent: int | None, texte_normalise: str) -> bool:
        if self.salons and salon not in self.salons and parent not in self.salons:
            return False
        if salon in self.salons_exclus or parent in self.salons_exclus:
            return False
        return bool(self.motif.search(texte_normalise))

    def disponible(self, salon: int, maintenant: float) -> bool:
        return not self.delai_salon or maintenant - self.derniers.get(salon, -1e9) >= self.delai_salon

    def marquer(self, salon: int, maintenant: float) -> None:
        self.derniers[salon] = maintenant
        if len(self.derniers) > 500:  # purge des salons anciens
            seuil = maintenant - max(self.delai_salon, 3600)
            self.derniers = {k: v for k, v in self.derniers.items() if v >= seuil}

    def plafond_atteint(self, jour: str | None) -> bool:
        return bool(self.max_par_jour and jour and self.compte_jour[0] == jour
                    and self.compte_jour[1] >= self.max_par_jour)

    def reponse_disponible(self, salon: int, maintenant: float, jour: str | None = None) -> bool:
        return bool(self.reponses) and not self.plafond_atteint(jour) and (
            not self.delai_reponse or maintenant - self.derniers_reponse.get(salon, -1e9) >= self.delai_reponse
        )

    def marquer_reponse(self, salon: int, maintenant: float, jour: str | None = None) -> None:
        if jour:
            if self.compte_jour[0] != jour:
                self.compte_jour = [jour, 0]
            self.compte_jour[1] += 1
        self.derniers_reponse[salon] = maintenant
        if len(self.derniers_reponse) > 500:
            seuil = maintenant - max(self.delai_reponse, 3600)
            self.derniers_reponse = {k: v for k, v in self.derniers_reponse.items() if v >= seuil}


def construire_motif(mots: list[str], regex: list[str]) -> re.Pattern:
    """Mots entiers (accents et majuscules ignorés) ; « * » final = n'importe quelle terminaison."""
    morceaux = []
    for mot in mots:
        mot = normaliser(mot.strip())
        if not mot:
            continue
        if mot.endswith("*"):
            morceaux.append(r"\b" + re.escape(mot[:-1]) + r"\w*")
        else:
            morceaux.append(r"\b" + re.escape(mot) + r"\b")
    morceaux.extend(f"(?:{r})" for r in regex)
    if not morceaux:
        raise ValueError("règle sans mot ni regex")
    return re.compile("|".join(morceaux))


def charger_regles(chemin: Path) -> tuple[list[Regle], dict]:
    donnees = json.loads(chemin.read_text(encoding="utf-8"))
    options = donnees.get("options", {})
    regles = []
    for i, r in enumerate(donnees.get("regles", []), start=1):
        if not r.get("actif", True):
            continue
        nom = r.get("nom", f"règle {i}")
        try:
            reactions = list(dict.fromkeys(r.get("reactions", [])))  # sans doublons, ordre conservé
            reponses = [str(t).strip() for t in r.get("reponses", []) if str(t).strip()]
            if any(len(t) > 2000 for t in reponses):
                raise ValueError("réponse de plus de 2 000 caractères (limite de Discord)")
            if not reactions and not reponses:
                raise ValueError("ni réaction ni réponse")
            regles.append(
                Regle(
                    nom=nom,
                    motif=construire_motif(r.get("mots", []), r.get("regex", [])),
                    reactions=reactions,
                    probabilite=min(1.0, max(0.0, float(r.get("probabilite", 1.0)))),
                    delai_salon=int(r.get("delai_salon_secondes", options.get("delai_salon_secondes", 0))),
                    salons={int(s) for s in r.get("salons", [])},
                    salons_exclus={int(s) for s in r.get("salons_exclus", options.get("salons_exclus", []))},
                    reponses=reponses,
                    probabilite_reponse=min(1.0, max(0.0, float(
                        r.get("probabilite_reponse", options.get("probabilite_reponse", 1.0))))),
                    delai_reponse=int(r.get("delai_reponse_secondes", options.get("delai_reponse_secondes", 900))),
                    repondre_au_message=bool(r.get("repondre_au_message", options.get("repondre_au_message", True))),
                    video=(chemin.parent / r["video"]) if r.get("video") else None,
                    max_par_jour=max(0, int(r.get("reponses_max_par_jour", 0))),
                )
            )
        except (KeyError, ValueError, TypeError, re.error) as err:
            # Une règle fautive est ignorée ; les autres restent actives.
            log.error("Règle « %s » ignorée : %s", nom, err)
    return regles, options


class SeauAJetons:
    """Plafond global : au plus `capacite` réactions par fenêtre de `periode` secondes."""

    def __init__(self, capacite: int, periode: float = 60.0) -> None:
        self.capacite, self.periode = capacite, periode
        self.instants: deque[float] = deque()

    def prendre(self, maintenant: float) -> bool:
        while self.instants and maintenant - self.instants[0] > self.periode:
            self.instants.popleft()
        if self.capacite and len(self.instants) >= self.capacite:
            return False
        self.instants.append(maintenant)
        return True


def choisir_reactions(regles: list[Regle], salon: int, parent: int | None, texte: str,
                      maintenant: float, maximum: int, tirage=random.random) -> list[tuple[Regle, list[str]]]:
    """Logique pure (testable sans Discord) : quelles règles se déclenchent, avec quels émojis."""
    retenues, deja = [], set()
    for regle in regles:
        if len(deja) >= maximum:
            break
        if not regle.correspond(salon, parent, texte) or not regle.disponible(salon, maintenant):
            continue
        if tirage() > regle.probabilite:
            continue
        emojis = [e for e in regle.reactions if e not in deja][: maximum - len(deja)]
        if emojis:
            deja.update(emojis)
            retenues.append((regle, emojis))
    return retenues


def choisir_reponse(regles: list[Regle], salon: int, parent: int | None, texte: str, maintenant: float,
                    tirage=random.random, choix=random.choice, jour: str | None = None) -> tuple[Regle, str] | None:
    """Une réponse au plus par message : la première règle (ordre du fichier) admissible l'emporte."""
    for regle in regles:
        if not regle.reponses or not regle.correspond(salon, parent, texte):
            continue
        if not regle.reponse_disponible(salon, maintenant, jour):
            continue
        if tirage() > regle.probabilite_reponse:
            continue
        return regle, choix(regle.reponses)
    return None


# --------------------------------------------------------------------------
# Quiz (logique pure, testable sans Discord)
# --------------------------------------------------------------------------

RUBRIQUE_DEFAUT = "general"
_DEJA_SIGNALE: set[str] = set()


def signaler_une_fois(message: str) -> None:
    """Erreur de configuration relevée à chaque passage (toutes les 30 s) : journalisée une seule fois."""
    if message not in _DEJA_SIGNALE:
        _DEJA_SIGNALE.add(message)
        log.error("%s", message)


def heure_locale_quiz(conf: dict, maintenant_utc: datetime | None = None) -> datetime:
    """Heure murale (sans fuseau) servant au calendrier du quiz : celle du fuseau options.quiz.fuseau
    (« Europe/Paris » par défaut), indépendante du réglage de la machine ; à défaut, l'heure de la machine."""
    maintenant_utc = maintenant_utc or datetime.now(timezone.utc)
    nom = conf.get("fuseau", "Europe/Paris")
    if nom:
        try:
            from zoneinfo import ZoneInfo
            return maintenant_utc.astimezone(ZoneInfo(str(nom))).replace(tzinfo=None)
        except Exception as err:  # fuseau inconnu, ou base des fuseaux absente (paquet tzdata sous Windows)
            signaler_une_fois(f"Quiz : fuseau « {nom} » inutilisable ({err!r}) ; heure de la machine utilisée.")
    return maintenant_utc.astimezone().replace(tzinfo=None)


def charger_quiz(chemin: Path) -> list[dict]:
    """Questions valides de quiz.json ; une question fautive est écartée avec un message.

    Une question sans « rubrique » appartient à la rubrique « general » (format de la version 4.0)."""
    donnees = json.loads(chemin.read_text(encoding="utf-8"))
    valides, ids = [], set()
    for q in donnees.get("questions", []):
        try:
            if not isinstance(q, dict):
                raise TypeError("question mal formée")
            if not q.get("id") or q["id"] in ids:
                raise ValueError("identifiant absent ou en double")
            q = dict(q)
            q["rubrique"] = str(q.get("rubrique") or RUBRIQUE_DEFAUT).strip()
            choix = [str(c) for c in q["choix"]]
            if not (2 <= len(choix) <= 10) or any(len(c) > 55 or not c for c in choix) or len(set(choix)) != len(choix):
                raise ValueError("2 à 10 choix distincts, 55 caractères au plus chacun")
            if not 0 <= int(q["bonne"]) < len(choix):
                raise ValueError("« bonne » hors des choix")
            if not q["question"] or len(q["question"]) > 300:
                raise ValueError("question vide ou de plus de 300 caractères")
            valides.append(q)
            ids.add(q["id"])
        except (KeyError, ValueError, TypeError) as err:
            log.error("Question de quiz « %s » écartée : %s", q.get("id", "?") if isinstance(q, dict) else "?", err)
    return valides


def salons_quiz(conf: dict) -> list[dict]:
    """Salons du quiz quotidien, d'après options.quiz : liste « salons » (version 4.1)
    ou, à défaut, l'ancien couple « salon_id » + « heure » (version 4.0, rubrique « general »).
    Chaque entrée rendue : salon_id (int), heure (h, m), rubrique, duree_heures, nom. Une entrée fautive est écartée."""
    brutes = conf.get("salons")
    if not isinstance(brutes, list):
        brutes = [{"salon_id": conf.get("salon_id"), "heure": conf.get("heure", "15:00"),
                   "rubrique": RUBRIQUE_DEFAUT}] if conf.get("salon_id") else []
    resultat, vus = [], set()
    for e in brutes:
        try:
            if not isinstance(e, dict):
                raise TypeError("entrée mal formée")
            if e.get("actif", True) is False:
                continue
            salon_id = int(e["salon_id"])
            if salon_id in vus:
                raise ValueError("salon en double")
            duree = max(1, min(768, int(e.get("duree_heures", conf.get("duree_heures", 22)))))
            resultat.append({"salon_id": salon_id, "heure": heure_du_jour(e.get("heure", "15:00")),
                             "rubrique": str(e.get("rubrique") or RUBRIQUE_DEFAUT).strip(),
                             "duree_heures": duree, "nom": str(e.get("nom") or salon_id),
                             "jours": jours_de_semaine(e.get("jours", conf.get("jours")))})
            vus.add(salon_id)
        except (KeyError, ValueError, TypeError) as err:
            signaler_une_fois(f"Salon de quiz écarté ({e}) : {err}")
    return resultat


JOURS_SEMAINE = {"lundi": 0, "mardi": 1, "mercredi": 2, "jeudi": 3, "vendredi": 4, "samedi": 5, "dimanche": 6}
NOMS_JOURS = {v: k for k, v in JOURS_SEMAINE.items()}


def jours_de_semaine(valeur) -> frozenset[int] | None:
    """["mardi", "vendredi"] → {1, 4} (lundi = 0). Absent ou liste vide : None, c'est-à-dire chaque jour."""
    if valeur in (None, "", []):
        return None
    if not isinstance(valeur, list):
        raise ValueError(f"« jours » doit être une liste, par ex. [\"mardi\", \"vendredi\"] ({valeur!r})")
    jours = set()
    for v in valeur:
        nom = normaliser(str(v)).strip()
        if nom not in JOURS_SEMAINE:
            raise ValueError(f"jour inconnu : {v!r}")
        jours.add(JOURS_SEMAINE[nom])
    return frozenset(jours)


def texte_jours(jours: frozenset[int] | None) -> str:
    return "chaque jour" if jours is None else ", ".join(NOMS_JOURS[j] for j in sorted(jours))


def choisir_question(questions: list[dict], deja: list[str], dernier_theme: str | None,
                     rng: random.Random = random) -> dict | None:
    """Question jamais posée (ou, quand toutes l'ont été, nouveau cycle), d'un autre thème que la veille si possible."""
    if not questions:
        return None
    restantes = [q for q in questions if q["id"] not in deja] or list(questions)
    autre_theme = [q for q in restantes if q.get("theme") != dernier_theme]
    return rng.choice(autre_theme or restantes)


def melanger_choix(question: dict, rng: random.Random = random) -> tuple[list[str], int]:
    """Ordre des réponses tiré au hasard ; renvoie aussi la position de la bonne réponse."""
    ordre = list(range(len(question["choix"])))
    rng.shuffle(ordre)
    return [question["choix"][i] for i in ordre], ordre.index(int(question["bonne"]))


def heure_du_jour(texte: str) -> tuple[int, int]:
    h, m = (int(x) for x in str(texte).strip().split(":"))
    if not (0 <= h < 24 and 0 <= m < 60):
        raise ValueError(texte)
    return h, m


def quiz_a_publier(maintenant_local: datetime, heure: tuple[int, int], dernier_jour: str | None,
                   rattrapage_heures: float = 3, jours: frozenset[int] | None = None) -> bool:
    """Vrai si c'est un jour de quiz (`jours`, None = chaque jour), que l'heure est passée (depuis moins de
    `rattrapage_heures`) et que rien n'a été publié aujourd'hui."""
    if jours is not None and maintenant_local.weekday() not in jours:
        return False
    echeance = maintenant_local.replace(hour=heure[0], minute=heure[1], second=0, microsecond=0)
    return (dernier_jour != maintenant_local.date().isoformat()
            and echeance <= maintenant_local < echeance + timedelta(hours=rattrapage_heures))


def texte_revelation(question: dict, votes: list[int] | None, position_bonne: int) -> str:
    """Message de clôture : bonne réponse, explication, source, et taux de réussite si connu."""
    bonne = question["choix"][int(question["bonne"])]
    lignes = [f"🔮 **Réponse du quiz : {bonne}**", question.get("explication", "").strip()]
    if question.get("source"):
        lignes.append(f"📚 Source : {question['source']}")
    if votes is not None and 0 <= position_bonne < len(votes):
        total = sum(votes)
        if total:
            justes = votes[position_bonne]
            lignes.append(f"🗳️ {justes} sur {total} ont trouvé ({round(100 * justes / total)} %).")
        else:
            lignes.append("🗳️ Personne n'a voté : le grimoire reste muet.")
    lignes.append(SIGNATURE)
    return "\n".join(l for l in lignes if l)[:2000]


def retrouver_question(question: str, reponses: list[str], questions: list[dict]) -> tuple[dict, int] | None:
    """Question de quiz.json correspondant à un sondage publié (même texte, mêmes choix), et position de la
    bonne réponse dans le sondage (l'ordre des choix y a été mélangé) ; None si le sondage n'est pas un quiz connu."""
    for q in questions:
        if q["question"] == question and sorted(q["choix"]) == sorted(reponses):
            return q, reponses.index(q["choix"][int(q["bonne"])])
    return None


def bonne_reponse_sondage(question: str, reponses: list[str], questions: list[dict]) -> int | None:
    trouve = retrouver_question(question, reponses, questions)
    return trouve[1] if trouve else None


def bornes_concours(conf: dict, conf_quiz: dict) -> tuple[datetime, datetime]:
    """Début (à 0 h) et fin (à minuit, fin du jour inclus) du concours, en UTC, d'après les dates
    AAAA-MM-JJ de options.concours, lues dans le fuseau du quiz."""
    nom = conf_quiz.get("fuseau", "Europe/Paris") or None
    try:
        from zoneinfo import ZoneInfo
        fuseau = ZoneInfo(str(nom)) if nom else None
    except Exception:
        fuseau = None
    def instant(texte: str, decalage: int) -> datetime:
        jour = datetime.strptime(str(texte), "%Y-%m-%d") + timedelta(days=decalage)
        return (jour.replace(tzinfo=fuseau) if fuseau else jour.astimezone()).astimezone(timezone.utc)
    debut, fin = instant(conf["debut"], 0), instant(conf["fin"], 1)
    if fin <= debut:
        raise ValueError("options.concours : « fin » doit suivre « debut »")
    return debut, fin


def texte_classement(scores: dict, clos: int, ouverts: int, places: int = 10) -> str:
    """Classement dans la voix du mage ; les ex aequo partagent le même rang."""
    lignes = ["🏆 **Le grand livre du mage** · bonnes réponses aux quiz du concours"]
    if not scores:
        lignes.append("Aucune bonne réponse n'est encore inscrite au grimoire.")
    else:
        tries = sorted(scores.values(), key=lambda v: (-v[1], v[0].casefold()))
        rang, precedent, restants = 0, None, 0
        for i, (nom, points) in enumerate(tries):
            if points != precedent:
                if i >= places:
                    break
                rang, precedent = i + 1, points
            if i >= places:  # ex aequo du dernier rang affiché, au-delà des places : résumés en une ligne
                restants += 1
                continue
            medaille = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rang, f"{rang}.")
            lignes.append(f"{medaille} {nom} : {points} bonne{'s' if points > 1 else ''} réponse{'s' if points > 1 else ''}")
        if restants:
            lignes.append(f"… et {restants} autre{'s' if restants > 1 else ''} ex aequo au {rang}{'er' if rang == 1 else 'e'} rang.")
    lignes.append(f"🗳️ {clos} sondage{'s' if clos > 1 else ''} clos compté{'s' if clos > 1 else ''}"
                  + (f" ; {ouverts} encore ouvert{'s' if ouverts > 1 else ''}, compté{'s' if ouverts > 1 else ''} à sa clôture."
                     if ouverts else "."))
    lignes.append(SIGNATURE)
    texte = "\n".join(lignes)
    while len(texte) > 2000 and len(lignes) > 3:  # 2 000 caractères au plus : on retire les derniers rangs
        del lignes[-3]
        texte = "\n".join(lignes)
    return texte


def lire_etat_quiz(chemin: Path, salon_ancien: int | None = None) -> dict:
    """État du quiz : {"rubriques": {rubrique: {"utilisees": [...], "dernier_theme": ...}},
    "jours": {salon_id: "AAAA-MM-JJ"}, "en_cours": [...]}.

    Un fichier de la version 4.0 (clés « utilisees », « dernier_theme », « dernier_jour » à la racine) est converti :
    ses questions posées vont à la rubrique « general », son dernier jour au salon `salon_ancien`."""
    try:
        etat = json.loads(chemin.read_text(encoding="utf-8"))
        if not isinstance(etat, dict):
            etat = {}
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        etat = {}
    if not isinstance(etat.get("rubriques"), dict):
        etat["rubriques"] = {}
    if not isinstance(etat.get("jours"), dict):
        etat["jours"] = {}
    if not isinstance(etat.get("en_cours"), list):
        etat["en_cours"] = []
    if "utilisees" in etat or "dernier_theme" in etat or "dernier_jour" in etat:  # format 4.0
        ancien = etat["rubriques"].setdefault(RUBRIQUE_DEFAUT, {})
        ancien.setdefault("utilisees", list(etat.pop("utilisees", None) or []))
        ancien.setdefault("dernier_theme", etat.pop("dernier_theme", None))
        jour = etat.pop("dernier_jour", None)
        if jour and salon_ancien:
            etat["jours"].setdefault(str(salon_ancien), jour)
        etat.pop("utilisees", None)
        etat.pop("dernier_theme", None)
    for r in etat["rubriques"].values():
        r.setdefault("utilisees", [])
        r.setdefault("dernier_theme", None)
    return etat


def etat_rubrique(etat: dict, rubrique: str) -> dict:
    return etat["rubriques"].setdefault(rubrique, {"utilisees": [], "dernier_theme": None})


def ecrire_etat_quiz(chemin: Path, etat: dict) -> None:
    temporaire = chemin.with_suffix(".tmp")
    temporaire.write_text(json.dumps(etat, ensure_ascii=False, indent=2), encoding="utf-8")
    temporaire.replace(chemin)  # écriture atomique : pas de fichier à moitié écrit en cas de coupure


def remplir(modele: str, auteur: str, salon: str) -> str:
    """Remplace {auteur} et {salon} ; toute autre accolade est laissée telle quelle."""
    return modele.replace("{auteur}", auteur).replace("{salon}", salon)[:2000]


# --------------------------------------------------------------------------
# Définitions « mage pomme » (logique pure, testable sans Discord ni réseau)
# --------------------------------------------------------------------------

API_WIKTIONNAIRE = "https://fr.wiktionary.org/w/api.php"
AGENT_HTTP = f"MagicienFougueux/{VERSION} (bot Discord de La Zone Libre ; discord.py)"

_DEMANDE = re.compile(
    r"^\s*(?:(?:le|grand|cher|o|ô)\s+)?mage\s*[,:!]?\s+"
    r"(?P<explicite>(?:(?:donne|dis)(?:[- ]moi)?\s+)?(?:la\s+|une\s+)?d[ée]finitions?\s+(?:de\s+la\s+|de\s+l['’]\s*|du\s+|des\s+|de\s+|d['’]\s*)?"
    r"|d[ée]finis(?:[- ]moi)?\s+(?:le\s+mot\s+)?)?"
    r"(?:«\s*|\"|“)?(?P<mot>[^\W\d_](?:[\w'’-]*\w)?(?:\s+[\w'’-]+){0,2}?)(?:\s*»|\"|”)?\s*[?!.…]*\s*$",
    re.IGNORECASE)


# mots d'adresse : « mage merci », « mage bonjour » restent des politesses, pas des demandes de définition
MOTS_ADRESSE = {"merci", "bonjour", "bonsoir", "salut", "coucou", "hello", "bravo", "oui", "non", "stp", "svp",
                "aide", "help", "fougueux", "tu", "toi", "vous", "quiz", "ok", "dis", "allez", "pitié", "please"}


def analyser_demande(texte: str) -> tuple[str, bool] | None:
    """« mage pomme » → ("pomme", False) ; « mage, définition de pomme ? » → ("pomme", True).

    Le booléen dit si la demande est explicite (le mot « définition » ou « définis » y figure) : une demande
    implicite restée sans résultat laisse le message aux règles ordinaires (« mage tu es là » n'est pas une demande)."""
    m = _DEMANDE.match(texte or "")
    if not m:
        return None
    mot = re.sub(r"\s+", " ", m.group("mot")).strip(" '’-").replace("’", "'")
    explicite = bool(m.group("explicite"))
    if not mot or len(mot) > 40 or (not explicite and mot.split()[0].lower() in MOTS_ADRESSE):
        return None
    return mot, explicite


class _ExtracteurWiktionnaire:
    """Lecture tolérante du HTML rendu d'une page du Wiktionnaire : sens numérotés de la section Français.

    On garde, pour chaque titre de nature (Nom commun, Verbe…), le texte des <li> de premier niveau de la
    liste numérotée qui le suit, sans les exemples (<ul>, <dl>), sous-sens (<ol> imbriquée) ni appels de note."""

    IGNORES = {"ul", "dl", "style", "script", "sup", "table", "figure"}

    def __init__(self) -> None:
        import html.parser

        outer = self

        class P(html.parser.HTMLParser):
            def handle_starttag(self, tag, attrs):
                outer.debut(tag, dict(attrs))

            def handle_endtag(self, tag):
                outer.fin(tag)

            def handle_data(self, data):
                outer.texte(data)

        self.p = P(convert_charrefs=True)
        self.pile: list[tuple[str, str | None]] = []
        self.dans_fr = False
        self.titre_niveau: str | None = None   # "h2", "h3"… en cours de lecture
        self.titre_txt: list[str] = []
        self.titre_ids: list[str] = []
        self.nature: str | None = None
        self.ol_profondeur = 0  # 1 dans la liste numérotée des sens
        self.li_courant: list[str] | None = None
        self.ignore = 0         # profondeur dans un élément ignoré (exemples…)
        self.sections: list[tuple[str, list[str]]] = []

    VIDES = {"br", "img", "hr", "meta", "link", "input", "wbr", "source", "area", "col", "embed", "param", "track"}

    def debut(self, tag, attrs):
        if tag in self.VIDES:
            return
        effet = None
        if tag in ("h2", "h3", "h4", "h5", "h6") and not self.titre_niveau:
            self.titre_niveau, self.titre_txt, self.titre_ids = tag, [], [attrs.get("id") or ""]
            effet = "titre"
        elif self.titre_niveau:
            self.titre_ids.append(attrs.get("id") or "")
        elif self.dans_fr:
            classes = (attrs.get("class") or "").split()
            if self.ignore or tag in self.IGNORES or "reference" in classes or "mw-editsection" in classes \
                    or (tag == "ol" and ("references" in classes or self.ol_profondeur >= 1)):
                self.ignore += 1      # exemples, notes, sous-sens (<ol> imbriquée), références
                effet = "ignore"
            elif tag == "ol":
                self.ol_profondeur = 1
                effet = "ol"
            elif tag == "li" and self.ol_profondeur == 1 and self.li_courant is None and self.nature:
                self.li_courant = []
                effet = "li"
        self.pile.append((tag, effet))

    def fin(self, tag):
        if tag in self.VIDES or tag not in (t for t, _ in self.pile):
            return
        # remonte la pile jusqu'à la balise fermée (HTML parfois mal équilibré)
        while self.pile:
            t, effet = self.pile.pop()
            self._fermer(effet)
            if t == tag:
                break

    def _fermer(self, effet):
        if effet == "titre":
            texte = re.sub(r"\s+", " ", "".join(self.titre_txt)).strip()
            texte = re.sub(r"\s*\[[^\]]*\]\s*$", "", texte)  # « [modifier] » éventuel
            ids = set(self.titre_ids)
            if self.titre_niveau == "h2":
                self.dans_fr = texte == "Français" or "Français" in ids or "fr" in ids
                self.nature = None
            elif self.dans_fr:
                self.nature = re.sub(r"\s+\d+$", "", texte) or None
            self.titre_niveau = None
        elif effet == "ignore":
            self.ignore -= 1
        elif effet == "ol":
            self.ol_profondeur = 0
        elif effet == "li":
            sens = re.sub(r"\s+", " ", "".join(self.li_courant or [])).strip()
            sens = re.sub(r"\s+([,.;:)])", r"\1", sens).replace("( ", "(")
            if sens and self.nature:
                if not self.sections or self.sections[-1][0] != self.nature:
                    self.sections.append((self.nature, []))
                self.sections[-1][1].append(sens)
            self.li_courant = None

    def texte(self, data):
        if self.titre_niveau:
            self.titre_txt.append(data)
        elif self.dans_fr and not self.ignore and self.li_courant is not None:
            self.li_courant.append(data)

    def lire(self, html_: str) -> list[tuple[str, list[str]]]:
        self.p.feed(html_)
        self.p.close()
        # le titre « Étymologie », « Prononciation »… n'a pas de liste de sens : seules restent les natures
        return [(n, s) for n, s in self.sections if s]


def extraire_definitions(html_: str) -> list[tuple[str, list[str]]]:
    """[(nature, [sens…]), …] pour la section Français ; liste vide si rien n'est trouvé."""
    try:
        return _ExtracteurWiktionnaire().lire(html_ or "")
    except Exception:  # HTML imprévu : on ne plante jamais le bot pour une définition
        log.exception("Lecture de la page du Wiktionnaire impossible")
        return []


def lien_wiktionnaire(titre: str) -> str:
    from urllib.parse import quote
    return "https://fr.wiktionary.org/wiki/" + quote(titre.replace(" ", "_"))


def lien_larousse(mot: str) -> str:
    from urllib.parse import quote
    return "https://www.larousse.fr/dictionnaires/francais/" + quote(mot.lower())


def texte_definition(mot: str, titre: str, sections: list[tuple[str, list[str]]], max_sens: int = 3) -> str:
    """Réponse du mage : sens numérotés (natures mêlées, dans l'ordre de la page), source et liens."""
    lignes = [f"📖 **{titre}**, selon le grimoire du Wiktionnaire :"]
    n = 0
    for nature, sens in sections:
        for s in sens:
            if n >= max_sens:
                break
            n += 1
            s = s if len(s) <= 350 else s[:349].rstrip() + "…"
            lignes.append(f"{n}. *{nature.lower()}* : {s}")
        if n >= max_sens:
            break
    total = sum(len(s) for _, s in sections)
    if total > n:
        lignes.append(f"… et {total - n} autre(s) sens.")
    lignes.append(f"Source : Wiktionnaire (CC BY-SA), <{lien_wiktionnaire(titre)}> · Larousse : <{lien_larousse(mot)}>")
    lignes.append(SIGNATURE)
    texte = "\n".join(lignes)
    while len(texte) > 2000 and len(lignes) > 3:  # garde-fou : jamais plus de 2 000 caractères
        del lignes[-4]
        texte = "\n".join(lignes)
    return texte[:2000]


def resultat_ok(texte: str) -> bool:
    return "selon le grimoire du Wiktionnaire" in texte


def texte_inconnu(mot: str) -> str:
    return (f"📖 Mon grimoire ne connaît pas « {mot} ». Vérifiez l'orthographe, ou consultez le Larousse : "
            f"<{lien_larousse(mot)}>\n{SIGNATURE}")


async def chercher_wiktionnaire(session, mot: str, api: str = API_WIKTIONNAIRE,
                                delai: float = 8.0) -> tuple[str, list[tuple[str, list[str]]]] | None:
    """Interroge l'API MediaWiki du Wiktionnaire (action=parse, redirections suivies).

    Essaie le mot en minuscules, puis tel qu'écrit (« Paris »). Rend (titre de la page, sections) ou None.
    Lève les erreurs réseau (à journaliser par l'appelant)."""
    import aiohttp

    essais = [mot.lower()] + ([mot] if mot != mot.lower() else [])
    for essai in essais:
        params = {"action": "parse", "page": essai, "prop": "text", "redirects": "1", "format": "json",
                  "formatversion": "2", "disabletoc": "1", "disableeditsection": "1"}
        async with session.get(api, params=params, headers={"User-Agent": AGENT_HTTP},
                               timeout=aiohttp.ClientTimeout(total=delai)) as r:
            if r.status != 200:
                raise RuntimeError(f"Wiktionnaire : HTTP {r.status}")
            donnees = await r.json(content_type=None)
        if "error" in donnees:
            if donnees["error"].get("code") in ("missingtitle", "invalidtitle"):
                continue
            raise RuntimeError(f"Wiktionnaire : {donnees['error'].get('code')}")
        page = donnees.get("parse", {})
        texte = page.get("text")
        if isinstance(texte, dict):  # formatversion=1
            texte = texte.get("*", "")
        sections = extraire_definitions(texte or "")
        if sections:
            return page.get("title") or essai, sections
    return None


# --------------------------------------------------------------------------
# Client Discord
# --------------------------------------------------------------------------

def creer_client(simulation: bool):
    import discord  # importé ici pour que --verifier fonctionne sans discord.py

    class Magicien(discord.Client):
        def __init__(self) -> None:
            intents = discord.Intents.none()
            intents.guilds = True
            intents.guild_messages = True
            intents.message_content = True  # intention privilégiée, à activer dans le portail développeur
            super().__init__(
                intents=intents,
                max_messages=None,  # pas de cache de messages : inutile ici, économise la mémoire
                allowed_mentions=discord.AllowedMentions.none(),
            )
            self.simulation = simulation
            self.regles: list[Regle] = []
            self.options: dict = {}
            self._horodatage = 0.0
            self._derniere_verif = 0.0
            self.auteurs: dict[int, float] = {}
            self.salons_bloques: dict[int, float] = {}
            self.salons_muets: dict[int, float] = {}   # salons où l'envoi de texte est refusé
            self.emojis_invalides: set[str] = set()
            self.seau = SeauAJetons(30)
            self.seau_reponses = SeauAJetons(20, periode=3600.0)
            self.csv = JournalCSV(DOSSIER_JOURNAUX / "declenchements.csv")
            self.compteurs = {"messages": 0, "declenchements": 0, "reactions": 0, "reponses": 0, "erreurs": 0}
            self._verrou_quiz = asyncio.Lock()  # un seul accès à la fois au fichier d'état du quiz
            self._session_web = None  # session aiohttp du Wiktionnaire, ouverte à la première demande
            self._cache_definitions: dict[str, tuple[float, object]] = {}

        # ---- règles -------------------------------------------------------
        def recharger_si_modifie(self, force: bool = False) -> None:
            maintenant = time.monotonic()
            if not force and maintenant - self._derniere_verif < 5:  # au plus un accès disque / 5 s
                return
            self._derniere_verif = maintenant
            try:
                mtime = FICHIER_REGLES.stat().st_mtime
            except FileNotFoundError:
                log.error("Fichier introuvable : %s", FICHIER_REGLES)
                return
            if mtime == self._horodatage:
                return
            self._horodatage = mtime
            try:
                regles, options = charger_regles(FICHIER_REGLES)
            except (json.JSONDecodeError, OSError) as err:
                log.error("mots_cles.json illisible, anciennes règles conservées : %s", err)
                return
            # on conserve les délais en cours pour les règles de même nom
            anciens = {r.nom: (r.derniers, r.derniers_reponse, r.compte_jour) for r in self.regles}
            for r in regles:
                r.derniers, r.derniers_reponse, r.compte_jour = anciens.get(r.nom, ({}, {}, ["", 0]))
            self.regles, self.options = regles, options
            self.seau.capacite = int(options.get("reactions_max_par_minute", 30))
            self.seau_reponses.capacite = int(options.get("reponses_max_par_heure", 20))
            self.emojis_invalides.clear()
            log.info("%d règle(s) active(s) chargée(s) depuis %s", len(regles), FICHIER_REGLES.name)

        # ---- événements ---------------------------------------------------
        async def setup_hook(self) -> None:
            self.recharger_si_modifie(force=True)
            self.loop.create_task(self._bilan_periodique())
            self.loop.create_task(self._boucle_quiz())

        async def on_ready(self) -> None:
            log.info("Connecté en tant que %s sur %d serveur(s)%s", self.user, len(self.guilds),
                     " — MODE SIMULATION, aucune réaction ne sera posée" if self.simulation else "")
            # Bilan des permissions : quels salons le bot voit-il, où peut-il réagir et écrire ?
            for guilde in self.guilds:
                moi = guilde.me
                salons = [c for c in guilde.channels if isinstance(c, (discord.TextChannel, discord.ForumChannel,
                                                                        discord.VoiceChannel))]
                vus = [c for c in salons if c.permissions_for(moi).view_channel]
                sans_ecrire = [c for c in vus if not (c.permissions_for(moi).send_messages
                                                      and c.permissions_for(moi).read_message_history)]
                sans_reagir = [c for c in vus if not c.permissions_for(moi).add_reactions]
                log.info("Serveur « %s » : le bot voit %d salon(s) sur %d.", guilde.name, len(vus), len(salons))
                if sans_reagir:
                    log.info("  Sans droit de réagir (%d) : %s", len(sans_reagir),
                             ", ".join("#" + c.name for c in sans_reagir[:15]) + (" …" if len(sans_reagir) > 15 else ""))
                if sans_ecrire:
                    log.info("  Sans droit d'écrire ou de lire l'historique (%d) : %s", len(sans_ecrire),
                             ", ".join("#" + c.name for c in sans_ecrire[:15]) + (" …" if len(sans_ecrire) > 15 else ""))
            await self._fixer_pseudo()
            self._verifier_quiz()
            log.info("Prêt. Chaque message lu s'affichera ci-dessous (ligne « Lu dans … »).")

        async def _fixer_pseudo(self) -> None:
            """Donne au bot son nom d'affichage sur chaque serveur (pseudo de serveur, 32 caractères au plus)."""
            pseudo = str(self.options.get("pseudo", "Mage fougueux")).strip()[:32]
            if not pseudo:
                return
            for guilde in self.guilds:
                moi = guilde.me
                if moi is None or moi.nick == pseudo:
                    continue
                try:
                    await moi.edit(nick=pseudo)
                    log.info("Pseudo du bot sur « %s » : %s", guilde.name, pseudo)
                except discord.Forbidden:
                    log.warning("Impossible de renommer le bot en « %s » sur « %s » : donnez à son rôle la "
                                "permission « Changer le pseudo ».", pseudo, guilde.name)
                except discord.HTTPException as err:
                    log.warning("Renommage du bot refusé par Discord : %s", err)

        async def on_resumed(self) -> None:
            log.info("Session reprise après coupure.")

        async def on_disconnect(self) -> None:
            log.warning("Déconnecté de la passerelle ; reconnexion automatique en cours.")

        async def on_error(self, evenement: str, *args, **kwargs) -> None:
            self.compteurs["erreurs"] += 1
            log.exception("Erreur non prévue dans %s", evenement)

        async def on_message(self, message: discord.Message) -> None:
            if message.author.bot or message.webhook_id or not message.guild:
                return
            if message.type not in (discord.MessageType.default, discord.MessageType.reply):
                log.debug("Lu dans #%s : message de type %s ignoré", message.channel, message.type)
                return
            self.compteurs["messages"] += 1
            self.recharger_si_modifie()
            if message.content.strip().lower() == str(self.config_quiz().get("commande", "!quiz")).lower():
                await self._commande_quiz(message)
                return
            conf_concours = self.config_concours()
            if (conf_concours.get("actif") and
                    message.content.strip().lower() == str(conf_concours.get("commande", "!classement")).lower()):
                await self._commande_classement(message)
                return
            demande = analyser_demande(message.content) if self.config_definition().get("actif", True) else None
            if demande and await self._commande_definition(message, *demande):
                return
            detail = bool(self.options.get("journal_detaille", True))

            def noter(decision: str) -> None:
                # une ligne par message lu : permet de voir pourquoi le bot n'a rien fait
                if detail:
                    log.info("Lu dans #%s (%s) : « %s » -> %s", message.channel, message.author.display_name,
                             message.content[:60].replace("\n", " "), decision)

            if not message.content:
                noter("texte vide : intention « Message Content » désactivée sur le portail développeur ?")
                return
            if not self.regles:
                noter("aucune règle chargée")
                return
            maintenant = time.monotonic()
            salon = message.channel.id
            delai_auteur = int(self.options.get("delai_auteur_secondes", 20))
            if delai_auteur and maintenant - self.auteurs.get(message.author.id, -1e9) < delai_auteur:
                noter(f"ignoré : même membre il y a moins de {delai_auteur} s")
                return

            maximum = int(self.options.get("reactions_max_par_message", 3))
            parent = getattr(message.channel, "parent_id", None)
            texte = normaliser(message.content)
            retenues = choisir_reactions(self.regles, salon, parent, texte, maintenant, maximum)
            if retenues and self.salons_bloques.get(salon, 0) > maintenant:
                retenues = []  # réactions refusées récemment dans ce salon : on n'insiste pas pendant 1 h
            jour = self.jour_local()
            reponse = choisir_reponse(self.regles, salon, parent, texte, maintenant, jour=jour)
            if not retenues and not reponse:
                touchees = [r.nom for r in self.regles if r.correspond(salon, parent, texte)]
                noter("aucun mot-clé" if not touchees else
                      "mot-clé trouvé (" + ", ".join(touchees) + ") mais délai, plafond du jour ou probabilité en cours")
                return
            # Réservation immédiate des délais, avant tout envoi : un second message arrivant
            # pendant les envois (événements traités en parallèle) voit déjà les délais en cours.
            self.auteurs[message.author.id] = maintenant
            if len(self.auteurs) > 5000:
                self.auteurs = {k: v for k, v in self.auteurs.items() if maintenant - v < 3600}
            for regle, _ in retenues:
                regle.marquer(salon, maintenant)
            if reponse:
                if self.salons_muets.get(salon, 0) > maintenant:
                    reponse = None
                elif not self.seau_reponses.prendre(maintenant):
                    log.info("Plafond de réponses par heure atteint ; « %s » sans réponse.", reponse[0].nom)
                    reponse = None
                else:
                    reponse[0].marquer_reponse(salon, maintenant, jour)
            plafonnees = [r.nom for r in self.regles if r.reponses and r.plafond_atteint(jour)
                          and r.correspond(salon, parent, texte)]
            noter("réactions : " + (", ".join(r.nom for r, _ in retenues) or "aucune")
                  + " ; réponse : " + (reponse[0].nom if reponse else "aucune")
                  + (" ; plafond du jour atteint : " + ", ".join(plafonnees) if plafonnees else ""))

            for regle, emojis in retenues:
                posees = []
                for emoji in emojis:
                    if emoji in self.emojis_invalides:
                        continue
                    if not self.seau.prendre(time.monotonic()):
                        log.info("Plafond de réactions par minute atteint ; « %s » différée.", regle.nom)
                        break
                    if self.simulation:
                        posees.append(emoji)
                        continue
                    if await self._reagir(message, emoji):
                        posees.append(emoji)
                    await asyncio.sleep(0.35)  # espace les appels sur la même route
                if posees:
                    self.compteurs["declenchements"] += 1
                    self.compteurs["reactions"] += len(posees)
                    log.info("« %s » déclenchée dans #%s (%s)", regle.nom, message.channel, " ".join(posees))
                    self.csv.ecrire(datetime.now(timezone.utc).isoformat(timespec="seconds"), regle.nom, salon,
                                    str(message.channel), message.author.id, message.id, " ".join(posees),
                                    int(self.simulation), "")

            if reponse:
                await self._traiter_reponse(message, *reponse)

        async def _traiter_reponse(self, message: discord.Message, regle: Regle, modele: str) -> None:
            salon = message.channel.id
            texte = remplir(modele, message.author.display_name, getattr(message.channel, "name", ""))
            if not self.simulation:
                await asyncio.sleep(float(self.options.get("pause_avant_reponse_secondes", 2)))
                if not await self._repondre(message, regle, texte):
                    return
            self.compteurs["reponses"] += 1
            log.info("« %s » : réponse %sdans #%s : %s", regle.nom, "(simulée) " if self.simulation else "",
                     message.channel, texte)
            self.csv.ecrire(datetime.now(timezone.utc).isoformat(timespec="seconds"), regle.nom, salon,
                            str(message.channel), message.author.id, message.id, "", int(self.simulation), texte)

        async def _repondre(self, message: discord.Message, regle: Regle, texte: str) -> bool:
            # 1er essai : réponse citée (exige aussi « Lire l'historique des messages ») ;
            # en cas de refus, 2e essai : simple message dans le salon.
            essais = ["citation", "simple"] if regle.repondre_au_message else ["simple"]
            for mode in essais:
                fichier = self._fichier_video(regle, message)
                try:
                    if mode == "citation":
                        await message.reply(texte, mention_author=False, **fichier)
                    else:
                        await message.channel.send(texte, **fichier)
                    return True
                except discord.HTTPException as err:
                    self.compteurs["erreurs"] += 1
                    log.warning("Réponse (%s) refusée dans #%s : HTTP %s, code %s, %s", mode, message.channel,
                                getattr(err, "status", "?"), getattr(err, "code", "?"), getattr(err, "text", err))
            # aucun envoi possible : on cesse d'écrire dans ce salon pendant une heure
            self.salons_muets[message.channel.id] = time.monotonic() + 3600
            log.warning("Impossible d'écrire dans #%s : donnez au bot « Envoyer des messages » (et « Lire "
                        "l'historique des messages ») dans ce salon. Salon ignoré 1 h pour les réponses.",
                        message.channel)
            return False

        def _fichier_video(self, regle: Regle, message: discord.Message) -> dict:
            """Paramètre « file » pour envoyer la vidéo de la règle, ou rien si elle est absente ou trop lourde."""
            if not regle.video:
                return {}
            try:
                taille = regle.video.stat().st_size
            except OSError:
                log.warning("Vidéo introuvable pour « %s » : %s (réponse envoyée sans vidéo).", regle.nom, regle.video)
                return {}
            if message.guild and not message.channel.permissions_for(message.guild.me).attach_files:
                log.warning("Pas de droit « Joindre des fichiers » dans #%s : réponse envoyée sans vidéo.", message.channel)
                return {}
            limite = message.guild.filesize_limit if message.guild else 10 * 1024 * 1024
            if taille > limite:
                log.warning("Vidéo %s trop lourde (%.1f Mo, limite du serveur %.0f Mo) : envoyée sans vidéo.",
                            regle.video.name, taille / 1e6, limite / 1048576)
                return {}
            return {"file": discord.File(regle.video, filename=regle.video.name)}

        # ---- définitions (« mage pomme ») ---------------------------------
        def config_definition(self) -> dict:
            conf = self.options.get("definition", {})
            return conf if isinstance(conf, dict) else {}

        async def close(self) -> None:
            if self._session_web is not None and not self._session_web.closed:
                await self._session_web.close()
            await super().close()

        async def _definir(self, mot: str):
            """Résultat de chercher_wiktionnaire, gardé 24 h en mémoire (le Wiktionnaire n'est interrogé qu'une fois)."""
            import aiohttp

            cle = mot.lower()
            maintenant = time.monotonic()
            en_cache = self._cache_definitions.get(cle)
            if en_cache and maintenant - en_cache[0] < 86400:
                return en_cache[1]
            if self._session_web is None or self._session_web.closed:
                self._session_web = aiohttp.ClientSession()
            conf = self.config_definition()
            resultat = await chercher_wiktionnaire(self._session_web, mot, api=str(conf.get("api") or API_WIKTIONNAIRE),
                                                   delai=float(conf.get("delai_secondes", 8)))
            if len(self._cache_definitions) > 500:
                self._cache_definitions.clear()
            self._cache_definitions[cle] = (maintenant, resultat)
            return resultat

        async def _commande_definition(self, message: discord.Message, mot: str, explicite: bool) -> bool:
            """Répond par la définition. Rend False si le message doit poursuivre vers les règles ordinaires
            (demande implicite sans résultat, par exemple « mage tu es là »)."""
            try:
                resultat = await self._definir(mot)
            except Exception as err:  # réseau coupé, délai dépassé, réponse imprévue
                log.warning("Définition de « %s » impossible : %r", mot, err)
                if not explicite:
                    return False
                texte = (f"📖 Mon grimoire est momentanément scellé : impossible de consulter le Wiktionnaire. "
                         f"Le Larousse reste ouvert : <{lien_larousse(mot)}>\n{SIGNATURE}")
            else:
                if resultat is None:
                    if not explicite:
                        log.info("Lu dans #%s : « mage %s » : pas un mot du Wiktionnaire, règles ordinaires.",
                                 message.channel, mot)
                        return False
                    texte = texte_inconnu(mot)
                else:
                    titre, sections = resultat
                    texte = texte_definition(mot, titre, sections, int(self.config_definition().get("max_sens", 3)))
            if self.simulation:
                log.info("Définition (simulée) dans #%s : %s", message.channel, texte[:200].replace("\n", " | "))
                return True
            try:
                await message.reply(texte, mention_author=False)
            except discord.HTTPException:
                try:
                    await message.channel.send(texte)
                except discord.HTTPException as err:
                    log.warning("Définition de « %s » non publiée dans #%s : %s", mot, message.channel, err)
                    return True
            self.compteurs["reponses"] += 1
            log.info("Définition de « %s » donnée dans #%s (%s).", mot, message.channel,
                     "trouvée" if resultat_ok(texte) else "introuvable")
            self.csv.ecrire(datetime.now(timezone.utc).isoformat(timespec="seconds"), "Définition", message.channel.id,
                            str(message.channel), message.author.id, message.id, "", int(self.simulation), mot)
            return True

        # ---- quiz ---------------------------------------------------------
        def config_quiz(self) -> dict:
            conf = self.options.get("quiz", {})
            return conf if isinstance(conf, dict) else {}

        def jour_local(self) -> str:
            """Date du jour (AAAA-MM-JJ) dans le fuseau du quiz (« Europe/Paris ») : sert aux plafonds quotidiens."""
            return heure_locale_quiz(self.config_quiz()).date().isoformat()

        def salons_du_quiz(self) -> list[dict]:
            return salons_quiz(self.config_quiz())

        def _salon_ancien(self) -> int | None:
            """Salon auquel rattacher le « dernier jour » d'un fichier d'état de la version 4.0."""
            conf = self.config_quiz()
            if conf.get("salon_id"):
                try:
                    return int(conf["salon_id"])
                except (TypeError, ValueError):
                    return None
            return next((e["salon_id"] for e in self.salons_du_quiz() if e["rubrique"] == RUBRIQUE_DEFAUT), None)

        def _lire_etat(self) -> dict:
            return lire_etat_quiz(FICHIER_ETAT_QUIZ, self._salon_ancien())

        def _verifier_quiz(self) -> None:
            conf = self.config_quiz()
            if not conf.get("actif"):
                log.info("Quiz quotidien désactivé (options.quiz.actif).")
                return
            try:
                questions = charger_quiz(FICHIER_QUIZ)
            except (OSError, ValueError, json.JSONDecodeError) as err:
                log.error("Quiz : quiz.json illisible (%s).", err)
                return
            salons = self.salons_du_quiz()
            if not salons:
                log.error("Quiz : aucun salon valide dans options.quiz.salons.")
                return
            log.info("Quiz : %d salon(s), heures du fuseau « %s » (il y est %s).", len(salons),
                     conf.get("fuseau", "Europe/Paris") or "de la machine", heure_locale_quiz(conf).strftime("%H:%M"))
            for e in salons:
                nb = len([q for q in questions if q["rubrique"] == e["rubrique"]])
                salon = self.get_channel(e["salon_id"])
                if salon is None:
                    log.error("  Quiz « %s » : salon %s introuvable ou invisible pour le bot.", e["nom"], e["salon_id"])
                    continue
                droits = salon.permissions_for(salon.guild.me)
                manquants = [nom for nom, ok in (("Voir le salon", droits.view_channel),
                                                 ("Envoyer des messages", droits.send_messages),
                                                 ("Créer des sondages", droits.send_polls),
                                                 ("Lire l'historique des messages", droits.read_message_history)) if not ok]
                log.info("  #%s : %s à %02d:%02d, rubrique « %s » (%d questions), durée %d h.%s%s",
                         salon.name, texte_jours(e["jours"]), e["heure"][0], e["heure"][1], e["rubrique"], nb, e["duree_heures"],
                         " AUCUNE QUESTION DANS CETTE RUBRIQUE." if not nb else "",
                         (" PERMISSIONS MANQUANTES : " + ", ".join(manquants)) if manquants else "")

        async def _commande_quiz(self, message: discord.Message) -> None:
            droits = message.channel.permissions_for(message.author)
            if not (droits.manage_messages or droits.administrator):
                log.info("Commande quiz refusée à %s (permission « Gérer les messages » requise).",
                         message.author.display_name)
                return
            entree = next((e for e in self.salons_du_quiz() if e["salon_id"] == message.channel.id), None)
            rubrique = entree["rubrique"] if entree else RUBRIQUE_DEFAUT
            duree = entree["duree_heures"] if entree else max(1, min(768, int(self.config_quiz().get("duree_heures", 22))))
            log.info("Quiz lancé à la main par %s dans #%s (rubrique « %s »).", message.author.display_name,
                     message.channel, rubrique)
            async with self._verrou_quiz:
                await self._publier_quiz(message.channel, rubrique, duree)

        async def _publier_quiz(self, salon, rubrique: str, duree: int, jour: str | None = None) -> bool:
            """Publie un sondage de la rubrique dans le salon. `jour` (AAAA-MM-JJ) : quiz quotidien de ce jour ;
            None : quiz lancé à la main. À appeler verrou du quiz tenu."""
            try:
                questions = [q for q in charger_quiz(FICHIER_QUIZ) if q["rubrique"] == rubrique]
            except (OSError, json.JSONDecodeError) as err:
                log.error("quiz.json illisible : %s", err)
                return False
            if not questions:
                log.error("Aucune question de quiz valide dans la rubrique « %s ».", rubrique)
                return False
            etat = self._lire_etat()
            er = etat_rubrique(etat, rubrique)
            ids = {q["id"] for q in questions}
            deja = [i for i in er["utilisees"] if i in ids]  # questions retirées du fichier : oubliées
            if ids <= set(deja):
                deja = []  # toutes posées : nouveau cycle
            question = choisir_question(questions, deja, er["dernier_theme"])
            choix, position = melanger_choix(question)
            sondage = discord.Poll(question=question["question"], duration=timedelta(hours=duree))
            for c in choix:
                sondage.add_answer(text=c)
            entete = f"🔮 **Le quiz du mage** · {question.get('theme', 'Quiz')}"
            if self.simulation:
                log.info("Quiz (simulé) dans #%s : %s %s", salon, question["question"], choix)
                return True
            try:
                envoye = await salon.send(entete, poll=sondage)
            except discord.HTTPException as err:
                log.error("Publication du quiz refusée dans #%s : %s (permissions « Créer des sondages » "
                          "et « Envoyer des messages » ?)", salon, err)
                return False
            etat = self._lire_etat()  # relu après l'envoi, par prudence
            er = etat_rubrique(etat, rubrique)
            er["utilisees"] = deja + [question["id"]]
            er["dernier_theme"] = question.get("theme")
            if jour:
                etat["jours"][str(salon.id)] = jour
            etat["en_cours"].append({"message_id": envoye.id, "salon_id": salon.id, "question_id": question["id"],
                                     "position_bonne": position,
                                     "fin": (datetime.now(timezone.utc) + timedelta(hours=duree, minutes=1)).isoformat()})
            ecrire_etat_quiz(FICHIER_ETAT_QUIZ, etat)
            log.info("Quiz publié dans #%s (%s) : %s", salon, question["id"], question["question"][:80])
            return True

        async def _reveler(self, entree: dict, questions: list[dict]) -> None:
            question = next((q for q in questions if q["id"] == entree["question_id"]), None)
            salon = self.get_channel(int(entree["salon_id"]))
            if question is None or salon is None:
                log.warning("Révélation impossible (question %s ou salon disparu).", entree.get("question_id"))
                return
            votes, message = None, None
            try:
                message = await salon.fetch_message(int(entree["message_id"]))
                if message.poll:
                    votes = [r.vote_count for r in message.poll.answers]
            except discord.NotFound:
                log.info("Sondage %s supprimé : réponse publiée sans résultats.", entree["message_id"])
            except discord.HTTPException as err:
                log.warning("Résultats du sondage illisibles : %s", err)
            texte = texte_revelation(question, votes, int(entree["position_bonne"]))
            try:
                if message is not None:
                    await message.reply(texte, mention_author=False)
                else:
                    await salon.send(texte)
                log.info("Réponse du quiz %s publiée dans #%s.", question["id"], salon)
            except discord.HTTPException as err:
                log.error("Réponse du quiz non publiée dans #%s : %s", salon, err)

        async def _tour_quiz(self, maintenant_local: datetime | None = None) -> None:
            async with self._verrou_quiz:
                await self._tour_quiz_verrouille(maintenant_local)

        async def _tour_quiz_verrouille(self, maintenant_local: datetime | None) -> None:
            """Un passage : révèle les sondages échus, publie le quiz du jour de chaque salon dont l'heure est venue."""
            conf = self.config_quiz()
            etat = self._lire_etat()
            maintenant = datetime.now(timezone.utc)
            echus = [e for e in etat["en_cours"] if datetime.fromisoformat(e["fin"]) <= maintenant]
            if echus:
                try:
                    questions = charger_quiz(FICHIER_QUIZ)
                except (OSError, json.JSONDecodeError):
                    questions = []
                # retrait d'abord, révélation ensuite : une erreur imprévue fait perdre une révélation,
                # mais ne peut jamais la faire publier deux fois
                ids = {e["message_id"] for e in echus}
                etat["en_cours"] = [e for e in etat["en_cours"] if e["message_id"] not in ids]
                ecrire_etat_quiz(FICHIER_ETAT_QUIZ, etat)
                for e in echus:
                    await self._reveler(e, questions)
            if not conf.get("actif"):
                return
            maintenant_local = maintenant_local or heure_locale_quiz(conf)
            jour = maintenant_local.date().isoformat()
            for e in self.salons_du_quiz():
                etat = self._lire_etat()  # relu à chaque salon : la publication précédente l'a enrichi
                if not quiz_a_publier(maintenant_local, e["heure"], etat["jours"].get(str(e["salon_id"])),
                                      jours=e["jours"]):
                    continue
                salon = self.get_channel(e["salon_id"])
                publie = False
                if salon is None:
                    log.error("Quiz « %s » : salon %s introuvable.", e["nom"], e["salon_id"])
                else:
                    publie = await self._publier_quiz(salon, e["rubrique"], e["duree_heures"], jour=jour)
                if not publie or self.simulation:
                    # échec ou simulation : on marque quand même la journée, pour ne pas réessayer toutes les 30 s
                    etat = self._lire_etat()
                    etat["jours"][str(e["salon_id"])] = jour
                    ecrire_etat_quiz(FICHIER_ETAT_QUIZ, etat)

        async def _reconstituer_etat_quiz(self, jours_examines: int = 120) -> None:
            """quiz_etat.json absent (par exemple après un nouvel envoi du bot sur le serveur) : l'état est
            reconstitué à partir des sondages du mage encore présents dans les salons du quiz — questions déjà
            posées, dernier thème, dernier jour de publication, sondages encore ouverts (révélés à leur clôture)."""
            questions = charger_quiz(FICHIER_QUIZ)
            conf = self.config_quiz()
            etat = {"rubriques": {}, "jours": {}, "en_cours": []}
            maintenant = datetime.now(timezone.utc)
            depuis = maintenant - timedelta(days=jours_examines)
            for e in self.salons_du_quiz():
                salon = self.get_channel(e["salon_id"])
                if salon is None:
                    continue
                async for m in salon.history(limit=None, after=depuis, oldest_first=True):
                    if m.author.id != self.user.id or m.poll is None:
                        continue
                    trouve = retrouver_question(m.poll.question, [a.text for a in m.poll.answers], questions)
                    if trouve is None:
                        continue
                    q, position = trouve
                    er = etat_rubrique(etat, q["rubrique"])
                    if q["id"] in er["utilisees"]:
                        er["utilisees"].remove(q["id"])
                    er["utilisees"].append(q["id"])
                    er["dernier_theme"] = q.get("theme")
                    publie_le = heure_locale_quiz(conf, m.created_at)
                    if (publie_le.hour, publie_le.minute) >= e["heure"]:  # un « !quiz » du matin ne compte pas
                        etat["jours"][str(salon.id)] = publie_le.date().isoformat()
                    fin = m.poll.expires_at
                    if not m.poll.is_finalized() and fin and fin > maintenant:
                        etat["en_cours"].append({"message_id": m.id, "salon_id": salon.id, "question_id": q["id"],
                                                 "position_bonne": position,
                                                 "fin": (fin + timedelta(minutes=1)).isoformat()})
            ecrire_etat_quiz(FICHIER_ETAT_QUIZ, etat)
            log.info("Quiz : quiz_etat.json absent, reconstitué d'après les salons : %d question(s) déjà posée(s), "
                     "%d sondage(s) en cours.", sum(len(r["utilisees"]) for r in etat["rubriques"].values()),
                     len(etat["en_cours"]))

        async def _boucle_quiz(self) -> None:
            await self.wait_until_ready()
            if self.config_quiz().get("actif") and not FICHIER_ETAT_QUIZ.exists():
                async with self._verrou_quiz:
                    try:
                        await self._reconstituer_etat_quiz()
                    except Exception:  # jamais bloquant : à défaut, le quiz repart d'un état vide comme avant
                        log.exception("Quiz : reconstitution de l'état impossible (le quiz repart de zéro)")
            while not self.is_closed():
                try:
                    await self._tour_quiz()
                except Exception:  # le quiz ne doit jamais arrêter le bot
                    log.exception("Erreur dans le quiz (le bot continue)")
                await asyncio.sleep(30)

        # ---- concours (« !classement ») ------------------------------------
        def config_concours(self) -> dict:
            conf = self.options.get("concours", {})
            return conf if isinstance(conf, dict) else {}

        async def compter_concours(self) -> tuple[dict, int, int]:
            """Parcourt les sondages du mage publiés pendant le concours dans les salons du quiz.
            Rend ({membre_id: [nom, points]}, sondages clos comptés, sondages encore ouverts).
            Un point par bonne réponse, d'après la liste des votants que Discord tient pour chaque réponse."""
            conf = self.config_concours()
            debut, fin = bornes_concours(conf, self.config_quiz())
            questions = charger_quiz(FICHIER_QUIZ)
            maintenant = datetime.now(timezone.utc)
            scores: dict[int, list] = {}
            clos = ouverts = 0
            for e in self.salons_du_quiz():
                salon = self.get_channel(e["salon_id"])
                if salon is None:
                    continue
                try:
                    async for m in salon.history(limit=None, after=debut, before=fin, oldest_first=True):
                        if m.author.id != self.user.id or m.poll is None:
                            continue
                        sondage = m.poll
                        if not (sondage.is_finalized() or (sondage.expires_at and sondage.expires_at <= maintenant)):
                            ouverts += 1
                            continue
                        position = bonne_reponse_sondage(sondage.question, [a.text for a in sondage.answers], questions)
                        if position is None:
                            log.info("Concours : sondage %s sans question reconnue dans quiz.json, ignoré.", m.id)
                            continue
                        clos += 1
                        async for votant in sondage.answers[position].voters():
                            if votant.bot:
                                continue
                            ligne = scores.setdefault(votant.id, [votant.display_name, 0])
                            ligne[0] = votant.display_name
                            ligne[1] += 1
                except discord.HTTPException as err:
                    log.warning("Concours : lecture impossible dans #%s (%s) ; salon non compté.", salon, err)
            return scores, clos, ouverts

        async def _commande_classement(self, message: discord.Message) -> None:
            droits = message.channel.permissions_for(message.author)
            if not (droits.manage_messages or droits.administrator):
                log.info("Commande classement refusée à %s (permission « Gérer les messages » requise).",
                         message.author.display_name)
                return
            try:
                scores, clos, ouverts = await self.compter_concours()
            except (OSError, ValueError, KeyError, TypeError) as err:  # JSONDecodeError est une ValueError
                log.error("Classement impossible (options.concours : debut et fin au format AAAA-MM-JJ ?) : %r", err)
                return
            conf = self.config_concours()
            texte = texte_classement(scores, clos, ouverts, int(conf.get("places", 10)))
            log.info("Classement demandé par %s dans #%s : %d participant(s), %d sondage(s) clos.",
                     message.author.display_name, message.channel, len(scores), clos)
            if self.simulation:
                log.info("Classement (simulé) : %s", texte.replace("\n", " | "))
                return
            try:
                await message.channel.send(texte)
            except discord.HTTPException as err:
                log.warning("Classement non publié dans #%s : %s", message.channel, err)

        async def _reagir(self, message: discord.Message, emoji: str) -> bool:
            try:
                await message.add_reaction(emoji)
                return True
            except discord.Forbidden:
                # Pas le droit dans ce salon : quarantaine d'une heure pour éviter les requêtes invalides
                self.salons_bloques[message.channel.id] = time.monotonic() + 3600
                log.warning("Permission refusée dans #%s : salon ignoré pendant 1 h.", message.channel)
            except discord.NotFound:
                pass  # message supprimé entre-temps
            except discord.HTTPException as err:
                self.compteurs["erreurs"] += 1
                if err.code == 10014:  # Unknown Emoji
                    self.emojis_invalides.add(emoji)
                    log.error("Émoji inconnu %r : corrigez mots_cles.json (ignoré d'ici là).", emoji)
                else:
                    log.warning("Réaction %r impossible (%s) dans #%s", emoji, err, message.channel)
            return False

        async def _bilan_periodique(self) -> None:
            await self.wait_until_ready()
            while not self.is_closed():
                await asyncio.sleep(3600)
                log.info("Bilan horaire : %(messages)d messages lus, %(declenchements)d déclenchements, "
                         "%(reactions)d réactions, %(reponses)d réponses, %(erreurs)d erreurs.", self.compteurs)

    return Magicien()


# --------------------------------------------------------------------------
# Lancement
# --------------------------------------------------------------------------

def verifier(textes: list[str]) -> int:
    """Contrôle hors ligne de mots_cles.json, et test sur des phrases d'exemple."""
    regles, options = charger_regles(FICHIER_REGLES)
    print(f"{len(regles)} règle(s) active(s) ; options : {options}")
    for t in textes:
        res = choisir_reactions(regles, 0, None, normaliser(t), time.monotonic(),
                                int(options.get("reactions_max_par_message", 3)), tirage=lambda: 0.0)
        print(f"« {t} » → " + (", ".join(f"{r.nom} {''.join(e)}" for r, e in res) or "aucune réaction"))
        rep = choisir_reponse(regles, 0, None, normaliser(t), time.monotonic(), tirage=lambda: 0.0,
                              choix=lambda l: l[0])
        if rep:
            autres = len(rep[0].reponses) - 1
            print(f"   réponse ({rep[0].nom}) : {remplir(rep[1], 'Membre', 'salon')}"
                  + (f"  [+{autres} variante(s) tirée(s) au hasard]" if autres else ""))
    return 0


async def definir_en_ligne(texte: str) -> int:
    """Essai réel, hors Discord : python bot.py --definir pomme  (interroge le vrai Wiktionnaire)."""
    import aiohttp

    demande = analyser_demande(texte if texte.lower().startswith(("mage", "le mage")) else "mage " + texte)
    if not demande:
        print(f"« {texte} » n'est pas une demande de définition reconnue.")
        return 1
    async with aiohttp.ClientSession() as session:
        try:
            resultat = await chercher_wiktionnaire(session, demande[0])
        except Exception as err:
            print(f"Wiktionnaire injoignable : {err!r}")
            return 2
    print(texte_inconnu(demande[0]) if resultat is None else texte_definition(demande[0], *resultat))
    return 0 if resultat else 3


def arret_configuration(message: str) -> None:
    """Erreur de configuration : journalisée, puis code 1 (le script de lancement ne relance pas)."""
    log.error("Arrêt du bot : %s", message)
    raise SystemExit(1)


def empecher_veille() -> None:
    """Windows : demande au système de ne pas se mettre en veille tant que ce processus tourne.
    (SetThreadExecutionState, ES_CONTINUOUS | ES_SYSTEM_REQUIRED ; l'écran peut s'éteindre.)
    Sans effet sur une mise en veille manuelle ni sur la fermeture du capot d'un portable."""
    if sys.platform != "win32" or os.getenv("ANTI_VEILLE", "1").strip() == "0":
        return
    try:
        import ctypes
        if ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001):
            log.info("Mise en veille automatique de l'ordinateur bloquée tant que le bot tourne.")
        else:
            log.warning("Impossible de bloquer la mise en veille : réglez-la sur « Jamais » dans Windows.")
    except Exception as err:  # ne doit jamais empêcher le bot de démarrer
        log.warning("Blocage de la mise en veille indisponible : %s", err)


def main() -> None:
    if len(sys.argv) > 2 and sys.argv[1] == "--definir":
        logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
        raise SystemExit(asyncio.run(definir_en_ligne(" ".join(sys.argv[2:]))))
    if len(sys.argv) > 1 and sys.argv[1] == "--verifier":
        logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
        raise SystemExit(verifier(sys.argv[2:]))

    from dotenv import load_dotenv

    load_dotenv(DOSSIER / ".env")
    configurer_journaux(os.getenv("NIVEAU_JOURNAL", "INFO"))
    log.info("Le magicien fougueux, version %s (%s)", VERSION, Path(__file__).resolve())
    jeton = (os.getenv("DISCORD_TOKEN") or "").strip()
    if not jeton:
        arret_configuration("Jeton absent : copiez .env.exemple en .env et renseignez DISCORD_TOKEN.")
    if jeton.lower().startswith("bot "):
        jeton = jeton[4:]  # discord.py ajoute lui-même le préfixe
    simulation = os.getenv("SIMULATION", "0").strip().lower() in ("1", "oui", "true", "vrai")

    import aiohttp  # installé avec discord.py
    import discord

    empecher_veille()
    try:
        creer_client(simulation).run(jeton, log_handler=None)
        log.warning("Arrêt du bot : connexion fermée (Ctrl+C ou fermeture demandée).")
    except discord.LoginFailure:
        arret_configuration("Jeton refusé par Discord : régénérez-le (onglet Bot > Reset Token) et recopiez-le dans .env.")
    except discord.PrivilegedIntentsRequired:
        arret_configuration("Activez « Message Content Intent » dans le portail développeur (onglet Bot).")
    except KeyboardInterrupt:
        log.warning("Arrêt du bot : Ctrl+C.")
        raise SystemExit(0)
    except (OSError, aiohttp.ClientError) as err:
        log.error("Connexion à Discord impossible (Internet coupé ?) : %s. Nouvel essai dans 15 s.", err)
        raise SystemExit(2)
    except Exception:
        log.exception("Arrêt inattendu du bot ; cause ci-dessous")
        raise SystemExit(2)  # code 2 : le script de lancement relance le bot


if __name__ == "__main__":
    main()
