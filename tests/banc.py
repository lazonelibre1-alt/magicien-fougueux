"""Banc d'essai : vrais objets discord.py 2.6.4 ; seule la couche HTTP est remplacée."""
import asyncio, sys, logging, shutil, tempfile, inspect, time
from pathlib import Path
SRC = Path(sys.argv[1])
tmp = Path(tempfile.mkdtemp()); shutil.copytree(SRC, tmp / "b", ignore=shutil.ignore_patterns("journaux", ".venv"))
sys.path.insert(0, str(tmp / "b"))
import bot, discord
from discord.permissions import Permissions

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
LOGS = []
class Capt(logging.Handler):
    def emit(self, r): LOGS.append(r.getMessage())
logging.getLogger().addHandler(Capt())
bot.DOSSIER_JOURNAUX.mkdir(exist_ok=True)

ECHECS = []
def verifie(cond, libelle):
    print(("  OK   " if cond else "  ÉCHEC ") + libelle)
    if not cond: ECHECS.append(libelle)

GUILD, BOT_ID, DAVID, AUTRE = 771360301815693352, 1558403564383117412, 1001, 1002
SALON_OK, SALON_MUET, SALON_INTERDIT, SALON_EXCLU = 2001, 2002, 2003, 771366603711053866
SALON_GENERAL, MODO = 771374881123467294, 1003
SALON_ECO, SALON_ARTS, SALON_SOC, SALON_SCI = 861563896980307978, 945667010791104562, 1434970155984883752, 1467556046603157816
THEMATIQUES = {SALON_ECO: "économie", SALON_ARTS: "arts_culture_jeux", SALON_SOC: "société_humanités_histoire", SALON_SCI: "santé-sciences"}
NEXT = [5000]
def sid(): NEXT[0] += 1; return NEXT[0]

class Reponse:  # objet réponse HTTP minimal pour construire les exceptions discord
    def __init__(self, status): self.status, self.reason = status, "x"

class FauxHTTP:
    """Remplace les méthodes HTTP utilisées ; vérifie les signatures réelles de discord.py."""
    def __init__(self, vrai):
        self.vrai = vrai; self.envois = []; self.reactions = []
        self.refus_envoi = {}   # salon -> liste de (status, code) à lever successivement
        self.refus_reaction = {}
        self.pseudos = []; self.refus_pseudo = False
        self.sondages = {}; self.votes = {}; self.refus_sondage = False
        self.latence = 0  # secondes : simule un Discord lent, pour tester les accès concurrents
        self.historique = {}; self.votants = {}; self.lectures_historique = 0; self.pages_votants = 0
    async def change_my_nickname(self, guild_id, nickname, *, reason=None):
        inspect.signature(self.vrai.change_my_nickname).bind(guild_id, nickname, reason=reason)
        if self.refus_pseudo:
            raise discord.Forbidden(Reponse(403), {"code": 50013, "message": "Missing Permissions"})
        self.pseudos.append(nickname); return {"nick": nickname}
    async def send_message(self, channel_id, *, params):
        inspect.signature(self.vrai.send_message).bind(channel_id, params=params)
        if self.latence:
            await asyncio.sleep(self.latence)
        payload = params.payload or {}
        if params.multipart:  # envoi avec fichier : la charge utile est dans payload_json
            import json as _j
            payload = _j.loads(next(p["value"] for p in params.multipart if p["name"] == "payload_json"))
        payload = dict(payload); payload["_fichiers"] = [f.filename for f in (params.files or [])]
        if self.refus_sondage and "poll" in payload:
            raise discord.Forbidden(Reponse(403), {"code": 50013, "message": "Missing Permissions"})
        refus = self.refus_envoi.get(int(channel_id), [])
        if refus:
            status, code, avec_ref = refus[0]
            if avec_ref is None or avec_ref == ("message_reference" in payload):
                refus.pop(0)
                exc = discord.Forbidden if status == 403 else discord.HTTPException
                raise exc(Reponse(status), {"code": code, "message": f"refus {code}"})
        self.envois.append((int(channel_id), payload))
        rep_ = msg_payload(int(channel_id), BOT_ID, payload.get("content", ""), bot_=True)
        if "poll" in payload:
            self.sondages[int(rep_["id"])] = (int(channel_id), payload["poll"])
        return rep_
    async def get_message(self, channel_id, message_id):
        inspect.signature(self.vrai.get_message).bind(channel_id, message_id)
        if int(message_id) not in self.sondages:
            raise discord.NotFound(Reponse(404), {"code": 10008, "message": "Unknown Message"})
        cid, poll = self.sondages[int(message_id)]
        d = msg_payload(cid, BOT_ID, "", bot_=True); d["id"] = str(message_id)
        d["poll"] = {"question": poll["question"], "expiry": "2026-11-30T13:00:00+00:00", "allow_multiselect": False, "layout_type": 1,
                     "answers": [{"answer_id": i + 1, "poll_media": a["poll_media"]} for i, a in enumerate(poll["answers"])],
                     "results": {"is_finalized": True, "answer_counts": [{"id": i + 1, "count": n, "me_voted": False}
                                                                          for i, n in enumerate(self.votes.get(int(message_id), []))]}}
        return d
    async def logs_from(self, channel_id, limit, before=None, after=None, around=None):
        inspect.signature(self.vrai.logs_from).bind(channel_id, limit, before=before, after=after, around=around)
        tous = sorted(self.historique.get(int(channel_id), []), key=lambda d: int(d["id"]))
        if after is not None:
            tous = [d for d in tous if int(d["id"]) > int(after)][:limit]   # comme Discord : les plus anciens après « after »
        if before is not None:
            tous = [d for d in tous if int(d["id"]) < int(before)][-limit:]
        self.lectures_historique += 1
        return list(reversed(tous))  # Discord rend du plus récent au plus ancien
    async def get_poll_answer_voters(self, channel_id, message_id, answer_id, after=None, limit=None):
        inspect.signature(self.vrai.get_poll_answer_voters).bind(channel_id, message_id, answer_id, after=after, limit=limit)
        assert limit is None or 1 <= limit <= 100, limit
        tous = sorted(self.votants.get((int(message_id), int(answer_id)), []), key=lambda u: int(u["id"]))
        if after is not None:
            tous = [u for u in tous if int(u["id"]) > int(after)]
        self.pages_votants += 1
        return {"users": tous[: (limit or 25)]}
    async def add_reaction(self, channel_id, message_id, emoji):
        inspect.signature(self.vrai.add_reaction).bind(channel_id, message_id, emoji)
        code = self.refus_reaction.get(int(channel_id))
        if code:
            exc = discord.Forbidden if code == 50013 else discord.HTTPException
            raise exc(Reponse(403 if code == 50013 else 400), {"code": code, "message": "refus"})
        self.reactions.append((int(channel_id), int(message_id), emoji))

def user(uid, nom, bot_=False): return {"id": str(uid), "username": nom, "global_name": nom, "discriminator": "0", "avatar": None, "bot": bot_}
def msg_payload(cid, auteur, contenu, bot_=False, type_=0, webhook=None):
    d = {"id": str(sid()), "channel_id": str(cid), "guild_id": str(GUILD), "author": user(auteur, "David LZL" if auteur == DAVID else ("CM Bot" if bot_ else "Autre"), bot_),
         "content": contenu, "timestamp": "2026-11-28T22:00:00+00:00", "edited_timestamp": None, "tts": False,
         "mention_everyone": False, "mentions": [], "mention_roles": [], "attachments": [], "embeds": [], "pinned": False, "type": type_,
         "member": {"roles": [], "joined_at": "2020-01-01T00:00:00+00:00", "deaf": False, "mute": False, "nick": None, "flags": 0}}
    if webhook: d["webhook_id"] = str(webhook)
    return d

def construire(simulation=False, plafonds=False):
    client = bot.creer_client(simulation)
    st = client._connection
    st.user = discord.ClientUser(state=st, data=user(BOT_ID, "CM Bot", True))
    tout = Permissions(view_channel=True, send_messages=True, read_message_history=True, add_reactions=True,
                       send_polls=True, attach_files=True, change_nickname=True).value
    voir_seul = Permissions(view_channel=True, add_reactions=True).value
    def salon(cid, nom, refus=0):
        ow = [] if not refus else [{"id": str(GUILD), "type": 0, "allow": "0", "deny": str(refus)}]
        return {"id": str(cid), "type": 0, "name": nom, "position": 0, "permission_overwrites": ow, "guild_id": str(GUILD)}
    data = {"id": str(GUILD), "name": "La Zone Libre", "icon": None, "owner_id": str(MODO), "features": [], "member_count": 3,
            "roles": [{"id": str(GUILD), "name": "@everyone", "permissions": str(tout), "position": 0, "color": 0, "hoist": False, "managed": False, "mentionable": False}],
            "channels": [salon(SALON_OK, "général"), salon(SALON_MUET, "actualité", Permissions(send_messages=True).value),
                         salon(SALON_INTERDIT, "admin", Permissions(view_channel=True).value), salon(SALON_EXCLU, "arrivées"), salon(SALON_GENERAL, "général-quiz")]
                        + [salon(k, v) for k, v in THEMATIQUES.items()],
            "members": [{"user": user(BOT_ID, "CM Bot", True), "roles": [], "joined_at": "2020-01-01T00:00:00+00:00", "deaf": False, "mute": False, "flags": 0}],
            "emojis": [], "stickers": [], "threads": [], "voice_states": [], "presences": []}
    st._add_guild_from_data(data)
    faux = FauxHTTP(client.http)
    client.http.send_message = faux.send_message
    client.http.add_reaction = faux.add_reaction
    client.http.change_my_nickname = faux.change_my_nickname
    client.http.get_message = faux.get_message
    client.http.logs_from = faux.logs_from
    client.http.get_poll_answer_voters = faux.get_poll_answer_voters
    client.recharger_si_modifie(force=True)
    client.options["pause_avant_reponse_secondes"] = 0
    if not plafonds:  # réglage d'avant la 4.3 : ni plafond, ni délai de réponse, quiz chaque jour
        for r in client.regles: r.delai_reponse = 0; r.max_par_jour = 0
        client.options["quiz"] = dict(client.options["quiz"], jours=None)
    return client, st, faux

