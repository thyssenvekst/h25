#!/usr/bin/env python3
"""Liest die heruntergeladenen Exposé-Seiten von h25.de (abgerufen 28.11.2026) und schreibt objekte.json.
Aufruf: python3 -I _werkzeuge/extrahiere.py <ordner-mit-html>"""
import html, json, pathlib, re, sys, urllib.parse
SRC = pathlib.Path(sys.argv[1]); ROOT = pathlib.Path(__file__).resolve().parent
# Datei, Kategorie, Art (kauf/miete) – laut Übersichtsseiten wohnungen.html, haeuser.html, gewerbe.html
AKTUELL = [
    ("sonnige-innenhof-oase-in-neuhausen", "wohnung", "kauf"),
    ("lehel-charmante-innenhoflage-2", "wohnung", "kauf"),
    ("dachgeschosswohnung-schwabing", "wohnung", "kauf"),
    ("wohnen-in-der-amalienpassage", "wohnung", "kauf"),
    ("tuebingen-unterjesingen-dachgeschoss-mit-ausblick-und-garten", "wohnung", "kauf"),
    ("eichhoernchenweg33", "haus", "kauf"),
    ("im-waegner-22", "haus", "kauf"),
    ("stoecklestr-22", "haus", "kauf"),
    ("uebernahme-premium-friseursalon", "gewerbe", "miete"),
]
def clean(s):
    s = re.sub(r'<img[^>]*>', '', s)
    s = re.sub(r'<(/?)(h\d)[^>]*>', r'<\1p>', s)
    s = re.sub(r'<(?!/?(p|br|strong|b|ul|li|a)\b)[^>]+>', '', s)
    s = re.sub(r'<(p|li|ul|strong|b)\s[^>]*>', r'<\1>', s)
    s = s.replace('&nbsp;', ' ')
    s = re.sub(r'<p>\s*(<br>\s*)*</p>', '', s)
    s = re.sub(r'(<br>\s*){3,}', '<br><br>', s)
    s = re.sub(r'[ \t]+', ' ', s)
    return s.strip()
out = []
for slug, kat, art in AKTUELL:
    t = (SRC / f"{slug}.html").read_text("utf-8")
    m = re.search(r'<main.*?</main>', t, re.S).group(0)
    titel = " ".join(html.unescape(re.search(r'<h1[^>]*>(.*?)</h1>', m, re.S).group(1)).split())
    fakten = [" ".join(html.unescape(re.sub(r'<[^>]+>', '', x)).split()) for x in re.findall(r'<td[^>]*>(.*?)</td>', m, re.S)]
    fakten = [f for f in fakten if f]
    secs = []
    for name, body in re.findall(r'<div class="toggler">\s*(.*?)\s*</div>\s*<div class="accordion">\s*<div>(.*?)</div>\s*</div>\s*</section>', m, re.S):
        secs.append({"titel": html.unescape(name.strip()), "html": clean(body)})
    bilder = []
    for h in re.findall(r'<a href="([^"]+)" data-lightbox', m):
        if h not in bilder: bilder.append(h)
    dl = [{"datei": html.unescape(urllib.parse.unquote(re.sub(r'.*file=', '', a).split('&')[0])), "text": " ".join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split())}
          for a, x in re.findall(r'<li class="download-element[^"]*">\s*<a href="([^"]+)"[^>]*>(.*?)</a>', m, re.S)]
    is24 = re.findall(r'href="(https://www\.immobilienscout24\.de/expose/\d+)"', m)
    out.append({"slug": slug, "kategorie": kat, "art": art, "titel": titel, "fakten": fakten, "abschnitte": secs,
                "bilder": bilder, "downloads": dl, "is24": is24[0] if is24 else None, "quelle": f"https://www.h25.de/{slug}.html"})
(ROOT / "objekte.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
for o in out: print(o["slug"], "|", o["titel"], "|", o["fakten"], "|", [s["titel"] for s in o["abschnitte"]], "|", len(o["bilder"]), "Bilder |", o["is24"], [d["datei"] for d in o["downloads"]])
