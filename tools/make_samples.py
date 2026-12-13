"""Draws the placeholder images for the sample projects and the avatar.
No stock photos, no fonts: only shapes, so the output is identical on every machine.
Run: python tools/make_samples.py
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "src" / "images"
S = 2  # draw at 2x, then downscale for smooth edges


def canvas(w, h, bg):
    im = Image.new("RGB", (w * S, h * S), bg)
    return im, ImageDraw.Draw(im)


def done(im, name):
    w, h = im.width // S, im.height // S
    OUT.mkdir(parents=True, exist_ok=True)
    im.resize((w, h), Image.LANCZOS).save(OUT / name, optimize=True)


def vgrad(w, h, top, bot):
    im = Image.new("RGB", (w * S, h * S))
    d = ImageDraw.Draw(im)
    for y in range(h * S):
        t = y / (h * S - 1)
        d.line([(0, y), (w * S, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bot)))
    return im, d


def rr(d, box, r, fill, outline=None):
    d.rounded_rectangle([v * S for v in box], r * S, fill=fill, outline=outline, width=S * 2 if outline else 0)


def circ(d, cx, cy, r, fill=None, outline=None, width=3):
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=fill, outline=outline, width=width * S)


def leaf(d, cx, cy, length, width, ang, fill):
    pts = []
    for i in range(25):  # one side of the blade, then the other
        t = i / 24
        pts.append((t * length, math.sin(t * math.pi) * width))
    pts += [(x, -y) for x, y in reversed(pts)]
    ca, sa = math.cos(ang), math.sin(ang)
    d.polygon([((cx + x * ca - y * sa) * S, (cy + x * sa + y * ca) * S) for x, y in pts], fill=fill)


def tidewater():
    w, h = 1600, 1000
    im, d = canvas(w, h, (12, 24, 48))
    rr(d, (60, 60, 1540, 140), 14, (20, 38, 72))
    for i, c in enumerate([(255, 107, 107), (255, 200, 87), (80, 200, 140)]):
        circ(d, 110 + i * 40, 100, 11, fill=c)
    rr(d, (60, 180, 1000, 940), 18, (20, 38, 72))
    rng = random.Random(3)
    for i in range(24):  # tide bars
        bh = 120 + 260 * (0.5 + 0.5 * math.sin(i / 3.2)) + rng.randint(0, 50)
        x = 110 + i * 37
        rr(d, (x, 880 - bh, x + 24, 880), 6, (64, 140, 237))
    pts = [((110 + i * 37 + 12) * S, (520 - 150 * math.sin(i / 3.2 + 0.8)) * S) for i in range(24)]
    d.line(pts, fill=(255, 200, 87), width=6 * S, joint="curve")
    rr(d, (1040, 180, 1540, 540), 18, (20, 38, 72))
    for k, (a, b, c) in enumerate([(0, 150, (64, 140, 237)), (150, 260, (80, 200, 140)), (260, 360, (255, 200, 87))]):
        d.pieslice([1160 * S, 230 * S, 1420 * S, 490 * S], a - 90, b - 90, fill=c)
    circ(d, 1290, 360, 72, fill=(20, 38, 72))
    rr(d, (1040, 580, 1540, 940), 18, (20, 38, 72))
    for r in range(5):
        y = 620 + r * 64
        rr(d, (1070, y, 1070 + 120 + rng.randint(0, 120), y + 22), 8, (90, 110, 150))
        rr(d, (1400, y, 1510, y + 22), 8, (64, 140, 237) if r % 2 else (80, 200, 140))
    done(im, "tidewater-dashboard.png")


def tidewater_g1():
    im, d = canvas(1000, 750, (12, 24, 48))
    for k, (a, b, c) in enumerate([(0, 200, (64, 140, 237)), (200, 300, (80, 200, 140)), (300, 360, (255, 200, 87))]):
        d.pieslice([200 * S, 100 * S, 700 * S, 600 * S], a - 90, b - 90, fill=c)
    circ(d, 450, 350, 140, fill=(12, 24, 48))
    done(im, "tidewater-dashboard-g1.png")


def tidewater_g2():
    im, d = canvas(1000, 750, (12, 24, 48))
    rng = random.Random(5)
    for r in range(8):
        y = 80 + r * 80
        rr(d, (80, y, 80 + 200 + rng.randint(0, 300), y + 34), 10, (90, 110, 150))
        rr(d, (780, y, 920, y + 34), 10, (64, 140, 237) if r % 3 else (255, 200, 87))
    done(im, "tidewater-dashboard-g2.png")


def oriel():
    w, h = 1600, 1200
    im, d = canvas(w, h, (246, 238, 224))
    cx, cy = 800, 470
    for i, c in enumerate([(196, 90, 52), (232, 168, 70), (58, 110, 96), (246, 238, 224)]):
        circ(d, cx, cy, 280 - i * 62, fill=c)
    d.pieslice([(cx - 280) * S, (cy - 280) * S, (cx + 280) * S, (cy + 280) * S], 200, 340, fill=(246, 238, 224))
    for i, c in enumerate([(196, 90, 52), (232, 168, 70), (58, 110, 96), (40, 50, 60), (214, 200, 176)]):
        rr(d, (200 + i * 250, 900, 420 + i * 250, 1100), 18, c)
    done(im, "oriel-identity.png")


def kestrel():
    w, h = 1200, 1700
    im, d = vgrad(w, h, (46, 24, 84), (230, 96, 90))
    circ(d, 600, 760, 330, fill=(255, 214, 120))
    for i in range(7):  # sun stripes cut by sky colour
        y = 780 + i * 48
        d.rectangle([250 * S, y * S, 950 * S, (y + 10 + i * 3) * S], fill=tuple(round(a + (b - a) * (y / h)) for a, b in zip((46, 24, 84), (230, 96, 90))))
    rng = random.Random(8)
    x = 0
    while x < w:  # skyline
        bw = rng.randint(70, 150)
        bh = rng.randint(180, 520)
        d.rectangle([x * S, (h - bh) * S, (x + bw) * S, h * S], fill=(24, 12, 44))
        for wy in range(h - bh + 24, h - 20, 46):
            for wx in range(x + 14, x + bw - 20, 30):
                if rng.random() < 0.45:
                    d.rectangle([wx * S, wy * S, (wx + 12) * S, (wy + 18) * S], fill=(255, 214, 120))
        x += bw + 6
    for i in range(40):
        circ(d, rng.randint(40, 1160), rng.randint(40, 380), rng.choice([2, 3, 4]), fill=(255, 240, 220))
    done(im, "kestrel-poster.png")


def fernwood():
    w, h = 1600, 1200
    im, d = canvas(w, h, (22, 58, 46))
    rng = random.Random(11)
    cols = [(52, 120, 80), (88, 160, 96), (140, 196, 120), (214, 226, 160), (30, 84, 64)]
    for gy in range(0, h + 200, 200):
        for gx in range(0, w + 200, 200):
            ox, oy = gx + (100 if (gy // 200) % 2 else 0), gy
            for k in range(7):  # radial frond
                leaf(d, ox, oy, 150, 30, k * math.pi / 3.5 + rng.random() * 0.2, cols[(gx // 200 + gy // 200 + k) % len(cols)])
    done(im, "fernwood-pattern.png")


def harbor():
    w, h = 1600, 1000
    im, d = canvas(w, h, (238, 243, 248))
    d.polygon([(p[0] * S, p[1] * S) for p in [(0, 600), (260, 560), (420, 640), (640, 580), (900, 700), (1180, 640), (1600, 720), (1600, 1000), (0, 1000)]], fill=(196, 220, 240))
    for x in range(0, w, 100):
        d.line([(x * S, 0), (x * S, h * S)], fill=(222, 230, 238), width=S)
    for y in range(0, h, 100):
        d.line([(0, y * S), (w * S, y * S)], fill=(222, 230, 238), width=S)
    rng = random.Random(21)
    nodes = [(rng.randint(120, 1480), rng.randint(100, 520)) for _ in range(14)]
    for i, a in enumerate(nodes):
        for b in sorted(nodes, key=lambda n: (n[0] - a[0]) ** 2 + (n[1] - a[1]) ** 2)[1:3]:
            d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=(64, 140, 237), width=4 * S)
    for x, y in nodes:
        circ(d, x, y, 20, fill=(255, 255, 255), outline=(30, 80, 160), width=5)
        circ(d, x, y, 7, fill=(231, 102, 36))
    done(im, "harbor-map.png")


def lumen():
    w, h = 1600, 1200
    im, d = vgrad(w, h, (250, 240, 226), (240, 214, 190))
    for k, (x0, tilt) in enumerate([(300, 0), (860, 70)]):
        y0 = 120 + tilt
        rr(d, (x0, y0, x0 + 440, y0 + 900), 56, (30, 34, 44))
        rr(d, (x0 + 16, y0 + 16, x0 + 424, y0 + 884), 44, (252, 249, 242))
        rr(d, (x0 + 50, y0 + 70, x0 + 390, y0 + 380), 24, (232, 168, 70) if k == 0 else (58, 110, 96))
        circ(d, x0 + 220, y0 + 225, 70, fill=(252, 249, 242))
        for r in range(5):
            yy = y0 + 430 + r * 80
            circ(d, x0 + 80, yy + 22, 20, fill=(196, 90, 52) if r % 2 else (58, 110, 96))
            rr(d, (x0 + 120, yy + 8, x0 + 330, yy + 22), 7, (60, 66, 80))
            rr(d, (x0 + 120, yy + 32, x0 + 260, yy + 42), 5, (190, 190, 190))
    done(im, "lumen-app.png")


def lanterns():
    w, h = 1600, 1200
    base, _ = vgrad(w, h, (14, 12, 36), (52, 24, 60))
    glow = Image.new("RGB", base.size, (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    rng = random.Random(4)
    pts = [(rng.randint(100, 1500), rng.randint(100, 1000), rng.randint(40, 110)) for _ in range(18)]
    for x, y, r in pts:
        circ(gd, x, y, r * 1.6, fill=(190, 90, 20))
    glow = glow.filter(ImageFilter.GaussianBlur(60 * S))
    from PIL import ImageChops
    im = ImageChops.add(base, glow)
    d = ImageDraw.Draw(im)
    for x, y, r in pts:
        d.ellipse([(x - r * .8) * S, (y - r) * S, (x + r * .8) * S, (y + r) * S], fill=(255, 168, 70))
        d.ellipse([(x - r * .45) * S, (y - r * .6) * S, (x + r * .45) * S, (y + r * .6) * S], fill=(255, 226, 150))
        d.line([(x * S, (y - r) * S), (x * S, (y - r - 60) * S)], fill=(90, 60, 40), width=3 * S)
    done(im, "paper-lanterns.png")


def almanac(name="almanac-cover.png", phase=0, size=(1200, 1600), rows=4, cols=4, step=260):
    w, h = size
    im, d = canvas(w, h, (28, 36, 58))
    rr(d, (40, 40, w - 40, h - 40), 6, None, outline=(214, 190, 120))
    x0, y0 = (w - (cols - 1) * step) / 2, 300 if h > w else (h - (rows - 1) * step) / 2
    r0 = step * 0.37
    for r in range(rows):
        for c in range(cols):
            cx, cy = x0 + c * step, y0 + r * step
            k = (r * cols + c + phase) % 8
            m = Image.new("L", im.size, 0)  # lit part = disc minus an offset shadow disc
            md = ImageDraw.Draw(m)
            md.ellipse([(cx - r0) * S, (cy - r0) * S, (cx + r0) * S, (cy + r0) * S], fill=255)
            if k:
                md.ellipse([(cx + (k - 4) * r0 / 2 - r0) * S, (cy - r0) * S, (cx + (k - 4) * r0 / 2 + r0) * S, (cy + r0) * S], fill=0)
                md.ellipse([(cx - r0) * S, (cy - r0) * S, (cx + r0) * S, (cy + r0) * S], outline=90, width=2 * S)
            im.paste((240, 232, 205), mask=m)
    if h > w:
        rr(d, (w // 2 - 220, 1400, w // 2 + 220, 1424), 8, (214, 190, 120))
    done(im, name)


def almanac_g(n):
    almanac(f"almanac-cover-g{n}.png", phase=n * 3, size=(1000, 750), rows=2, cols=4, step=230)


def avatar():
    """Neutral geometric portrait for the fictional person (square, then an Open Graph card)."""
    w = 720
    im, d = vgrad(w, w, (214, 226, 246), (170, 190, 230))
    d.ellipse([(w * .26) * S, (w * .12) * S, (w * .74) * S, (w * .60) * S], fill=(238, 200, 170))  # head
    d.pieslice([(w * .26) * S, (w * .08) * S, (w * .74) * S, (w * .56) * S], 180, 360, fill=(52, 40, 36))  # hair
    d.ellipse([(w * .08) * S, (w * .62) * S, (w * .92) * S, (w * 1.5) * S], fill=(58, 110, 96))  # shoulders
    d.polygon([(w * .42 * S, w * .66 * S), (w * .58 * S, w * .66 * S), (w * .5 * S, w * .80 * S)], fill=(246, 238, 224))
    im = im.resize((w, w), Image.LANCZOS)
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT.parent / "me.webp", "WEBP", quality=85)
    og = Image.new("RGB", (1200, 630), (246, 238, 224))
    og.paste(im.resize((500, 500)), (80, 65))
    od = ImageDraw.Draw(og)
    for i, c in enumerate([(196, 90, 52), (232, 168, 70), (58, 110, 96)]):
        od.rounded_rectangle([660, 180 + i * 90, 1100 - i * 120, 230 + i * 90], 14, fill=c)
    og.save(OUT.parent / "me-og.jpg", quality=88)


if __name__ == "__main__":
    for fn in (tidewater, tidewater_g1, tidewater_g2, oriel, kestrel, fernwood, harbor, lumen, lanterns, almanac, avatar):
        fn()
    for n in (1, 2, 3):
        almanac_g(n)
    print("wrote", len(list(OUT.glob("*.png"))), "images to", OUT.name)
