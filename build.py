#!/usr/bin/env python3
"""Baut die Website nach _site/.

  python3 build.py                 baut mit den gespeicherten Versionen
  python3 build.py --versionen     holt vorher die Versionen von GitHub

Braucht nur Python 3, keine weiteren Pakete.
"""
import hashlib, html, json, os, re, shutil, struct, sys, urllib.request
from pathlib import Path

import suche

W = Path(__file__).resolve().parent
ZIEL = W / "_site"
DATEN = json.loads((W / "projekte.json").read_text("utf-8"))
SEITE, PROJEKTE = DATEN["seite"], DATEN["projekte"]
STAND = W / "versionen.json"
GH = SEITE["github"]
MONATE = "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split()
esc = html.escape
SPRACHEN = ("de", "en")  # Deutsch ist die Quelle, Übersetzungen liegen in sprachen/<kürzel>/


# ---------- Sprachen ----------
class Sprache:
    """Gibt zu jedem deutschen Text die Übersetzung. Fehlende werden gesammelt und am Ende gemeldet."""
    def __init__(self, kuerzel):
        self.k, self.fehlt, self.benutzt, self.buch = kuerzel, [], set(), {}
        if kuerzel != "de":
            for f in sorted((W / "sprachen" / kuerzel).glob("*.json")):
                self.buch[f.stem] = json.loads(f.read_text("utf-8"))

    def text(self, t, datei="_allgemein"):
        if self.k == "de" or not re.search(r"[A-Za-zÄÖÜäöüß]", t):
            return t
        kern = re.sub(r"\s+", " ", t.strip()) if t.strip() else t
        for d in (datei, "_allgemein"):
            if kern in self.buch.get(d, {}):
                self.benutzt.add((d, kern))
                neu = self.buch[d][kern]
                vor, nach = t[:len(t) - len(t.lstrip())], t[len(t.rstrip()):]
                return t if neu == "=" else vor + neu + nach
        if (datei, kern) not in self.fehlt:
            self.fehlt.append((datei, kern))
        return t

    def link(self, u):
        return self.buch.get("_links", {}).get(u, u)

    def seite(self, t, datei):
        """Übersetzt eine ganze Seite: sichtbaren Text, Beschreibungen, Links und T('...') in Skripten."""
        if self.k == "de":
            return re.sub(r"\bT\('([^']*)'\)", r"'\1'", t)
        aus = []
        for teil in re.split(r"(<script>.*?</script>|<[^>]+>|\{\{.*?\}\})", t, flags=re.S):
            if teil.startswith("<script>"):
                teil = re.sub(r"\bT\('([^']*)'\)", lambda m: json.dumps(self.text(m[1], datei), ensure_ascii=False).replace('"', "'") if "'" not in self.text(m[1], datei) else json.dumps(self.text(m[1], datei), ensure_ascii=False), teil)
            elif teil.startswith("<"):
                teil = re.sub(r'\b(alt|aria-label|placeholder|data-i|data-t)="([^"]+)"', lambda m: f'{m[1]}="{self.text(m[2], datei)}"', teil)
                teil = re.sub(r'href="(http[^"]+)"', lambda m: f'href="{self.link(m[1])}"', teil)
            elif teil.startswith("{{"):
                name, _, rest = teil[2:-2].partition(":")
                if rest:
                    a = rest.split("|")
                    ab = 0 if name == "download" else 1
                    teil = "{{" + name + ":" + "|".join(x if i < ab else self.text(x, datei) for i, x in enumerate(a)) + "}}"
            else:
                teil = self.text(teil, datei)
            aus.append(teil)
        return "".join(aus)


L = Sprache("de")


def T(t):
    return L.text(t)


def sprachwahl(ziel):
    """DE / EN. ziel ist der Weg zur selben Seite in der anderen Sprache."""
    o = []
    for k, name in (("de", "Deutsch"), ("en", "English")):
        if k == L.k:
            o.append(f'<b aria-current="true" aria-label="{name}">{k.upper()}</b>')
        else:
            o.append(f'<a href="{ziel}" lang="{k}" hreflang="{k}" aria-label="{name}" onclick="try{{localStorage.sprache=\'{k}\'}}catch{{}}">{k.upper()}</a>')
    sonne = '<svg class="sonne" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.6"/><path d="M12 1v4M12 19v4M1 12h4M19 12h4M4.2 4.2l2.8 2.8M17 17l2.8 2.8M4.2 19.8L7 17M17 7l2.8-2.8" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>'
    mond = '<svg class="mond" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 14.6A9 9 0 1 1 9.4 3.5a7.2 7.2 0 0 0 11.1 11.1z"/></svg>'
    o.append(f'<button type="button" onclick="modusWechsel()" aria-label="{T("Hell oder dunkel umschalten")}" title="{T("Hell oder dunkel")}">{sonne}{mond}</button>')
    return f'<div class="spr">{"".join(o)}</div>'


