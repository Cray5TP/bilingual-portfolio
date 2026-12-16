"""Before/after for bilingual-portfolio: the JSON you write vs the English and Korean pages build.py makes from it.

  python analysis/before_after.py        (needs playwright + chromium; builds into a temp folder)
"""
import functools
import re
import http.server
import subprocess
import sys
import tempfile
import threading
import textwrap
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

KO = "--ko" in sys.argv  # Korean twin: python analysis/before_after.py --ko -> before-after.ko.png
W, PAD, PH = 1600, 40, 620  # canvas width, padding, panel image height
BG, PANEL, FG, DIM = (24, 24, 27), (39, 39, 42), (244, 244, 245), (161, 161, 170)


def _font(size, bold=False):
    if KO:  # Noto Sans KR 가변 글꼴(기본이 Thin이라 굵기 지정), 없으면 아래 폴백
        try:
            f = ImageFont.truetype("C:/Windows/Fonts/NotoSansKR-VF.ttf", size)
            f.set_variation_by_name("Bold" if bold else "Regular")
            return f
        except OSError:
            pass
    if KO:  # Hangul-capable system font (Windows: Malgun Gothic)
        for n in ("malgunbd.ttf" if bold else "malgun.ttf", "NanumGothic.ttf", "NotoSansCJK-Regular.ttc"):
            try:
                return ImageFont.truetype(n, size)
            except OSError:
                pass
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / name), size)


def grid(imgs, cols=2, w=380, h=300):
    """Tile images into a grid of cells (each fitted into w x h on white)."""
    rows = -(-len(imgs) // cols)
    g = Image.new("RGB", (cols * w, rows * h), "white")
    for i, im in enumerate(imgs):
        im = im.convert("RGB")
        im.thumbnail((w - 8, h - 8))
        g.paste(im, ((i % cols) * w + (w - im.width) // 2, (i // cols) * h + (h - im.height) // 2))
    return g


def compose(before, after, cap_before, cap_after, out):
    """Two labelled panels on a dark background, a short caption under each."""
    pw = (W - 3 * PAD) // 2
    ims = []
    for im in (before, after):
        im = im.convert("RGB")
        im.thumbnail((pw - 24, PH - 24))
        ims.append(im)
    ph = max(im.height for im in ims) + 24
    canvas = Image.new("RGB", (W, PAD + 70 + ph + 120), BG)
    d = ImageDraw.Draw(canvas)
    for k, (im, label, cap, col) in enumerate(zip(ims, (("이전", "이후") if KO else ("Before", "After")), (cap_before, cap_after),
                                                  ((239, 120, 70), (52, 211, 153)))):
        x = PAD + k * (pw + PAD)
        d.text((x, PAD), label, font=_font(34, True), fill=col)
        d.rounded_rectangle((x, PAD + 70, x + pw, PAD + 70 + ph), 12, fill=PANEL)
        canvas.paste(im, (x + (pw - im.width) // 2, PAD + 70 + (ph - im.height) // 2))
        d.multiline_text((x, PAD + 70 + ph + 18), "\n".join(textwrap.wrap(cap, 44 if KO else 62)), font=_font(19), fill=DIM, spacing=6)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
tmp = Path(tempfile.mkdtemp())
subprocess.run([sys.executable, str(ROOT / "build.py"), "--base-path", "", "--out", str(tmp / "site")], check=True, cwd=ROOT)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp / "site")))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_address[1]}"
shots = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for path in ("/", "/ko/"):
        pg = b.new_page(viewport={"width": 900, "height": 520})
        pg.goto(base + path, wait_until="networkidle")
        pg.wait_for_timeout(800)
        pg.screenshot(path=str(tmp / "s.png"))
        shots.append(Image.open(tmp / "s.png").copy())
        pg.close()
    b.close()
srv.shutdown()

# the input: the first lines of items.json, monospace (Hangul shown as ...)
lines = (ROOT / "items.json").read_text(encoding="utf-8").splitlines()[6:32]
src = Image.new("RGB", (900, 28 * len(lines) + 24), (30, 30, 33))
d = ImageDraw.Draw(src)
mono = ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSansMono.ttf"), 16)
for i, line in enumerate(lines):
    d.text((14, 12 + i * 28), re.sub(r"[^\x00-\x7f]+", "...", line)[:74], font=mono, fill=(220, 220, 224))
compose(src, grid(shots, cols=1, w=760, h=330),
        "입력: items.json (+ i18n.json, site.json). 필드마다 en과 ko 글이 들어 있는 단순한 데이터예요" if KO else "Input: items.json (+ i18n.json, site.json), plain data with an en and a ko text per field",
        "python build.py의 결과: 영어 페이지(위)와 한국어 페이지(아래), 같은 데이터예요" if KO else "Output of python build.py: the English page (top) and the Korean page (bottom), same data",
        ROOT / "assets" / ("before-after.ko.png" if KO else "before-after.png"))
