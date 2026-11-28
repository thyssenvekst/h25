#!/usr/bin/env python3
"""Erzeugt die statische Website-Entwurf von H25 Immobilien.
Aufruf im Projektordner: python3 -I _werkzeuge/build.py
Alle Inhalte stammen von h25.de (abgerufen 28.11.2026); Objektdaten in _werkzeuge/objekte.json (extrahiere.py)."""
import html
import json
import pathlib
import re
import struct
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOMAIN = "https://www.h25.de/"
TEL, TEL_T = "+498933038220", "089 330 38 220"
FAX_T = "089 330 38 221"
HV_TEL, HV_TEL_T = "+498933038228", "089 330 38 228"
MAIL, HV_MAIL = "info@h25.de", "hv@h25.de"
ROUTE = "https://g.page/h-25-immobilien?share"
OSM = "https://www.openstreetmap.org/?mlat=48.159778&mlon=11.580861#map=17/48.159778/11.580861"
MATTERPORT = "https://my.matterport.com/show/?m=dQEb6DzrbJs"
IS24 = "https://www.immobilienscout24.de/anbieter/h-25-immobilien/a7c0f6e2cd8dbd69ad693"
WKDB = "https://www.werkenntdenbesten.de/e/B29051469/finanzberatung/muenchen/h-25-immobilien-bewertungen.html"
EXT = ' target="_blank" rel="noopener"'

# Objekt-Metadaten. Preise wörtlich aus dem jeweiligen Exposé auf h25.de (Abschnitt „Preis“/„Kaufpreis“/„Miete“).
META = {
    "sonnige-innenhof-oase-in-neuhausen": dict(datei="expose-neuhausen-innenhof.html", titel="Sonnige Innenhof-Oase in Neuhausen",
        ort="München-Neuhausen", region="muenchen", preis="€ 548.000", zusatz="zzgl. TG-Platz, provisionsfrei für Kaufende"),
    "lehel-charmante-innenhoflage-2": dict(datei="expose-lehel-innenhof.html", titel="Lehel – charmante Innenhoflage",
        ort="München-Lehel", region="muenchen", preis="€ 448.000", zusatz="provisionsfrei für Kaufende"),
    "dachgeschosswohnung-schwabing": dict(datei="expose-schwabing-maisonette.html", titel="Dachgeschossmaisonette in Alt-Schwabing",
        ort="München-Schwabing", region="muenchen", preis="€ 879.000", zusatz="zzgl. TG-Stellplatz, provisionsfrei für Kaufende"),
    "wohnen-in-der-amalienpassage": dict(datei="expose-amalienpassage.html", titel="Wohnen in der Amalienpassage",
        ort="München, Schwabing/Maxvorstadt", region="muenchen", preis="€ 678.000", zusatz="provisionsfrei für Kaufende"),
    "tuebingen-unterjesingen-dachgeschoss-mit-ausblick-und-garten": dict(datei="expose-unterjesingen-dachgeschoss.html",
        titel="Unterjesingen: Wohnen mit Aussicht und Garten", ort="Tübingen-Unterjesingen", region="tuebingen", preis="€ 398.000", zusatz="provisionsfrei für Kaufende"),
    "eichhoernchenweg33": dict(datei="expose-baldham-einfamilienhaus.html", titel="Baldham: charmantes Einfamilienhaus",
        ort="Baldham, Gemeinde Vaterstetten", region="umland", preis="€ 1.298.000", zusatz="zzgl. 3,57 % Käuferprovision inkl. MwSt."),
    "im-waegner-22": dict(datei="expose-tuebingen-mehrgenerationenhaus.html", titel="Mehrfamilien- und Mehrgenerationenhaus",
        ort="Tübingen-Unterjesingen", region="tuebingen", preis="€ 1.198.000", zusatz="zzgl. Einzelgarage, provisionsfrei für Kaufende"),
    "stoecklestr-22": dict(datei="expose-tuebingen-panoramablick.html", titel="Charmantes Wohnhaus mit Panoramablick",
        ort="Tübingen", region="tuebingen", preis="€ 1.098.000", zusatz="provisionsfrei für Kaufende"),
    "uebernahme-premium-friseursalon": dict(datei="expose-schwabing-friseursalon.html", titel="Übernahme Premium-Friseursalon",
        ort="München-Schwabing", region="muenchen", preis="€ 3.000 netto im Monat", zusatz="zzgl. USt., Ablöse nach Vereinbarung"),
}
TYP = {"wohnung": "Wohnung", "haus": "Haus", "gewerbe": "Gewerbe"}
ART = {"kauf": "Kauf", "miete": "Miete"}
REGION = {"muenchen": "München", "umland": "Münchner Umland", "tuebingen": "Tübingen"}

# Vermittelte Objekte laut Übersichtsseiten auf h25.de (Vermerk VERKAUFT / VERMIETET), Stand 28.11.2026
VERMITTELT = [
    ("Wohnungen", "verkauft", ["Altbau Neuhausen", "Kapitalanlage Au-Haidhausen", "Maisonette in Schwabinger Dachgeschoss", "Kapitalanlage Maxvorstadt",
        "Apartment am Hohenzollernplatz", "Kapitalanlage Schwabing", "Helle 2-Zimmer-Wohnung Unterhaching", "Penthouse Harlaching", "Gartenwohnung Aubing",
        "Schwabinger Kapitalanlage", "Dachterrassenwohnung Berlin-Dahlem", "Altbauwohnung Glockenbachviertel", "Kapitalanlage am Elisabethplatz",
        "Kapitalanlage Maxvorstadt", "Gartenwohnung Aubing", "Familienwohnung Parkstadt Schwabing", "Apartment Schwabing/Maxvorstadt"]),
    ("Häuser", "verkauft", ["Charmantes Zweifamilienhaus Heidenheim", "Quattrohäuser Aubing", "Einfamilienhaus Großkarolinenfeld", "Doppelhaushälfte Solln",
        "Zweifamilienhaus Heidenheim", "Doppelhaushälfte Obermenzing"]),
    ("Gewerbe", "vermietet", ["Gewerberäume Viktor-Scheffel-Straße", "Gewerberaum nahe Kurfürstenplatz"]),
    ("Ausland", "verkauft", ["Traumvilla am Luganer See", "Altes Landhaus in Ligurien", "Villa in Triest"]),
]

OBJ = json.loads((ROOT / "_werkzeuge" / "objekte.json").read_text("utf-8"))
for o in OBJ:
    o.update(META[o["slug"]])
KAUF = [o for o in OBJ if o["art"] == "kauf"]
MIETE = [o for o in OBJ if o["art"] == "miete"]

BILDNACHWEIS = [
    ("Haus Hohenzollernstraße 25", "Digital cat", "CC BY-SA 3.0", "https://commons.wikimedia.org/wiki/File:Hohenzollernstra%C3%9Fe_25_-_M%C3%BCnchen.jpg"),
    ("Hohenzollernstraße 11", "Ricardalovesmonuments", "CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Hohenzollernstra%C3%9Fe_11_M%C3%BCnchen_1.jpg"),
    ("Hohenzollernstraße 38", "Ricardalovesmonuments", "CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Hohenzollernstra%C3%9Fe_38_M%C3%BCnchen_2.jpg"),
]


AC = ' aria-current="page"'
CUR = ' aria-current="true"'


def zelle(n, a):
    return f'<a href="{a}">{n} Angebot</a>' if n else "derzeit keine Angebote"


def dl_name(t):
    return re.sub(r"\s*\(.*?\)", "", t).replace("_", " ").replace("-", " ").rsplit(".", 1)[0]


WEICH = [("Immobiliensuchauftrag", "Immobilien&shy;such&shy;auftrag"), ("Immobilienbewertung", "Immobilien&shy;bewertung"),
         ("Dachgeschossmaisonette", "Dachgeschoss&shy;maisonette"), ("Mehrgenerationenhaus", "Mehr&shy;generationen&shy;haus"),
         ("Gewerbeimmobilien", "Gewerbe&shy;immobilien"), ("Mehrfamilien-", "Mehr&shy;familien-"), ("Hausverwaltung", "Haus&shy;verwaltung"),
         ("Friseursalon", "Friseur&shy;salon"), ("Panoramablick", "Panorama&shy;blick")]


def weich(s):
    for a, b in WEICH:
        s = s.replace(a, b)
    return s


def e(s):
    return html.escape(s, quote=True)


def jpg_size(path):
    data = path.read_bytes()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return 0, 0


def img(src, alt, sizes="100vw", cls="", prio=False):
    w, h = jpg_size(ROOT / src)
    c = f' class="{cls}"' if cls else ""
    p = ' fetchpriority="high"' if prio else ' loading="lazy"'
    return f'<img{c} src="{src}" width="{w}" height="{h}" alt="{e(alt)}" sizes="{sizes}" decoding="async"{p}>'


