"""Measures build time, page weight and (if npx is available) Lighthouse scores.
Everything is written to analysis/results.json; the README quotes only these numbers.

Run: python analysis/measure.py [--runs 5] [--no-lighthouse]
"""
import argparse
import gzip
import http.server
import json
import platform
import re
import shutil
import socketserver
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = 8791
PAGES = {"en home": "/", "en work": "/work/", "en project": "/work/kestrel-poster/", "ko home": "/ko/", "ko project": "/ko/work/tidewater-dashboard/"}
LH_PAGES = ["en home", "en work", "en project", "ko home"]
LH_RUNS = 3  # Lighthouse scores vary run to run (one project page showed CLS 0.333 once and 0 later); report the median


def build_times(runs, out):
    ts = []
    for _ in range(runs):
        t0 = time.perf_counter()
        r = subprocess.run([sys.executable, str(ROOT / "build.py"), "--out", str(out), "--base-path", ""], capture_output=True, text=True)
        ts.append(time.perf_counter() - t0)
        assert r.returncode == 0, r.stdout + r.stderr
    return {"runs": runs, "all_s": [round(t, 2) for t in ts], "median_s": round(statistics.median(ts), 2), "min_s": round(min(ts), 2), "max_s": round(max(ts), 2)}


def phase_split():
    """In-process split of one build: image conversion vs writing the HTML pages."""
    sys.path.insert(0, str(ROOT))
    import build
    out = Path(tempfile.mkdtemp()) / "site"
    build.load(ROOT, out, "")
    out.mkdir()
    t = time.perf_counter()
    items = build.prepare_items()
    t1 = time.perf_counter()
    build.build_pages(items)
    return {"images_s": round(t1 - t, 2), "pages_s": round(time.perf_counter() - t1, 2)}


def page_weight(site, url):
    """HTML + the CSS/JS/images that page loads at first view, in bytes (raw and gzip for text)."""
    p = site / url.lstrip("/") / "index.html"
    htm = p.read_bytes()
    refs = re.findall(r'(?:href|src)="(/[^"#?]+\.(?:css|js|webp|jpg|png))', htm.decode("utf-8"))
    refs = [r for r in dict.fromkeys(refs) if not r.endswith("-og.jpg")]
    sizes = {r: (site / r.lstrip("/")).stat().st_size for r in refs}
    text = len(gzip.compress(htm)) + sum(len(gzip.compress((site / r.lstrip("/")).read_bytes())) for r in refs if r.endswith((".css", ".js")))
    imgs = sum(v for r, v in sizes.items() if r.endswith((".webp", ".jpg", ".png")))
    return {"html_bytes": len(htm), "total_kb": round((len(htm) + sum(sizes.values())) / 1024, 1), "images_kb": round(imgs / 1024, 1),
            "text_gzip_kb": round(text / 1024, 1), "requests": 1 + len(refs)}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def handle(self):  # Chrome drops keep-alive sockets; ignore the resulting resets
        try:
            super().handle()
        except ConnectionError:
            pass


def lighthouse(site):
    npx = shutil.which("npx")
    if not npx:
        return {"skipped": "npx not found"}
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        chrome = p.chromium.executable_path
    handler = lambda *a, **k: Quiet(*a, directory=str(site), **k)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    res = {}
    try:
        for name in LH_PAGES:
            runs = []
            for _ in range(LH_RUNS):
                out = Path(tempfile.mkdtemp()) / "lh.json"
                cmd = [npx, "--yes", "lighthouse", f"http://127.0.0.1:{PORT}{PAGES[name]}", "--output=json", f"--output-path={out}", "--quiet",
                       "--only-categories=performance,accessibility,best-practices,seo", "--chrome-flags=--headless=new --no-sandbox"]
                r = subprocess.run(cmd, capture_output=True, text=True, env={**__import__("os").environ, "CHROME_PATH": chrome})
                if not out.exists():
                    res[name] = {"error": (r.stderr or r.stdout)[-300:]}
                    break
                j = json.loads(out.read_text(encoding="utf-8"))
                a = j["audits"]
                runs.append({**{k: round(v["score"] * 100) for k, v in j["categories"].items()},
                             "lcp_ms": round(a["largest-contentful-paint"]["numericValue"]), "cls": round(a["cumulative-layout-shift"]["numericValue"], 3),
                             "tbt_ms": round(a["total-blocking-time"]["numericValue"]), "transfer_kb": round(a["total-byte-weight"]["numericValue"] / 1024, 1)})
                res["_lighthouse"] = j["lighthouseVersion"]
                res["_chrome"] = j["environment"]["hostUserAgent"].split("Chrome/")[-1].split(" ")[0]
                res["_form_factor"] = j["configSettings"]["formFactor"]
            if runs:
                res[name] = {"runs": len(runs), **{k: statistics.median(x[k] for x in runs) for k in runs[0]},
                             "performance_min": min(x["performance"] for x in runs), "cls_max": max(x["cls"] for x in runs)}
    finally:
        srv.shutdown()
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--no-lighthouse", action="store_true")
    ap.add_argument("--phase-only", action="store_true", help="only add the build phase split to the existing results.json")
    a = ap.parse_args()
    res_file = Path(__file__).parent / "results.json"
    if a.phase_only:
        r = json.loads(res_file.read_text(encoding="utf-8"))
        r["build"]["phase_split"] = phase_split()
        res_file.write_text(json.dumps(r, indent=2), encoding="utf-8")
        print(r["build"]["phase_split"])
        sys.exit(0)
    out = Path(tempfile.mkdtemp()) / "site"
    r = {"date": str(date.today()), "machine": f"{platform.processor()} / {platform.system()} {platform.release()} / Python {platform.python_version()}",
         "build": build_times(a.runs, out)}
    r["build"]["phase_split"] = phase_split()
    r["site_total_kb"] = round(sum(f.stat().st_size for f in out.rglob("*") if f.is_file()) / 1024, 1)
    r["files"] = sum(1 for f in out.rglob("*") if f.is_file())
    r["html_pages"] = len(list(out.rglob("index.html")))
    r["weight"] = {n: page_weight(out, u) for n, u in PAGES.items()}
    if not a.no_lighthouse:
        r["lighthouse"] = lighthouse(out)
    (Path(__file__).parent / "results.json").write_text(json.dumps(r, indent=2), encoding="utf-8")
    print(json.dumps(r, indent=2))
