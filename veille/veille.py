#!/usr/bin/env python3
"""Veille de la Gazette du mage : lit les flux de sources.json et écrit un condensé sans aucun LLM.

Tourne dans GitHub Actions (.github/workflows/veille.yml), qui publie le résultat sur la branche
« veille » du dépôt ; la session Claude le lit en un seul appel (gazette.py veille).
Bibliothèque standard uniquement.

  python3 veille.py --sortie DOSSIER [--sources sources.json] [--heures 72]
Produit DOSSIER/derniere.json (éléments complets) et DOSSIER/derniere.md (titres et liens) ;
DOSSIER/etat.md donne l'état de chaque source (ok, vide, erreur HTTP…).
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import email.utils
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = "Mozilla/5.0 (compatible; LZL-veille/1.0; +https://github.com/lazonelibre1-alt/magicien-fougueux)"
MAX_PAR_SOURCE = 25
UTC = dt.timezone.utc


def telecharger(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*", "Accept-Language": "fr,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def nettoyer(texte, n=None):
    if not texte:
        return ""
    t = re.sub(r"<[^>]+>", " ", texte)
    t = re.sub(r"\s+", " ", html.unescape(t)).strip()
    return (t[: n - 1] + "…") if n and len(t) > n else t


def lire_date(texte):
    if not texte:
        return None
    texte = texte.strip()
    try:
        d = email.utils.parsedate_to_datetime(texte)
    except (TypeError, ValueError, IndexError):
        d = None
    if d is None:
        try:
            d = dt.datetime.fromisoformat(texte.replace("Z", "+00:00"))
        except ValueError:
            m = re.match(r"(\d{4}-\d{2}-\d{2})", texte)
            d = dt.datetime.fromisoformat(m.group(1)) if m else None
    if d is not None and d.tzinfo is None:
        d = d.replace(tzinfo=UTC)
    return d.astimezone(UTC) if d else None


def local(tag):
    return tag.rsplit("}", 1)[-1].lower()


def enfant(el, *noms):
    for c in el:
        if local(c.tag) in noms:
            return c
    return None


def texte_de(el, *noms):
    c = enfant(el, *noms)
    return (c.text or "").strip() if c is not None and c.text else ""


def analyser_flux(octets):
    """RSS 2.0, Atom ou RDF → liste de {titre, url, date, resume}."""
    racine = ET.fromstring(octets)
    elements = [e for e in racine.iter() if local(e.tag) in ("item", "entry")]
    sortie = []
    for e in elements:
        titre = nettoyer(texte_de(e, "title"))
        url = texte_de(e, "link")
        if not url:  # Atom : <link href=… rel="alternate">
            liens = [c for c in e if local(c.tag) == "link"]
            alt = [c for c in liens if c.get("rel", "alternate") == "alternate"] or liens
            url = alt[0].get("href", "") if alt else ""
        if not url:
            guid = texte_de(e, "guid", "id")
            url = guid if guid.startswith("http") else ""
        date = lire_date(texte_de(e, "pubdate", "published", "updated", "date", "issued"))
        resume = nettoyer(texte_de(e, "description", "summary", "encoded", "content"), 600)
        if titre and url:
            sortie.append({"titre": titre, "url": url.strip(), "date": date, "resume": resume})
    return sortie


def lire_crossref(src, depuis):
    q = urllib.parse.urlencode({
        "filter": f"from-online-pub-date:{depuis.date().isoformat()}",
        "rows": "100", "sort": "published-online", "order": "desc",
        "select": "DOI,title,type,published-online,created,abstract,subtitle",
    })
    donnees = json.loads(telecharger(f"https://api.crossref.org/journals/{src['issn']}/works?{q}"))
    sortie = []
    for it in donnees["message"]["items"]:
        titre = nettoyer(" ".join(it.get("title") or []))
        if not titre:
            continue
        parts = (it.get("published-online") or {}).get("date-parts", [[None]])[0]
        date = (dt.datetime(*parts[:3], tzinfo=UTC) if parts and len(parts) >= 3 and parts[0]
                else lire_date((it.get("created") or {}).get("date-time")))
        doi = it["DOI"]
        genre = "actualité" if "/d41586-" in doi else "article"
        sortie.append({"titre": f"[{genre}] {titre}", "url": f"https://doi.org/{doi}", "date": date,
                       "resume": nettoyer(it.get("abstract"), 600)})
    return sortie


def lire_html(src):
    """Page HTML de liste : liens dont l'adresse correspond au motif (date inconnue). L'URL peut contenir
    {aujourdhui} / {hier} au format strftime de src["format_date"] (ex. « %Y/%B/%d »)."""
    maintenant = dt.datetime.now(UTC)
    urls = [src["url"]]
    if "{" in src["url"]:
        fmt = src.get("format_date", "%Y-%m-%d")
        urls = [src["url"].format(aujourdhui=maintenant.strftime(fmt).lower(),
                                  hier=(maintenant - dt.timedelta(days=1)).strftime(fmt).lower())]
        if "{hier}" not in src["url"]:
            urls.append(src["url"].format(aujourdhui=(maintenant - dt.timedelta(days=1)).strftime(fmt).lower()))
    sortie, vus, erreurs = [], set(), []
    for url in urls:
        try:
            page = telecharger(url).decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            erreurs.append(e)
            continue
        for href, texte in re.findall(r'<a\b[^>]*?href="([^"]+)"[^>]*>(.*?)</a>', page, re.S | re.I):
            lien = urllib.parse.urljoin(url, html.unescape(href))
            titre = nettoyer(texte)
            if re.search(src["motif"], lien) and len(titre) >= 25 and lien not in vus:
                vus.add(lien)
                sortie.append({"titre": titre, "url": lien, "date": None, "resume": ""})
    if not sortie and erreurs:
        raise erreurs[0]
    return sortie


def lire_source(src, depuis):
    try:
        if src["type"] == "html":
            elements = lire_html(src)
            limite = depuis
        elif src["type"] == "crossref":
            jours = src.get("jours", 3)
            elements = lire_crossref(src, dt.datetime.now(UTC) - dt.timedelta(days=jours))
            limite = dt.datetime.now(UTC) - dt.timedelta(days=jours)
        else:
            elements = analyser_flux(telecharger(src["url"]))
            limite = depuis
    except Exception as e:  # noqa: BLE001 — l'état de chaque source est rapporté, jamais bloquant
        code = getattr(e, "code", None)
        return src, [], f"erreur {code or type(e).__name__}: {str(e)[:120]}"
    recents = [x for x in elements if x["date"] is None or x["date"] >= limite]
    recents.sort(key=lambda x: x["date"] or dt.datetime.min.replace(tzinfo=UTC), reverse=True)
    etat = f"ok ({len(elements)} lus, {len(recents)} récents)" if elements else "vide ou illisible"
    return src, recents[:src.get("max", MAX_PAR_SOURCE)], etat


def resume_nature(url):
    """Résumé d'un article de Nature (balise dc.description de la page : résumé de l'article ou chapeau de l'actualité)."""
    m = re.search(r"([sd]41586-\d{3}-\d+-\w)", url)
    page = telecharger(f"https://www.nature.com/articles/{m.group(1)}").decode("utf-8", "replace")
    for nom in ("dc.description", "description", "og:description"):
        t = re.search(r'<meta[^>]+(?:name|property)="' + re.escape(nom) + r'"[^>]+content="([^"]*)"', page)
        if t and len(t.group(1)) > 40:
            return nettoyer(t.group(1), 1500)
    return ""


