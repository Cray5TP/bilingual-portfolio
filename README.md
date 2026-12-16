<p align="center"><img src="assets/hero.png" alt="One JSON file in, a bilingual portfolio out. Lighthouse 100 on the home page, measured." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.12-338ced?style=flat-square" alt="Python 3.12">
  <img src="https://img.shields.io/badge/tests-12_passing-00a888?style=flat-square" alt="12 tests passing">
  <img src="https://img.shields.io/badge/Lighthouse-100%2F100%2F100%2F100-e76624?style=flat-square" alt="Lighthouse 100 in all four categories">
</p>

<h1 align="center">🌐 A bilingual portfolio site in 5 seconds,<br>100 on every Lighthouse category.</h1>

<h3 align="center">A tiny Python script turns <code>items.json</code> + <code>i18n.json</code> into a static English/Korean portfolio with a language toggle, ready for GitHub Pages.<br>Numbers below are measured on the included sample site, not estimated.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>💯 100</h2><b>Lighthouse, all four categories</b><br><sub>4 pages, mobile preset, median of 3 runs</sub></td>
<td align="center" width="33%"><h2>⏱️ 5.1 s</h2><b>to build 24 pages</b><br><sub>8 projects, 2 languages, median of 5 cold runs</sub></td>
<td align="center" width="33%"><h2>📦 108 KB</h2><b>first view of the home page</b><br><sub>8 requests, no web fonts, one 827-byte script</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#%EF%B8%8F-limits">⚠️ Limits</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/screenshot.png" alt="The generated home page in English at / and in Korean at /ko/, side by side" width="100%"></p>

> [!NOTE]
> The person, projects and pictures in this repo are fictional. The images are drawn by `tools/make_samples.py` (shapes only, no photos). Replace them with your own.

<p align="center"><img src="assets/toggle.gif" alt="Filtering the work grid, then switching from English to Korean and back" width="88%"></p>

## 🌱 New here?

A portfolio is a web page that shows your work to clients or employers. If you work in two languages, keeping two versions of every page up to date is a chore. Here you write your projects once in a plain data file, run one command, and get a complete website with an English and a Korean version and a language button. It is for designers, developers and artists who want a fast, simple site on free GitHub hosting. The headline "100" is a score from Google's Lighthouse checker, which grades a page from 0 to 100 on speed, accessibility, good practices and search-friendliness, so 100 means no problem was found in any of the four.

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: the plain `items.json` data you write (Korean text elided). Right: the English and Korean pages `python build.py` generates from it. Regenerate with `python analysis/before_after.py`.

## 🤔 Why

Most portfolio builders want a framework, a theme and a build chain, and most of them make a second language an afterthought. This one is a single Python file, two JSON files and a stylesheet. The first language in `i18n.json` is the default and lives at the site root; every other language gets its own folder (`/ko/`, `/ja/`, ...), the same page at the same address, with `hreflang`, a sitemap and a toggle in the header.

