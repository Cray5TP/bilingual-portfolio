#!/usr/bin/env python3
"""items.json + i18n.json + site.json -> a static multi-language portfolio (site/).

Usage:  python build.py [--root DIR] [--out DIR] [--base-path /sub/path]
The first language in i18n.json is the default and lives at the site root;
every other language gets its own folder (/ko/, /ja/, ...). Add a language by
adding a block to i18n.json and a value per language in items.json.
"""
import argparse
import hashlib
import html
import json
import os
import shutil
import sys
import time
from datetime import date
from pathlib import Path

from PIL import Image

E = html.escape
MARKER = ".bilingual-portfolio-out"  # only folders carrying this file are ever wiped
HL = {"zh": "zh-Hans"}  # hreflang/lang attribute overrides (the folder stays /zh/)
CUR_P, CUR_T = ' aria-current="page"', ' aria-current="true"'
NAV = [("home", ""), ("work", "work/"), ("about", "about/"), ("contact", "contact/")]

# Filled by load(); the page functions read them.
ROOT = SRC = SITE = CFG = DATA = T = METHODS = None
LANGS, BASE, BP, BRAND, LOGO, PROFILE_LINKS = [], "", "", "", "", ""


def load(root, out, base_path=None):
    global ROOT, SRC, SITE, CFG, DATA, T, METHODS, LANGS, BASE, BP, BRAND, LOGO, PROFILE_LINKS
    ROOT, SRC, SITE = Path(root).resolve(), Path(root).resolve() / "src", Path(out).resolve()
    rd = lambda n: json.loads((ROOT / n).read_text(encoding="utf-8"))
    CFG, DATA, T = rd("site.json"), rd("items.json"), rd("i18n.json")
    METHODS = rd("methods.json") if (ROOT / "methods.json").exists() else {}
    LANGS = list(T)
    BRAND = CFG["brand"]
    BP = (CFG.get("base_path", "") if base_path is None else base_path).rstrip("/")
    BASE = f"https://{CFG['domain']}{BP}"  # absolute URLs for canonical/OG/sitemap
    LOGO = "".join(f'<span class="b{i}">{E(s)}</span>' for i, s in enumerate(CFG.get("logo") or [BRAND]))
    PROFILE_LINKS = "".join(f'<a href="{E(u)}" rel="me noopener">{E(k)}</a>' for k, u in CFG["links"].items() if u)


# ---------- images ----------
def save_webp(im, path, max_w, max_h=99999, q=82):
    im = im.convert("RGB")
    r = min(max_w / im.width, max_h / im.height, 1)
    if r < 1:
        im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "WEBP", quality=q, method=5)
    return im.size


def cover_crop(im, w, h, focus):
    """Crop to the target ratio around a focus point, then resize."""
    im = im.convert("RGB")
    if im.width / im.height > w / h:
        nw = round(im.height * w / h)
        x = round((im.width - nw) * focus[0])
        box = (x, 0, x + nw, im.height)
    else:
        nh = round(im.width * h / w)
        y = round((im.height - nh) * focus[1])
        box = (0, y, im.width, y + nh)
    return im.crop(box).resize((w, h), Image.LANCZOS)


def open_src(rel):
    p = SRC / rel
    if not p.is_file():
        sys.exit(f"missing image: src/{rel}")
    im = Image.open(p)
    im.load()
    return im


def prepare_items():
    a = SITE / "assets"
    items = []
    for it in DATA["items"]:
        it = dict(it)
        im = open_src(it["full"])
        it["w"], it["h"] = save_webp(im, a / f"{it['id']}.webp", 1800, 2200)
        it["tw"], it["th"] = save_webp(im, a / f"{it['id']}-s.webp", 900, 1200, 78)
        cover_crop(im, 1200, 630, it.get("focus", [0.5, 0.5])).save(a / f"{it['id']}-og.jpg", quality=86)
        it["gallery_files"] = []
        for n, g in enumerate(it.get("gallery", []), 1):
            gi = open_src(g)
            name = f"{it['id']}-g{n}.webp"
            w, h = save_webp(gi, a / name, 800)
            it["gallery_files"].append((name, w, h))
        items.append(it)
    return items


