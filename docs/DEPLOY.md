# Deploying to GitHub Pages

The folder to publish is `site/`. Run `python build.py` again after every change.

## Before you publish
1. Edit `site.json`: `brand`, `person_name`, `email`, `domain`, `base_path`, `links`.
   - Project page at `https://USER.github.io/REPO/`: `domain` = `USER.github.io`, `base_path` = `/REPO`.
   - User page (`USER.github.io`) or a custom domain: `base_path` = `""`.
2. Replace the sample content: `items.json` (projects), `i18n.json` (all text), `methods.json` (optional "how it was made" steps), and the images in `src/`.
3. Delete `tools/make_samples.py` and the `src/images/*` samples once you have your own pictures. Put your portrait at `src/me.webp` and a 1200 x 630 card at `src/me-og.jpg`.
4. `python -m pytest -q` must pass (every language has every key, no broken link, no missing image).

## Option A: GitHub Actions (included)
1. Push the repo to GitHub.
2. Settings > Pages > Source: **GitHub Actions**.
3. Every push to `main` runs the tests, builds, and publishes `site/` (`.github/workflows/pages.yml`).

## Option B: publish `site/` yourself
Build locally and push the contents of `site/` to a `gh-pages` branch, or upload the folder to any static host (Cloudflare Pages, Netlify, S3). Use `--base-path ""` if the host serves the site at its root.

## Custom domain
Set `domain` in `site.json`, `base_path` to `""`, rebuild, and add the domain under Settings > Pages. Then submit `https://YOUR-DOMAIN/sitemap.xml` to a search console.

## Add a language
1. Copy the `en` block in `i18n.json` to a new key (for example `ja`) and translate the values. Keep the same keys.
2. In `items.json`, add the same key to `disclosure` and to each item's `title`, `sub`, `desc`, `role`, `format`; in `methods.json`, to each step's `t` and `d`.
3. `python build.py`. The new language appears at `/ja/` and in the toggle. The first language in `i18n.json` stays the default at the site root.

## Limits
Videos larger than 25 MB are rejected by GitHub Pages file limits, so this builder only handles images. Keep each image under a few hundred KB after conversion (the builder writes WebP).