# ---------- Versionen ----------
def hole_versionen():
    """Liest je Projekt die neueste fertige Version und die neueste Beta."""
    alt = json.loads(STAND.read_text("utf-8")) if STAND.exists() else {}
    kopf = {"Accept": "application/vnd.github+json", "User-Agent": "schrotty74-website"}
    if os.environ.get("GITHUB_TOKEN"):
        kopf["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    konto = GH.rsplit("/", 1)[1]
    for p in PROJEKTE:
        if p.get("ohne_version"):  # Sammlung mit mehreren Apps: eine einzelne Nummer wäre irreführend
            continue
        url = f"https://api.github.com/repos/{konto}/{p['repo']}/releases?per_page=30"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=kopf), timeout=20) as r:
                liste = [x for x in json.load(r) if not x["draft"]]
        except Exception as f:
            print(f"  {p['name']}: nicht erreichbar, alter Stand bleibt ({f})")
            continue
        neu = {}
        for x in sorted(liste, key=lambda x: x["published_at"], reverse=True):
            art = "beta" if x["prerelease"] else "final"
            if art in neu:
                continue
            d = {"version": x["tag_name"], "datum": x["published_at"][:10], "url": x["html_url"]}
            for a in x["assets"]:
                for endung in ("dmg", "zip", "ipk"):
                    if a["name"].lower().endswith("." + endung):
                        d.setdefault(endung, a["browser_download_url"])
            neu[art] = d
        alt[p["slug"]] = neu
    STAND.write_text(json.dumps(alt, indent=2, ensure_ascii=False) + "\n", "utf-8")


def nummer(v):
    """e2Atlas: v1.0.0-final -> 1.0.0, boxsysteminfo-v0.1.11 -> 0.1.11"""
    m = re.search(r"\d+(\.\d+)+(-beta[\w.]*)?", v)
    t = m.group(0) if m else v
    t = re.sub(r"-beta\.(\d+)", r" Beta \1", t)
    return t.replace("-beta", " Beta")


def datum(d):
    j, m, t = d.split("-")
    if L.k == "en":
        return f"{int(t)} {'January February March April May June July August September October November December'.split()[int(m) - 1]} {j}"
    return f"{int(t)}. {MONATE[int(m) - 1]} {j}"


# ---------- Bausteine ----------
def groesse(pfad):
    """Breite und Höhe einer WebP-Datei, damit beim Laden nichts springt."""
    b = pfad.read_bytes()[:40]
    if b[12:16] == b"VP8X":
        return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if b[12:16] == b"VP8L":
        n = struct.unpack("<I", b[21:25])[0]
        return (n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1
    w, h = struct.unpack("<HH", b[26:30])
    return w & 0x3FFF, h & 0x3FFF


def bild(name, alt, klasse="", sofort=False):
    datei = name if "." in name else name + ".webp"
    ordner, _, rest = datei.partition("/")
    if L.k != "de" and (W / f"assets/img/{ordner}/{L.k}/{rest}").exists():
        datei = f"{ordner}/{L.k}/{rest}"
    pfad = W / "assets/img" / datei
    if not pfad.exists():
        sys.exit(f"Bild fehlt: {pfad}")
    masse = "" if datei.endswith("svg") else ' width="%d" height="%d"' % groesse(pfad)
    nacht = datei.rsplit(".", 1)[0] + "-dunkel.webp"  # eigenes Bild für den Dunkelmodus, wenn vorhanden
    vor, nach = "", ""
    if (W / "assets/img" / nacht).exists():
        vor, nach = f'<picture><source srcset="../assets/img/{nacht}" media="(prefers-color-scheme:dark)" data-nur="dunkel">', "</picture>"
    return (f'{vor}<img src="../assets/img/{datei}" alt="{esc(alt)}"{masse}'
            f'{" class=" + chr(34) + klasse + chr(34) if klasse else ""}{"" if sofort else " loading=" + chr(34) + "lazy" + chr(34)}>{nach}')


def zoom(name, alt, unterschrift=""):
    """Bild, das sich beim Antippen groß öffnet."""
    u = f"<figcaption>{esc(unterschrift)}</figcaption>" if unterschrift else ""
    b = bild(name, alt)
    return f'<figure><a class="zoom" href="{re.search('src="([^"]+)', b)[1]}">{b}</a>{u}</figure>'