async def ecrire(client, st, cid, texte, auteur=DAVID, **kw):
    ch = st._get_guild(GUILD).get_channel(cid)
    m = discord.Message(state=st, channel=ch, data=msg_payload(cid, auteur, texte, **kw))
    LOGS.clear()
    await client.on_message(m)
    return m

async def main():
    print("== 1. Démarrage : bilan des permissions (on_ready)")
    c, st, f = construire()
    LOGS.clear(); await c.on_ready()
    verifie(any("voit 8 salon(s) sur 9" in l for l in LOGS), "le bot voit 8 salons sur 9 (admin masqué)")
    verifie(any("Sans droit d'écrire" in l and "#actualité" in l for l in LOGS), "salon sans droit d'écrire signalé (#actualité)")
    verifie(len(c.regles) == 66, f"66 règles chargées ({len(c.regles)})")

    print("== 2. Gros mot : réactions + réponse citée sans notification")
    m = await ecrire(c, st, SALON_OK, "Quelle pute")
    verifie([e for _, _, e in f.reactions] == ["🧙", "🔥"], f"réactions 🧙🔥 posées ({[e for *_, e in f.reactions]})")
    cid, p = f.envois[-1]; print("   charge utile :", {k: v for k, v in p.items() if k != "content"})
    verifie(int(p.get("message_reference", {}).get("message_id", 0)) == m.id, "réponse citant le message")
    verifie(p.get("allowed_mentions", {}).get("replied_user") is False, "l'auteur n'est pas notifié")
    verifie("Belzébuth" in p["content"] and "Le mage de la Zone Libre a parlé." in p["content"], "texte de magie noire")
    verifie("{auteur}" not in p["content"] and "{salon}" not in p["content"], "variables remplacées")

    print("== 3. Aucune limitation d'apparition (réglage demandé)")
    n = len(f.envois); r = len(f.reactions); await ecrire(c, st, SALON_OK, "connard")
    verifie(len(f.envois) == n + 1 and len(f.reactions) == r + 2, "même membre, même règle, aussitôt après : réponse et réactions")
    n = len(f.envois)
    for _ in range(5): await ecrire(c, st, SALON_OK, "Napoléon")
    verifie(len(f.envois) == n + 5, "5 « Napoléon » d'affilée : 5 anecdotes")
    print("== 3 bis. Les limites restent disponibles si on les remet dans le fichier")
    cL, stL, fL = construire(); cL.options["delai_auteur_secondes"] = 5
    for x in cL.regles: x.delai_reponse = 600
    await ecrire(cL, stL, SALON_OK, "connard"); await ecrire(cL, stL, SALON_OK, "connard")
    verifie(len(fL.envois) == 1 and any("moins de 5 s" in l for l in LOGS), "délai par membre actif quand il est réglé")
    cL.auteurs.clear(); await ecrire(cL, stL, SALON_OK, "connard")
    verifie(len(fL.envois) == 1, "délai de réponse actif quand il est réglé")

    print("== 4. Personnages, accents, apostrophes, faux positifs")
    for texte, attendu in [("Napoléon", "Napoléon"), ("NAPOLEON", None), ("jeanne d’arc", "Jeanne d'Arc"),
                           ("Louis Pasteur", "Louis Pasteur"), ("Hegel", "Hegel"), ("Bertrand Russell", "Bertrand Russell")]:
        c.auteurs.clear(); n = len(f.envois)
        await ecrire(c, st, SALON_OK, texte, auteur=AUTRE)
        attendu = attendu or "Napoléon"
        verifie(len(f.envois) == n + 1 and f.envois[-1][1]["content"].startswith(f"J'ai très bien connu {attendu}."), f"« {texte} » → anecdote {attendu}")
    for texte in ["le pasteur du village", "dix newtons", "une connexion", "la dispute", "cesar salade"]:
        c.auteurs.clear(); n = len(f.envois); r = len(f.reactions)
        await ecrire(c, st, SALON_OK, texte, auteur=AUTRE)
        verifie(len(f.envois) == n and len(f.reactions) == r, f"« {texte} » → rien (pas de faux positif)")

    print("== 5. Autres règles")
    c.auteurs.clear(); n = len(f.envois); r = len(f.reactions)
    await ecrire(c, st, SALON_OK, "c'est un homme de paille", auteur=AUTRE)
    verifie(len(f.envois) == n and [e for *_, e in f.reactions[r:]] == ["🧐"], "« homme de paille » → 🧐 seulement (le logicien répond)")
    for texte, regle in [("souveraineté", "souveraineté"), ("source ?", "sources"),
                         ("tu as raison", "courtoisie"), ("grand mage", "On interpelle"), ("je suis nouvelle ici", "Nouvel apprenti")]:
        c.auteurs.clear(); [setattr(x, "probabilite_reponse", 1.0) for x in c.regles]
        await ecrire(c, st, SALON_OK, texte, auteur=AUTRE)
        verifie(any("Lu dans" in l and regle in l.split("réponse :")[-1] for l in LOGS), f"« {texte} » → réponse « {regle} »")

    print("== 6. Repli : réponse citée refusée (lire l'historique manquant) → message simple")
    c2, st2, f2 = construire()
    f2.refus_envoi[SALON_OK] = [(400, 160002, True)]
    await ecrire(c2, st2, SALON_OK, "salope")
    verifie(len(f2.envois) == 1 and "message_reference" not in f2.envois[0][1], "message simple envoyé après refus de la citation")
    verifie(any("160002" in l for l in LOGS), "motif du refus journalisé (code 160002)")

    print("== 7. Écriture interdite : réactions maintenues, salon muet 1 h, aucun plantage")
    f2.refus_envoi[SALON_MUET] = [(403, 50013, None), (403, 50013, None)]
    await ecrire(c2, st2, SALON_MUET, "salope", auteur=AUTRE)
    verifie(len([1 for ch, *_ in f2.reactions if ch == SALON_MUET]) == 2, "réactions posées malgré l'interdiction d'écrire")
    verifie(SALON_MUET in c2.salons_muets and any("Impossible d'écrire" in l for l in LOGS), "salon mis en sourdine, consigne affichée")
    n = len(f2.envois)
    await ecrire(c2, st2, SALON_MUET, "Napoléon", auteur=AUTRE)
    verifie(len(f2.envois) == n, "pas de nouvelle tentative d'écriture pendant 1 h")

    print("== 8. Réaction interdite : quarantaine des réactions, les réponses continuent")
    c3, st3, f3 = construire()
    f3.refus_reaction[SALON_OK] = 50013
    await ecrire(c3, st3, SALON_OK, "salope")
    verifie(SALON_OK in c3.salons_bloques, "salon en quarantaine pour les réactions")
    verifie(len(f3.envois) == 1, "la réponse texte part quand même")
    c3.auteurs.clear(); await ecrire(c3, st3, SALON_OK, "Napoléon", auteur=AUTRE)
    verifie(len(f3.envois) == 2, "réponses toujours possibles dans ce salon")
    print("== 9. Émoji inconnu écarté")
    f3.refus_reaction[SALON_OK] = 10014; c3.salons_bloques.clear(); c3.auteurs.clear()
    [setattr(x, "probabilite", 1.0) for x in c3.regles]
    await ecrire(c3, st3, SALON_OK, "philosophie", auteur=AUTRE)
    verifie("🦉" in c3.emojis_invalides and any("Émoji inconnu" in l for l in LOGS), "émoji refusé mis à l'écart et signalé")

    print("== 10. Messages ignorés : bots, webhooks, salon exclu, messages système")
    c4, st4, f4 = construire()
    await ecrire(c4, st4, SALON_OK, "salope", auteur=BOT_ID, bot_=True)
    await ecrire(c4, st4, SALON_OK, "salope", webhook=999)
    await ecrire(c4, st4, SALON_EXCLU, "salope")
    await ecrire(c4, st4, SALON_OK, "salope", type_=7)  # arrivée d'un membre
    verifie(not f4.envois and not f4.reactions, "aucune action")

    print("== 11. Deux messages simultanés : une réponse chacun, jamais deux")
    c5, st5, f5 = construire(); c5.options["pause_avant_reponse_secondes"] = 0.2
    ch = st5._get_guild(GUILD).get_channel(SALON_OK)
    m1 = discord.Message(state=st5, channel=ch, data=msg_payload(SALON_OK, DAVID, "Napoléon"))
    m2 = discord.Message(state=st5, channel=ch, data=msg_payload(SALON_OK, AUTRE, "Napoléon !"))
    await asyncio.gather(c5.on_message(m1), c5.on_message(m2))
    verifie(len(f5.envois) == 2, f"chaque message reçoit sa réponse ({len(f5.envois)})")
    verifie(all(len([1 for cid, p in f5.envois if int(p["message_reference"]["message_id"]) == mm.id]) == 1 for mm in (m1, m2)), "une réponse par message, pas plus")

    print("== 12. Simulation : rien n'est envoyé, tout est journalisé")
    c6, st6, f6 = construire(simulation=True)
    await ecrire(c6, st6, SALON_OK, "salope Napoléon")
    verifie(not f6.envois and not f6.reactions and any("(simulée)" in l for l in LOGS), "aucun appel à Discord, réponse simulée journalisée")

    print("== 13. Rechargement à chaud : délais conservés")
    c.recharger_si_modifie(force=True); c._horodatage = 0; c.recharger_si_modifie(force=True)
    nap = next(r for r in c.regles if r.nom == "J'ai connu : Napoléon")
    verifie(SALON_OK in nap.derniers_reponse, "délai de réponse conservé après rechargement")

    print("== 14. Journal CSV")
    lignes = (bot.DOSSIER_JOURNAUX / "declenchements.csv").read_text(encoding="utf-8").splitlines()
    verifie(lignes[0].endswith("reponse") and len(lignes) > 5, f"en-tête et {len(lignes)-1} lignes")

    print("== 15. Pseudo « Mage fougueux »")
    c7, st7, f7 = construire()
    await c7.on_ready()
    verifie(f7.pseudos == ["Mage fougueux"], f"pseudo demandé à Discord ({f7.pseudos})")
    st7._get_guild(GUILD).me.nick = "Mage fougueux"; f7.pseudos.clear(); await c7.on_ready()
    verifie(f7.pseudos == [], "déjà nommé : aucune requête inutile à la reconnexion")
    c8, st8, f8 = construire(); f8.refus_pseudo = True; LOGS.clear(); await c8.on_ready()
    verifie(any("Changer le pseudo" in l for l in LOGS) and any("Prêt." in l for l in LOGS), "refus : consigne affichée, le bot continue")

    print("== 16. Insultes dures : chaque forme déclenche réactions ET réponse de magie noire")
    POS = ["Salope?", "SALOPE", "salopes !", "saloooope", "connard", "Connasse", "CONNAAARD",
           "enculé", "Enculés", "fils de pute", "fdp", "nique ta mère", "NTM",
           "pd", "pédé", "sale pédale", "fiotte", "salopard", "tarlouze",
           "motherfucker", "va te faire foutre", "pute",
           "bougnoule", "chinetoque", "«salope»", "(connard)", "gouine"]
    cG, stG, fG = construire()
    rates = []
    for t in POS:
        n, r = len(fG.envois), len(fG.reactions)
        await ecrire(cG, stG, SALON_OK, t)
        ok = (len(fG.reactions) == r + 2 and len(fG.envois) == n + 1 and "Belzébuth" in fG.envois[-1][1]["content"])
        if not ok: rates.append(t)
    verifie(not rates, f"{len(POS)} formes testées, non reconnues : {rates}")
    COURANTS = ["Putain", "PUTAIIIN", "ptn", "Merde.", "merdique", "bordel", "quel bordel", "abruti", "crétine", "débile",
                "imbécile", "idiot", "FUCK", "fuuuck", "fucking", "WTF", "shit", "bouffon", "cassos", "couillon", "t'es con",
                "conne", "gogol", "taré", "fait chier", "chiant", "branleur", "garce", "emmerdeur", "il traîne", "ta mère",
                "nique", "saloperie", "c'est de la merde", "foutre", "cul", "couilles",
                "Mon cul..", "dans le cul", "trou du cul", "sous-merde", "ces sous merdes", "ta gueule", "TG le vioc!", "tg",
                "ferme ta gueule", "enfoiré", "salaud", "bâtard", "Bâtarde", "pouffiasse", "raclure", "grognasse", "catin",
                "bitch", "asshole", "bastard", "enculer les mouches", "la pédale de frein", "une tapette à mouches",
                "faire la bamboula", "chier", "chiasse", "emmerder", "merdeux", "putain de merde", "con comme un balai"]
    sortis = []
    for t in COURANTS:
        n, r = len(fG.envois), len(fG.reactions)
        await ecrire(cG, stG, SALON_OK, t)
        if any("gros mots" in l for l in LOGS) or len(fG.envois) != n: sortis.append(t)
    verifie(not sortis, f"{len(COURANTS)} grossièretés courantes ou ambiguës (merde, cul, ta gueule…) : plus de magie noire ; encore déclenchées : {sortis}")
    NEG = ["salopette", "consensus", "constitution", "concours", "une connexion", "unique", "la dispute", "computer",
           "Scunthorpe", "il s'est attardé", "l'Empire mongol", "bitcoin", "assassin", "classique", "shitake", "putride",
           "conférence", "déconnecté", "raconter", "pédagogie", "pédiatre", "pédalo", "chiffre", "culture", "reculer",
           "merci", "Merlin", "contrat", "idiome", "tarif", "tarte", "cassoulet", "négociation", "niqab", "technique",
           "Bastia", "garçon", "traîneau", "Pouf ! disparu", "pute? non: député"]
    faux = []
    for t in NEG[:-2]:
        n, r = len(fG.envois), len(fG.reactions)
        await ecrire(cG, stG, SALON_OK, t)
        if any("gros mots" in l for l in LOGS): faux.append(t)
    verifie(not faux, f"{len(NEG)-2} mots ordinaires, faux positifs : {faux}")

    print("== 17. Souveraineté : toutes les déclinaisons")
    cS, stS, fS = construire(); rates = []
    for t in ["souverainiste", "souverainistes", "souveraineté", "Souverain", "souveraine", "souverains", "souverainisme",
              "SOUVERAINETÉS", "La souveraineté?", "autodétermination"]:
        n = len(fS.envois); await ecrire(cS, stS, SALON_OK, t)
        if not (len(fS.envois) == n + 1 and "magie ancestrale" in fS.envois[-1][1]["content"].lower() or
                len(fS.envois) == n + 1 and "souveraineté" in fS.envois[-1][1]["content"].lower()):
            rates.append(t)
    verifie(not rates, f"10 formes testées, non reconnues : {rates}")

    print("== 18. Vidéos jointes aux réponses")
    cV, stV, fV = construire()
    await ecrire(cV, stV, SALON_OK, "salope")
    verifie(fV.envois[-1][1]["_fichiers"] == ["electrocution.mp4"] and "Belzébuth" in fV.envois[-1][1]["content"], "gros mot → texte + electrocution.mp4")
    await ecrire(cV, stV, SALON_OK, "les souverainistes", auteur=AUTRE)
    verifie(fV.envois[-1][1]["_fichiers"] == ["sort_en_l_air.mp4"], "souverainiste → sort_en_l_air.mp4")
    await ecrire(cV, stV, SALON_OK, "Napoléon", auteur=MODO)
    verifie(fV.envois[-1][1]["_fichiers"] == [], "personnage → texte seul")
    gm = cV.regles[0]; vraie = gm.video
    gm.video = vraie.parent / "absente.mp4"; await ecrire(cV, stV, SALON_OK, "connard")
    verifie(fV.envois[-1][1]["_fichiers"] == [] and any("introuvable" in l for l in LOGS), "vidéo absente → texte seul, signalé")
    lourde = tmp / "lourde.mp4"; lourde.write_bytes(b"0" * (11 * 1024 * 1024)); gm.video = lourde
    await ecrire(cV, stV, SALON_OK, "connard")
    verifie(fV.envois[-1][1]["_fichiers"] == [] and any("trop lourde" in l for l in LOGS), "vidéo > 10 Mo → texte seul, signalé")
    gm.video = vraie
    fV.refus_envoi[SALON_OK] = [(400, 160002, True)]
    await ecrire(cV, stV, SALON_OK, "connard")
    verifie(fV.envois[-1][1]["_fichiers"] == ["electrocution.mp4"] and "message_reference" not in fV.envois[-1][1], "repli en message simple : vidéo toujours jointe")

    cA, stA, fA = construire(); g = stA._get_guild(GUILD)
    g.get_channel(SALON_OK)._overwrites = []  # puis retrait du droit de joindre des fichiers au rôle @everyone
    g.default_role._permissions = g.default_role.permissions.value & ~Permissions(attach_files=True).value
    await ecrire(cA, stA, SALON_OK, "salope")
    verifie(fA.envois and fA.envois[-1][1]["_fichiers"] == [] and any("Joindre des fichiers" in l for l in LOGS), "sans droit « Joindre des fichiers » : texte seul, signalé")
    print("== 19. Quiz quotidien : un quiz par salon thématique")
    from datetime import datetime as DT, timedelta as TD, timezone as TZ
    import json as _j, random as _r
    E = bot.FICHIER_ETAT_QUIZ
    E.unlink(missing_ok=True)
    qs = bot.charger_quiz(bot.FICHIER_QUIZ)
    par_rub = {}
    for x in qs: par_rub.setdefault(x["rubrique"], []).append(x)
    verifie(len(qs) == 176, f"176 questions valides dans quiz.json ({len(qs)})")
    verifie({k: len(v) for k, v in par_rub.items()} == {"general": 46, "sciences": 34, "economie": 33, "societe": 32, "arts": 31},
            f"rubriques : {({k: len(v) for k, v in par_rub.items()})}")
    verifie(all(len(x["question"]) <= 300 and all(len(c) <= 55 for c in x["choix"]) and x.get("source") and x.get("explication") for x in qs),
            "limites de Discord respectées ; chaque question a explication et source")
    verifie(all(len(bot.texte_revelation(x, [1] * len(x["choix"]), 0)) < 2000 for x in qs), "toutes les révélations tiennent dans un message")
    salons_conf = [(e["salon_id"], e["heure"], e["rubrique"]) for e in bot.salons_quiz(_j.loads(bot.FICHIER_REGLES.read_text(encoding="utf-8"))["options"]["quiz"])]
    PLAN = [(SALON_ECO, (13, 0), "economie"), (SALON_GENERAL, (15, 0), "general"), (SALON_ARTS, (16, 30), "arts"),
            (SALON_SOC, (17, 30), "societe"), (SALON_SCI, (20, 0), "sciences")]
    verifie(salons_conf == PLAN, "mots_cles.json : 5 salons, 13 h, 15 h, 16 h 30, 17 h 30, 20 h, bonnes rubriques")
    cQ, stQ, fQ = construire()
    LOGS.clear(); cQ._verifier_quiz()
    verifie(any("5 salon(s)" in l for l in LOGS) and sum("rubrique «" in l for l in LOGS) == 5
            and not any("MANQUANTES" in l or "AUCUNE QUESTION" in l or "introuvable" in l for l in LOGS),
            "bilan au démarrage : 5 salons, questions et permissions OK")

    def sondages(f): return [(c, p) for c, p in f.envois if "poll" in p]
    def rub_de(texte): return next(x["rubrique"] for x in qs if x["question"] == texte)
    J1 = DT(2026, 11, 29, 12, 59)
    await cQ._tour_quiz(J1); verifie(not fQ.envois, "12 h 59 : rien")
    for (cid, (h, m), rub) in PLAN:
        await cQ._tour_quiz(DT(2026, 11, 29, h, m))
        dern = sondages(fQ)[-1]
        verifie(dern[0] == cid and rub_de(dern[1]["poll"]["question"]["text"]) == rub,
                f"{h:02d}:{m:02d} : sondage dans #{THEMATIQUES.get(cid, 'général')}, rubrique « {rub} »")
    verifie(len(sondages(fQ)) == 5, "5 sondages dans la journée")
    await cQ._tour_quiz(DT(2026, 11, 29, 21, 0)); verifie(len(sondages(fQ)) == 5, "21 h : pas de doublon")
    etat = bot.lire_etat_quiz(E)
    verifie(len(etat["en_cours"]) == 5 and set(etat["jours"]) == {str(c) for c, _, _ in PLAN}, "état : 5 sondages en cours, 5 jours notés")
    for e in etat["en_cours"]:
        q_ = next(x for x in qs if x["id"] == e["question_id"])
        p_ = fQ.sondages[e["message_id"]][1]
        if p_["answers"][e["position_bonne"]]["poll_media"]["text"] != q_["choix"][q_["bonne"]]:
            verifie(False, "position de la bonne réponse"); break
    else:
        verifie(True, "position de la bonne réponse mémorisée après mélange, pour les 5")
    eco = next(p for c, p in sondages(fQ) if c == SALON_ECO)
    verifie(eco["poll"]["duration"] == 46.0 and eco["content"].startswith("🔮 **Le quiz du mage** · "), "46 h, en-tête du mage avec la discipline")

    print("   redémarrage du bot : nouvel objet, même fichier d'état")
    cQ2, stQ2, fQ2 = construire(); fQ2.sondages = fQ.sondages
    await cQ2._tour_quiz(DT(2026, 11, 29, 20, 30)); verifie(not fQ2.envois, "après redémarrage : pas de doublon")
    etat = bot.lire_etat_quiz(E); eg = next(e for e in etat["en_cours"] if e["salon_id"] == SALON_GENERAL)
    qg = next(x for x in qs if x["id"] == eg["question_id"])
    mid = eg["message_id"]; nb = len(qg["choix"]); fQ2.votes[mid] = [0] * nb; fQ2.votes[mid][eg["position_bonne"]] = 3
    fQ2.votes[mid][(eg["position_bonne"] + 1) % nb] = 1
    eg["fin"] = (DT.now(TZ.utc) - TD(minutes=1)).isoformat(); bot.ecrire_etat_quiz(E, etat)
    await cQ2._tour_quiz(DT(2026, 11, 29, 20, 31))
    rv = fQ2.envois[-1]
    verifie(rv[0] == SALON_GENERAL and qg["choix"][qg["bonne"]] in rv[1]["content"] and "3 sur 4 ont trouvé (75 %)" in rv[1]["content"]
            and "Source" in rv[1]["content"] and int(rv[1]["message_reference"]["message_id"]) == mid,
            "révélation dans #général, en réponse au sondage : bonne réponse, 3 sur 4 (75 %), source")
    verifie(len(fQ2.envois) == 1 and len(bot.lire_etat_quiz(E)["en_cours"]) == 4, "une seule révélation ; les 4 autres sondages restent en cours")
    await cQ2._tour_quiz(DT(2026, 11, 29, 20, 32)); verifie(len(fQ2.envois) == 1, "pas de seconde révélation")

    print("   lendemain, bot allumé tard (18 h 01)")
    n = len(sondages(fQ2)); await cQ2._tour_quiz(DT(2026, 11, 30, 18, 1))
    nouveaux = [c for c, p in sondages(fQ2)[n:]]
    verifie(sorted(nouveaux) == sorted([SALON_ARTS, SALON_SOC]), "seuls arts (16 h 30) et société (17 h 30) rattrapés ; économie et général sautés")
    await cQ2._tour_quiz(DT(2026, 11, 30, 20, 0)); verifie(sondages(fQ2)[-1][0] == SALON_SCI, "20 h : santé-sciences")
    await cQ2._tour_quiz(DT(2026, 12, 1, 15, 0))
    e2 = [e for e in bot.lire_etat_quiz(E)["en_cours"] if e["salon_id"] == SALON_GENERAL][-1]; q2 = next(x for x in qs if x["id"] == e2["question_id"])
    verifie(q2["rubrique"] == "general" and q2["id"] != qg["id"] and q2["theme"] != qg["theme"],
            f"#général le surlendemain : autre question, autre thème ({qg['theme']} → {q2['theme']})")
    e3 = [e for e in bot.lire_etat_quiz(E)["en_cours"] if e["salon_id"] == SALON_ECO][-1]
    verifie(next(x for x in qs if x["id"] == e3["question_id"])["rubrique"] == "economie", "économie (13 h, rattrapé à 15 h) : question d'économie")

    print("   commande !quiz")
    n = len(fQ2.envois); await ecrire(cQ2, stQ2, SALON_SCI, "!quiz", auteur=AUTRE)
    verifie(len(fQ2.envois) == n and any("refusée" in l for l in LOGS), "membre ordinaire : refusé")
    await ecrire(cQ2, stQ2, SALON_SCI, "!quiz", auteur=MODO)
    verifie(fQ2.envois[-1][0] == SALON_SCI and rub_de(fQ2.envois[-1][1]["poll"]["question"]["text"]) == "sciences", "modérateur dans #santé-sciences : question de sciences")
    await ecrire(cQ2, stQ2, SALON_OK, "!quiz", auteur=MODO)
    verifie(fQ2.envois[-1][0] == SALON_OK and rub_de(fQ2.envois[-1][1]["poll"]["question"]["text"]) == "general", "modérateur dans un autre salon : question de #général")
    jours_avant = bot.lire_etat_quiz(E)["jours"]
    await ecrire(cQ2, stQ2, SALON_ECO, "!quiz", auteur=MODO)
    verifie(bot.lire_etat_quiz(E)["jours"] == jours_avant, "!quiz ne supprime pas le quiz programmé du jour")

    print("   accès simultanés (Discord lent) : verrou")
    E.unlink(); cL, stL, fL = construire(); fL.latence = 0.05
    await cL._tour_quiz(DT(2026, 12, 3, 13, 0))
    etat = bot.lire_etat_quiz(E); etat["en_cours"][0]["fin"] = (DT.now(TZ.utc) - TD(minutes=1)).isoformat(); bot.ecrire_etat_quiz(E, etat)
    async def cmd(): await ecrire(cL, stL, SALON_ARTS, "!quiz", auteur=MODO)
    await asyncio.gather(cL._tour_quiz(DT(2026, 12, 3, 15, 0)), cmd(), cL._tour_quiz(DT(2026, 12, 3, 15, 0)))
    await cL._tour_quiz(DT(2026, 12, 3, 15, 1))
    etat = bot.lire_etat_quiz(E)
    revel = [p for c, p in fL.envois if "poll" not in p]
    verifie(len(revel) == 1, f"une seule révélation malgré trois passages simultanés ({len(revel)})")
    verifie(len(sondages(fL)) == 3 and len(etat["en_cours"]) == 2 and {e["salon_id"] for e in etat["en_cours"]} == {SALON_GENERAL, SALON_ARTS},
            "sondages : économie (révélé), général, arts (commande) ; aucun perdu ni doublé")

    print("   reprise d'un fichier d'état de la version 4.0")
    E.write_text(_j.dumps({"utilisees": ["citation-01", "logique-02"], "en_cours": [], "dernier_jour": "2026-12-05", "dernier_theme": "Logique"}), encoding="utf-8")
    cM, stM, fM = construire(); await cM._tour_quiz(DT(2026, 12, 5, 15, 30))
    etat = bot.lire_etat_quiz(E)
    verifie([c for c, p in sondages(fM)] == [SALON_ECO], "le jour même : #général non republié, économie publié")
    verifie(etat["rubriques"]["general"]["utilisees"] == ["citation-01", "logique-02"] and "utilisees" not in etat and "dernier_jour" not in etat,
            "questions déjà posées dans #général conservées, ancien format converti")
    await cM._tour_quiz(DT(2026, 12, 6, 15, 0))
    e4 = [e for e in bot.lire_etat_quiz(E)["en_cours"] if e["salon_id"] == SALON_GENERAL][-1]
    verifie(e4["question_id"] not in ("citation-01", "logique-02"), "lendemain : #général ne repose pas une question déjà posée")

    print("   configuration fautive ou ancienne")
    verifie([(e["salon_id"], e["heure"], e["rubrique"]) for e in bot.salons_quiz({"salon_id": "42", "heure": "15:00"})] == [(42, (15, 0), "general")],
            "ancien réglage (salon_id + heure) toujours compris")
    LOGS.clear()
    r = bot.salons_quiz({"salons": [{"salon_id": "1", "heure": "25:00"}, {"salon_id": "x"}, {"heure": "10:00"}, {"salon_id": "2", "heure": "9:05", "actif": False},
                                    {"salon_id": "3", "heure": "09:05", "rubrique": "arts"}, {"salon_id": "3", "heure": "10:00"}]})
    verifie([(e["salon_id"], e["heure"]) for e in r] == [(3, (9, 5))] and sum("écarté" in l for l in LOGS) == 4,
            "heure impossible, identifiant illisible ou absent, doublon : écartés et signalés ; salon inactif ignoré")
    print("   fuseau horaire (serveur réglé en UTC)")
    U = TZ.utc
    verifie(bot.heure_locale_quiz({}, DT(2026, 11, 29, 14, 0, tzinfo=U)) == DT(2026, 11, 29, 15, 0), "hiver : 14 h UTC = 15 h à Paris (fuseau par défaut)")
    verifie(bot.heure_locale_quiz({"fuseau": "Europe/Paris"}, DT(2026, 7, 1, 13, 0, tzinfo=U)) == DT(2026, 7, 1, 15, 0), "été : 13 h UTC = 15 h à Paris")
    verifie(bot.heure_locale_quiz({"fuseau": "Europe/Paris"}, DT(2026, 3, 29, 1, 30, tzinfo=U)) == DT(2026, 3, 29, 3, 30), "passage à l'heure d'été (29 mars 2026) géré")
    LOGS.clear(); a = bot.heure_locale_quiz({"fuseau": "Mars/Olympus"}, DT(2026, 11, 29, 14, 0, tzinfo=U)); bot.heure_locale_quiz({"fuseau": "Mars/Olympus"})
    verifie(a == DT(2026, 11, 29, 14, 0, tzinfo=U).astimezone().replace(tzinfo=None) and sum("Mars/Olympus" in l for l in LOGS) == 1,
            "fuseau inconnu : heure de la machine, signalé une seule fois")
    verifie(bot.heure_locale_quiz({"fuseau": ""}, DT(2026, 11, 29, 14, 0, tzinfo=U)) == DT(2026, 11, 29, 14, 0, tzinfo=U).astimezone().replace(tzinfo=None),
            "fuseau vide : heure de la machine")
    E.unlink(missing_ok=True); cT, stT, fT = construire()
    from zoneinfo import ZoneInfo as _Z
    ici = DT.now(_Z("Europe/Paris")).replace(tzinfo=None); vise = (ici - TD(minutes=1)).strftime("%H:%M")
    cT.options["quiz"]["salons"] = [{"salon_id": str(SALON_ECO), "heure": vise, "rubrique": "economie"}]
    await cT._tour_quiz()
    verifie(len(sondages(fT)) == (1 if ici.hour > 0 or ici.minute > 0 else 0), f"boucle réelle : l'heure {vise} de Paris déclenche le quiz (machine en {DT.now().astimezone().tzname()})")
    E.unlink(); cV, stV, fV = construire()
    cV.options["quiz"]["salons"][0]["rubrique"] = "inconnue"
    LOGS.clear(); cV._verifier_quiz(); verifie(any("AUCUNE QUESTION" in l for l in LOGS), "rubrique sans question : signalée au démarrage")
    await cV._tour_quiz(DT(2026, 12, 7, 13, 0)); n = len(LOGS)
    verifie(not fV.envois and any("Aucune question" in l for l in LOGS), "rubrique sans question : rien publié, erreur journalisée")
    await cV._tour_quiz(DT(2026, 12, 7, 13, 1)); verifie(not any("Aucune question" in l for l in LOGS[n:]), "pas de nouvel essai toutes les 30 s")

    print("   sondage refusé par Discord")
    E.unlink(); cR, stR, fR = construire(); fR.refus_sondage = True; LOGS.clear()
    await cR._tour_quiz(DT(2026, 12, 2, 15, 0)); n = len(LOGS)
    verifie(any("refusée" in l and "Créer des sondages" in l for l in LOGS), "refus journalisé avec la permission à donner")
    await cR._tour_quiz(DT(2026, 12, 2, 15, 1)); verifie(not any("refusée" in l for l in LOGS[n:]), "pas de nouvel essai toutes les 30 s")

    print("   cycles complets")
    for rub, lst in par_rub.items():
        deja, theme, vus, g = [], None, set(), _r.Random(1)
        for _ in range(len(lst)):
            qq = bot.choisir_question(lst, deja, theme, g); deja.append(qq["id"]); theme = qq["theme"]; vus.add(qq["id"])
        verifie(len(vus) == len(lst), f"« {rub} » : {len(lst)} tirages, {len(lst)} questions différentes")
    E.unlink(missing_ok=True); cC, stC, fC = construire()
    etat = bot.lire_etat_quiz(E); bot.etat_rubrique(etat, "arts")["utilisees"] = [x["id"] for x in par_rub["arts"]] + ["supprimee-99"]
    bot.ecrire_etat_quiz(E, etat)
    await ecrire(cC, stC, SALON_ARTS, "!quiz", auteur=MODO)
    verifie(len(bot.lire_etat_quiz(E)["rubriques"]["arts"]["utilisees"]) == 1, "rubrique épuisée : nouveau cycle (identifiants disparus oubliés)")
    dbl = tmp / "doublon.json"; base = _j.loads(bot.FICHIER_QUIZ.read_text(encoding="utf-8"))
    base["questions"].append(dict(base["questions"][0])); dbl.write_text(_j.dumps(base, ensure_ascii=False), encoding="utf-8")
    LOGS.clear(); verifie(len(bot.charger_quiz(dbl)) == 176 and any("double" in l for l in LOGS), "identifiant en double : question écartée et signalée")
    E.unlink(missing_ok=True)

    print("== 20. Définitions « mage pomme » (Wiktionnaire simulé par un vrai serveur web local)")
    from aiohttp import web
    POMME = """<div class="mw-content-ltr mw-parser-output" lang="fr" dir="ltr">
<div class="mw-heading mw-heading2"><h2 id="Français"><span class="sectionlangue" id="fr"><a href="/wiki/Portail:Fran%C3%A7ais" title="Portail:Français">Français</a></span></h2></div>
<div class="mw-heading mw-heading3"><h3 id="Étymologie"><span class="titredef" id="fr-étym">Étymologie</span></h3></div>
<dl><dd>Du <a href="/wiki/latin">latin</a> <i>pomum</i> (« fruit »).<sup id="cite_ref-1" class="reference"><a href="#cite_note-1">[1]</a></sup></dd></dl>
<div class="mw-heading mw-heading3"><h3 id="Nom_commun"><span class="titredef" id="fr-nom">Nom commun</span></h3></div>
<p><b>pomme</b> <span class="API" title="Prononciation API">\\pɔm\\</span> <span class="ligne-de-forme"><i>féminin</i></span></p>
<ol><li><span class="emploi"><span id="fr-botanique"></span>(<a href="/wiki/Annexe:Glossaire_grammatical#B" title="botanique">Botanique</a>)</span> <a href="/wiki/fruit">Fruit</a> comestible du <a href="/wiki/pommier">pommier</a>, à la chair croquante.<sup class="reference"><a href="#cite_note-2">[2]</a></sup>
<ul><li><span class="example"><q><i>Il croqua une <b>pomme</b>.</i></q></span></li></ul></li>
<li>Tout objet en forme de pomme.
<ol><li>Pomme d'arrosoir.</li><li>Pomme de douche.</li></ol></li>
<li>Fruit interdit du <a href="/wiki/paradis">paradis</a> terrestre.</li>
<li><span class="emploi">(<a href="/wiki/cuisine">Cuisine</a>)</span> <span class="emploi">(Par ellipse)</span> <a href="/wiki/pomme_de_terre">Pomme de terre</a>.</li></ol>
<div class="mw-heading mw-heading4"><h4 id="Traductions"><span class="titretrad">Traductions</span></h4></div>
<ul><li>Anglais : apple</li></ul>
<div class="mw-heading mw-heading3"><h3 id="Verbe"><span class="titredef" id="fr-verb">Verbe</span></h3></div>
<ol><li><span class="emploi">(Rare)</span> Se former en pomme, pour un chou.</li></ol>
<ol class="references"><li id="cite_note-1">Larousse, 1905.</li></ol>
<div class="mw-heading mw-heading2"><h2 id="Anglais"><span class="sectionlangue" id="en">Anglais</span></h2></div>
<div class="mw-heading mw-heading3"><h3 id="Nom_commun_2"><span class="titredef" id="en-nom">Nom commun</span></h3></div>
<ol><li>NE DOIT PAS APPARAÎTRE.</li></ol>
</div>"""
    ANCIEN = """<div class="mw-parser-output"><h2><span class="mw-headline" id="Français"><span class="sectionlangue" id="fr">Français</span></span><span class="mw-editsection">[<a href="x">modifier</a>]</span></h2>
<h3><span class="mw-headline" id="Nom_commun_1"><span class="titredef">Nom commun 1</span></span></h3>
<p><b>liberté</b></p><ol><li>État d'une personne qui n'est pas soumise à la servitude.<ul><li>exemple</li></ul></li><li>Pouvoir d'agir selon sa volonté.</li></ol>
<h3><span class="mw-headline">Nom commun 2</span></h3><ol><li>Sens second.</li></ol></div>"""
    ETRANGER = """<div class="mw-parser-output"><div class="mw-heading mw-heading2"><h2 id="Anglais"><span class="sectionlangue" id="en">Anglais</span></h2></div><h3>Nom</h3><ol><li>Only English.</li></ol></div>"""
    PAGES = {"pomme": ("pomme", POMME), "liberté": ("liberté", ANCIEN), "paris": ("paris", ETRANGER),
             "Paris": ("Paris", POMME.replace("pomme", "Paris")), "pommes": ("pomme", POMME)}
    REQUETES = []
    async def api(req):
        q = dict(req.query); REQUETES.append((q, req.headers.get("User-Agent", "")))
        page = q.get("page", "")
        if page == "panne": return web.Response(status=503, text="indisponible")
        if page == "lent": await asyncio.sleep(3); return web.json_response({})
        if page not in PAGES: return web.json_response({"error": {"code": "missingtitle", "info": "The page you specified doesn't exist."}})
        titre, html_ = PAGES[page]
        return web.json_response({"parse": {"title": titre, "pageid": 1, "text": html_}})
    appli = web.Application(); appli.router.add_get("/w/api.php", api)
    runner = web.AppRunner(appli); await runner.setup(); site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
    port = site._server.sockets[0].getsockname()[1]
    API = f"http://127.0.0.1:{port}/w/api.php"

    secs = bot.extraire_definitions(POMME)
    verifie([n for n, _ in secs] == ["Nom commun", "Verbe"] and len(secs[0][1]) == 4, f"page récente : natures et 4 sens du nom ({[(n, len(x)) for n, x in secs]})")
    verifie(secs[0][1][0] == "(Botanique) Fruit comestible du pommier, à la chair croquante.", f"sens 1 propre, sans exemple ni note : {secs[0][1][0]!r}")
    verifie(secs[0][1][1] == "Tout objet en forme de pomme." and secs[0][1][3] == "(Cuisine) (Par ellipse) Pomme de terre.", "sous-sens retirés ; marques d'emploi gardées")
    verifie(not any("NE DOIT PAS" in x or "Larousse, 1905" in x or "apple" in x for _, l in secs for x in l), "ni section anglaise, ni références, ni traductions")
    sa = bot.extraire_definitions(ANCIEN)
    verifie(sa == [("Nom commun", ["État d'une personne qui n'est pas soumise à la servitude.", "Pouvoir d'agir selon sa volonté.", "Sens second."])],
            "ancienne mise en page (mw-headline, « Nom commun 1/2 ») lue aussi")
    verifie(bot.extraire_definitions(ETRANGER) == [] and bot.extraire_definitions("<div><p>rien") == [] and bot.extraire_definitions("") == [], "pas de français / HTML tronqué : rien, sans plantage")
    t = bot.texte_definition("pomme", "pomme", secs, 3)
    verifie(t.startswith("📖 **pomme**") and "1. *nom commun* : (Botanique) Fruit" in t and "3. *nom commun* : Fruit interdit" in t and "4." not in t and "… et 2 autre(s) sens." in t,
            "réponse : 3 sens numérotés, reste signalé")
    verifie("<https://fr.wiktionary.org/wiki/pomme>" in t and "<https://www.larousse.fr/dictionnaires/francais/pomme>" in t and t.endswith(bot.SIGNATURE), "source, liens (sans aperçu) et signature")
    long_ = [("Nom", ["x" * 1500] * 10)]
    verifie(len(bot.texte_definition("x", "x", long_, 10)) <= 2000, "jamais plus de 2 000 caractères")
    verifie(bot.lien_wiktionnaire("pomme de terre") == "https://fr.wiktionary.org/wiki/pomme_de_terre" and "libert%C3%A9" in bot.lien_larousse("Liberté"), "liens encodés")

    cD, stD, fD = construire(); cD.options["definition"] = {"actif": True, "max_sens": 3, "api": API}
    await ecrire(cD, stD, SALON_OK, "mage pomme")
    rep_ = fD.envois[-1][1] if fD.envois else {}
    verifie(len(fD.envois) == 1 and "Fruit comestible du pommier" in rep_.get("content", "") and "message_reference" in rep_
            and rep_["allowed_mentions"]["replied_user"] is False, "« mage pomme » : définition en réponse citée, sans notification")
    q0, ua = REQUETES[-1]
    verifie(q0["action"] == "parse" and q0["page"] == "pomme" and q0["redirects"] == "1" and q0["format"] == "json" and ua.startswith("MagicienFougueux/"),
            "requête MediaWiki correcte (parse, redirections, JSON) et agent HTTP identifié")
    verifie(not fD.reactions, "aucune réaction de mot-clé en plus")
    n = len(REQUETES); await ecrire(cD, stD, SALON_OK, "Mage POMME ?"); verifie(len(REQUETES) == n and len(fD.envois) == 2, "2e demande : servie par le cache, sans requête")
    await ecrire(cD, stD, SALON_OK, "mage pommes"); verifie("**pomme**" in fD.envois[-1][1]["content"], "redirection : le titre de la page d'arrivée est affiché")
    await ecrire(cD, stD, SALON_OK, "mage Paris")
    verifie([q["page"] for q, _ in REQUETES[-2:]] == ["paris", "Paris"] and "**Paris**" in fD.envois[-1][1]["content"], "minuscule essayée d'abord, puis la graphie du membre")
    n = len(fD.envois); await ecrire(cD, stD, SALON_OK, "mage, définition de xyzzyq ?")
    verifie(len(fD.envois) == n + 1 and "ne connaît pas « xyzzyq »" in fD.envois[-1][1]["content"], "demande explicite d'un mot inconnu : le mage le dit")
    n = len(fD.envois); await ecrire(cD, stD, SALON_OK, "le mage tu es là")
    verifie(len(fD.envois) == n + 1 and "Fruit" not in fD.envois[-1][1]["content"] and not any("Définition" in l for l in LOGS if "donnée" in l),
            "« le mage tu es là » : pas une demande, la règle d'interpellation répond")
    n = len(fD.envois); await ecrire(cD, stD, SALON_OK, "le mage arbalétrier")
    verifie(any("règles ordinaires" in l for l in LOGS), "mot inconnu sans « définition » : laissé aux règles ordinaires")
    n = len(fD.envois); await ecrire(cD, stD, SALON_OK, "mage définition panne")
    verifie(len(fD.envois) == n + 1 and "scellé" in fD.envois[-1][1]["content"] and any("impossible" in l for l in LOGS), "Wiktionnaire en panne (503) : réponse d'attente, incident journalisé")
    cD.options["definition"]["delai_secondes"] = 0.5
    t0 = time.monotonic(); n = len(fD.envois); await ecrire(cD, stD, SALON_OK, "mage définis lent")
    verifie(time.monotonic() - t0 < 2.5 and "scellé" in fD.envois[-1][1]["content"], "Wiktionnaire muet : abandon après le délai, le bot ne reste pas bloqué")
    n = len(fD.envois); await ecrire(cD, stD, SALON_OK, "mage merci")
    verifie(not any(q["page"] == "merci" for q, _ in REQUETES), "« mage merci » : politesse, pas de recherche")
    fD.refus_envoi[SALON_OK] = [(400, 50035, True)]
    n = len(fD.envois); await ecrire(cD, stD, SALON_OK, "mage liberté")
    verifie(len(fD.envois) == n + 1 and "message_reference" not in fD.envois[-1][1] and "servitude" in fD.envois[-1][1]["content"], "réponse citée refusée : repli en message simple")
    cD.options["definition"]["actif"] = False; n = len(REQUETES)
    await ecrire(cD, stD, SALON_OK, "mage pomme de terre"); verifie(len(REQUETES) == n, "options.definition.actif = false : fonction coupée")
    cS, stS, fS = construire(simulation=True); cS.options["definition"] = {"api": API}
    await ecrire(cS, stS, SALON_OK, "mage pomme"); verifie(not fS.envois and any("Définition (simulée)" in l for l in LOGS), "simulation : rien n'est envoyé")
    await cD.close(); await cS.close()
    verifie(cD._session_web is None or cD._session_web.closed, "session web fermée à l'arrêt du bot")
    await runner.cleanup()

    print("== 21. Version 4.3 : volume réduit (réglages réels de mots_cles.json)")
    regles_f = {r["nom"]: r for r in _j.loads(bot.FICHIER_REGLES.read_text(encoding="utf-8"))["regles"]}
    gm_f, sv_f = regles_f["Magie noire : gros mots"], regles_f["Magie ancestrale : souveraineté"]
    verifie(gm_f["reponses_max_par_jour"] == 3 and gm_f["delai_reponse_secondes"] == 3600 and sv_f["reponses_max_par_jour"] == 1,
            "fichier : insultes 3 réponses par jour et 1 par heure et par salon ; souveraineté 1 par jour")
    cP, stP, fP = construire(plafonds=True); cP.jour_local = lambda: "2026-12-08"
    def bilan(f, n, r): return (len(f.envois) - n, len(f.reactions) - r)
    n, r = len(fP.envois), len(fP.reactions); await ecrire(cP, stP, SALON_OK, "connard")
    verifie(bilan(fP, n, r) == (1, 2) and fP.envois[-1][1]["_fichiers"] == ["electrocution.mp4"], "1re insulte du jour : réactions, réponse et vidéo")
    n, r = len(fP.envois), len(fP.reactions); await ecrire(cP, stP, SALON_OK, "salope", auteur=AUTRE)
    verifie(bilan(fP, n, r) == (0, 2), "2e insulte dans le même salon, moins d'une heure après : réactions seules")
    await ecrire(cP, stP, SALON_ECO, "fils de pute"); await ecrire(cP, stP, SALON_SOC, "enculé")
    n, r = len(fP.envois), len(fP.reactions); await ecrire(cP, stP, SALON_ARTS, "pd")
    verifie(bilan(fP, n, r) == (0, 2) and any("plafond du jour atteint : Magie noire" in l for l in LOGS),
            "4e insulte du jour (3 déjà répondues dans 3 salons) : réactions seules, plafond journalisé")
    nb_magie = sum(1 for c_, p_ in fP.envois if "Belzébuth" in p_.get("content", "") or "electrocution.mp4" in p_["_fichiers"])
    verifie(nb_magie == 3, f"magie noire : 3 réponses dans la journée ({nb_magie})")
    cP._horodatage = 0; cP.recharger_si_modifie(force=True)
    n = len(fP.envois); await ecrire(cP, stP, SALON_SCI, "connard")
    verifie(len(fP.envois) == n, "rechargement de mots_cles.json : le compte du jour est conservé")
    cP.jour_local = lambda: "2026-12-09"
    n, r = len(fP.envois), len(fP.reactions); await ecrire(cP, stP, SALON_ARTS, "connasse")
    verifie(bilan(fP, n, r) == (1, 2), "lendemain : le mage répond de nouveau")
    cP.jour_local = lambda: "2026-12-08"
    n = len(fP.envois); await ecrire(cP, stP, SALON_OK, "souveraineté")
    verifie(len(fP.envois) == n + 1 and fP.envois[-1][1]["_fichiers"] == ["sort_en_l_air.mp4"], "1re souveraineté du jour : réponse et vidéo")
    n, r = len(fP.envois), len(fP.reactions); await ecrire(cP, stP, SALON_ECO, "les souverainistes", auteur=AUTRE)
    verifie(bilan(fP, n, r) == (0, 2) and [e for *_, e in fP.reactions[-2:]] == ["👑", "✨"], "2e souveraineté le même jour, autre salon : 👑✨ seulement")
    n = len(fP.envois); await ecrire(cP, stP, SALON_SOC, "la souveraineté selon Napoléon")
    verifie(len(fP.envois) == n + 1 and fP.envois[-1][1]["content"].startswith("J'ai très bien connu Napoléon"),
            "souveraineté plafonnée + Napoléon : l'anecdote répond à sa place")
    cP.jour_local = lambda: "2026-12-09"
    n = len(fP.envois); await ecrire(cP, stP, SALON_ECO, "souverain")
    verifie(len(fP.envois) == n + 1, "souveraineté : une réponse le lendemain")
    verifie(cP.jour_local.__class__ is not None and bot.heure_locale_quiz({}).date().isoformat() == construire()[0].jour_local(),
            "jour des plafonds = date de Paris")

    print("   quiz : mardi et vendredi")
    E.unlink(missing_ok=True)
    cJ, stJ, fJ = construire(plafonds=True)
    LOGS.clear(); cJ._verifier_quiz()
    verifie(sum("mardi, vendredi à" in l for l in LOGS) == 5, "bilan au démarrage : 5 salons, mardi et vendredi")
    publies = {}
    for jour in range(7, 14):  # du lundi 7 au dimanche 13 décembre 2026
        avant = len(sondages(fJ))
        for (_, (h, m), _) in PLAN:
            await cJ._tour_quiz(DT(2026, 12, jour, h, m)); await cJ._tour_quiz(DT(2026, 12, jour, h, m + 1))
        publies[DT(2026, 12, jour).strftime("%A")] = len(sondages(fJ)) - avant
    verifie(publies == {"Monday": 0, "Tuesday": 5, "Wednesday": 0, "Thursday": 0, "Friday": 5, "Saturday": 0, "Sunday": 0},
            f"semaine du 7 décembre : 5 sondages le mardi, 5 le vendredi, rien les autres jours ({publies})")
    verifie(all(p_["poll"]["duration"] == 46.0 for _, p_ in sondages(fJ)), "sondages ouverts 46 h")
    n = len(sondages(fJ)); await ecrire(cJ, stJ, SALON_SCI, "!quiz", auteur=MODO)
    verifie(len(sondages(fJ)) == n + 1, "!quiz reste possible n'importe quel jour")
    verifie(bot.jours_de_semaine(["Mardi", "VENDREDI"]) == frozenset({1, 4}) and bot.jours_de_semaine([]) is None
            and bot.jours_de_semaine(None) is None, "jours lus sans tenir compte des majuscules ; liste vide = chaque jour")
    LOGS.clear()
    r_ = bot.salons_quiz({"jours": ["mardi"], "salons": [{"salon_id": "1", "heure": "10:00", "jours": ["samedi"]},
                                                       {"salon_id": "2", "heure": "10:00"}, {"salon_id": "3", "heure": "10:00", "jours": ["mardy"]},
                                                       {"salon_id": "4", "heure": "10:00", "jours": "mardi"}]})
    verifie([(e["salon_id"], e["jours"]) for e in r_] == [(1, frozenset({5})), (2, frozenset({1}))] and sum("écarté" in l for l in LOGS) == 2,
            "jours propres à un salon ; jour mal orthographié ou liste mal formée : salon écarté et signalé")

    print("   concours : « !classement »")
    from discord.utils import time_snowflake
    conf_c = _j.loads(bot.FICHIER_REGLES.read_text(encoding="utf-8"))["options"]["concours"]
    verifie(conf_c == {"actif": True, "debut": "2026-12-08", "fin": "2026-12-31", "commande": "!classement", "places": 10},
            "fichier : concours du 8 au 31 décembre, commande !classement, 10 places")
    d_, f_ = bot.bornes_concours(conf_c, {"fuseau": "Europe/Paris"})
    verifie(d_ == DT(2026, 12, 7, 23, 0, tzinfo=TZ.utc) and f_ == DT(2026, 12, 31, 23, 0, tzinfo=TZ.utc),
            "bornes : du 8 décembre 0 h au 31 décembre minuit, heure de Paris")
    try:
        bot.bornes_concours({"debut": "2026-12-31", "fin": "2026-12-08"}, {}); verifie(False, "fin avant début refusée")
    except ValueError:
        verifie(True, "fin avant début refusée")
    cC, stC, fC = construire(plafonds=True)
    par_r = {r_: [q for q in qs if q["rubrique"] == r_] for r_ in ("general", "economie", "sciences", "arts")}
    def u(i, nom, bot_=False): return user(i, nom, bot_)
    ALICE, BOB, CAROL = u(1101, "Alice"), u(1102, "Bob"), u(1103, "Carol")
    def sondage_hist(cid, quand, q, justes, faux_, fini=True, auteur=BOT_ID, inconnu=False):
        ordre = list(reversed(q["choix"]))  # ordre mélangé, différent de quiz.json
        mid = time_snowflake(quand)
        d = msg_payload(cid, auteur, "🔮 **Le quiz du mage**", bot_=(auteur == BOT_ID)); d["id"] = str(mid)
        d["timestamp"] = quand.isoformat()
        bonne = ordre.index(q["choix"][q["bonne"]]) + 1
        d["poll"] = {"question": {"text": q["question"] + (" (modifiée)" if inconnu else "")},
                     "expiry": (quand + TD(hours=46)).isoformat(), "allow_multiselect": False, "layout_type": 1,
                     "answers": [{"answer_id": i + 1, "poll_media": {"text": t}} for i, t in enumerate(ordre)],
                     "results": {"is_finalized": fini, "answer_counts": [{"id": i + 1, "count": len(justes) if i + 1 == bonne else (len(faux_) if i + 1 == (bonne % len(ordre)) + 1 else 0), "me_voted": False} for i in range(len(ordre))]}}
        fC.historique.setdefault(cid, []).append(d)
        fC.votants[(mid, bonne)] = justes; fC.votants[(mid, (bonne % len(ordre)) + 1)] = faux_
        return mid
    FOULE = [u(3000 + i, f"Membre{i:03d}") for i in range(130)]
    sondage_hist(SALON_GENERAL, DT(2026, 12, 8, 14, 0, tzinfo=TZ.utc), par_r["general"][0], [ALICE, BOB], [CAROL])
    sondage_hist(SALON_ECO, DT(2026, 12, 11, 12, 0, tzinfo=TZ.utc), par_r["economie"][0], [ALICE, CAROL, u(BOT_ID, "CM Bot", True)], [BOB])
    sondage_hist(SALON_SCI, DT(2026, 12, 15, 19, 0, tzinfo=TZ.utc), par_r["sciences"][0], FOULE + [ALICE], [])
    sondage_hist(SALON_ARTS, DT(2026, 12, 29, 15, 30, tzinfo=TZ.utc), par_r["arts"][0], [BOB], [], fini=False)  # encore ouvert
    sondage_hist(SALON_GENERAL, DT(2026, 12, 5, 14, 0, tzinfo=TZ.utc), par_r["general"][1], [BOB, CAROL], [])  # avant le concours
    sondage_hist(SALON_GENERAL, DT(2026, 12, 31, 23, 30, tzinfo=TZ.utc), par_r["general"][2], [BOB], [])  # 1er janvier, heure de Paris
    sondage_hist(SALON_GENERAL, DT(2026, 12, 31, 22, 30, tzinfo=TZ.utc), par_r["general"][3], [CAROL], [ALICE])  # 31 décembre, 23 h 30 à Paris
    sondage_hist(SALON_ECO, DT(2026, 12, 18, 12, 0, tzinfo=TZ.utc), par_r["economie"][1], [BOB], [], inconnu=True)  # question absente de quiz.json
    sondage_hist(SALON_ECO, DT(2026, 12, 18, 13, 0, tzinfo=TZ.utc), par_r["economie"][2], [BOB], [], auteur=AUTRE)  # sondage d'un membre
    for k in range(250):  # conversation ordinaire : plusieurs pages d'historique
        d = msg_payload(SALON_GENERAL, AUTRE, f"message {k}"); d["id"] = str(time_snowflake(DT(2026, 12, 9, 10, 0, tzinfo=TZ.utc) + TD(minutes=k)))
        fC.historique[SALON_GENERAL].append(d)
    LOGS.clear()
    scores, clos, ouverts = await cC.compter_concours()
    noms = {v[0]: v[1] for v in scores.values()}
    verifie(noms.get("Alice") == 3 and noms.get("Carol") == 2 and noms.get("Bob") == 1, f"Alice 3, Carol 2, Bob 1 ({ {k: noms.get(k) for k in ('Alice', 'Carol', 'Bob')} })")
    verifie(len(scores) == 133 and all(noms[f"Membre{i:03d}"] == 1 for i in range(130)), "130 votants d'une même réponse tous comptés (pagination des votants)")
    verifie(BOT_ID not in scores, "votes des bots ignorés")
    verifie(clos == 4 and ouverts == 1, f"4 sondages clos comptés, 1 encore ouvert ({clos}, {ouverts})")
    verifie(any("sans question reconnue" in l for l in LOGS), "sondage inconnu de quiz.json : ignoré et signalé")
    verifie(fC.pages_votants == 5, f"votants lus par pages de 100 : 4 sondages, dont un de 131 votants en 2 pages ({fC.pages_votants} pages)")
    n = len(fC.envois); await ecrire(cC, stC, SALON_OK, "!classement", auteur=AUTRE)
    verifie(len(fC.envois) == n and any("refusée" in l for l in LOGS), "membre ordinaire : !classement refusé")
    await ecrire(cC, stC, SALON_OK, "!Classement ", auteur=MODO)
    txt = fC.envois[-1][1]["content"]; print("   " + txt.replace("\n", "\n   "))
    verifie(fC.envois[-1][0] == SALON_OK and "🥇 Alice : 3 bonnes réponses" in txt and "🥈 Carol : 2 bonnes réponses" in txt
            and "3. Bob : 1 bonne réponse" not in txt and "🥉 Bob : 1 bonne réponse" in txt, "modérateur : classement publié, médailles, accords")
    verifie("… et 123 autres ex aequo au 3e rang." in txt and "4 sondages clos comptés ; 1 encore ouvert" in txt and len(txt) <= 2000,
            "10 places, ex aequo au-delà résumés, sondages ouverts signalés, moins de 2 000 caractères")
    verifie("allowed_mentions" not in fC.envois[-1][1] or fC.envois[-1][1]["allowed_mentions"].get("parse") == [], "aucune notification")
    t0 = bot.texte_classement({}, 0, 2); verifie("Aucune bonne réponse" in t0 and "2 encore ouverts" in t0, "aucun point : message du mage")
    t1 = bot.texte_classement({1: ["A", 5], 2: ["B", 5], 3: ["C", 4]}, 3, 0, 10)
    verifie("🥇 A : 5" in t1 and "🥇 B : 5" in t1 and "🥉 C : 4" in t1, "ex aequo en tête : même médaille, le suivant est 3e")
    cS2, stS2, fS2 = construire(simulation=True, plafonds=True); fS2.historique = fC.historique; fS2.votants = fC.votants
    await ecrire(cS2, stS2, SALON_OK, "!classement", auteur=MODO)
    verifie(not fS2.envois and any("Classement (simulé)" in l for l in LOGS), "simulation : rien n'est publié")
    cC.options["concours"] = dict(conf_c, debut="pas une date")
    n = len(fC.envois); await ecrire(cC, stC, SALON_OK, "!classement", auteur=MODO)
    verifie(len(fC.envois) == n and any("Classement impossible" in l for l in LOGS), "date illisible : rien n'est publié, erreur journalisée")
    cC.options["concours"] = dict(conf_c, actif=False)
    n = len(fC.envois); await ecrire(cC, stC, SALON_OK, "!classement", auteur=MODO)
    verifie(len(fC.envois) == n, "concours inactif : la commande ne fait rien")

    print("== 22. quiz_etat.json absent (nouvel envoi sur le serveur) : état reconstitué d'après les salons")
    E.unlink(missing_ok=True)
    cR, stR, fR = construire(plafonds=True)
    fR.historique, fR.votants = {}, {}
    fC_hist = fC  # réutilise le constructeur de sondages de la section 21
    fC.historique, fC.votants = fR.historique, fR.votants
    maint = DT.now(TZ.utc)
    gq = par_r["general"]
    sondage_hist(SALON_GENERAL, maint - TD(days=10), gq[4], [ALICE], [])
    sondage_hist(SALON_GENERAL, maint - TD(days=3), gq[5], [ALICE], [])
    ouvert = sondage_hist(SALON_ECO, maint - TD(hours=5), par_r["economie"][3], [BOB], [], fini=False)
    fR.historique[SALON_ECO][-1]["poll"]["expiry"] = (maint + TD(hours=41)).isoformat()
    sondage_hist(SALON_SCI, maint - TD(days=200), par_r["sciences"][3], [BOB], [])  # trop ancien : ignoré
    sondage_hist(SALON_ARTS, maint - TD(days=1), par_r["arts"][3], [BOB], [], inconnu=True)  # inconnu : ignoré
    LOGS.clear(); await cR._reconstituer_etat_quiz()
    etat = bot.lire_etat_quiz(E)
    verifie(etat["rubriques"]["general"]["utilisees"] == [gq[4]["id"], gq[5]["id"]] and etat["rubriques"]["general"]["dernier_theme"] == gq[5].get("theme"),
            "#général : questions déjà posées, dans l'ordre, et dernier thème")
    verifie(set(etat["rubriques"]) == {"general", "economie"}, f"sondages trop anciens ou inconnus ignorés ({sorted(etat['rubriques'])})")
    eo = etat["en_cours"]
    verifie(len(eo) == 1 and eo[0]["message_id"] == ouvert and eo[0]["question_id"] == par_r["economie"][3]["id"]
            and fR.historique[SALON_ECO][-1]["poll"]["answers"][eo[0]["position_bonne"]]["poll_media"]["text"] == par_r["economie"][3]["choix"][par_r["economie"][3]["bonne"]],
            "sondage encore ouvert repris, avec la bonne réponse à révéler")
    verifie(any("reconstitué" in l and "3 question(s)" in l and "1 sondage(s) en cours" in l for l in LOGS), "reconstitution journalisée")
    # le sondage ouvert est révélé à sa clôture
    fR.sondages[ouvert] = (SALON_ECO, {"question": {"text": par_r["economie"][3]["question"]},
                                       "answers": fR.historique[SALON_ECO][-1]["poll"]["answers"]})
    etat["en_cours"][0]["fin"] = (DT.now(TZ.utc) - TD(minutes=1)).isoformat(); bot.ecrire_etat_quiz(E, etat)
    cR.options["quiz"] = dict(cR.options["quiz"], actif=False)
    await cR._tour_quiz(DT(2026, 12, 9, 10, 0))
    verifie(fR.envois and fR.envois[-1][0] == SALON_ECO and "Réponse du quiz" in fR.envois[-1][1]["content"], "sondage repris : réponse publiée à sa clôture")
    # boucle : reconstitution seulement si le fichier manque
    E.unlink(); cB, stB, fB = construire(plafonds=True); fB.historique = fR.historique
    cB.wait_until_ready = lambda: asyncio.sleep(0)
    t = asyncio.ensure_future(cB._boucle_quiz()); await asyncio.sleep(0.3); t.cancel()
    verifie(E.exists() and bot.lire_etat_quiz(E)["rubriques"].get("general", {}).get("utilisees") == [gq[4]["id"], gq[5]["id"]],
            "au démarrage, fichier absent : reconstitué avant le premier passage")
    bot.ecrire_etat_quiz(E, {"rubriques": {}, "jours": {}, "en_cours": []}); n = fB.lectures_historique
    cB2, stB2, fB2 = construire(plafonds=True); cB2.wait_until_ready = lambda: asyncio.sleep(0)
    t = asyncio.ensure_future(cB2._boucle_quiz()); await asyncio.sleep(0.3); t.cancel()
    verifie(fB2.lectures_historique == 0 and bot.lire_etat_quiz(E)["rubriques"] == {}, "fichier présent : rien n'est relu ni remplacé")
    # !quiz du matin : n'empêche pas le quiz programmé ; quiz de l'après-midi : le bloque
    E.unlink(); cK, stK, fK = construire(plafonds=True)
    fK.historique = {}; fC.historique, fC.votants = fK.historique, fK.votants
    aujourd_hui = bot.heure_locale_quiz({}).date()
    import zoneinfo
    paris = zoneinfo.ZoneInfo("Europe/Paris")
    sondage_hist(SALON_ECO, DT(aujourd_hui.year, aujourd_hui.month, aujourd_hui.day, 9, 0, tzinfo=paris).astimezone(TZ.utc), par_r["economie"][4], [], [], fini=False)
    sondage_hist(SALON_ARTS, DT(aujourd_hui.year, aujourd_hui.month, aujourd_hui.day, 16, 30, tzinfo=paris).astimezone(TZ.utc) - TD(days=1), par_r["arts"][4], [], [])
    sondage_hist(SALON_SOC, DT(aujourd_hui.year, aujourd_hui.month, aujourd_hui.day, 17, 30, tzinfo=paris).astimezone(TZ.utc), [q for q in qs if q["rubrique"] == "societe"][0], [], [], fini=False)
    await cK._reconstituer_etat_quiz(); jrs = bot.lire_etat_quiz(E)["jours"]
    verifie(str(SALON_ECO) not in jrs and jrs.get(str(SALON_SOC)) == aujourd_hui.isoformat()
            and jrs.get(str(SALON_ARTS)) == (aujourd_hui - TD(days=1)).isoformat(),
            "dernier jour : un !quiz de 9 h ne bloque pas le quiz de 13 h ; le quiz de 17 h 30 publié aujourd'hui n'est pas refait")

    print()
    print("RÉSULTAT :", "tout est conforme" if not ECHECS else f"{len(ECHECS)} échec(s) : {ECHECS}")
    return not ECHECS

ok = asyncio.run(main())
sys.exit(0 if ok else 1)