| You edit | What it holds |
|---|---|
| `site.json` | brand, email, domain, `base_path` for GitHub Pages, profile links |
| `items.json` | projects: one image, optional gallery, and title/description/role per language |
| `i18n.json` | every string on the site, one block per language |
| `methods.json` | optional "how it was made" steps per project |
| `src/` | `style.css`, `app.js` (the category filter), your images |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="python build.py and python -m pytest -q with real output" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/bilingual-portfolio   # or use this repo as a template
cd bilingual-portfolio
pip install -r requirements.txt           # Pillow, plus pytest for the tests
python build.py --base-path ""            # writes site/, links work from the root
python -m http.server -d site 8000        # open http://localhost:8000
```

For a GitHub project page, leave `base_path` in `site.json` as `/bilingual-portfolio` (your repo name) and run plain `python build.py`. The included workflow `.github/workflows/pages.yml` runs the tests, builds and publishes `site/`. Step by step: [docs/DEPLOY.md](docs/DEPLOY.md).

## 📊 Results

One machine, one day: 2026-12-14, Windows 11, AMD64 desktop (Family 25 Model 97), Python 3.12.8, Lighthouse 13.8.0 on Chrome 156 with the default mobile preset, against a local `http.server`. Reproduce with `python analysis/measure.py`; raw numbers are in [analysis/results.json](analysis/results.json).

- **Lighthouse 100 / 100 / 100 / 100** (performance, accessibility, best practices, SEO) on the English home, work grid, a project page and the Korean home. Median of 3 runs per page. One of the three Korean home runs scored 80 on performance; I did not find out why.
- **108 KB** for the first view of the home page (93 KB of it images), 155 KB for the work grid, 43 to 47 KB for a project page.
- **5.1 s** median to build all 24 pages from cold (range 4.4 to 6.4 s over 5 runs). Nearly all of it is image conversion to WebP: in one warm process, 2.3 s for images and 0.03 s for writing the 24 HTML pages.
- **Two layout shifts found and fixed by measuring.** The first run scored CLS 0.333 on the tall poster page and 0.082 on the work grid. Causes: a `width:auto` image with no reserved height, and a filter bar that appeared only after the script ran. The numbers above are after the fix.

**How to read the numbers:** Lighthouse scores run from 0 to 100; 90 and above is considered good and 100 is the top. Page weight (KB) and build time (seconds) are better when lower: 108 KB for a first view is tiny (many pages are several MB), and 5.1 s to build 24 pages is quick. LCP is how long until the biggest thing on screen appears: under 2.5 s is good, and 1.04 to 1.19 s is well inside that. CLS is how much the page jumps around while loading: 0.1 or less is good, 0 is perfect, and the early 0.333 was bad before the fix.

<table><tr>
<td width="50%"><img src="assets/fig-lighthouse.png" alt="Fig. 1 Lighthouse scores"><br><sub><b>Fig. 1</b> Lighthouse scores, 4 pages × 4 categories, all 100 (median of 3).</sub></td>
<td width="50%"><img src="assets/fig-weight.png" alt="Fig. 2 first-view weight"><br><sub><b>Fig. 2</b> First-view weight: 108 KB home, 155 KB work grid, 43 KB project page (EN).</sub></td>
</tr><tr>
<td><img src="assets/fig-build.png" alt="Fig. 3 build time"><br><sub><b>Fig. 3</b> Build time of 24 pages, 5 cold runs, median 5.07 s.</sub></td>
<td><img src="assets/fig-lcp.png" alt="Fig. 4 Largest Contentful Paint"><br><sub><b>Fig. 4</b> Largest Contentful Paint 1.04 to 1.19 s under simulated mobile throttling; CLS 0.</sub></td>
</tr></table>

## ⚙️ How it works

- **One data flow.** `build.py` reads the three JSON files, converts each image to a full-size WebP (max 1800 px), a 900 px thumbnail and a 1200 x 630 social card cropped around the item's `focus` point, then writes plain HTML.
- **Languages are data.** `LANGS` is the key list of `i18n.json`. Add a block there plus one value per language in `items.json` and the new language appears in the toggle, the sitemap and `hreflang` tags. A test adds a language and builds it.
- **Search and sharing.** Canonical URLs, `hreflang` with `x-default`, an XML sitemap with alternates, Open Graph cards, and JSON-LD (`Person`, `VisualArtwork`) per page.
- **No layout jumps.** Every `<img>` carries `width`, `height` and an `aspect-ratio`; the tall-image rule uses an explicit width. A test checks every image tag.
- **Tests (12).** The build runs and exits 0; every i18n key exists in every language; no broken internal link (with and without `base_path`); no missing image file; no external request or tracker in the HTML; adding a language works; the script refuses to wipe a folder it did not create.

## 🛠️ Customize

- Edit `site.json` and `i18n.json`, replace the entries in `items.json`, drop your pictures in `src/`, run `python build.py`.
- Delete `tools/make_samples.py` and `src/images/*` once you have your own images. Put a portrait at `src/me.webp` (square) and a 1200 x 630 card at `src/me-og.jpg`.
- `python build.py --out DIR --base-path ""` builds somewhere else, for example for a custom domain.

## ⚠️ Limits

- Images only: no video, no CMS, no search, no RSS, no dark mode, no right-to-left layout.
- The sample images are flat shapes. A photo-heavy portfolio will weigh much more than 108 KB; the builder converts to WebP but does not resize below 900 px thumbnails.
- Lighthouse ran against a local Python server: no TLS, no HTTP/2, no compression, no CDN. Transfer sizes on GitHub Pages will be smaller (gzip) and latency different.
- One machine, one day, three runs per page. One Korean home run scored 80 and the cause is unknown.
- Fonts are the system stack (Pretendard, Apple SD Gothic Neo and Malgun Gothic for Korean), so it looks a little different on each OS.
- I did not run the GitHub Actions workflow; it follows the official Pages actions but is untested here.

## 📖 Words used here

- **Portfolio:** a page or site that shows examples of your work.
- **Static site:** a website made of ready-made files, with no server program running behind it. It is cheap, fast and safe, and GitHub Pages can host it for free.
- **GitHub Pages / GitHub Actions workflow:** GitHub's free hosting for static sites, and the automatic job (`pages.yml`) that tests, builds and publishes the site when you push changes.
- **JSON:** a plain text file of data in a tidy format. Here it holds your projects and all the words on the site.
- **i18n:** short for "internationalization", meaning a site that supports several languages. `i18n.json` holds the text for each language.
- **`hreflang` / sitemap / canonical URL:** hints to search engines. `hreflang` says "this page also exists in Korean", a sitemap lists all pages, and a canonical URL names the main address of a page.
- **Open Graph card / JSON-LD:** extra information in a page. The card is the preview picture and title shown when you share a link; JSON-LD describes the page to search engines in a data format.
- **Lighthouse:** a free checker built into Chrome that grades a page's speed, accessibility, best practices and SEO.
- **SEO:** search engine optimization, making a page easy for Google and others to find and understand.
- **Accessibility:** whether people with disabilities, for example with screen readers, can use the page.
- **Mobile preset / throttling:** a Lighthouse setting that pretends to be a phone on a slower network.
- **LCP (Largest Contentful Paint):** the time until the biggest visible item has appeared.
- **CLS (Cumulative Layout Shift):** how much things jump around while the page loads. Lower is better.
- **WebP / thumbnail:** WebP is a picture format with smaller files than JPEG or PNG; a thumbnail is a small copy of a picture.
- **KB / ms / s:** kilobyte (a small unit of file size), millisecond (a thousandth of a second), second.
- **Median / cold run:** the middle value of several runs; a cold run starts with nothing cached, so it is the slow case.
- **Request / TLS / HTTP/2 / gzip / CDN:** a request is one file fetched by the browser. The rest are web speed and safety features that a real host adds (encryption, faster transfer, compression, servers around the world), which the local test server did not have.
- **Template / `base_path`:** a template is a repo you copy as your starting point; `base_path` is the folder name in the site's address when it lives at `username.github.io/repo-name`.
- **pip / pytest / Pillow:** pip installs Python packages, pytest runs the tests and Pillow handles pictures.
- **MIT:** a licence that lets you use and change the code freely.

## ⭐ If this helped

Star the repo, and open an issue with the language you added.

## 📄 License

MIT