def objbilder(o):
    out = []
    for i, url in enumerate(o["bilder"]):
        name = urllib.parse.unquote(url.rsplit("/", 1)[1]).rsplit(".", 1)[0]
        label = re.sub(r"[_\-]+", " ", re.sub(r"[_\-]?\d+$", "", name)).strip()
        label = {"Vorschlag Südterrasse": "Visualisierung Südterrasse", "Einrichtungsvorschlag": "Einrichtungsvorschlag"}.get(label, label)
        out.append((f"assets/img/objekte/{o['slug']}/{i + 1:02d}.jpg", f"{o['titel']}: {label}" if label else o["titel"]))
    return out


def marke():
    return ('<span class="marke" aria-hidden="true"><span class="marke-h">H</span><span class="marke-linie"></span>'
            '<span class="marke-z">25</span></span><span class="marke-wort">Immobilien</span>')


NAV = [
    ("Angebote", "angebote.html", [("Alle Angebote", "angebote.html"), ("Kaufen", "kaufen.html"), ("Mieten", "mieten.html"),
                                   ("Häuser und Wohnungen", "haeuser-wohnungen.html"), ("Gewerbe und Großobjekte", "gewerbe-grossobjekte.html")]),
    ("Verkaufen", "verkaufen.html", [("Immobilie verkaufen", "verkaufen.html"), ("Immobilienbewertung", "bewertung.html")]),
    ("Suchauftrag", "suchauftrag.html", None),
    ("Hausverwaltung", "hausverwaltung.html", None),
    ("Referenzen", "referenzen.html", None),
    ("Über H25", "ueber-h25.html", None),
    ("Kontakt", "kontakt.html", None),
]
GRUPPE = {"index.html": None}
for label, href, sub in NAV:
    for _, h in (sub or [(label, href)]):
        GRUPPE[h] = label
for o in OBJ:
    GRUPPE[o["datei"]] = "Angebote"


