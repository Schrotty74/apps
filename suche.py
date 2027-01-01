"""Alles für Suchmaschinen und geteilte Links. Wird von build.py benutzt."""
import json
from pathlib import Path

W = Path(__file__).resolve().parent
ARTEN = {  # Art in projekte.json -> Typ nach schema.org, Kategorie, System
    "Mac-App": ("SoftwareApplication", "UtilitiesApplication", "macOS"),
    "Web-App": ("WebApplication", "UtilitiesApplication", "Browser"),
    "Browserspiel": (["VideoGame", "WebApplication"], "GameApplication", "Browser"),
    "Sammlung": ("CollectionPage", None, None),
}


def adresse(seite, sprache, pfad):
    return f'{seite["adresse"]}/{"en/" if sprache == "en" else ""}{pfad}'


def teilbild(seite, slug):
    """Vorschaubild für geteilte Links. Ohne eigenes Bild gilt das der Übersicht."""
    datei = slug if (W / f"assets/teilen/{slug}.jpg").exists() else "start"
    return f'{seite["adresse"]}/assets/teilen/{datei}.jpg'


def meta(seite, sprache, pfad, daten=None):
    """Gültige Adresse, Vorschaubild und strukturierte Angaben für den Kopf einer Seite."""
    url, bild = adresse(seite, sprache, pfad), teilbild(seite, pfad.strip("/") or "start")
    t = (f'<link rel="canonical" href="{url}">\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="{seite["titel"]}">\n'
         f'<meta property="og:url" content="{url}">\n<meta property="og:locale" content="{"de_AT" if sprache == "de" else "en_US"}">\n'
         f'<meta property="og:image" content="{bild}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
         '<meta name="twitter:card" content="summary_large_image">\n')
    if not pfad and sprache == "de" and seite.get("google"):
        t += f'<meta name="google-site-verification" content="{seite["google"]}">\n'
    if daten:
        daten = {"@context": "https://schema.org", **daten, "url": url, "image": bild, "inLanguage": sprache}
        t += '<script type="application/ld+json">' + json.dumps(daten, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    return t


def projektdaten(seite, p, kurz, version):
    typ, kategorie, system = ARTEN[p["art"]]
    d = {"@type": typ, "name": p["name"], "description": kurz, "author": {"@type": "Person", "name": seite["titel"], "url": seite["github"]}}
    if kategorie:
        d |= {"applicationCategory": kategorie, "operatingSystem": system, "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}}
        if version:
            d["softwareVersion"] = version
    return d


def sitemap(seite, pfade):
    z = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for pfad in pfade:
        andere = "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{adresse(seite, h, pfad)}"/>' for h in ("de", "en"))
        z += [f"<url><loc>{adresse(seite, s, pfad)}</loc>{andere}</url>" for s in ("de", "en")]
    return "\n".join(z + ["</urlset>", ""])


def fehlerseite(seite):
    """Erscheint bei falschen Adressen in beliebiger Tiefe, darum mit vollen Adressen und in beiden Sprachen."""
    a = seite["adresse"]
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<meta name="color-scheme" content="light dark">
<title>Seite nicht gefunden, {seite["titel"]}</title>
<link rel="icon" href="{a}/assets/favicon.svg">
<style>
@font-face{{font-family:archivo;src:url({a}/assets/fonts/archivo.woff2) format("woff2");font-weight:100 900;font-stretch:60% 130%;font-display:swap}}
body{{margin:0;min-height:100svh;display:grid;align-content:center;gap:28px;padding:clamp(20px,5vw,72px);font:500 clamp(18px,1.6vw,23px)/1.45 archivo,sans-serif}}
h1{{margin:0;font-size:clamp(38px,8vw,120px);font-weight:800;font-stretch:125%;line-height:1;letter-spacing:-.03em}}
p{{margin:0;max-width:34em}}
a{{color:inherit;font-weight:700;display:inline-block;padding:10px 0}}
</style>
</head>
<body>
<h1>Nicht gefunden</h1>
<p>Diese Seite gibt es hier nicht oder nicht mehr.<br><a href="{a}/">Zu allen Projekten</a></p>
<p lang="en">This page does not exist or has moved.<br><a href="{a}/en/">See all projects</a></p>
</body>
</html>
"""
