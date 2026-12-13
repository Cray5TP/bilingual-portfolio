"""Renders the README stills from the HTML files here, filling {{numbers}} from analysis/results.json.
Run order: python shoot.py (site screenshots + toggle GIF), then python render.py, then python gif.py.
"""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent
R = json.loads((HERE.parent.parent / "analysis" / "results.json").read_text(encoding="utf-8"))
SIZES = {"hero": (1280, 640), "screenshot": (1280, 720), "fig-lighthouse": (640, 400), "fig-weight": (640, 400), "fig-build": (640, 400), "fig-lcp": (640, 400)}


def numbers():
    lh, w = R["lighthouse"], R["weight"]
    h = lh["en home"]
    return {"build_median": f"{R['build']['median_s']:.1f}", "pages": R["html_pages"], "home_kb": round(w["en home"]["total_kb"]),
            "lh_perf": int(h["performance"]), "lh_a11y": int(h["accessibility"]), "lh_bp": int(h["best-practices"]), "lh_seo": int(h["seo"]),
            "site_kb": round(R["site_total_kb"]), "files": R["files"], "date": R["date"]}


def fill(name):
    txt = (HERE / f"{name}.html").read_text(encoding="utf-8").replace("/*DATA*/", "const DATA=" + json.dumps(R) + ";")
    for k, v in numbers().items():
        txt = txt.replace("{{" + k + "}}", str(v))
    p = HERE / f"_{name}.html"
    p.write_text(txt, encoding="utf-8")
    return p


def shoot(page, name, w, h):
    page.set_viewport_size({"width": w, "height": h})
    page.goto(fill(name).as_uri())
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    page.screenshot(path=str(OUT / f"{name}.png"), clip={"x": 0, "y": 0, "width": w, "height": h})


if __name__ == "__main__":
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(device_scale_factor=2)
        for n in sys.argv[1:] or list(SIZES):
            shoot(page, n, *SIZES[n])
            (HERE / f"_{n}.html").unlink()
            print("wrote", OUT / f"{n}.png")
        b.close()