def enrichir(items, precedent, maximum=40):
    """Ajoute le résumé complet des articles Nature ; réutilise ceux du passage précédent."""
    anciens = {x["url"]: x.get("resume_long", "") for x in (precedent or {}).get("items", [])}
    a_lire = []
    for x in items:
        if not re.search(r"[sd]41586-", x["url"]):
            continue
        if anciens.get(x["url"]):
            x["resume_long"] = anciens[x["url"]]
        else:
            a_lire.append(x)
    a_lire = a_lire[:maximum]

    def lire(x):
        try:
            x["resume_long"] = resume_nature(x["url"])
        except Exception:  # noqa: BLE001
            x["resume_long"] = ""
    with cf.ThreadPoolExecutor(6) as ex:
        list(ex.map(lire, a_lire))
    return len(a_lire)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--sources", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources.json"))
    ap.add_argument("--heures", type=int, default=72)
    ap.add_argument("--precedent", help="derniere.json du passage précédent (réutilise les résumés Nature)")
    a = ap.parse_args()
    sources = json.load(open(a.sources, encoding="utf-8"))["sources"]
    maintenant = dt.datetime.now(UTC)
    depuis = maintenant - dt.timedelta(hours=a.heures)
    os.makedirs(a.sortie, exist_ok=True)

    with cf.ThreadPoolExecutor(8) as ex:
        resultats = list(ex.map(lambda s: lire_source(s, depuis), sources))

    vus, items, etats = set(), [], []
    for src, elements, etat in resultats:
        etats.append((src, etat))
        for x in elements:
            m = re.search(r"([sd]41586-\d{3}-\d+-\w)", x["url"])  # même article Nature : DOI ou nature.com
            cle = m.group(1) if m else x["url"].split("?")[0].rstrip("/")
            if cle in vus:
                continue
            vus.add(cle)
            items.append({"rubrique": src["rubrique"], "source": src["nom"], "titre": x["titre"], "url": x["url"],
                          "date": x["date"].isoformat(timespec="minutes") if x["date"] else None,
                          "resume": x["resume"]})

    precedent = None
    if a.precedent and os.path.exists(a.precedent):
        try:
            precedent = json.load(open(a.precedent, encoding="utf-8"))
        except ValueError:
            precedent = None
    lus = enrichir(items, precedent)
    etats.append(({"nom": "Résumés Nature (pages d'articles)", "rubrique": "-"},
                  f"ok ({lus} lus ce passage, {sum(1 for x in items if x.get('resume_long'))} disponibles)"))

    ok = sum(1 for s, e in etats if e.startswith("ok") and s["rubrique"] != "-")
    entete = {"genere": maintenant.isoformat(timespec="minutes"), "heures": a.heures,
              "sources_ok": ok, "sources_total": len(sources)}
    with open(os.path.join(a.sortie, "derniere.json"), "w", encoding="utf-8") as f:
        json.dump({**entete, "etats": {s["nom"]: e for s, e in etats}, "items": items}, f, ensure_ascii=False, indent=0)

    lignes = [f"# Veille du {maintenant:%Y-%m-%d %H:%M} UTC : {len(items)} éléments de moins de {a.heures} h "
              f"({ok}/{len(sources)} sources lues)"]
    for rub in ("international", "economie", "sciences", "tech"):
        lignes.append(f"\n## {rub}")
        for src, elements, etat in resultats:
            if src["rubrique"] != rub:
                continue
            mes = [x for x in items if x["source"] == src["nom"]]
            if not mes:
                continue
            lignes.append(f"### {src['nom']}")
            for x in mes:
                d = dt.datetime.fromisoformat(x["date"]).strftime("%d/%m %H:%M") if x["date"] else "??/??"
                lignes.append(f"- {d} {x['titre']} — {x['url']}")
    with open(os.path.join(a.sortie, "derniere.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lignes) + "\n")
    with open(os.path.join(a.sortie, "etat.md"), "w", encoding="utf-8") as f:
        f.write(f"# État des sources, {maintenant:%Y-%m-%d %H:%M} UTC\n\n")
        f.write("\n".join(f"- {s['nom']} : {e}" for s, e in etats) + "\n")
    print(lignes[0])
    for s, e in etats:
        print(f"  {s['nom']} : {e}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