def schriftregel(name, familie=None, datei=None):
    breite = "font-stretch:60% 130%;" if name in ("archivo", "saira", "instrument-sans", "encode-sans", "tektur") else ""
    gewicht = "400" if name == "lilita-one" else "100 900"
    return (f'@font-face{{font-family:"{familie or name}";src:url(../assets/fonts/{datei or name}.woff2) format("woff2");'
            f"font-weight:{gewicht};{breite}font-display:swap}}")


def kopf(titel, beschreibung, farbe, pfad, anders, extra="", dunkel="#0e0f11", daten=None):
    extra += suche.meta(SEITE, L.k, pfad, daten)
    extra += "".join(f'<link rel="alternate" hreflang="{h}" href="{suche.adresse(SEITE, h, pfad)}">\n' for h in ("de", "en", "x-default"))
    if L.k == "de":  # Wer keinen deutschen Browser hat, landet auf Englisch. Die eigene Wahl geht vor.
        extra += ("<script>try{const s=localStorage.sprache;if(s?s==='en':!/^de/i.test(navigator.language)&&!/bot|crawl|spider/i.test(navigator.userAgent))"
                  f"location.replace('{anders}'+location.hash)}}catch{{}}</script>\n")
    return (f'<!DOCTYPE html>\n<html lang="{L.k}">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{esc(titel)}</title>\n'
            f'<meta name="description" content="{esc(beschreibung)}">\n<meta name="color-scheme" content="light dark">\n<meta name="theme-color" content="{farbe}" media="(prefers-color-scheme:light)" data-nur="hell">\n<meta name="theme-color" content="{dunkel}" media="(prefers-color-scheme:dark)" data-nur="dunkel">\n'
            f'<meta property="og:title" content="{esc(titel)}">\n<meta property="og:description" content="{esc(beschreibung)}">\n'
            f"{extra}")


def anderswo(p):
    return f'../en/{p["slug"]}/index.html' if L.k == "de" else f'../../{p["slug"]}/index.html'


def navi(p):
    start = f'<a href="{L.link(p["start"])}">{T(p.get("kurzwort") or p["startwort"])}</a>' if p.get("start") else '<a href="#download">Download</a>'
    return (f'<nav class="top" aria-label="{T("Seite")}"><a href="../index.html">{T("Alle Projekte")}</a><span></span>'
            f'<a class="gh" href="{GH}/{p["repo"]}">GitHub</a>{start}{sprachwahl(anderswo(p))}</nav>')


def knoepfe(p, v):
    k = []
    if p.get("start"):
        k.append(f'<a class="btn" href="{L.link(p["start"])}">{T(p["startwort"])}</a>')
    d = v.get("final") or v.get("beta") or {}
    namen = {"dmg": T("DMG laden"), "zip": T("ZIP laden"), "ipk": T("IPK laden")}
    for e in ("dmg", "zip", "ipk"):
        if d.get(e) and not (e == "ipk" and d.get("dmg")):
            k.append(f'<a class="btn{" zwei" if k else ""}" href="{d[e]}">{namen[e]}</a>')
    return "".join(k)


