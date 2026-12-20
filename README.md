# nelsul.com

The portfolio of the nelsul apps, live at **https://nelsul.com**: [Games Night](https://github.com/nelsul/games-night), [Cotinha](https://github.com/nelsul/cotinha), [Albums](https://github.com/nelsul/albums), [EasyLife](https://github.com/nelsul/easylife) and the [nelsul account](https://github.com/nelsul/accounts).

One static page in Brazilian Portuguese, styled after apple.com: big banners, phone frames drawn in CSS and scroll animations. No build step, no framework and no requests to other sites. Code and docs are in English.

## What's here

| Path | What |
|---|---|
| `site/index.html` | The page. Written by hand: edit it directly |
| `site/style.css` | All the styles, including the phone frames |
| `site/app.js` | Motion only (reveal on scroll, the pinned games carousel, the galleries' arrows). The page reads fine without it |
| `site/img/<app>/` | Screenshots, as JPEG at most 1400 px tall and never enlarged |
| `site/fonts/` | Bebas Neue (SIL OFL), for the Games Night title |
| `nginx/nelsul.com.conf` | The server's site file: pages not cached, `img/` and `fonts/` cached 30 days, `downloads/*.apk` served as an Android package. Installed by hand when it changes |
| `scripts/check.py` | What CI runs: the page parses, every local file it names exists, nothing loads from another site |

## Run it locally

```sh
python3 -m http.server 8110 --bind 127.0.0.1 --directory site
```

Then open http://localhost:8110. Before a pull request: `python3 scripts/check.py`.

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

Corrections and improvements are welcome: open a pull request. Keep the page free of build steps and of requests to other sites, and keep the text direct, in the first person (it's the author's portfolio) and in pt-BR.