def head(datei, titel, desc, ld=""):
    canon = DOMAIN + ("" if datei == "index.html" else datei)
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{e(titel)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#3e2a22">
<meta property="og:title" content="{e(titel)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="de_DE">
<meta property="og:url" content="{canon}">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/young-serif-latin-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/site.css">
<script>document.documentElement.classList.add("js")</script>{ld}
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
"""


def kopf(datei):
    aktiv = GRUPPE.get(datei)
    items = []
    for i, (label, href, sub) in enumerate(NAV):
        cur = ' class="ist-aktiv"' if label == aktiv else ""
        if sub:
            links = "".join(f'<li><a href="{h}"{AC if h == datei else ""}>{t}</a></li>' for t, h in sub)
            items.append(f'<li{cur} data-sub><button type="button" class="nav-knopf" aria-expanded="false" aria-controls="sub{i}">{label}</button>'
                         f'<ul class="sub" id="sub{i}">{links}</ul></li>')
        else:
            ac = ' aria-current="page"' if href == datei else ""
            items.append(f'<li{cur}><a href="{href}"{ac}>{label}</a></li>')
    return f"""<div class="ladenzeile">
  <div class="huelle ladenzeile-in">
    <span>Ladenbüro Hohenzollernstraße 25, Schwabing</span>
    <span class="status" data-status>Mo–Fr 9:30–19:00 Uhr</span>
    <a href="tel:{TEL}">{TEL_T}</a>
  </div>
</div>
<header class="kopf">
  <div class="huelle kopf-in">
    <a class="logo" href="index.html" aria-label="H25 Immobilien, zur Startseite">{marke()}</a>
    <button class="menue-knopf" type="button" aria-expanded="false" aria-controls="hauptnav"><span>Menü</span></button>
    <nav class="hauptnav" id="hauptnav" aria-label="Hauptnavigation">
      <ul>{''.join(items)}</ul>
    </nav>
  </div>
</header>
<main id="inhalt">
"""


def fuss():
    nav = "".join(f'<li><a href="{h}">{t}</a></li>' for t, h in [("Alle Angebote", "angebote.html"), ("Kaufen", "kaufen.html"), ("Mieten", "mieten.html"),
                  ("Immobilie verkaufen", "verkaufen.html"), ("Immobilienbewertung", "bewertung.html"), ("Suchauftrag", "suchauftrag.html"),
                  ("Hausverwaltung", "hausverwaltung.html"), ("Referenzen", "referenzen.html"), ("Über H25", "ueber-h25.html"), ("Kontakt und Anfahrt", "kontakt.html")])
    return f"""</main>
<footer class="fuss">
  <div class="huelle fuss-raster">
    <div class="fuss-marke">
      <a class="logo logo-hell" href="index.html" aria-label="H25 Immobilien, zur Startseite">{marke()}</a>
      <p>Ihr Immobilienmakler im Herzen Schwabings.</p>
    </div>
    <div>
      <h2 class="fuss-titel">Ladenbüro</h2>
      <address>Hohenzollernstraße 25<br>80801 München</address>
      <p>Montag bis Freitag<br>9:30–19:00 Uhr</p>
      <p><a href="{ROUTE}"{EXT}>Route planen</a></p>
    </div>
    <div>
      <h2 class="fuss-titel">Kontakt</h2>
      <p>Telefon <a href="tel:{TEL}">{TEL_T}</a><br>Fax {FAX_T}<br><a href="mailto:{MAIL}">{MAIL}</a></p>
      <p>Hausverwaltung<br><a href="tel:{HV_TEL}">{HV_TEL_T}</a><br><a href="mailto:{HV_MAIL}">{HV_MAIL}</a></p>
    </div>
    <nav aria-label="Seitenübersicht"><h2 class="fuss-titel">Seiten</h2><ul class="fuss-nav">{nav}</ul></nav>
  </div>
  <div class="huelle fuss-recht">
    <span>© H25 Immobilien, Inhaber Helmut Dorn</span>
    <a href="impressum.html">Impressum</a>
    <a href="datenschutz.html">Datenschutz</a>
  </div>
</footer>
<script src="assets/js/site.js" defer></script>
</body>
</html>
"""


def seite(datei, titel, desc, inhalt, ld=""):
    (ROOT / datei).write_text(head(datei, titel, desc, ld) + kopf(datei) + inhalt + fuss(), "utf-8")


def pfad(*teile):
    items = ['<li><a href="index.html">Start</a></li>'] + [
        f'<li><a href="{h}">{t}</a></li>' if h else f'<li aria-current="page">{t}</li>' for t, h in teile]
    return f'<nav class="pfad" aria-label="Brotkrumen"><ol>{"".join(items)}</ol></nav>'


def seitenkopf(h1, lead, *krumen, cls=""):
    return f"""<section class="seitenkopf {cls}">
  <div class="huelle">
    {pfad(*krumen)}
    <h1>{weich(h1)}</h1>
    {f'<p class="lead">{lead}</p>' if lead else ''}
  </div>
</section>
"""


def fakten_kurz(o):
    return ", ".join(o["fakten"][:2])


def aushang(o, prio=False):
    """Exposé-Blatt im Schaufenster (Startseite)."""
    src, alt = objbilder(o)[0]
    return f"""<li class="aushang">
  <a href="{o['datei']}">
    <span class="aushang-kopf"><span>{ART[o['art']]}</span><span>{TYP[o['kategorie']]}</span></span>
    {img(src, alt, "(max-width: 700px) 78vw, 340px")}
    <span class="aushang-ort">{e(o['ort'])}</span>
    <span class="aushang-titel">{weich(e(o['titel']))}</span>
    <span class="aushang-fakten">{e(fakten_kurz(o))}</span>
    <span class="aushang-preis">{o['preis']}</span>
  </a>
</li>"""


def zeile(o):
    """Angebotszeile für Übersichtsseiten."""
    src, alt = objbilder(o)[0]
    fakten = "".join(f"<li>{e(f)}</li>" for f in o["fakten"])
    such = " ".join([o["titel"], o["ort"], TYP[o["kategorie"]], ART[o["art"]]] + o["fakten"]).lower()
    return f"""<li class="zeile" data-art="{o['art']}" data-typ="{o['kategorie']}" data-region="{o['region']}" data-such="{e(such)}">
  <a class="zeile-bild" href="{o['datei']}" tabindex="-1" aria-hidden="true">{img(src, alt, "(max-width: 760px) 100vw, 420px")}</a>
  <div class="zeile-text">
    <p class="zeile-ort">{e(o['ort'])}, {ART[o['art']]}</p>
    <h3><a href="{o['datei']}">{weich(e(o['titel']))}</a></h3>
    <ul class="fakten">{fakten}</ul>
    <p class="zeile-preis"><strong>{o['preis']}</strong> <span>{o['zusatz']}</span></p>
  </div>
</li>"""


def liste(objs, cls=""):
    return f'<ul class="zeilen {cls}">' + "".join(zeile(o) for o in objs) + "</ul>"


def kontaktband(titel, text, knopf=("Suchauftrag stellen", "suchauftrag.html")):
    return f"""<section class="band">
  <div class="huelle band-in">
    <div>
      <h2>{titel}</h2>
      <p>{text}</p>
    </div>
    <div class="band-aktion">
      <a class="knopf" href="{knopf[1]}">{knopf[0]}</a>
      <p>oder anrufen: <a href="tel:{TEL}">{TEL_T}</a></p>
    </div>
  </div>
</section>
"""


def keine(text):
    return f'<p class="leer">{text}</p>'


# ---------------------------------------------------------------- Startseite
def startseite():
    ld = """
<script type="application/ld+json">{"@context":"https://schema.org","@type":"RealEstateAgent","name":"H25 Immobilien","url":"https://www.h25.de/",
"telephone":"+49 89 33038220","faxNumber":"+49 89 33038221","email":"info@h25.de","founder":"Helmut Dorn",
"address":{"@type":"PostalAddress","streetAddress":"Hohenzollernstraße 25","postalCode":"80801","addressLocality":"München","addressCountry":"DE"},
"geo":{"@type":"GeoCoordinates","latitude":48.159778,"longitude":11.580861},
"openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"09:30","closes":"19:00"}]}</script>"""
    reihenfolge = ["dachgeschosswohnung-schwabing", "uebernahme-premium-friseursalon", "wohnen-in-der-amalienpassage", "lehel-charmante-innenhoflage-2",
                   "sonnige-innenhof-oase-in-neuhausen", "eichhoernchenweg33", "stoecklestr-22", "im-waegner-22",
                   "tuebingen-unterjesingen-dachgeschoss-mit-ausblick-und-garten"]
    by = {o["slug"]: o for o in OBJ}
    aushaenge = "".join(aushang(by[s]) for s in reihenfolge)
    inhalt = f"""<section class="einstieg">
  <div class="huelle einstieg-raster">
    <div class="einstieg-text">
      <p class="einstieg-adresse">Hohenzollernstraße 25, 80801 München</p>
      <h1>Ihr Immobilien&shy;makler im Herzen Schwabings</h1>
      <p class="lead">Seit über zwanzig Jahren das Maklerbüro mit Ladenatmosphäre in der Hohenzollernstraße. Viele unserer Kundinnen und Kunden kommen wieder oder kommen auf Empfehlung, als Kaufinteressenten wie als Eigentümer.</p>
      <div class="knoepfe">
        <a class="knopf" href="angebote.html">Aktuelle Angebote</a>
        <a class="knopf knopf-leise" href="bewertung.html">Immobilie bewerten lassen</a>
      </div>
    </div>
    <figure class="einstieg-bild">
      {img("assets/img/haus-h25-fassade.jpg", "Jugendstilfassade des Hauses Hohenzollernstraße 25 in Schwabing, im Erdgeschoss Läden", "(max-width: 900px) 100vw, 46vw", prio=True)}
      <figcaption>Das Haus Nr. 25, im Erdgeschoss das Ladenbüro</figcaption>
    </figure>
  </div>
</section>

<section class="schaufenster" aria-labelledby="sf-titel">
  <div class="huelle schaufenster-kopf">
    <h2 id="sf-titel">Derzeit im Schaufenster</h2>
    <p>{len(OBJ)} Angebote, {len(KAUF)} zum Kauf und {len(MIETE)} zur Miete. <a href="angebote.html">Alle Angebote mit Suche</a></p>
    <div class="schaufenster-knoepfe" data-sf-knoepfe hidden>
      <button type="button" data-sf="-1" aria-label="Vorherige Angebote">‹</button>
      <button type="button" data-sf="1" aria-label="Weitere Angebote">›</button>
    </div>
  </div>
  <ul class="schaufenster-reihe" data-sf-reihe tabindex="0" aria-label="Aktuelle Angebote, seitlich blätterbar">{aushaenge}</ul>
</section>

<section class="espresso">
  <div class="huelle espresso-raster">
    <figure class="oval">
      {img("assets/img/buero-rundblick.jpg", "Blick in das Ladenbüro von H25 mit Besprechungstisch und Wendeltreppe", "(max-width: 900px) 100vw, 50vw")}
    </figure>
    <div class="espresso-text">
      <h2>Erst ein Espresso, dann die Suche</h2>
      <p>In ungezwungener Atmosphäre erzählen Sie uns im Ladenbüro, wie Ihre Wunschimmobilie aussehen soll. Sobald ein passendes Objekt hereinkommt, schicken wir es Ihnen mit den Eckdaten für einen ersten Eindruck.</p>
      <p>Das geht auch ohne Besuch: Ihr Suchprofil können Sie online ausfüllen oder als Formular schicken.</p>
      <p class="links-reihe"><a class="knopf" href="suchauftrag.html">Suchauftrag stellen</a> <a href="{MATTERPORT}"{EXT}>360°-Rundgang durch das Büro <span class="hinweis">(Matterport, externe Seite)</span></a></p>
    </div>
  </div>
</section>

<section class="verkauf">
  <div class="huelle verkauf-raster">
    <div class="verkauf-kopf">
      <h2>Verkaufen mit H25</h2>
      <p>Wir bereiten alle Informationen zu Ihrer Immobilie gründlich auf und erstellen die verkaufsrelevanten Unterlagen, auf Wunsch sehr diskret. Entscheidend ist die richtige Einschätzung des Marktwerts: Dafür nutzen wir umfangreiche Immobilien-Datenbanken, die aktuellen Bodenrichtwerte des Gutachterausschusses und unsere eigene Verkaufshistorie.</p>
      <p><a class="knopf" href="verkaufen.html">Mehr zum Verkauf</a></p>
    </div>
    <div class="wege">
      <h3 class="wege-titel">Drei Wege zu den richtigen Käufern</h3>
      <dl>
        <div><dt>Diskret über die Kundenkartei</dt><dd>Bonitätsstarke Kaufinteressenten, die uns bereits ihren Suchauftrag gegeben haben.</dd></div>
        <div><dt>Breit über die Portale</dt><dd>Veröffentlichung auf den marktführenden Immobilienportalen.</dd></div>
        <div><dt>In unseren Schaukästen</dt><dd>Mitten in der viel besuchten Hohenzollernstraße, direkt am Ladenbüro.</dd></div>
      </dl>
    </div>
  </div>
</section>

<section class="schwabing">
  <div class="huelle schwabing-raster">
    <figure class="schwabing-a">{img("assets/img/schwabing-hohenzollernstrasse-11.jpg", "Eckhaus mit Turm in der Hohenzollernstraße 11, Schwabing", "(max-width: 900px) 60vw, 30vw")}</figure>
    <figure class="schwabing-b">{img("assets/img/schwabing-hohenzollernstrasse-38.jpg", "Rosafarbene Altbaufassade in der Hohenzollernstraße 38 mit Apotheke im Erdgeschoss", "(max-width: 900px) 70vw, 34vw")}</figure>
    <div class="schwabing-text">
      <h2>Mitten in der Hohenzollernstraße</h2>
      <p>Unser Büro liegt in einer stark frequentierten Einkaufsstraße in Schwabing. Hier können Sie sich in Ruhe über die aktuellen Angebote informieren oder Ihren Suchauftrag direkt im Ladenbüro stellen.</p>
      <p>Durch die Lage und ein über Jahrzehnte geknüpftes Netzwerk zu Kollegen, Bauträgern und Family-Offices bieten wir umfassende Dienstleistungen rund um die Immobilie.</p>
      <dl class="oeffnung">
        <div><dt>Geschäftszeiten</dt><dd>Montag bis Freitag, 9:30–19:00 Uhr</dd></div>
        <div><dt>Telefon</dt><dd><a href="tel:{TEL}">{TEL_T}</a></dd></div>
        <div><dt>E-Mail</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></div>
      </dl>
      <p><a href="kontakt.html">Kontakt und Anfahrt</a></p>
    </div>
  </div>
</section>

<section class="motto">
  <div class="huelle">
    <blockquote>
      <p>Ein Weg entsteht, wenn man ihn geht.</p>
    </blockquote>
    <p>Das Thema Wohnen ist immer emotional. Deshalb sind Ehrlichkeit, Verlässlichkeit und Kompetenz für uns unabdingbar.</p>
  </div>
</section>
"""
    seite("index.html", "H25 Immobilien – Ihr Immobilienmakler im Herzen Schwabings",
          "Immobilienmakler in der Hohenzollernstraße 25, München-Schwabing: Wohnungen, Häuser und Gewerbe kaufen und mieten, Immobilienverkauf, Bewertung und Hausverwaltung.",
          inhalt, ld)


# ---------------------------------------------------------------- Angebote
def angebote():
    inhalt = seitenkopf("Aktuelle Angebote", f"{len(OBJ)} Immobilien, die wir derzeit vermitteln. Alle Angaben stammen von den Verkäufern bzw. Vermietern.",
                        ("Angebote", None)) + f"""<section class="abschnitt">
  <div class="huelle">
    <form class="filter" data-filter role="search" aria-label="Angebote filtern">
      <div class="feld"><label for="f-such">Suchbegriff</label><input id="f-such" name="such" type="search" placeholder="z. B. Schwabing, Garten, 3 Zimmer"></div>
      <div class="feld"><label for="f-art">Kauf oder Miete</label><select id="f-art" name="art"><option value="">Alle</option><option value="kauf">Kaufen</option><option value="miete">Mieten</option></select></div>
      <div class="feld"><label for="f-typ">Objektart</label><select id="f-typ" name="typ"><option value="">Alle</option><option value="wohnung">Wohnungen</option><option value="haus">Häuser</option><option value="gewerbe">Gewerbe</option></select></div>
      <div class="feld"><label for="f-region">Region</label><select id="f-region" name="region"><option value="">Alle</option><option value="muenchen">München</option><option value="umland">Münchner Umland</option><option value="tuebingen">Tübingen</option></select></div>
    </form>
    <p class="treffer" data-treffer aria-live="polite">{len(OBJ)} Angebote</p>
    {liste(OBJ)}
    <div class="leer-box" data-leer hidden>
      <p>Zu dieser Auswahl haben wir gerade kein veröffentlichtes Angebot. Manche Objekte bieten wir diskret über unsere Kundenkartei an, ohne sie zu veröffentlichen. Hinterlegen Sie Ihren Suchauftrag, dann melden wir uns, sobald etwas Passendes hereinkommt.</p>
      <p><a class="knopf" href="suchauftrag.html">Suchauftrag stellen</a> <button type="button" class="knopf knopf-leise" data-filter-reset>Auswahl zurücksetzen</button></p>
    </div>
    <p class="quelle">Weitere Exposés finden Sie in unserem Profil bei <a href="{IS24}"{EXT}>ImmobilienScout24</a>.</p>
  </div>
</section>
""" + kontaktband("Nichts Passendes dabei?", "Sagen Sie uns, was Sie suchen. Sobald ein passendes Objekt hereinkommt, schicken wir Ihnen die Eckdaten.")
    seite("angebote.html", "Aktuelle Immobilienangebote – H25 Immobilien Schwabing",
          "Aktuelle Kauf- und Mietangebote von H25 Immobilien: Wohnungen in Schwabing, Maxvorstadt, Lehel und Neuhausen, Häuser im Umland und in Tübingen, Gewerbe.", inhalt)


def kaufen():
    w = [o for o in KAUF if o["kategorie"] == "wohnung"]
    h = [o for o in KAUF if o["kategorie"] == "haus"]
    inhalt = seitenkopf("Immobilie kaufen", "Wohnungen und Häuser, die wir derzeit zum Kauf anbieten. Die meisten Wohnungen sind provisionsfrei für Kaufende.",
                        ("Angebote", "angebote.html"), ("Kaufen", None)) + f"""<section class="abschnitt">
  <div class="huelle">
    <h2 class="gruppe">Wohnungen <span>{len(w)}</span></h2>
    {liste(w)}
    <h2 class="gruppe">Häuser <span>{len(h)}</span></h2>
    {liste(h)}
    <h2 class="gruppe">Ausland <span>0</span></h2>
    {keine('Derzeit bieten wir keine Auslandsimmobilien an. Zuletzt vermittelt: eine Villa am Luganer See, ein altes Landhaus in Ligurien und eine Villa in Triest. <a href="referenzen.html">Zu den Referenzen</a>')}
  </div>
</section>
""" + kontaktband("Ihre Wunschimmobilie ist nicht dabei?", "Mit einem Suchauftrag erfahren Sie von neuen Objekten, auch von solchen, die wir diskret anbieten.")
    seite("kaufen.html", "Immobilien kaufen in München – H25 Immobilien", "Eigentumswohnungen und Häuser zum Kauf: aktuelle Angebote von H25 Immobilien aus Schwabing.", inhalt)


def mieten():
    tafel = [("Wohnungen", 0, None), ("Häuser", 0, None), ("Wohnen auf Zeit", 0, None), ("Gewerbe", len(MIETE), "#gewerbe"), ("Ausland", 0, None)]
    zeilen = "".join(f'<tr><th scope="row">{t}</th><td>{zelle(n, a)}</td></tr>' for t, n, a in tafel)
    inhalt = seitenkopf("Immobilie mieten", "Mietangebote zeigen wir nur, solange sie frei sind. Mit einem Suchauftrag erfahren Sie von neuen Objekten.",
                        ("Angebote", "angebote.html"), ("Mieten", None)) + f"""<section class="abschnitt">
  <div class="huelle mieten-raster">
    <div>
      <h2>Was gerade frei ist</h2>
      <table class="tafel"><caption>Mietangebote nach Bereich, Stand der Veröffentlichung</caption><tbody>{zeilen}</tbody></table>
      <p>Für Mietwohnungen und Häuser lohnt sich ein Suchauftrag: Wir melden uns, sobald etwas Passendes hereinkommt.</p>
      <p><a class="knopf" href="suchauftrag.html">Suchauftrag stellen</a></p>
    </div>
    <div id="gewerbe">
      <h2>Gewerbe zur Miete</h2>
      {liste(MIETE, "zeilen-schmal")}
    </div>
  </div>
</section>
"""
    seite("mieten.html", "Immobilien mieten in München – H25 Immobilien", "Mietangebote von H25 Immobilien: Wohnungen, Häuser, Wohnen auf Zeit und Gewerbe in München.", inhalt)


def haeuser_wohnungen():
    w = [o for o in OBJ if o["kategorie"] == "wohnung"]
    h = [o for o in OBJ if o["kategorie"] == "haus"]

    def kompakt(objs):
        out = []
        for o in objs:
            src, alt = objbilder(o)[0]
            out.append(f"""<li class="kompakt"><a href="{o['datei']}">{img(src, alt, "(max-width: 760px) 40vw, 200px")}
<span class="kompakt-text"><span class="kompakt-titel">{e(o['titel'])}</span><span>{e(o['ort'])}</span><span>{e(fakten_kurz(o))}</span><strong>{o['preis']}</strong></span></a></li>""")
        return '<ul class="kompakt-liste">' + "".join(out) + "</ul>"

    inhalt = seitenkopf("Häuser und Wohnungen", "Alle Wohnimmobilien auf einen Blick, zum Kauf und zur Miete.", ("Angebote", "angebote.html"), ("Häuser und Wohnungen", None)) + f"""<section class="abschnitt">
  <div class="huelle zwei-spalten">
    <div><h2 class="gruppe">Wohnungen <span>{len(w)}</span></h2>{kompakt(w)}<p class="klein">Mietwohnungen: derzeit keine Angebote. <a href="suchauftrag.html">Suchauftrag stellen</a></p></div>
    <div><h2 class="gruppe">Häuser <span>{len(h)}</span></h2>{kompakt(h)}<p class="klein">Häuser zur Miete: derzeit keine Angebote.</p></div>
  </div>
</section>
"""
    seite("haeuser-wohnungen.html", "Häuser und Wohnungen – H25 Immobilien", "Wohnungen und Häuser von H25 Immobilien: München, Münchner Umland und Tübingen.", inhalt)


def gewerbe():
    inhalt = seitenkopf("Gewerbe und Großobjekte", "Gewerbeflächen, Praxen und Läden sowie gewerbliche und wohnwirtschaftliche Großobjekte.",
                        ("Angebote", "angebote.html"), ("Gewerbe und Großobjekte", None)) + f"""<section class="abschnitt">
  <div class="huelle">
    <h2 class="gruppe">Gewerbe <span>{len(MIETE)}</span></h2>
    {liste(MIETE)}
    <p class="klein">Zuletzt vermietet: Gewerberäume in der Viktor-Scheffel-Straße und ein Gewerberaum nahe dem Kurfürstenplatz.</p>
  </div>
</section>
<section class="abschnitt abschnitt-putz">
  <div class="huelle zwei-spalten">
    <div>
      <h2>Großobjekte</h2>
      <p>Gewerbliche und wohnwirtschaftliche Großobjekte: Derzeit ist hier kein Angebot veröffentlicht.</p>
      <p>Über unser über Jahrzehnte gewachsenes Netzwerk zu Kollegen, Bauträgern und Family-Offices sprechen wir Käufer und Verkäufer größerer Objekte direkt an. Rufen Sie uns an, wenn Sie ein Großobjekt suchen oder verkaufen möchten.</p>
    </div>
    <dl class="oeffnung">
      <div><dt>Gewerbliche Großobjekte</dt><dd>derzeit kein veröffentlichtes Angebot</dd></div>
      <div><dt>Wohnwirtschaftliche Großobjekte</dt><dd>derzeit kein veröffentlichtes Angebot</dd></div>
      <div><dt>Telefon</dt><dd><a href="tel:{TEL}">{TEL_T}</a></dd></div>
      <div><dt>E-Mail</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></div>
    </dl>
  </div>
</section>
"""
    seite("gewerbe-grossobjekte.html", "Gewerbeimmobilien und Großobjekte – H25 Immobilien", "Gewerbeflächen in Schwabing sowie gewerbliche und wohnwirtschaftliche Großobjekte über H25 Immobilien.", inhalt)


# ---------------------------------------------------------------- Exposés
def abschnitt_html(s):
    h = re.sub(r"</?a[^>]*>", "", s["html"])
    h = re.sub(r"<p>\s*<strong>\s*" + re.escape(s["titel"]) + r"\s*:?\s*</strong>\s*</p>", "", h, count=1)
    h = re.sub(r"<p>\s*Alle Informationen sind ausschl\. Angaben des Verkäufers\.\s*</p>", "", h)
    h = h.replace("[ ", " ").replace("€ 39,000,00", "€ 39.000,00").replace("gewachsenenMünchner", "gewachsenen Münchner")
    return h.strip()


def expose(o):
    bilder = objbilder(o)
    haupt_src, haupt_alt = bilder[0]
    thumbs = "".join(f'<li><button type="button" data-bild="{s}" data-alt="{e(a)}" aria-label="Foto {i + 1} von {len(bilder)} zeigen"'
                     f'{CUR if i == 0 else ""}>{img(s, "", "120px")}</button></li>' for i, (s, a) in enumerate(bilder))
    secs, preis = [], ""
    for s in o["abschnitte"]:
        if s["titel"] in ("Preis", "Kaufpreis", "Miete"):
            preis = abschnitt_html(s)
        else:
            secs.append(f'<section class="expose-abschnitt"><h2>{e(s["titel"])}</h2>{abschnitt_html(s)}</section>')
    dl = [d for d in o["downloads"] if "Aufnahme-Formular" not in d["datei"]]
    dls = "".join(f'<li><a href="{DOMAIN}{urllib.parse.quote(d["datei"])}"{EXT}>{e(dl_name(d["text"]))}</a> '
                  f'<span class="hinweis">({d["datei"].rsplit(".", 1)[1].upper()}, auf h25.de)</span></li>' for d in dl)
    fakten = "".join(f"<li>{e(f)}</li>" for f in o["fakten"])
    betreff = urllib.parse.quote(f"Anfrage zum Exposé: {o['titel']}")
    andere = [x for x in OBJ if x["slug"] != o["slug"] and (x["region"] == o["region"] or x["kategorie"] == o["kategorie"])][:3]
    weiter = "".join(f'<li><a href="{x["datei"]}">{e(x["titel"])}</a> <span>{e(x["ort"])}</span></li>' for x in andere)
    inhalt = f"""<article class="expose">
  <div class="huelle">
    {pfad(("Angebote", "angebote.html"), (o['titel'], None))}
    <header class="expose-kopf">
      <p class="expose-ort">{e(o['ort'])}, {TYP[o["kategorie"]]} {"zur Miete" if o["art"] == "miete" else "zum Kauf"}</p>
      <h1>{weich(e(o['titel']))}</h1>
      <ul class="fakten fakten-gross">{fakten}</ul>
    </header>
    <div class="expose-raster">
      <div class="galerie" data-galerie>
        <button type="button" class="galerie-haupt" data-lupe aria-label="Foto vergrößern">{img(haupt_src, haupt_alt, "(max-width: 900px) 100vw, 60vw", prio=True)}</button>
        <p class="galerie-zahl"><span data-nr>1</span> von {len(bilder)} Fotos</p>
        <ul class="galerie-leiste">{thumbs}</ul>
      </div>
      <aside class="preisblatt" aria-label="Preis und Kontakt">
        <h2>{"Miete" if o['art'] == 'miete' else "Kaufpreis"}</h2>
        <div class="preis-text">{preis}</div>
        <p class="klein">Alle Informationen sind ausschließlich Angaben des {"Vermieters" if o['art'] == 'miete' else "Verkäufers"}.</p>
        <p><a class="knopf" href="mailto:{MAIL}?subject={betreff}">Exposé anfragen</a></p>
        <p>oder anrufen: <a href="tel:{TEL}">{TEL_T}</a></p>
        {f'<h3>Unterlagen</h3><ul class="unterlagen">{dls}</ul>' if dls else ''}
      </aside>
    </div>
    <div class="expose-text">{''.join(secs)}</div>
    <nav class="expose-weiter" aria-label="Weitere Angebote">
      <h2>Weitere Angebote</h2>
      <ul>{weiter}</ul>
      <p><a href="angebote.html">Alle {len(OBJ)} Angebote</a></p>
    </nav>
  </div>
</article>
<dialog class="lupe" data-lupe-dialog aria-label="Fotoansicht">
  <img src="{haupt_src}" alt="{e(haupt_alt)}">
  <p class="lupe-zahl" data-lupe-nr></p>
  <button type="button" class="lupe-zu" data-lupe-zu>Schließen</button>
  <button type="button" class="lupe-pfeil lupe-zurueck" data-lupe-schritt="-1" aria-label="Vorheriges Foto">‹</button>
  <button type="button" class="lupe-pfeil lupe-vor" data-lupe-schritt="1" aria-label="Nächstes Foto">›</button>
</dialog>
"""
    desc = f"{o['titel']} in {o['ort']}: {fakten_kurz(o)}. {o['preis']}, {o['zusatz']}. Exposé von H25 Immobilien."
    seite(o["datei"], f"{o['titel']} – {o['ort']} – H25 Immobilien", desc, inhalt)


# ---------------------------------------------------------------- Verkaufen, Bewertung, Suchauftrag
def verkaufen():
    inhalt = seitenkopf("Immobilie verkaufen", "Individuelle Betreuung für Eigentümer, auf Wunsch sehr diskret.", ("Verkaufen", None)) + f"""<section class="abschnitt">
  <div class="huelle text-raster">
    <div class="fliesstext">
      <h2>Gründlich vorbereitet</h2>
      <p>Wir bereiten alle Informationen zu Ihrer Immobilie gründlich auf und erstellen alle verkaufsrelevanten Unterlagen. Ein ausnehmend wichtiger Punkt ist die richtige Einschätzung des Marktwerts.</p>
      <p>Dafür nutzen wir unseren Zugang zu umfangreichen Immobilien-Datenbanken, die aktuellen Bodenrichtwerte des Gutachterausschusses und unsere eigene Verkaufshistorie. In der Vergangenheit stimmte unsere Einwertung nahezu immer mit dem erzielten Verkaufspreis überein.</p>
      <h2>Der passende Vertriebsweg</h2>
      <p>Entweder diskret über unsere Kundenkartei mit bonitätsstarken Kaufinteressenten oder breit angelegt über die marktführenden Immobilienportale sowie über unsere Schaukästen in der viel besuchten Hohenzollernstraße.</p>
      <p>Wenn Sie den Verkauf einer Immobilie in Betracht ziehen, rufen Sie uns an oder besuchen Sie uns zu einer ausführlichen Beratung im Ladenbüro.</p>
    </div>
    <figure class="hochbild">{img("assets/img/laden-eingang.jpg", "Eingang des Ladenbüros von H25 in der Hohenzollernstraße 25 mit Schaukästen", "(max-width: 900px) 100vw, 36vw")}
      <figcaption>Die Schaukästen am Ladenbüro</figcaption></figure>
  </div>
</section>
<section class="abschnitt abschnitt-putz">
  <div class="huelle zwei-spalten">
    <div>
      <h2>Was ist Ihre Immobilie wert?</h2>
      <p>Die Bewertung ist kostenfrei. Sie schicken uns die wichtigsten Angaben, wir melden uns mit einem Schätzwert und Informationen zu Lage und Infrastruktur.</p>
      <p><a class="knopf" href="bewertung.html">Zur Immobilienbewertung</a></p>
    </div>
    <div>
      <h2>Partner für Gutachten</h2>
      <p>Für ausführliche Wertgutachten arbeiten wir mit dem <a href="https://immoservice-wert.blogspot.com/"{EXT}>Sachverständigenbüro Knoll</a> zusammen.</p>
    </div>
  </div>
</section>
"""
    seite("verkaufen.html", "Immobilie verkaufen in München – H25 Immobilien", "Immobilienverkauf mit H25: Marktwerteinschätzung, Unterlagen, diskreter Vertrieb über die Kundenkartei, Portale und Schaukästen in Schwabing.", inhalt)


def formular_hinweis(pdf, was):
    return f"""<p class="klein">Beim Klick auf „E-Mail vorbereiten“ öffnet sich Ihr E-Mail-Programm mit Ihren Angaben an {MAIL}. Gesendet wird erst, wenn Sie dort auf Senden klicken. Es werden keine Daten über diese Website übertragen. <a href="datenschutz.html">Datenschutz</a></p>
<p class="klein">Lieber auf Papier? <a href="{pdf}" download>{was} als PDF</a> (zum Ausfüllen, per Post, Fax an {FAX_T} oder E-Mail zurück).</p>"""


def wahl(name, optionen, typ="radio"):
    return "".join(f'<label class="wahl"><input type="{typ}" name="{name}" value="{e(x)}"> {x}</label>' for x in optionen)


def bewertung():
    inhalt = seitenkopf("Immobilienbewertung", "Kostenfrei und vertraulich: Sie erhalten in Kürze den Schätzwert Ihrer Immobilie und Informationen zu Lage und Infrastruktur.",
                        ("Verkaufen", "verkaufen.html"), ("Immobilienbewertung", None)) + f"""<section class="abschnitt">
  <div class="huelle formular-raster">
    <form class="formular" data-mailform data-betreff="Immobilienbewertung" action="mailto:{MAIL}" method="post" enctype="text/plain">
      <fieldset><legend>Ihre Kontaktdaten</legend>
        <div class="felder">
          <div class="feld"><label for="b-name">Name</label><input id="b-name" name="Name" autocomplete="family-name" required></div>
          <div class="feld"><label for="b-vorname">Vorname</label><input id="b-vorname" name="Vorname" autocomplete="given-name"></div>
          <div class="feld"><label for="b-str">Straße</label><input id="b-str" name="Straße" autocomplete="street-address"></div>
          <div class="feld"><label for="b-plzort">PLZ und Wohnort</label><input id="b-plzort" name="PLZ und Wohnort"></div>
          <div class="feld"><label for="b-mail">E-Mail</label><input id="b-mail" name="E-Mail" type="email" autocomplete="email" required></div>
          <div class="feld"><label for="b-tel">Telefon <span class="hinweis">(freiwillig)</span></label><input id="b-tel" name="Telefon" type="tel" autocomplete="tel"></div>
        </div>
      </fieldset>
      <fieldset><legend>Immobilienart</legend><div class="wahlen">{wahl("Immobilienart", ["Eigentumswohnung", "Einfamilienhaus", "Doppelhaushälfte", "Reiheneckhaus", "Reihenmittelhaus"])}</div></fieldset>
      <fieldset><legend>Details zur Immobilie</legend>
        <div class="felder">
          <div class="feld"><label for="b-oplz">Postleitzahl und Ort</label><input id="b-oplz" name="Objekt PLZ und Ort" required></div>
          <div class="feld"><label for="b-ostr">Straße und Hausnummer</label><input id="b-ostr" name="Objekt Straße und Nr."></div>
          <div class="feld"><label for="b-bj">Baujahr</label><input id="b-bj" name="Baujahr" inputmode="numeric"></div>
          <div class="feld"><label for="b-wfl">Wohnfläche in m²</label><input id="b-wfl" name="Wohnfläche in m²" inputmode="decimal"></div>
          <div class="feld"><label for="b-zi">Zimmer</label><input id="b-zi" name="Zimmer" inputmode="decimal"></div>
          <div class="feld"><label for="b-bad">Badezimmer</label><input id="b-bad" name="Badezimmer" inputmode="numeric"></div>
          <div class="feld"><label for="b-gar">Garagenstellplätze</label><input id="b-gar" name="Garagenstellplätze" inputmode="numeric"></div>
          <div class="feld"><label for="b-aus">Außenstellplätze</label><input id="b-aus" name="Außenstellplätze" inputmode="numeric"></div>
        </div>
      </fieldset>
      <fieldset><legend>Zustand</legend><div class="wahlen">{wahl("Zustand", ["renovierungsbedürftig", "gut erhalten", "neu oder kürzlich renoviert"])}</div></fieldset>
      <fieldset><legend>Ausstattung</legend><div class="wahlen">{wahl("Ausstattung", ["einfach", "normal", "gehoben", "luxuriös"])}</div></fieldset>
      <label class="wahl einwilligung"><input type="checkbox" name="Einwilligung" value="ja" required> Ich bin mit der Verarbeitung meiner Angaben zur Erstellung der Immobilienbewertung und mit einer Kontaktaufnahme durch H25 einverstanden.</label>
      <p><button class="knopf" type="submit">E-Mail vorbereiten</button></p>
      {formular_hinweis("assets/docs/H25-Immobilienbewertung-Formular.pdf", "Bewertungsformular")}
    </form>
    <aside class="randnotiz">
      <h2>So geht es weiter</h2>
      <ol>
        <li>Sie schicken uns die Angaben per E-Mail, Fax oder Post.</li>
        <li>Wir werten sie mit Datenbanken, Bodenrichtwerten und unserer Verkaufshistorie aus.</li>
        <li>Sie erhalten in Kürze den Schätzwert und Informationen zu Lage und Infrastruktur.</li>
      </ol>
      <p>Fragen vorab? <a href="tel:{TEL}">{TEL_T}</a></p>
    </aside>
  </div>
</section>
"""
    seite("bewertung.html", "Kostenfreie Immobilienbewertung – H25 Immobilien München", "Kostenfreie Immobilienbewertung von H25 Immobilien: Angaben online oder als PDF schicken und Schätzwert mit Lageinformationen erhalten.", inhalt)


def suchauftrag():
    lagen = ["Schwabing", "Maxvorstadt", "Neuhausen", "Haidhausen", "Bogenhausen", "Lehel", "Au", "Glockenbach", "Sendling", "Isarvorstadt", "Zentrum", "Alle Altbau-Stadtteile", "Sonstige"]
    jn = ["ja", "nein", "nicht wichtig"]
    inhalt = seitenkopf("Immobiliensuchauftrag", "Sagen Sie uns, was Sie suchen. Sobald ein passendes Objekt hereinkommt, schicken wir es Ihnen umgehend mit den Eckdaten.",
                        ("Suchauftrag", None)) + f"""<section class="abschnitt">
  <div class="huelle formular-raster">
    <form class="formular" data-mailform data-betreff="Suchauftrag" action="mailto:{MAIL}" method="post" enctype="text/plain">
      <fieldset><legend>Ihre Kontaktdaten</legend>
        <div class="felder">
          <div class="feld"><label for="s-name">Name</label><input id="s-name" name="Name" autocomplete="family-name" required></div>
          <div class="feld"><label for="s-vorname">Vorname</label><input id="s-vorname" name="Vorname" autocomplete="given-name"></div>
          <div class="feld"><label for="s-mail">E-Mail</label><input id="s-mail" name="E-Mail" type="email" autocomplete="email" required></div>
          <div class="feld"><label for="s-tel">Telefon oder Mobil</label><input id="s-tel" name="Telefon" type="tel" autocomplete="tel"></div>
          <div class="feld"><label for="s-str">Straße <span class="hinweis">(freiwillig)</span></label><input id="s-str" name="Straße" autocomplete="street-address"></div>
          <div class="feld"><label for="s-ort">PLZ und Ort <span class="hinweis">(freiwillig)</span></label><input id="s-ort" name="PLZ und Ort"></div>
        </div>
      </fieldset>
      <fieldset><legend>Lage</legend><div class="wahlen">{wahl("Lage", lagen, "checkbox")}</div></fieldset>
      <fieldset><legend>Größe und Preis</legend>
        <div class="felder">
          <div class="feld"><label for="s-von">Wohnfläche ab m²</label><input id="s-von" name="Größe von m²" inputmode="numeric"></div>
          <div class="feld"><label for="s-bis">Wohnfläche bis m²</label><input id="s-bis" name="Größe bis m²" inputmode="numeric"></div>
          <div class="feld"><label for="s-zi">Anzahl Zimmer</label><input id="s-zi" name="Zimmer" inputmode="decimal"></div>
          <div class="feld"><label for="s-pv">Preis ab €</label><input id="s-pv" name="Preis von €" inputmode="numeric"></div>
          <div class="feld"><label for="s-pb">Preis bis maximal €</label><input id="s-pb" name="Preis bis maximal €" inputmode="numeric"></div>
          <div class="feld"><label for="s-et">Etage ab dem … OG</label><input id="s-et" name="Etage ab OG" inputmode="numeric"></div>
        </div>
      </fieldset>
      <fieldset><legend>Baujahr</legend><div class="wahlen">{wahl("Baujahr", ["Altbau", "Neubau", "1950–1960", "1970–1980", "nicht wichtig"], "checkbox")}</div></fieldset>
      <fieldset><legend>Etage</legend><div class="wahlen">{wahl("Etage", ["Erdgeschoss", "Dachgeschoss", "nicht wichtig"], "checkbox")}</div></fieldset>
      <div class="wahl-raster">
        <fieldset><legend>Lift</legend><div class="wahlen">{wahl("Lift", jn)}</div></fieldset>
        <fieldset><legend>Balkon</legend><div class="wahlen">{wahl("Balkon", jn)}</div></fieldset>
        <fieldset><legend>Terrasse</legend><div class="wahlen">{wahl("Terrasse", jn)}</div></fieldset>
        <fieldset><legend>Tiefgarage oder Stellplatz</legend><div class="wahlen">{wahl("TG/Stellplatz", jn)}</div></fieldset>
      </div>
      <fieldset><legend>Nutzung</legend><div class="wahlen">{wahl("Nutzung", ["Eigennutz", "Kapitalanlage"], "checkbox")}</div></fieldset>
      <div class="feld"><label for="s-sonst">Sonstiges</label><textarea id="s-sonst" name="Sonstiges" rows="4"></textarea></div>
      <label class="wahl einwilligung"><input type="checkbox" name="Einwilligung" value="ja" required> Ich willige ein, dass mir H25 Immobilien per E-Mail, Telefon, Fax oder SMS Informationen und Angebote entsprechend meinem Suchprofil schickt. Eine Weitergabe der Daten findet nicht statt. Die Einwilligung kann ich jederzeit widerrufen.</label>
      <p><button class="knopf" type="submit">E-Mail vorbereiten</button></p>
      {formular_hinweis("assets/docs/H25-Suchauftrag-Formular.pdf", "Suchauftrag-Formular")}
    </form>
    <aside class="randnotiz">
      <h2>Warum ein Suchauftrag?</h2>
      <p>Manche Objekte bieten wir diskret über unsere Kundenkartei an. Mit einem Suchauftrag stehen Sie darin.</p>
      <p>Sie können Ihren Suchauftrag auch persönlich im Ladenbüro stellen, Montag bis Freitag von 9:30 bis 19:00 Uhr.</p>
      <p><a href="angebote.html">Aktuelle Angebote ansehen</a></p>
    </aside>
  </div>
</section>
"""
    seite("suchauftrag.html", "Immobiliensuchauftrag – H25 Immobilien Schwabing", "Suchauftrag bei H25 Immobilien: Wunschlage, Größe, Preis und Ausstattung angeben und neue Objekte zuerst erhalten.", inhalt)


# ---------------------------------------------------------------- Weitere Seiten
def hausverwaltung():
    inhalt = seitenkopf("Hausverwaltung", "Die H25 Hausverwaltung erreichen Sie unter eigener Durchwahl und E-Mail-Adresse, im selben Haus wie das Maklerbüro.",
                        ("Hausverwaltung", None)) + f"""<section class="abschnitt">
  <div class="huelle zwei-spalten">
    <div class="karte-kontakt">
      <h2>H25 Hausverwaltung</h2>
      <address>Hohenzollernstraße 25<br>80801 München</address>
      <dl class="oeffnung">
        <div><dt>Telefon</dt><dd><a href="tel:{HV_TEL}">{HV_TEL_T}</a></dd></div>
        <div><dt>Fax</dt><dd>{FAX_T}</dd></div>
        <div><dt>E-Mail</dt><dd><a href="mailto:{HV_MAIL}">{HV_MAIL}</a></dd></div>
        <div><dt>Geschäftszeiten</dt><dd>Montag bis Freitag, 9:30–19:00 Uhr</dd></div>
      </dl>
    </div>
    <div>
      <h2>Für Eigentümer, Beiräte und Mieter</h2>
      <p>Für alle Fragen rund um die Verwaltung schreiben Sie an <a href="mailto:{HV_MAIL}">{HV_MAIL}</a> oder rufen Sie die Durchwahl der Hausverwaltung an.</p>
      <p>Für Kauf, Verkauf und Vermietung ist das Maklerbüro unter <a href="tel:{TEL}">{TEL_T}</a> erreichbar.</p>
    </div>
  </div>
</section>
"""
    seite("hausverwaltung.html", "Hausverwaltung – H25 Immobilien München", "H25 Hausverwaltung in der Hohenzollernstraße 25, München: Kontakt, Durchwahl und E-Mail.", inhalt)


def referenzen():
    fotos = sorted((ROOT / "assets/img/referenzen").glob("*.jpg"))
    bilder = "".join(f'<li>{img("assets/img/referenzen/" + f.name, "Von H25 vermitteltes Objekt, Referenzfoto " + str(i + 1), "(max-width: 760px) 50vw, 25vw")}</li>' for i, f in enumerate(fotos))
    gruppen = "".join(f'<div class="vermittelt-gruppe"><h3>{t} <span>{len(xs)} {zust}</span></h3><ul>{"".join(f"<li>{e(x)}</li>" for x in xs)}</ul></div>' for t, zust, xs in VERMITTELT)
    summe = sum(len(x[2]) for x in VERMITTELT)
    inhalt = seitenkopf("Referenzen", "Eine Auswahl der Immobilien, die wir zuletzt verkauft und vermietet haben, von Schwabing bis an den Luganer See.", ("Referenzen", None)) + f"""<section class="abschnitt">
  <div class="huelle">
    <h2>Zuletzt vermittelt <span class="zahl">{summe}</span></h2>
    <div class="vermittelt">{gruppen}</div>
  </div>
</section>
<section class="abschnitt abschnitt-holz">
  <div class="huelle">
    <h2>Aus dem Fotoarchiv</h2>
    <p class="lead">Objekte, die wir in den vergangenen Jahren betreut haben.</p>
    <ul class="archiv">{bilder}</ul>
  </div>
</section>
<section class="abschnitt">
  <div class="huelle zwei-spalten">
    <div><h2>Bewertungen unserer Kunden</h2><p>Erfahrungen mit H25 finden Sie bei <a href="{IS24}"{EXT}>ImmobilienScout24</a> und bei <a href="{WKDB}"{EXT}>Wer kennt den Besten</a>.</p></div>
    <div><h2>Ihre Immobilie als nächste Referenz?</h2><p>Wir beraten Sie gern zum Verkauf und zur Wertermittlung.</p><p><a class="knopf" href="verkaufen.html">Immobilie verkaufen</a></p></div>
  </div>
</section>
"""
    seite("referenzen.html", "Referenzen – verkaufte und vermietete Immobilien – H25 Immobilien", "Referenzen von H25 Immobilien: verkaufte Wohnungen und Häuser in München und Umgebung, vermietetes Gewerbe und Auslandsimmobilien.", inhalt)


def ueber():
    inhalt = seitenkopf("Über H25", "Ein Maklerbüro mit Ladenatmosphäre, seit über zwanzig Jahren in der Hohenzollernstraße.", ("Über H25", None)) + f"""<section class="abschnitt">
  <div class="huelle text-raster">
    <div class="fliesstext">
      <h2>Das Ladenbüro</h2>
      <p>H25 war das erste Maklerbüro mit gemütlicher Ladenatmosphäre in der Hohenzollernstraße. Über die Jahre sind viele Stammkunden dazugekommen, und daraus ist ein großer Empfehlungskreislauf entstanden, unter Kaufinteressenten wie unter Eigentümern.</p>
      <p>Wer vorbeikommt, kann sich in Ruhe über die aktuellen Angebote informieren, bei einem Espresso über die Wunschimmobilie sprechen oder den Suchauftrag direkt bei uns stellen.</p>
      <h2>Netzwerk</h2>
      <p>Durch die zentrale Lage und unser über Jahrzehnte geknüpftes Netzwerk zu Kollegen, Bauträgern und Family-Offices bieten wir umfassende Dienstleistungen rund um die Immobilie: Kauf, Verkauf, Vermietung, Bewertung und mit der H25 Hausverwaltung auch die laufende Betreuung.</p>
      <h2>Inhaber</h2>
      <p>Helmut Dorn führt H25 Immobilien als Inhaber.</p>
    </div>
    <figure class="hochbild">{img("assets/img/haus-h25-sonne.jpg", "Das Jugendstilhaus Hohenzollernstraße 25 bei Sonne", "(max-width: 900px) 100vw, 36vw")}</figure>
  </div>
</section>
<section class="abschnitt abschnitt-putz">
  <div class="huelle espresso-raster">
    <figure class="oval">{img("assets/img/buero-rundblick.jpg", "Rundblick durch das Ladenbüro von H25", "(max-width: 900px) 100vw, 50vw")}</figure>
    <div>
      <h2>Ein Blick ins Büro</h2>
      <p>Noch nicht bei uns gewesen? Im 360°-Rundgang können Sie sich vorab im Ladenbüro umsehen.</p>
      <p><a class="knopf" href="{MATTERPORT}"{EXT}>Rundgang öffnen</a></p>
      <p class="klein">Der Rundgang läuft auf der Plattform Matterport. Beim Öffnen gelten deren Datenschutzbestimmungen.</p>
    </div>
  </div>
</section>
<section class="abschnitt">
  <div class="huelle zwei-spalten">
    <div><h2>Partner</h2><ul class="partner"><li><a href="https://immoservice-wert.blogspot.com/"{EXT}>Sachverständigenbüro Knoll</a>, Gutachter</li><li><a href="https://citigrund.de/"{EXT}>citigrund</a></li></ul></div>
    <div><h2>Engagement</h2><p>Wir unterstützen die <a href="http://stiftungkleinehelden.de/"{EXT}>Stiftung Kleine Helden</a>.</p></div>
  </div>
</section>
"""
    seite("ueber-h25.html", "Über H25 – Immobilienmakler in der Hohenzollernstraße – H25 Immobilien", "H25 Immobilien: Maklerbüro mit Ladenatmosphäre in Schwabing, Inhaber Helmut Dorn, Netzwerk, Partner und virtueller Rundgang.", inhalt)


def kontakt():
    inhalt = seitenkopf("Kontakt und Anfahrt", "Besuchen Sie uns im Ladenbüro oder rufen Sie an.", ("Kontakt", None)) + f"""<section class="abschnitt">
  <div class="huelle kontakt-raster">
    <div class="karte-kontakt">
      <h2>H25 Immobilien</h2>
      <address>Hohenzollernstraße 25<br>80801 München</address>
      <dl class="oeffnung">
        <div><dt>Geschäftszeiten</dt><dd>Montag bis Freitag, 9:30–19:00 Uhr</dd></div>
        <div><dt>Telefon</dt><dd><a href="tel:{TEL}">{TEL_T}</a></dd></div>
        <div><dt>Fax</dt><dd>{FAX_T}</dd></div>
        <div><dt>E-Mail</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></div>
        <div><dt>Hausverwaltung</dt><dd><a href="tel:{HV_TEL}">{HV_TEL_T}</a>, <a href="mailto:{HV_MAIL}">{HV_MAIL}</a></dd></div>
      </dl>
    </div>
    <div>
      <h2>Anfahrt</h2>
      <p>Das Ladenbüro liegt im Erdgeschoss des Jugendstilhauses Hohenzollernstraße 25 in Schwabing, einer belebten Einkaufsstraße mit Läden und Cafés.</p>
      <p>Koordinaten: N 48°09'35.2", E 11°34'51.1"</p>
      <p class="links-reihe"><a class="knopf" href="{ROUTE}"{EXT}>Route planen</a> <a href="{OSM}"{EXT}>Auf OpenStreetMap ansehen</a></p>
      <p class="klein">Beide Links öffnen externe Kartendienste. Auf dieser Website ist keine Karte eingebunden.</p>
    </div>
    <figure class="kontakt-bild">{img("assets/img/laden-eingang.jpg", "Eingang zum Ladenbüro von H25 Immobilien in der Hohenzollernstraße 25", "(max-width: 900px) 100vw, 30vw")}</figure>
  </div>
</section>
"""
    seite("kontakt.html", "Kontakt und Anfahrt – H25 Immobilien, Hohenzollernstraße 25", "So erreichen Sie H25 Immobilien: Hohenzollernstraße 25, 80801 München, Telefon 089 330 38 220, Montag bis Freitag 9:30–19:00 Uhr.", inhalt)


def impressum():
    nachweis = "".join(f'<li>{t}: Foto von {a}, <a href="{u}"{EXT}>Wikimedia Commons</a>, Lizenz {l}</li>' for t, a, l, u in BILDNACHWEIS)
    inhalt = seitenkopf("Impressum", "", ("Impressum", None)) + f"""<section class="abschnitt">
  <div class="huelle fliesstext">
    <h2>Angaben gemäß § 5 DDG</h2>
    <p>H25 Immobilien<br>Hohenzollernstraße 25<br>80801 München</p>
    <p>Vertretungsberechtigter: Helmut Dorn (Inhaber)</p>
    <p>Telefon <a href="tel:{TEL}">{TEL_T}</a><br>Fax {FAX_T}<br>E-Mail <a href="mailto:{MAIL}">{MAIL}</a></p>
    <h2>Aufsichtsbehörde und Erlaubnis</h2>
    <p>Erlaubnis nach § 34c Absatz 1 Satz 1 Nummer 1 Gewerbeordnung (Immobilienmakler).<br>Zuständige Aufsichtsbehörde: Industrie- und Handelskammer für München und Oberbayern, Max-Joseph-Straße 2, 80333 München.</p>
    <h2>Bildnachweis</h2>
    <ul>{nachweis}<li>Objektfotos, Referenzfotos und Fotos des Ladenbüros: H25 Immobilien</li></ul>
    <h2>Schriften</h2>
    <p>Young Serif und Hanken Grotesk, SIL Open Font License 1.1, lokal eingebunden.</p>
  </div>
</section>
"""
    seite("impressum.html", "Impressum – H25 Immobilien", "Impressum von H25 Immobilien, Inhaber Helmut Dorn, Hohenzollernstraße 25, 80801 München.", inhalt)


def datenschutz():
    inhalt = seitenkopf("Datenschutz", "", ("Datenschutz", None)) + f"""<section class="abschnitt">
  <div class="huelle fliesstext">
    <h2>Verantwortlicher</h2>
    <p>H25 Immobilien, Inhaber Helmut Dorn, Hohenzollernstraße 25, 80801 München, Telefon {TEL_T}, E-Mail <a href="mailto:{MAIL}">{MAIL}</a>.</p>
    <h2>Diese Website</h2>
    <p>Diese Website setzt keine Cookies, verwendet keine Analyse- oder Trackingdienste und bindet keine Inhalte Dritter ein. Schriften und Bilder werden vom eigenen Server geladen.</p>
    <p>Beim Aufruf verarbeitet der Webserver technisch notwendige Daten (IP-Adresse, Zeitpunkt, aufgerufene Seite, Browserangaben) in Server-Protokollen, um die Website sicher auszuliefern (Art. 6 Abs. 1 lit. f DSGVO). Angaben zum Hosting-Anbieter werden vor der Veröffentlichung ergänzt.</p>
    <h2>Kontakt, Suchauftrag und Bewertung</h2>
    <p>Die Formulare für Suchauftrag und Immobilienbewertung übertragen keine Daten über diese Website. Sie bereiten eine E-Mail in Ihrem eigenen E-Mail-Programm vor, die Sie selbst absenden. Ihre Angaben verwenden wir zur Bearbeitung Ihrer Anfrage, für den Suchauftrag auf Grundlage Ihrer Einwilligung (Art. 6 Abs. 1 lit. a DSGVO), sonst zur Vertragsanbahnung (Art. 6 Abs. 1 lit. b DSGVO). Eine Weitergabe an Dritte findet nicht statt.</p>
    <h2>Externe Links</h2>
    <p>Links zu Kartendiensten, ImmobilienScout24, Bewertungsportalen und zum 360°-Rundgang (Matterport) öffnen fremde Websites. Erst dort gelten deren Datenschutzbestimmungen.</p>
    <h2>Ihre Rechte</h2>
    <p>Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch sowie das Recht, eine erteilte Einwilligung jederzeit zu widerrufen. Sie können sich außerdem bei einer Datenschutz-Aufsichtsbehörde beschweren, in Bayern beim Landesamt für Datenschutzaufsicht.</p>
  </div>
</section>
"""
    seite("datenschutz.html", "Datenschutz – H25 Immobilien", "Datenschutzerklärung von H25 Immobilien: keine Cookies, kein Tracking, Formulare per E-Mail.", inhalt)


def fehler():
    inhalt = seitenkopf("Diese Seite gibt es nicht", "Vielleicht ist das Angebot inzwischen verkauft oder vermietet.", ("Seite nicht gefunden", None)) + f"""<section class="abschnitt"><div class="huelle">
<p class="links-reihe"><a class="knopf" href="angebote.html">Aktuelle Angebote</a> <a href="suchauftrag.html">Suchauftrag stellen</a> <a href="index.html">Zur Startseite</a></p></div></section>
"""
    seite("404.html", "Seite nicht gefunden – H25 Immobilien", "Diese Seite gibt es nicht.", inhalt)


def nebendateien():
    seiten = ["index.html", "angebote.html", "kaufen.html", "mieten.html", "haeuser-wohnungen.html", "gewerbe-grossobjekte.html", "verkaufen.html",
              "bewertung.html", "suchauftrag.html", "hausverwaltung.html", "referenzen.html", "ueber-h25.html", "kontakt.html", "impressum.html",
              "datenschutz.html"] + [o["datei"] for o in OBJ]
    urls = "".join(f"<url><loc>{DOMAIN}{'' if s == 'index.html' else s}</loc></url>" for s in seiten)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', "utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nDisallow: /\n# Entwurf. Vor dem Livegang: Allow: / und Sitemap: {DOMAIN}sitemap.xml\n", "utf-8")
    (ROOT / "assets/img/favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="4" fill="#3e2a22"/>'
        '<text x="16" y="14" font-family="Georgia,serif" font-size="12" fill="#f7f5f1" text-anchor="middle">H</text><rect x="6" y="16.5" width="20" height="1.4" fill="#d0473c"/>'
        '<text x="16" y="28" font-family="Georgia,serif" font-size="10" fill="#f7f5f1" text-anchor="middle">25</text></svg>', "utf-8")


if __name__ == "__main__":
    startseite(); angebote(); kaufen(); mieten(); haeuser_wohnungen(); gewerbe()
    for o in OBJ:
        expose(o)
    verkaufen(); bewertung(); suchauftrag(); hausverwaltung(); referenzen(); ueber(); kontakt(); impressum(); datenschutz(); fehler(); nebendateien()
    print("fertig:", len(list(ROOT.glob("*.html"))), "Seiten")