def download(p, v, titel=None):
    """Der Download-Teil. Aufbau ist überall gleich, das Aussehen bestimmt die Seite."""
    f, b = v.get("final"), v.get("beta")
    repo = f'{GH}/{p["repo"]}'
    zeilen = []
    satz = lambda s, d: T(s).replace("#V", nummer(d["version"])).replace("#D", datum(d["datum"]))
    if f or b:
        zeilen.append(f'<p class="ver">{satz("Version #V vom #D", f or b)}</p>')
    ersatz = f'<a class="btn" href="{(f or b or {"url": repo})["url"]}">{T("Auf GitHub ansehen")}</a>'
    zeilen.append(f'<p class="btns">{knoepfe(p, v) or ersatz}</p>')
    if f and b and b["datum"] > f["datum"]:
        zeilen.append(f'<p>{satz("Neuer, aber noch im Test: <a>#V</a> vom #D.", b)}</p>'.replace("<a>", f'<a href="{b["url"]}">'))
    hilfe = ""
    if (f or b or {}).get("dmg"):
        hilfe = (f'<details><summary>{T("macOS blockiert den ersten Start?")}</summary><p>'
                 + T("Die App ist nicht von Apple notarisiert. Versuche einmal, sie zu öffnen. Gehe dann in den Systemeinstellungen zu „Datenschutz &amp; Sicherheit“, "
                     "scrolle zu „Sicherheit“ und klicke auf „Dennoch öffnen“. Mach das nur mit einem Download von der offiziellen GitHub-Seite.")
                 + "</p></details>")
    alle = f'<a href="{repo}/releases">{T("Alle Versionen und Prüfsummen")}</a>' if (f or b) else f'<a href="{repo}">{T("Quellcode auf GitHub")}</a>'
    return (f'<section class="dl" id="download"><div><h2>{titel or T("# laden").replace("#", p["name"])}</h2>{"".join(zeilen)}</div>'
            f'<dl><dt>{T("Voraussetzungen")}</dt><dd>{esc(T(p["braucht"]))}</dd><dt>{T("Lizenz")}</dt><dd>{p["lizenz"]}, {T("Quellcode offen")}</dd>'
            f'<dt>{T("Mehr")}</dt><dd>{alle}</dd></dl>{hilfe}</section>')


def fuss(p=None, hoch="../"):
    n = ""
    if p:
        q = PROJEKTE[(PROJEKTE.index(p) + 1) % len(PROJEKTE)]
        n = (f'<a class="next" href="../{q["slug"]}/index.html" style="--nb:{q["farbe"]};--nt:{q["text"]};--nbd:{q["dunkel"]};--ntd:{q["dunkeltext"]}">'
             f'<small>{T("Nächstes Projekt")}</small><b style="font-family:\'n-{q["slug"]}\',sans-serif;{q["namenstil"]}">{q["name"]}</b><span>{esc(T(q["kurz"]))}</span></a>')
    return (f'{n}<footer class="foot"><p>{T("Entwickelt von Schrotty74.")}</p><p>'
            f'<a href="{GH}">GitHub</a>'
            f'<a href="{hoch}impressum/index.html">{T("Impressum")}</a><a href="{hoch}datenschutz/index.html">{T("Datenschutz")}</a></p></footer>')


def namensschrift(p):
    klein = f'namen/{p["slug"]}'
    datei = klein if (W / f"assets/fonts/{klein}.woff2").exists() else p["schrift"]
    return schriftregel(p["schrift"], "n-" + p["slug"], datei)


# ---------- Seiten ----------
def fuelle(text, p, v):
    def ersetze(m):
        name, _, rest = m.group(1).partition(":")
        teile = [t.strip() for t in rest.split("|")] if rest else []
        if name == "navi": return navi(p)
        if name == "download": return download(p, v, *teile)
        if name == "fuss": return fuss(p)
        if name == "knoepfe": return knoepfe(p, v)
        if name == "bild": return bild(*teile)
        if name == "bild!": return bild(*teile, sofort=True)
        if name == "zoom": return zoom(*teile)
        if name == "version": return nummer((v.get("final") or v.get("beta") or {"version": ""})["version"])
        if name in p: return str(p[name])
        sys.exit(f"Unbekannter Platzhalter in {p['slug']}: {m.group(0)}")
    return re.sub(r"\{\{(.+?)\}\}", ersetze, text, flags=re.S)


def abschluss(text, tief):
    # Dunkle Farben in ein eigenes <style> legen, damit der Schalter sie an- und ausschalten kann
    dunkel = "html{--aussen:#08090b}.next{background:var(--nbd);color:var(--ntd)}"
    if "rechtliches.css" in text:
        dunkel += ":root{--bg:#0e0f11;--fg:#f3f3f1}"
    m = re.search(r"/\* Dunkelmodus \*/\n@media\(prefers-color-scheme:dark\)\{\n(.*?)\n\}\n(?=</style>)", text, re.S)
    if m:
        dunkel += "\n" + m[1]
        text = text.replace(m[0], "")
    text = text.replace("</head>", f'<style media="(prefers-color-scheme:dark)" data-nur="dunkel">{dunkel}</style>\n<script>\n{(W / "assets/modus.js").read_text("utf-8")}</script>\n</head>', 1)
    """Wählt Bilder der Sprache, wo es sie gibt, und setzt die Wege zu den gemeinsamen Dateien."""
    if L.k != "de":
        def b(m):
            return m[0] if not (W / f"assets/img/{m[1]}/{L.k}/{m[2]}").exists() else f"assets/img/{m[1]}/{L.k}/{m[2]}"
        text = re.sub(r"assets/img/([\w-]+)/([\w.-]+)", b, text)
        if tief:
            text = text.replace("../assets/", "../../assets/")
    elif not tief:
        text = text.replace("../assets/", "assets/")
    # Prüfwert hinter dem Dateinamen: Nach einer Änderung laden Browser die Datei sofort neu, statt alte und neue Teile zu mischen.
    text = re.sub(r'(assets/([\w-]+\.(?:css|js)))"', lambda m: f'{m[1]}?{hashlib.sha256((W / "assets" / m[2]).read_bytes()).hexdigest()[:8]}"', text)
    return text


