"""Test hors réseau de veille.py : python3 -I veille/tests/test_veille.py"""
import datetime as dt, json, os, sys, tempfile
ici = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ici))
import veille as V
now = dt.datetime.now(dt.timezone.utc); r = lambda h: now - dt.timedelta(hours=h)
rss = f"""<?xml version="1.0"?><rss version="2.0"><channel><title>T</title>
<item><title>Récent &amp; important</title><link>https://ex.org/a</link><pubDate>{r(5).strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate><description>&lt;p&gt;Résumé &lt;b&gt;HTML&lt;/b&gt;&lt;/p&gt;</description></item>
<item><title>Ancien</title><link>https://ex.org/b</link><pubDate>{r(200).strftime('%a, %d %b %Y %H:%M:%S GMT')}</pubDate></item>
</channel></rss>""".encode()
atom = f"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Atom un</title>
<link rel="alternate" href="https://ex.org/c"/><updated>{r(2).isoformat().replace('+00:00','Z')}</updated><summary>S</summary></entry></feed>""".encode()
rdf = f"""<?xml version="1.0"?><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns="http://purl.org/rss/1.0/" xmlns:dc="http://purl.org/dc/elements/1.1/">
<item><title>RDF un</title><link>https://ex.org/d</link><dc:date>{r(1).isoformat()}</dc:date></item>
<item><title>Doublon</title><link>https://ex.org/a?utm=1</link><dc:date>{r(1).isoformat()}</dc:date></item></rdf:RDF>""".encode()
cr = json.dumps({"message": {"items": [
  {"DOI": "10.1038/s41586-026-11111-x", "title": ["Un <i>article</i>"], "published-online": {"date-parts": [[now.year, now.month, now.day]]}},
  {"DOI": "10.1038/d41586-026-02222-y", "title": ["Une actu"], "created": {"date-time": r(3).isoformat()}}]}}).encode()
flux = {"https://f/rss": rss, "https://f/atom": atom, "https://f/rdf": rdf}
def faux(url, timeout=25):
    if url in flux: return flux[url]
    if "crossref" in url: assert "0028-0836" in url; return cr
    if url.startswith("https://f/liste/"):
        assert url.endswith(now.strftime("%Y/%B/%d").lower()) or url.endswith((now - dt.timedelta(days=1)).strftime("%Y/%B/%d").lower()), url
        return ('<a href="/news/AB12/un-titre.html">Un titre de communiqué assez long pour compter</a>'
                '<a href="/menu">Menu</a><a class="x" href="https://autre.org/news/ZZ/">Lien externe hors motif ici</a>').encode()
    if url.startswith("https://www.nature.com/articles/"):
        return b'<meta name="dc.description" content="Un r&#233;sum&#233; complet de l\'article, assez long pour compter comme r&#233;sum&#233;."/>'
    if url == "https://f/html": return b"<html><body>bloque</body></html><p>"
    raise V.urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
V.telecharger = faux
src = {"sources": [{"nom": "R", "rubrique": "international", "type": "rss", "url": "https://f/rss"},
  {"nom": "A", "rubrique": "economie", "type": "rss", "url": "https://f/atom"},
  {"nom": "D", "rubrique": "international", "type": "rss", "url": "https://f/rdf"},
  {"nom": "N", "rubrique": "sciences", "type": "crossref", "issn": "0028-0836"},
  {"nom": "H", "rubrique": "tech", "type": "rss", "url": "https://f/html"},
  {"nom": "L", "rubrique": "sciences", "type": "html", "url": "https://f/liste/{aujourdhui}", "format_date": "%Y/%B/%d", "motif": "f/news/[A-Z0-9]+/"},
  {"nom": "X", "rubrique": "tech", "type": "rss", "url": "https://f/403"}]}
d = tempfile.mkdtemp(); p = os.path.join(d, "s.json"); json.dump(src, open(p, "w"))
sys.argv = ["veille.py", "--sortie", d, "--sources", p]; code = V.main()
j = json.load(open(os.path.join(d, "derniere.json"))); md = open(os.path.join(d, "derniere.md")).read()
titres = [i["titre"] for i in j["items"]]
ok = True
def v(c, m):
    global ok; print(("ok  " if c else "ÉCHEC ") + m); ok &= c
v(code == 0, "code de retour 0")
v("Récent & important" in titres and "Ancien" not in titres, "filtre des 72 h et entités HTML")
v(j["items"][titres.index("Récent & important")]["resume"] == "Résumé HTML", "résumé débarrassé du HTML")
v("Atom un" in titres and "RDF un" in titres, "Atom et RDF")
v("Doublon" not in titres, "doublon d'URL écarté")
v("[article] Un article" in titres and "[actualité] Une actu" in titres, "Crossref : articles et actualités Nature")
v("erreur 403" in j["etats"]["X"] and "erreur" in j["etats"]["H"], f"sources en échec rapportées ({j['etats']['H']})")
v(j["sources_ok"] == 5, "5 sources lues sur 7")
v([i["url"] for i in j["items"] if i["source"] == "L"] == ["https://f/news/AB12/un-titre.html"], "page HTML : liens filtrés, dédoublonnés sur deux jours")
nat = [i for i in j["items"] if "41586" in i["url"]]
v(len(nat) == 2 and all(i.get("resume_long", "").startswith("Un résumé complet") for i in nat), "résumés Nature récupérés")
v("Résumés Nature (pages d'articles)" in j["etats"], "état des résumés rapporté")
v("## international" in md and "https://ex.org/c" in md, "condensé Markdown")
print("TOUS LES TESTS PASSENT" if ok else "ÉCHEC"); sys.exit(not ok)
