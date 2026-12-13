"""Tests: the build runs, i18n is complete, no broken links, no missing images."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

rd = lambda n: json.loads((ROOT / n).read_text(encoding="utf-8"))
T, DATA, CFG = rd("i18n.json"), rd("items.json"), rd("site.json")
LANGS = list(T)


def shape(x):
    """Key structure of a nested value: dict keys recursively, list lengths."""
    if isinstance(x, dict):
        return {k: shape(v) for k, v in x.items()}
    if isinstance(x, list):
        return [len(x)] + ([shape(x[0])] if x and isinstance(x[0], (dict, list)) else [])
    return None


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("out") / "site"
    r = subprocess.run([sys.executable, str(ROOT / "build.py"), "--out", str(out)], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "links: ok" in r.stdout
    return out


def test_build_makes_all_pages(site):
    pages = ["", "work/", "about/", "contact/"] + [f"work/{i['id']}/" for i in DATA["items"]]
    for lang in LANGS:
        for p in pages:
            base = site if lang == LANGS[0] else site / lang
            assert (base / p / "index.html").is_file(), (lang, p)
    for f in ("404.html", "sitemap.xml", "robots.txt", "style.css", "app.js", ".nojekyll"):
        assert (site / f).is_file(), f


def test_i18n_same_keys_in_every_language():
    ref = shape(T[LANGS[0]])
    for lang in LANGS[1:]:
        assert shape(T[lang]) == ref, f"i18n keys of {lang} differ from {LANGS[0]}"


def test_every_i18n_value_is_filled():
    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, f"{path}.{k}")
        elif isinstance(x, list):
            for n, v in enumerate(x):
                walk(v, f"{path}[{n}]")
        elif not re.search(r"\.ach\[\d\]\[[23]\]$", path):  # highlight detail and url may be empty
            assert x != "", path
    for lang in LANGS:
        walk(T[lang], lang)


def test_items_and_methods_cover_every_language():
    for lang in LANGS:
        assert DATA["disclosure"][lang]
    for it in DATA["items"]:
        assert it["cat"] in T[LANGS[0]]["cats"], it["id"]
        for f in ("title", "sub", "desc", "role", "format"):
            assert set(it[f]) >= set(LANGS), (it["id"], f)
    for steps in rd("methods.json").values():
        for s in steps:
            assert set(s["t"]) >= set(LANGS) and set(s["d"]) >= set(LANGS)
    for lang in LANGS:  # category labels used by items
        for it in DATA["items"]:
            assert it["cat"] in T[lang]["cats"]


def test_no_broken_internal_links(site):
    assert build.check_links(site, CFG["base_path"]) == []


def test_source_and_built_images_exist(site):
    for it in DATA["items"]:
        for rel in [it["full"], *it.get("gallery", [])]:
            assert (ROOT / "src" / rel).is_file(), rel
        for name in (f"{it['id']}.webp", f"{it['id']}-s.webp", f"{it['id']}-og.jpg"):
            assert (site / "assets" / name).is_file(), name
    html = (site / "work" / "index.html").read_text(encoding="utf-8")
    srcs = re.findall(r'<img src="([^"]+)"', html)
    assert len(srcs) == len(DATA["items"])
    for s in srcs:
        assert (site / s[len(CFG["base_path"]):].lstrip("/")).is_file(), s


def test_language_toggle_links_to_same_page(site):
    html = (site / "work" / "index.html").read_text(encoding="utf-8")
    bp = CFG["base_path"]
    assert f'href="{bp}/work/"' in html and f'href="{bp}/ko/work/"' in html
    assert 'hreflang="ko"' in html and 'hreflang="x-default"' in html


def test_no_external_requests_or_trackers(site):
    for f in site.rglob("*.html"):
        txt = f.read_text(encoding="utf-8")
        assert not re.search(r'<(script|img|iframe)[^>]+src="https?://', txt), f
        assert not re.search(r'<link[^>]+rel="stylesheet"[^>]+href="https?://', txt), f
        assert "gtag" not in txt and "googletagmanager" not in txt, f


def _copy_project(dst):
    for n in ("site.json", "items.json", "i18n.json", "methods.json"):
        shutil.copy2(ROOT / n, dst / n)
    shutil.copytree(ROOT / "src", dst / "src")


def test_adding_a_language_needs_only_data(tmp_path):
    _copy_project(tmp_path)
    t = json.loads((tmp_path / "i18n.json").read_text(encoding="utf-8"))
    t["de"] = {**t["en"], "lang_name": "Deutsch", "html_lang": "de", "og_locale": "de_DE"}
    (tmp_path / "i18n.json").write_text(json.dumps(t), encoding="utf-8")
    d = json.loads((tmp_path / "items.json").read_text(encoding="utf-8"))
    d["disclosure"]["de"] = d["disclosure"]["en"]
    for it in d["items"]:
        for f in ("title", "sub", "desc", "role", "format"):
            it[f]["de"] = it[f]["en"]
    (tmp_path / "items.json").write_text(json.dumps(d), encoding="utf-8")
    m = json.loads((tmp_path / "methods.json").read_text(encoding="utf-8"))
    for steps in m.values():
        for s in steps:
            s["t"]["de"], s["d"]["de"] = s["t"]["en"], s["d"]["en"]
    (tmp_path / "methods.json").write_text(json.dumps(m), encoding="utf-8")
    out = tmp_path / "site"
    build.build(tmp_path, out)
    assert (out / "de" / "work" / "index.html").is_file()
    assert "/de/" in (out / "sitemap.xml").read_text(encoding="utf-8")
    assert "DE</a>" in (out / "index.html").read_text(encoding="utf-8")
    assert build.check_links(out, build.BP) == []


def test_base_path_override_for_root_hosting(tmp_path):
    build.build(ROOT, tmp_path / "s", "")
    html = (tmp_path / "s" / "index.html").read_text(encoding="utf-8")
    assert 'href="/work/"' in html and "/bilingual-portfolio" not in html
    assert build.check_links(tmp_path / "s", "") == []


def test_refuses_to_wipe_a_foreign_folder(tmp_path):
    (tmp_path / "keep.txt").write_text("mine")
    with pytest.raises(SystemExit):
        build.build(ROOT, tmp_path)
    assert (tmp_path / "keep.txt").read_text() == "mine"


def test_every_image_has_dimensions(site):
    """width/height on every <img> keeps the layout from jumping while images load."""
    for f in site.rglob("index.html"):
        for tag in re.findall(r"<img [^>]+>", f.read_text(encoding="utf-8")):
            assert 'width="' in tag and 'height="' in tag and 'alt="' in tag, (f, tag[:80])