def baue_rechtliches(ziel):
    """Impressum und Datenschutz. Name, Ort, E-Mail und Stand kommen aus projekte.json."""
    for slug in ("impressum", "datenschutz"):
        rumpf = L.seite((W / f"seiten/_{slug}.html").read_text("utf-8"), "_" + slug)
        anders = f"../en/{slug}/index.html" if L.k == "de" else f"../../{slug}/index.html"
        mail = f'<a href="mailto:{SEITE["email"]}">{SEITE["email"]}</a>'
        for a, b in (("{{navi}}", f'<nav class="top" aria-label="{T("Seite")}"><a href="../index.html">{T("Alle Projekte")}</a><span></span>{sprachwahl(anders)}</nav>'),
                     ("{{streifen}}", '<div class="streifen" aria-hidden="true">' + "".join(f'<i style="background:{p["farbe"]}"></i>' for p in PROJEKTE) + "</div>"),
                     ("{{name}}", SEITE["name"]), ("{{ort}}", T(SEITE["ort"])), ("{{email}}", mail),
                     ("{{stand}}", datum(SEITE["rechtliches_stand"])), ("{{fuss}}", fuss())):
            rumpf = rumpf.replace(a, b)
        titel = T({"impressum": "Impressum", "datenschutz": "Datenschutz"}[slug])
        doc = (kopf(f"{titel}, Schrotty74", T("Angaben zur Website von Schrotty74."), "#ffffff", slug + "/", anders, '<link rel="icon" href="../assets/favicon.svg">\n')
               + '<link rel="stylesheet" href="../assets/basis.css">\n<link rel="stylesheet" href="../assets/rechtliches.css">\n<style>' + schriftregel("archivo") + "</style>\n</head>\n<body>\n" + rumpf.strip() + "\n</body>\n</html>\n")
        (ziel / slug).mkdir(parents=True)
        (ziel / slug / "index.html").write_text(abschluss(doc, True), "utf-8")


