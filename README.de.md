# Website von Schrotty74

[English](README.md)

Online: <https://schrotty74.github.io/apps/>

Eine Übersicht und 17 Projektseiten, jede mit eigenem Design, auf Deutsch und Englisch. Statisches HTML, ohne Framework, ohne Tracking und ohne fremde Server beim Laden.

## Wo was liegt

| Datei oder Ordner | Inhalt |
|---|---|
| `projekte.json` | Alle Projekte: Name, Kurztext, Farbe, Schrift, Bild, Voraussetzungen, Links |
| `seiten/` | Eine Datei pro Projekt mit Gestaltung und Text, dazu `_start.html` für die Übersicht |
| `sprachen/en/` | Die englischen Texte, eine Datei pro Seite. `_allgemein.json` gilt überall, `_links.json` tauscht Links aus |
| `assets/img/` | Bilder, nach Projekt sortiert |
| `assets/audio/` | Die Musik zum Anhören auf der Skybreak-Seite |
| `assets/fonts/` | Schriften samt Lizenz, lokal gespeichert |
| `assets/basis.css` | Was alle Seiten teilen: Navigation, Download-Teil, Fußzeile |
| `build.py`, `suche.py` | Bauen daraus die fertige Website in `_site/` |
| `versionen.json` | Zuletzt bekannte Versionen, automatisch gespeichert, falls GitHub nicht antwortet |

## Was von selbst passiert

GitHub baut die Website nach jeder Änderung auf `main` und einmal am Morgen neu. Dabei holt es die neuesten Versionsnummern und Download-Links aus den Releases. Nach einem Release musst du hier nichts ändern.

Findet der Lauf eine neue Version, speichert er sie auch in `versionen.json`. Das zählt für GitHub als Änderung. Gibt es in diesem Repository 60 Tage lang keine Änderung, schaltet GitHub den morgendlichen Lauf ab. Du schaltest ihn unter **Actions → Website veröffentlichen → Enable workflow** wieder ein.

## Häufige Änderungen

**Text auf einer Projektseite ändern:** Deutschen Satz in `seiten/` ändern. Danach in `sprachen/en/` den alten deutschen Satz links durch den neuen ersetzen und rechts das Englische anpassen. Ein `=` rechts heißt: in beiden Sprachen gleich.

**Kurztext in der Übersicht ändern:** `kurz` in `projekte.json` bearbeiten, Übersetzung in `sprachen/en/_allgemein.json`.

**Bild austauschen:** Neue WebP-Datei unter demselben Namen in `assets/img/<projekt>/` ablegen. Ein englisches Bild kommt mit gleichem Namen in den Unterordner `en/` und wird dann automatisch verwendet.

**Vorschaubild für geteilte Links:** Es liegt als JPG mit 1200 × 630 Pixeln in `assets/teilen/<slug>.jpg` und zeigt Name und Bild des Projekts, ohne weiteren Text, weil es für beide Sprachen gilt. Fehlt es, erscheint das Bild der Übersicht.

**Reihenfolge ändern:** Einträge in `projekte.json` umsortieren. Die Übersicht und „Nächstes Projekt“ folgen.

## Ein neues Projekt aufnehmen

Jede Projektseite hat ihr eigenes Design. Navigation, Download-Teil, Sprachumschaltung, Hell-Dunkel-Schalter und Fußzeile sind dagegen auf allen Seiten gleich. Kopiere also keine vorhandene Seite, um nur Farben und Namen auszutauschen.

1. **Design überlegen.** Farben, Schrift und Aufbau kommen aus dem Projekt selbst: aus Icon, Oberfläche oder Thema. Jede Seite braucht eine Idee, die nur zu ihr passt. TaktAtlas zeigt eine laufende Uhr, bei Funkenfuchs wählt man zwischen 20 Spielwelten. Vergleiche mit den vorhandenen Seiten. Die Schrift soll noch keine andere Seite als Hauptschrift verwenden.
2. **Eintrag in `projekte.json` anlegen**, mit denselben Feldern wie bei den anderen Projekten. `tags` bestimmt den Filter in der Übersicht (`mac`, `browser`, `spiele`, `tv`, `extras`), `dunkel` und `dunkeltext` die Farben im Dunkelmodus.
3. **Seite `seiten/<slug>.html` schreiben.** Die gemeinsamen Teile kommen über die Platzhalter weiter unten, mindestens `{{navi}}`, `{{download:…}}` und `{{fuss}}`, für Download-Knöpfe oben auch `{{knoepfe}}`. Sie werden nicht nachgebaut. Die dunklen Farben stehen im Block `/* Dunkelmodus */` am Ende des Stils.
4. **Bilder** als WebP in `assets/img/<slug>/` ablegen. Nur echte Screenshots ohne persönliche Daten verwenden.
5. **Schrift** als WOFF2 mit Lizenz in `assets/fonts/` ablegen. Nichts von fremden Servern laden.
6. **Englische Texte** in `sprachen/en/<slug>.json` eintragen, den Kurztext in `_allgemein.json`.
7. **Prüfen:** `python3 build.py --versionen` ausführen. Dann die Seite auf Deutsch und Englisch ansehen, hell und dunkel, am Handy (ab 320 Pixel Breite) und am Desktop.

