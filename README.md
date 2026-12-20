# nelsul.com

The portfolio of the nelsul apps, live at **https://nelsul.com**: [Games Night](https://github.com/nelsul/games-night), [Cotinha](https://github.com/nelsul/cotinha), [Albums](https://github.com/nelsul/albums), [EasyLife](https://github.com/nelsul/easylife) and the [nelsul account](https://github.com/nelsul/accounts).

One static page in two languages, Brazilian Portuguese at `/` and English at `/en/`, styled after apple.com: big banners, phone frames drawn in CSS and scroll animations. No framework and no requests to other sites. Everything in this repository (code, comments, docs, commits and pull requests) is in English; only the site's Portuguese text isn't.

## What's here

| Path | What |
|---|---|
| `site/index.html` | The page, in Portuguese. Written by hand: edit it directly |
| `site/en/index.html` | The page in English. **Generated** by `scripts/i18n.py`: never edit it by hand |
| `i18n/en.json` | How each piece of the page's text reads in English |
| `site/style.css` | All the styles, including the phone frames |
| `site/app.js` | Motion only (reveal on scroll, the pinned games carousel, the galleries' arrows). The page reads fine without it |
| `site/img/<app>/` | Screenshots, as JPEG at most 1400 px tall and never enlarged |
| `site/fonts/` | Bebas Neue (SIL OFL), for the Games Night title |
| `nginx/nelsul.com.conf` | The server's site file: pages not cached, `img/` and `fonts/` cached 30 days, `downloads/*.apk` served as an Android package. Installed by hand when it changes |
| `scripts/i18n.py` | Writes the English page from the Portuguese one and `i18n/en.json` |
| `scripts/check.py` | What CI runs: both pages parse, every local file they name exists, nothing loads from another site, every text has its English, and the English page is up to date |

## Run it locally

```sh
python3 -m http.server 8110 --bind 127.0.0.1 --directory site
```

Then open http://localhost:8110 (and http://localhost:8110/en/). Before a pull request: `python3 scripts/i18n.py && python3 scripts/check.py`.

## Two languages

The Portuguese page is the source. `python3 scripts/i18n.py` reads it, swaps every piece of text for its English in `i18n/en.json`, and writes `site/en/index.html`. A piece of text (a "unit") is the inside of the innermost element that holds text, inline tags included, or the value of an `alt`, `aria-label` or description attribute. `python3 scripts/i18n.py --list` prints them all.

`i18n/en.json` has three parts:

| Part | What |
|---|---|
| `text` | `{unit in Portuguese: the same unit in English}`, inline tags and all |
| `same` | Units that read the same in both languages: names, numbers, technologies |
| `markup` | What isn't text and differs: the `lang` attribute, the canonical address, where the language switch goes |

**To change a text:** edit it in `site/index.html`, change its key and its English in `i18n/en.json` (the key is the Portuguese unit, exactly), then run `scripts/i18n.py`. It refuses to write the page while a text has no English or `en.json` still has a text the page no longer has, and CI refuses a pull request whose English page is out of date.

A first visit to `/` from a browser that isn't set to Portuguese goes to `/en/` (a small script in the page's head). The switch in the nav (EN / PT) saves the choice in `localStorage`, and after that nobody is sent anywhere. The screenshots are the same in both languages: the apps themselves are in Portuguese.

## Phone frames

The frames are CSS (`.phone` in `style.css`), drawn to the iPhone 18 Pro's proportions, and every length follows the phone's own width, so a frame is right at any size. The class says what the screenshot is:

| Class | Screenshot | Frame |
|---|---|---|
| `phone` | iOS (it has its own status bar), 1206 x 2622 or the same shape | iPhone, with the Dynamic Island |
| `phone web` | A browser at 375 x 812, with no status bar | iPhone, with a status bar added above the page (`img/statusbar.svg`) on `--bar`, the color of the page's top edge |
| `phone android` | Android, 1080 x 2400 or the same shape | Android, with a camera hole |

A screenshot in another shape (16:9, for instance) is cropped by the frame, so don't use one.

## Screenshots

- Games Night, Cotinha and EasyLife: from each app's own repo (`docs/screenshots`), made with test data. EasyLife's come with the Simulator's frame around them, so only the screen is kept (`sips -c 1310 603 --cropOffset 26 39`).
- The nelsul account: the login emails in `docs/emails` of the accounts repo.
- **Albums: real screens from production**, by the owner's choice, showing a real trip and a real wedding. They exist only in this repo. Don't copy them into the Albums repo (its rule is no real people's photos), and don't add other people's photos here without asking them.

To capture an iOS screen in the right shape: an iPhone 18 Pro simulator, `xcrun simctl status_bar <udid> override --time 9:41`, then `xcrun simctl io <udid> screenshot <file>.png`.

## The Games Night APK

The page links `https://nelsul.com/downloads/GamesNight-<version>-android.apk`, a release build of `mobile/` in the games-night repo. APKs aren't in git: `scripts/publish-apk.sh <file>` puts one on the server, and a deploy never touches `downloads/`. A new version is a new file, plus its link, version and size in `site/index.html`.

## How a change ships

`main` is protected: every change is a pull request, and the `check` job must pass. A merge that touches `site/` deploys by itself (`.github/workflows/deploy.yml`): the site folder goes over SSH to a script on the server that can do nothing else, and the workflow then checks that nelsul.com serves that commit (`/version.txt`). `scripts/deploy.sh` is the manual fallback and gives the same result.

## Contributing

Corrections and improvements are welcome: open a pull request. Keep the page free of frameworks and of requests to other sites, and keep the text direct and in the first person (it's the author's portfolio), in both languages.