def baue_sprache(versionen):
    ziel = ZIEL if L.k == "de" else ZIEL / L.k
    for p in PROJEKTE:
        quelle = (W / "seiten" / f'{p["slug"]}.html').read_text("utf-8")
        stil, _, rumpf = quelle.partition("</style>")
        rumpf = L.seite(rumpf, p["slug"])
        weitere = re.findall(r"/\* schrift: ([\w-]+) \*/", stil)
        q = PROJEKTE[(PROJEKTE.index(p) + 1) % len(PROJEKTE)]
        schriften = "".join(schriftregel(s) for s in [p["schrift"], *weitere]) + namensschrift(q)
        ic = next((f"{p['slug']}/icon.{e}" for e in ("webp", "svg") if (W / f"assets/img/{p['slug']}/icon.{e}").exists()), None)
        extra = f'<link rel="icon" href="../assets/img/{ic}">\n' if ic else '<link rel="icon" href="../assets/favicon.svg">\n'
        extra += f'<link rel="preload" href="../assets/fonts/{p["schrift"]}.woff2" as="font" type="font/woff2" crossorigin>\n'
        v = versionen.get(p["slug"], {})
        daten = suche.projektdaten(SEITE, p, T(p["kurz"]), nummer((v.get("final") or v.get("beta"))["version"]) if v else "")
        doc = (kopf(f'{p["name"]}: {T(p["suchtitel"])}', T(p["kurz"]), p["farbe"], p["slug"] + "/", anderswo(p), extra, p["dunkel"], daten)
               + f'<link rel="stylesheet" href="../assets/basis.css">\n<style>{schriften}</style>\n'
               + fuelle(stil, p, {}) + "</style>\n</head>\n<body>\n" + fuelle(rumpf.strip(), p, v)
               + '\n<script src="../assets/basis.js" defer></script>\n</body>\n</html>\n')
        (ziel / p["slug"]).mkdir(parents=True)
        (ziel / p["slug"] / "index.html").write_text(abschluss(doc, True), "utf-8")
    baue_rechtliches(ziel)
    start = (W / "seiten/_start.html").read_text("utf-8")
    stil, _, rumpf = start.partition("</style>")
    rumpf = L.seite(rumpf, "_start")
    zeilen = []
    for i, p in enumerate(PROJEKTE):
        v = versionen.get(p["slug"], {})
        ver = nummer((v.get("final") or v.get("beta") or {"version": ""})["version"]) if v else ""
        b = (f'<i class="sprite" style="background-image:url(../assets/img/{p["bild"]}.webp)"></i>' if p.get("sprite")
             else bild(p["bild"], "", sofort=i < 3))
        zeilen.append(f'<li data-t="{" ".join(p["tags"])}"><a class="band{" gross" if p.get("gross") else " lang" if len(p["name"]) > 14 else ""}" href="{p["slug"]}/index.html" '
                      f'style="--b:{p["farbe"]};--t:{p["text"]};--bd:{p["dunkel"]};--td:{p["dunkeltext"]}"><span class="wort"><b style="font-family:\'n-{p["slug"]}\',sans-serif;{p["namenstil"]}">{p["name"]}</b>'
                      f'<span>{esc(T(p["kurz"]))}</span><small>{T(p["art"])}{" " + ver if ver else ""}</small></span><span class="pic">{b}</span></a></li>')
    anders = "en/index.html" if L.k == "de" else "../index.html"
    for a, b in (("{{projekte}}", "\n".join(zeilen)), ("{{fuss}}", fuss(hoch="")), ("{{anzahl}}", str(len(PROJEKTE))), ("{{sprache}}", sprachwahl(anders))):
        rumpf = rumpf.replace(a, b)
    doc = (kopf(T("Schrotty74: kostenlose Mac-Apps, Spiele und TV-Werkzeuge"), T("Mac-Apps, Browserspiele und TV-Werkzeuge von Schrotty74. Quelloffen und ohne Registrierung."), "#ffffff", "", anders,
                '<link rel="icon" href="../assets/favicon.svg">\n', daten={"@type": "WebSite", "name": SEITE["titel"]})
           + '<link rel="stylesheet" href="../assets/basis.css">\n<style>' + schriftregel("archivo") + "".join(namensschrift(p) for p in PROJEKTE)
           + "</style>\n" + stil + "</style>\n</head>\n<body>\n" + rumpf.strip() + "\n</body>\n</html>\n")
    (ziel / "index.html").write_text(abschluss(doc, False), "utf-8")


def baue():
    global L
    versionen = json.loads(STAND.read_text("utf-8")) if STAND.exists() else {}
    shutil.rmtree(ZIEL, ignore_errors=True)
    shutil.copytree(W / "assets", ZIEL / "assets")
    (ZIEL / ".nojekyll").touch()
    fehler = 0
    for k in SPRACHEN:
        L = Sprache(k)
        baue_sprache(versionen)
        for datei, t in L.fehlt:
            print(f"Übersetzung fehlt in sprachen/{k}/{datei}.json:\n  {t}")
        for datei, buch in L.buch.items():
            for t in buch:
                if datei != "_links" and (datei, t) not in L.benutzt:
                    print(f"Nicht mehr gebraucht in sprachen/{k}/{datei}.json:\n  {t}")
        fehler += len(L.fehlt)
    if fehler:
        sys.exit(f"Abbruch: {fehler} Übersetzungen fehlen.")
    (ZIEL / "sitemap.xml").write_text(suche.sitemap(SEITE, [""] + [p["slug"] + "/" for p in PROJEKTE] + ["impressum/", "datenschutz/"]), "utf-8")
    (ZIEL / "404.html").write_text(suche.fehlerseite(SEITE), "utf-8")
    print(f"Fertig: {len(PROJEKTE)} Projektseiten und die Übersicht, je auf {' und '.join(s.upper() for s in SPRACHEN)}, liegen in _site/")


if __name__ == "__main__":
    if "--versionen" in sys.argv:
        hole_versionen()
    baue()