Nur beschreiben, was das Projekt wirklich kann. Versionsnummern und Download-Links gehören nicht in den Text, sie kommen aus den Releases.

## Zwei Sprachen

Deutsch liegt direkt unter der Adresse, Englisch unter `/en/`. Wer keinen deutschen Browser hat, landet beim ersten Besuch auf Englisch. Die Wahl über „DE / EN“ bleibt im Browser gespeichert.

Fehlt eine Übersetzung, bricht `build.py` ab und nennt Datei und Satz. Die bisherige Website bleibt dann online, bis der Satz übersetzt ist. In Skripten markiert `T('…')` einen Text, der übersetzt wird.

**Impressum und Datenschutz:** Die Texte stehen in `seiten/_impressum.html` und `seiten/_datenschutz.html`. Name, Ort, E-Mail und Stand kommen aus `projekte.json`.

Die Adresse der Website steht in `projekte.json` unter `adresse`.

## Breite Bildschirme

Für ausführliche Abschnitte gibt es in `assets/basis.css` fertige Bausteine: `.alles` (Funktionen in Gruppen), `.schritte` (Anleitung mit Nummern), `.bilder2` (Text neben Bild) und `.fragen` (häufige Fragen). Die Farben legt jede Seite in ihrem eigenen Stil fest, auch für den Dunkelmodus.

Auf den Projektseiten ist der Inhalt höchstens 1560 Pixel breit und steht in der Mitte, nur einfarbige Flächen gehen bis an den Rand. Große Bilder und Animationen bleiben ebenfalls in der Mitte. Die Übersicht ist samt Kacheln höchstens 1640 Pixel breit. Unter 820 Pixel zeigt sie Bänder statt Kacheln. In den Stilen steht deshalb `calc(5*var(--vb))` statt `5vw`, sonst wachsen Schrift und Bilder auf großen Monitoren immer weiter. Abschnitte bekommen links und rechts `var(--g)` als Abstand. Beides steht in `assets/basis.css`. Hinter die Namen der CSS- und JS-Dateien setzt `build.py` einen Prüfwert, damit Browser nach einer Änderung nicht alte und neue Dateien mischen.

## Suchmaschinen

`suche.py` erzeugt die Sitemap, die Fehlerseite und die Angaben für Suchmaschinen und geteilte Links. Der Titel einer Projektseite besteht aus dem Namen und `suchtitel` in `projekte.json`. Dort gehört hinein, wonach jemand suchen würde, möglichst unter 60 Zeichen samt Namen. `kurz` ist die Beschreibung im Suchergebnis. `google` oben in `projekte.json` ist die Bestätigung für die Google Search Console und muss bleiben.

## Hell und dunkel

Die Website richtet sich nach der Einstellung am Gerät. Mit dem Symbol oben stellt man selbst um (`assets/modus.js`). Jede Seite hat ihre dunklen Farben im Block `/* Dunkelmodus */` am Ende ihres Stils in `seiten/`. In `projekte.json` bestimmen `dunkel` und `dunkeltext` die Farben für die Übersicht. Gibt es zu einem Bild eine zweite Fassung mit dem Namen `<name>-dunkel.webp`, erscheint sie im Dunkelmodus.

## Platzhalter in den Seiten

| Platzhalter | Ergebnis |
|---|---|
| `{{navi}}`, `{{fuss}}` | Navigation und Fußzeile |
| `{{knoepfe}}` | Download-Knöpfe mit aktuellen Links |
| `{{download:Überschrift}}` | Download-Teil mit Version, Voraussetzungen und Lizenz |
| `{{zoom:ordner/bild\|Beschreibung\|Unterschrift}}` | Bild, das sich groß öffnet |
| `{{bild:ordner/bild\|Beschreibung}}` | Einfaches Bild |

## Am eigenen Rechner ansehen

```sh
python3 build.py
open _site/index.html
```

## Lizenz

Der Code der Website steht unter der [GNU GPL v3](LICENSE). Die Schriften haben eigene Lizenzen, sie liegen in `assets/fonts/`. Bilder, Logos und Musik sind davon ausgenommen. Für sie gelten die Lizenzen der jeweiligen Projekte.