# ---------- page pieces ----------
def L(lang, path=""):
    """Site-absolute URL of a page; the default language sits at the root."""
    return BP + ("/" if lang == LANGS[0] else f"/{lang}/") + path


def A(path):
    return f"{BP}/{path}"


def tr(s):
    return s.replace("{brand}", BRAND)


def ach_html(t):
    rows = "".join(
        f'<li><span class="y">{E(y)}</span><div><b>'
        + (f'<a href="{E(u)}" rel="noopener">{E(h)}</a>' if u else E(h))
        + f'</b>{f"<small>{E(d)}</small>" if d else ""}</div></li>'
        for y, h, d, u in t["ach"])
    return f'<ul class="ach">{rows}</ul>'


def head(lang, path, title, desc, og_img, ld=None):
    t = T[lang]
    alts = "".join(f'<link rel="alternate" hreflang="{HL.get(x, x)}" href="{BASE}{L(x, path)[len(BP):]}">' for x in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{BASE}{L(LANGS[0], path)[len(BP):]}">'
    ldj = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    css_v = hashlib.md5((SRC / "style.css").read_bytes()).hexdigest()[:6]  # cache-busting
    url = f"{BASE}{L(lang, path)[len(BP):]}"
    return f"""<!doctype html>
<html lang="{HL.get(lang, t['html_lang'])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{E(BRAND)}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/{og_img}">
<meta property="og:locale" content="{t['og_locale']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 8 8'%3E%3Ccircle cx='4' cy='4' r='3.5' fill='%231d4ed8'/%3E%3C/svg%3E">
<link rel="stylesheet" href="{A('style.css')}?v={css_v}">
<noscript><style>.filters{{display:none}}</style></noscript>
{ldj}
</head>
"""


def header(lang, path, page):
    t = T[lang]
    nav = "".join(f'<a href="{L(lang, p)}"{CUR_P if page == k else ""}>{E(t["nav"][k])}</a>' for k, p in NAV)
    sw = "".join(
        f'<a href="{L(x, path)}" hreflang="{HL.get(x, x)}" lang="{HL.get(x, x)}" title="{E(T[x]["lang_name"])}"{CUR_T if x == lang else ""}>{x.upper()}</a>'
        for x in LANGS)
    return f"""<body class="p-{page}">
<a class="skip" href="#main">{E(t['skip'])}</a>
<header class="top"><div class="wrap">
<a class="brand" href="{L(lang)}" aria-label="{E(BRAND)}">{LOGO}</a>
<div class="langs" role="group" aria-label="{E(t['lang_label'])}">{sw}</div>
<nav class="nav" aria-label="Main">{nav}</nav>
</div></header>
<main id="main">
"""


def footer(lang):
    t = T[lang]
    links = "".join(f'<a href="{E(u)}" rel="me noopener">{E(k)}</a>' for k, u in CFG["links"].items() if u)
    return f"""</main>
<footer class="foot"><div class="wrap">
<p class="disc">{E(DATA['disclosure'][lang])}</p>
<div class="frow"><span>&copy; {date.today().year} {E(BRAND)}</span><span>{E(t['footer_note'])}</span>{links}</div>
</div></footer>
<script src="{A('app.js')}" defer></script>
</body></html>
"""


def img_tag(it, which="s"):
    if which == "s":
        src, w, h, lazy = f"{A('assets/' + it['id'])}-s.webp", it["tw"], it["th"], 'loading="lazy"'
    else:
        src, w, h, lazy = f"{A('assets/' + it['id'])}.webp", it["w"], it["h"], 'fetchpriority="high"'
    fx, fy = it.get("focus", [0.5, 0.5])
    return (f'<img src="{src}" width="{w}" height="{h}" alt="{E(it["_alt"])}" {lazy} decoding="async"'
            f' style="--fx:{fx*100:.0f}%;--fy:{fy*100:.0f}%;aspect-ratio:{w}/{h};--r:{w/h:.4f}">')


def ipath(it):
    return f"work/{it['id']}/"


def card(lang, it, show_sub=True):
    t = T[lang]
    sub = " · " + E(it["sub"][lang]) if show_sub else ""
    return (f'<a class="card" href="{L(lang, ipath(it))}" data-cat="{it["cat"]}"><span class="fig">{img_tag(it)}</span>'
            f'<span class="cap"><b>{E(it["title"][lang])}</b><small>{E(t["cats"][it["cat"]])}{sub}</small></span></a>')


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def person_ld(lang):
    same = [u for u in CFG["links"].values() if u]
    return {"@context": "https://schema.org", "@type": "Person", "name": CFG["person_name"], "url": f"{BASE}{L(lang)[len(BP):]}",
            "jobTitle": CFG.get("job_title", ""), "knowsAbout": CFG.get("knows_about", []), **({"sameAs": same} if same else {})}


def page(lang, path, pname, title, desc, og, body, ld=None):
    write(SITE / L(lang, path)[len(BP):].lstrip("/") / "index.html", head(lang, path, title, desc, og, ld) + header(lang, path, pname) + body + footer(lang))


def steps_html(lang, it):
    st = METHODS.get(it["id"])
    if not st:
        return ""
    li = "".join(
        f'<li><h3>{E(x["t"][lang])}</h3>' + (f'<code>{E(x["menu"])}</code>' if x.get("menu") else "")
        + f'<p>{E(x["d"][lang])}</p>' + (f'<pre>{E(x["code"])}</pre>' if x.get("code") else "") + "</li>" for x in st)
    return f'<section class="howto"><h2>{E(T[lang]["how_steps_h"])}</h2><ol>{li}</ol></section>'


# ---------- pages ----------
def build_pages(items):
    feat = next((i for i in items if i.get("featured")), items[0])
    sel = sorted((i for i in items), key=lambda i: not i.get("featured"))[:4]  # featured first
    cats = list(dict.fromkeys(i["cat"] for i in items))
    li = lambda xs: "".join(f"<li>{E(x)}</li>" for x in xs)
    mail = f'mailto:{CFG["email"]}'

    for lang in LANGS:
        t = T[lang]
        disc = E(DATA["disclosure"][lang])
        for i in items:
            i["_alt"] = f"{i['title'][lang]} - {i['sub'][lang]}"

        # Home
        sel_html = "".join(f'<li>{card(lang, i, False)}</li>' for i in sel)
        body = f"""<section class="wrap me">
<img class="me-photo" src="{A('assets/me.webp')}" width="720" height="720" alt="{E(t['me_name'])}" fetchpriority="high">
<div class="me-t"><h1>{E(t['me_name'])}</h1><p class="me-role">{E(t['me_role'])}</p>
<p class="lead">{E(t['me_intro'])}</p><p class="me-edu">{E(t['me_edu'])}</p>
<p class="btns"><a class="btn" href="{L(lang, 'work/')}">{E(t['all_work'])}</a><a class="btn ghost" href="{L(lang, 'about/')}">{E(t['nav']['about'])}</a></p>
<p class="links">{PROFILE_LINKS}</p></div></section>
<section class="wrap sec"><h2>{E(t['ach_h'])}</h2>{ach_html(t)}</section>
<section class="wrap sec"><h2>{E(t['selected_h'])}</h2><ul class="sel">{sel_html}</ul></section>"""
        page(lang, "", "home", tr(t["home_title"]), t["home_desc"], "me-og.jpg", body, [person_ld(lang)])

        # Work grid with category filter (buttons need JS; cards are plain links without it)
        filt = f'<button type="button" class="f" data-f="all" aria-pressed="true">{E(t["cats"]["all"])}</button>' + "".join(
            f'<button type="button" class="f" data-f="{c}" aria-pressed="false">{E(t["cats"][c])}</button>' for c in cats)
        body = f"""<section class="wrap sec"><h1>{E(t['work_h'])}</h1>
<div class="filters" role="group" aria-label="Filter">{filt}</div>
<div class="grid">{"".join(card(lang, i) for i in items)}</div></section>"""
        page(lang, "work/", "work", tr(t["work_title"]), t["work_desc"], f"{feat['id']}-og.jpg", body)

        # Project pages
        for n, i in enumerate(items):
            prv, nxt = items[n - 1], items[(n + 1) % len(items)]
            gal = ""
            if i["gallery_files"]:
                gal = f'<h2>{E(t["gallery_h"])}</h2><ul class="gal">' + "".join(
                    f'<li><img src="{A("assets/" + f)}" width="{w}" height="{h}" alt="{E(i["title"][lang])} ({k})" loading="lazy"></li>'
                    for k, (f, w, h) in enumerate(i["gallery_files"], 1)) + "</ul>"
            tags = "".join(f"<li>{E(x)}</li>" for x in i["tags"])
            body = f"""<article class="wrap sec item">
<p class="crumb"><a href="{L(lang, 'work/')}">&larr; {E(t['back'])}</a></p>
<p class="eyebrow">{E(t['cats'][i['cat']])} · {E(i['sub'][lang])}</p>
<h1>{E(i['title'][lang])}</h1>
<figure class="big{' tall' if i['h'] > i['w'] else ''}">{img_tag(i, "full")}</figure>
<div class="two"><div><p class="lead">{E(i['desc'][lang])}</p></div>
<dl class="spec"><dt>{E(t['role_h'])}</dt><dd>{E(i['role'][lang])}</dd>
<dt>{E(t['format_h'])}</dt><dd>{E(i['format'][lang])}</dd>
<dt>{E(t['year_h'])}</dt><dd>{E(i['year'])}</dd>
<dt>{E(t['tags_h'])}</dt><dd><ul class="tags">{tags}</ul></dd>
<dt>{E(t['note_h'])}</dt><dd>{disc}</dd></dl></div>
{gal}{steps_html(lang, i)}
<p class="pn"><a href="{L(lang, ipath(prv))}">&larr; {E(prv['title'][lang])}</a><a href="{L(lang, ipath(nxt))}">{E(nxt['title'][lang])} &rarr;</a></p>
</article>"""
            ld = [{"@context": "https://schema.org", "@type": "VisualArtwork", "name": i["title"][lang],
                   "description": i["desc"][lang], "image": f"{BASE}/assets/{i['id']}.webp", "inLanguage": HL.get(lang, lang),
                   "url": f"{BASE}{L(lang, ipath(i))[len(BP):]}", "keywords": ", ".join(i["tags"]),
                   "creator": {"@type": "Person", "name": CFG["person_name"]}}]
            page(lang, ipath(i), "work", f"{i['title'][lang]} | {BRAND}", i["desc"][lang][:155], f"{i['id']}-og.jpg", body, ld)

        # About
        body = f"""<section class="wrap sec narrow"><h1>{E(t['about_h'])}</h1><p class="lead">{E(t['about_lead'])}</p>
<div class="two"><div><h2>{E(t['about_exp_h'])}</h2><ul class="ul">{li(t['about_exp'])}</ul></div>
<div><h2>{E(t['me_edu_h'])}</h2><p>{E(t['me_edu'])}</p></div></div>
<h2>{E(t['ach_h'])}</h2>{ach_html(t)}
<div class="two"><div><h2>{E(t['about_skill_h'])}</h2><ul class="ul">{li(t['about_skill'])}</ul></div>
<div><h2>{E(t['about_lang_h'])}</h2><ul class="ul">{li(t['about_lang'])}</ul></div></div>
<h2>{E(t['about_links_h'])}</h2><p class="links">{PROFILE_LINKS}</p>
<h2>{E(t['how_h'])}</h2><p>{E(t['how_p'])}</p>
<h2>{E(t['about_why_h'])}</h2><p>{E(t['about_why'])}</p>
<p><a class="btn" href="{L(lang, 'contact/')}">{E(t['cta_contact'])}</a></p></section>"""
        page(lang, "about/", "about", tr(t["about_title"]), t["about_desc"], f"{feat['id']}-og.jpg", body, [person_ld(lang)])

        # Contact (a mailto link and an optional form URL; no form handling here)
        form = CFG.get("contact_form_url", "")
        btns = f'<a class="btn" href="{E(mail)}">{E(t["contact_btn"])}</a>'
        if form:
            btns += f' <a class="btn ghost" href="{E(form)}" rel="noopener">{E(CFG["email"])}</a>'
        body = f"""<section class="wrap sec narrow"><h1>{E(t['contact_h'])}</h1><p class="lead">{E(t['contact_lead'])}</p>
<h2>{E(t['contact_include_h'])}</h2><ul class="ul">{li(t['contact_include'])}</ul><p>{btns}</p><p class="disc">{E(CFG['email'])}</p></section>"""
        page(lang, "contact/", "contact", tr(t["contact_title"]), t["contact_desc"], f"{feat['id']}-og.jpg", body)

    # shared files
    shutil.copy2(SRC / "style.css", SITE / "style.css")
    shutil.copy2(SRC / "app.js", SITE / "app.js")
    for f in ("me.webp", "me-og.jpg"):
        shutil.copy2(SRC / f, SITE / "assets" / f)
    shutil.copy2(SITE / "assets" / f"{feat['id']}-og.jpg", SITE / "assets" / "og-default.jpg")
    nf = T[LANGS[0]]
    write(SITE / "404.html", head(LANGS[0], "", f"404 | {BRAND}", nf["not_found"], "og-default.jpg") + header(LANGS[0], "", "")
          + f'<section class="wrap sec"><h1>404</h1><p>{E(nf["not_found"])}</p><p><a class="btn" href="{L(LANGS[0])}">{E(nf["home_link"])}</a></p></section>' + footer(LANGS[0]))
    write(SITE / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    write(SITE / ".nojekyll", "")  # GitHub Pages: serve files as they are
    urls = [p for _, p in NAV] + [ipath(i) for i in items]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for p in urls:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{HL.get(a, a)}" href="{BASE}{L(a, p)[len(BP):]}"/>' for a in LANGS)
        for lg in LANGS:
            sm.append(f"<url><loc>{BASE}{L(lg, p)[len(BP):]}</loc><lastmod>{date.today()}</lastmod>{alts}</url>")
    sm.append("</urlset>\n")
    write(SITE / "sitemap.xml", "\n".join(sm))


def check_links(site=None, bp=None):
    """Count internal href/src values (site-absolute) that point at a missing file."""
    import re
    site, bp = Path(site or SITE), BP if bp is None else bp
    bad = []
    for f in site.rglob("*.html"):
        for m in re.finditer(r'(?:href|src)="(/[^"#?]*)', f.read_text(encoding="utf-8")):
            u = m.group(1)
            if bp and not u.startswith(bp + "/"):
                bad.append((f.relative_to(site).as_posix(), u))
                continue
            p = site / u[len(bp):].lstrip("/")
            if u.endswith("/"):
                p = p / "index.html"
            if not p.is_file():
                bad.append((f.relative_to(site).as_posix(), u))
    return bad


def build(root, out, base_path=None):
    load(root, out, base_path)
    if SITE.exists():
        if not (SITE / MARKER).exists() and any(SITE.iterdir()):
            sys.exit(f"refusing to wipe {SITE}: not a folder made by this script (no {MARKER})")
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)
    write(SITE / MARKER, "")
    items = prepare_items()
    build_pages(items)
    return items


def shown(p):
    """Path as printed: relative to the current folder when possible (different Windows drives cannot be)."""
    try:
        return os.path.relpath(p)
    except ValueError:
        return str(p)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    here = Path(__file__).resolve().parent
    ap.add_argument("--root", default=str(here))
    ap.add_argument("--out", default=None)
    ap.add_argument("--base-path", default=None, help='override site.json base_path, e.g. "" for local preview')
    a = ap.parse_args()
    t0 = time.perf_counter()
    items = build(a.root, a.out or Path(a.root) / "site", a.base_path)
    bad = check_links()
    for f, u in bad:
        print("broken link:", f, u)
    n = len(list(SITE.rglob("index.html")))
    print(f"{len(items)} projects, {len(LANGS)} languages, {n} pages -> {shown(SITE)} in {time.perf_counter() - t0:.2f}s; links: "
          + ("ok" if not bad else f"{len(bad)} broken"))
    sys.exit(1 if bad else 0)
