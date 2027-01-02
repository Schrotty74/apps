# Schrotty74 website

[Deutsch](README.de.md)

Online: <https://schrotty74.github.io/apps/>

An overview and 17 project pages in English and German, each with its own design. It is static HTML with no framework and no tracking, and it loads nothing from third-party servers.

## Where things are

| File or folder | Contents |
|---|---|
| `projekte.json` | All projects: name, short text, colour, font, image, requirements, links |
| `seiten/` | One file per project with its design and German text, plus `_start.html` for the overview |
| `sprachen/en/` | The English texts, one file per page. `_allgemein.json` applies everywhere, `_links.json` swaps links |
| `assets/img/` | Images, sorted by project |
| `assets/audio/` | The music you can play on the Skybreak page |
| `assets/fonts/` | Fonts with their licences, stored locally |
| `assets/basis.css` | What all pages share: navigation, download section, footer |
| `build.py`, `suche.py` | Build the finished website in `_site/` |
| `versionen.json` | Last known versions, saved automatically and used if GitHub does not respond |

## What happens by itself

GitHub rebuilds the website after every change to `main` and once every morning. It reads the latest version numbers and download links from the releases, so you do not need to change anything here after a release.

When the run finds a new version, it also saves it in `versionen.json`. GitHub counts that as a change. If this repository goes 60 days without a change, GitHub turns off the morning run. You can turn it back on under **Actions → Website veröffentlichen → Enable workflow**.

## Common changes

**Change text on a project page:** Edit the German sentence in `seiten/`. Then open the matching file in `sprachen/en/`, replace the old German sentence on the left with the new one and update the English on the right. A `=` on the right means the text is the same in both languages.

**Change the short text in the overview:** Edit `kurz` in `projekte.json` and its translation in `sprachen/en/_allgemein.json`.

**Replace an image:** Save the new WebP file under the same name in `assets/img/<project>/`. An English version goes into the `en/` subfolder under the same name and is then used automatically.

**Preview image for shared links:** It is a 1200 × 630 pixel JPG at `assets/teilen/<slug>.jpg`. It shows the name and a picture of the project and no other text, because both languages use it. Without one, the overview image appears.

**Change the order:** Move the entries in `projekte.json`. The overview and “Next project” follow.

## Adding a project

Every project page has its own design. Navigation, download section, language switch, light/dark switch and footer are the same everywhere. Don't copy an existing page and just swap the colours and the name.

1. **Plan the design.** Take colours, typeface and layout from the project itself: its icon, its interface or its subject. Each page needs one idea that only fits that project. TaktAtlas shows a running clock, and Funkenfuchs lets you pick from 20 game worlds. Compare it with the existing pages. Choose a main typeface that no other page uses as its main typeface.
2. **Add an entry to `projekte.json`** with the same fields as the other projects. `tags` sets the filter in the overview (`mac`, `browser`, `spiele`, `tv`, `extras`). `dunkel` and `dunkeltext` set the dark mode colours.
3. **Write `seiten/<slug>.html`.** Use the placeholders below for the shared parts, at least `{{navi}}`, `{{download:…}}` and `{{fuss}}`, plus `{{knoepfe}}` for download buttons at the top. Don't rebuild them. Dark colours go into the `/* Dunkelmodus */` block at the end of the styles.
4. **Add images** as WebP to `assets/img/<slug>/`. Use real screenshots without personal data.
5. **Add the font** as WOFF2 with its licence to `assets/fonts/`. Load nothing from third-party servers.
6. **Add the English texts** to `sprachen/en/<slug>.json` and the short text to `_allgemein.json`.
7. **Check the result.** Run `python3 build.py --versionen`. Then view the page in German and English, light and dark, on a phone (from 320 pixels wide) and on a desktop.

Only describe what the project can do. Leave version numbers and download links out of the text, because they come from the releases.

## Two languages

German is at the main address, English is under `/en/`. Visitors without a German browser are sent to English on their first visit. The choice made with “DE / EN” is stored in the browser.

If a translation is missing, `build.py` stops and names the file and sentence. The current website stays online until the sentence is translated. In scripts, `T('…')` marks a text to translate.

**Legal notice and privacy:** The texts are in `seiten/_impressum.html` and `seiten/_datenschutz.html`. Name, place, email and date come from `projekte.json`.

The website address is stored in `projekte.json` under `adresse`.

## Wide screens

`assets/basis.css` has ready-made blocks for the longer sections: `.alles` (features in groups), `.schritte` (numbered steps), `.bilder2` (text next to an image) and `.fragen` (common questions). Each page sets their colours in its own style, including dark mode.

On project pages the content is at most 1560 pixels wide and centered; only plain colored areas reach the edges. Large images and animations stay in the center as well. The overview, tiles included, is at most 1640 pixels wide. Below 820 pixels it shows bands instead of tiles. Styles therefore use `calc(5*var(--vb))` instead of `5vw`, because text and images would otherwise keep growing on large monitors. Sections use `var(--g)` as left and right padding. Both are defined in `assets/basis.css`. `build.py` adds a checksum to the names of CSS and JS files so that browsers never mix old and new files after a change.

## Search engines

`suche.py` creates the sitemap, the error page and the details for search engines and shared links. The title of a project page is its name plus `suchtitel` from `projekte.json`. Put in what people would search for and keep it under 60 characters with the name if you can. `kurz` is the description in search results. `google` at the top of `projekte.json` is the Google Search Console verification and has to stay.

## Light and dark

The website follows the device setting. The icon at the top switches manually (`assets/modus.js`). Each page keeps its dark colours in the block `/* Dunkelmodus */` at the end of its style in `seiten/`. In `projekte.json`, `dunkel` and `dunkeltext` set the colours for the overview. If an image has a second version named `<name>-dunkel.webp`, it is used in dark mode.

## Placeholders in the pages

| Placeholder | Result |
|---|---|
| `{{navi}}`, `{{fuss}}` | Navigation and footer |
| `{{knoepfe}}` | Download buttons with current links |
| `{{download:Heading}}` | Download section with version, requirements and licence |
| `{{zoom:folder/image\|Description\|Caption}}` | Image that opens in full size |
| `{{bild:folder/image\|Description}}` | Plain image |

## View it on your own computer

```sh
python3 build.py
open _site/index.html
```

## Licence

The website code is licensed under the [GNU GPL v3](LICENSE). The fonts have their own licences in `assets/fonts/`. Images, logos and music are not covered by the GPL. The licences of the individual projects apply to them.
