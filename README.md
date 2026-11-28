# Website-Entwurf H25 Immobilien, Hohenzollernstraße 25, München-Schwabing

Statische Website (HTML, CSS, wenig JavaScript) ohne Cookies, Tracking oder eingebundene Dienste Dritter. Schriften und Bilder liegen lokal.
Lokal ansehen: ZIP entpacken und `index.html` öffnen, oder im Ordner `python3 -m http.server` starten.
Erzeugt mit `python3 -I _werkzeuge/build.py` (Objektdaten: `_werkzeuge/objekte.json`, gewonnen mit `extrahiere.py` aus den Exposé-Seiten von h25.de).
Alle Seiten tragen `noindex, nofollow`, `robots.txt` sperrt alles – vor dem Livegang in `build.py` (Funktion `head`, `nebendateien`) ändern.

## Gestaltung
Leitidee „Das Ladenbüro Nr. 25“: Die Marke ist das Jugendstilhaus und das Schaufenster in der Hohenzollernstraße.
- Farben aus dem Haus: Kalkputz #DCD8D2, Papier #F7F5F1, Fensterholz #3E2A22, Tinte #221E1C, die rote Linie des H25-Logos #B0281F (nur als Linie und Markierung).
- Schriften: Young Serif (Überschriften, erinnert an Ladenschilder), Hanken Grotesk (Text), beide SIL OFL 1.1, lokal.
- Wortmarke als Satz nachgebaut: H, rote Linie, 25 – wie im bestehenden Logo.
- Startseite: Einstieg mit der Fassade Nr. 25, dann das „Schaufenster“ (alle aktuellen Exposés als Aushänge, seitlich blätterbar), „Erst ein Espresso“ mit dem Rundblick ins Büro, Verkauf mit den drei Vertriebswegen, Hohenzollernstraße, Leitsatz.
- Ladenzeile oben zeigt nach den Geschäftszeiten (Mo–Fr 9:30–19:00, Zeitzone München), ob gerade geöffnet ist. Feiertage kennt sie nicht.
- Ein einziger Auftakt: Linie unter der Adresse zieht sich, Fassade erscheint; bei „Bewegung reduzieren“ entfällt beides.

## Seiten (25)
Start, Angebote (mit Suche und Filtern Kauf/Miete, Objektart, Region, Suchbegriff), Kaufen, Mieten, Häuser und Wohnungen, Gewerbe und Großobjekte, 9 Exposé-Seiten, Immobilie verkaufen, Immobilienbewertung, Suchauftrag, Hausverwaltung, Referenzen, Über H25, Kontakt und Anfahrt, Impressum, Datenschutz, 404, dazu `sitemap.xml`, `robots.txt`.

## Funktionen der alten Seite und wie sie erhalten sind
- **Angebote:** alle 9 am 28.11.2026 auf h25.de als nicht verkauft/vermietet geführten Objekte mit Originaltexten, Fakten, Preisen und allen Fotos. Keine Objekte, Preise oder Angaben erfunden. Kategorien ohne Angebot zeigen „derzeit keine Angebote“.
- **Grundrisse und Kurzexposé:** verlinken direkt auf die Originaldateien auf h25.de (alle 21 Links geprüft, Status 200).
- **Suchauftrag und Bewertung:** wie bisher per E-Mail, Fax oder Post. Neu: Online-Formular mit genau den Feldern der beiden PDF-Vordrucke, das eine E-Mail an info@h25.de im eigenen Mailprogramm vorbereitet (keine Server-Übertragung). Die Original-PDFs liegen unter `assets/docs/` zum Download.
- **Suche:** die alte Volltextsuche (Contao) ist durch die Filter- und Suchbox auf der Angebotsseite ersetzt.
- **ImmobilienScout24:** das eingebettete Bewertungs-Widget wurde nicht übernommen (externer Dienst); stattdessen Links zum Anbieterprofil. Ebenso „Wer kennt den Besten“ als Link.
- **Virtueller Blick ins Büro:** Matterport-Rundgang als externer Link (nicht eingebettet), mit Hinweis.
- **Routenplaner:** Originallink (g.page) plus OpenStreetMap-Link, keine eingebettete Karte.

## Vor Veröffentlichung von H25 zu klären
1. **Friseursalon:** Der Text nennt „Schellingstraße 78“, Bildordner und Kurzexposé auf h25.de heißen „Viktor-Scheffel-Str. 15“. Welche Adresse stimmt? Ablöse steht im Original als „VB € 60.000“; auf der Karte steht „Ablöse nach Vereinbarung“, im Exposé der Originaltext.
2. **ImmobilienScout24-Links:** Drei Exposés auf h25.de verlinken dieselbe Exposé-Nummer 137903041 (Neuhausen, Lehel, Unterjesingen). Deshalb verlinkt der Entwurf nur das Anbieterprofil. Korrekte Exposé-Links nachreichen, falls gewünscht.
3. **Tippfehler im Original übernommen bzw. korrigiert:** Neuhausen „TG-Platz € 39,000,00“ → € 39.000,00; „gewachsenenMünchner“ → getrennt. Bitte Preise prüfen.
4. **„Seit über zwanzig Jahren“:** Die alte Startseite sagt „seit nunmehr 20 Jahren“ ohne Datum. Genaues Gründungsjahr nennen, dann kann es konkret dastehen.
5. **Hausverwaltung:** Die alte Seite enthält nur Kontaktdaten (089 330 38 228, hv@h25.de). Welche Leistungen und Objektarten sollen beschrieben werden? Ansprechpartner?
6. **Impressum:** Übernommen: Inhaber, § 34c GewO, IHK München als Aufsichtsbehörde. Fehlen: USt-IdNr. (falls vorhanden). Der Hinweis auf die EU-OS-Plattform wurde weggelassen (Plattform seit Juli 2025 eingestellt). Erklärung zur Verbraucherstreitbeilegung (§ 36 VSBG) bitte selbst festlegen.
7. **Datenschutz:** neu für eine Seite ohne Cookies und Tracking. Hosting-Anbieter ergänzen.
8. **Partner:** citigrund ist auf der alten Seite nur als Logo verlinkt – genauen Namen und Art der Partnerschaft bestätigen. „Sachverständigenbüro Knoll“ verlinkt wie bisher auf immoservice-wert.blogspot.com.
9. **Mitarbeitende und Porträt:** Die alte Seite zeigt nur den Inhaber im Impressum. Ein Porträt von Helmut Dorn und ggf. dem Team würde „Über H25“ deutlich stärken.
10. **Fotos:** Objektfotos liegen nur in 640 px Breite vor; für große Darstellung wären die Originaldateien besser. Referenzfotos sind unbeschriftet – Ort/Objektart ergänzen?
11. **Mietangebote:** „Wohnen auf Zeit“, Mietwohnungen, Mietshäuser, Ausland und Großobjekte haben derzeit keine Angebote; die Seiten sagen das offen.

## Bildnachweis
- Fassade Hohenzollernstraße 25: Digital cat, Wikimedia Commons, CC BY-SA 3.0.
- Hohenzollernstraße 11 und 38: Ricardalovesmonuments, Wikimedia Commons, CC BY-SA 4.0.
- Objektfotos, Referenzfotos, Büro-Rundblick, Eingang und Fassade bei Sonne (zugeschnitten): H25 Immobilien (h25.de).
Nachweis auch im Impressum.

## Prüfung (28.11.2026)
Alle 25 Seiten per Skript: interne Links, Bilder und Anker vorhanden, je eine `h1`, keine Platzhalter. Kein horizontales Scrollen bei 375, 768 und 1024 px. Im Browser: Startseite 1440 und 375 px, Mobilmenü mit Untermenü, Schaufenster, Angebotsfilter (Suchbegriff, Kauf/Miete, Leerzustand, Zurücksetzen), Exposé mit Galerie und Fotoansicht (vor/zurück), Referenzen, Mieten. Schriften geladen, Netzwerk ohne Fehler (alle Anfragen 200/304), Konsole ohne Skriptfehler.
Nicht automatisch getestet: das tatsächliche Öffnen des Mailprogramms durch die Formulare.
