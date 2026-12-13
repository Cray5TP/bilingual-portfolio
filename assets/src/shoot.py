"""Builds the sample site, screenshots EN/KO pages and records the language-toggle GIF from the real pages."""
import functools
import http.server
import pathlib
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
FFMPEG = shutil.which("ffmpeg") or r"C:\ffmpeg\ffmpeg.exe"
PORT = 8793
CURSOR = """addEventListener('DOMContentLoaded',()=>{const c=document.createElement('div');
c.style.cssText='position:fixed;z-index:99;width:18px;height:18px;border-radius:50%;background:rgba(29,78,216,.55);border:2px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,.4);pointer-events:none;left:-40px;top:-40px;transform:translate(-50%,-50%)';
document.body.appendChild(c);addEventListener('mousemove',e=>{c.style.left=e.clientX+'px';c.style.top=e.clientY+'px'});
if(window.__m){c.style.left=__m[0]+'px';c.style.top=__m[1]+'px'}});addEventListener('mousemove',e=>{window.__m=[e.clientX,e.clientY];sessionStorage.m=JSON.stringify(window.__m)});
addEventListener('DOMContentLoaded',()=>{try{const m=JSON.parse(sessionStorage.m);const c=document.body.lastChild;c.style.left=m[0]+'px';c.style.top=m[1]+'px'}catch(e){}});"""


def scroll_all(page):
    page.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}scrollTo({top:0,behavior:'instant'})}")
    page.wait_for_timeout(500)


def main():
    tmp = pathlib.Path(tempfile.mkdtemp())
    site = tmp / "site"
    subprocess.run([sys.executable, str(ROOT / "build.py"), "--out", str(site), "--base-path", ""], check=True, capture_output=True)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PORT}"
    shots = HERE / "shots"
    shots.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 1300})
        for name, url in (("en-home", "/"), ("ko-home", "/ko/")):
            pg.goto(base + url); pg.wait_for_load_state("networkidle"); scroll_all(pg)
            pg.screenshot(path=str(shots / f"{name}.png"))
        pg.close()

        # language-toggle GIF: real clicks on the built pages, a fake cursor is drawn in
        W, H = 960, 540
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.add_init_script(CURSOR)
        frames = tmp / "f"
        frames.mkdir()
        n = [0]
        def snap(k=1):
            for _ in range(k):
                pg.screenshot(path=str(frames / f"f{n[0]:04d}.png")); n[0] += 1
        def go_to(sel, hold=6, steps=9):
            box = pg.locator(sel).first.bounding_box()
            x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
            x0, y0 = pg.evaluate("window.__m||[W/2,H/2]".replace("W", str(W)).replace("H", str(H)))
            for i in range(1, steps + 1):
                t = i / steps; t = t * t * (3 - 2 * t)
                pg.mouse.move(x0 + (x - x0) * t, y0 + (y - y0) * t); snap()
            snap(hold)
        pg.goto(base + "/work/"); pg.wait_for_load_state("networkidle"); pg.mouse.move(700, 300); snap(10)
        go_to('.f[data-f="illustration"]'); pg.click('.f[data-f="illustration"]'); snap(12)
        go_to('.langs a[hreflang="ko"]'); pg.click('.langs a[hreflang="ko"]'); pg.wait_for_load_state("networkidle"); snap(12)
        go_to('.f[data-f="print"]'); pg.click('.f[data-f="print"]'); snap(12)
        go_to('.langs a[hreflang="en"]'); pg.click('.langs a[hreflang="en"]'); pg.wait_for_load_state("networkidle"); snap(10)
        b.close()
    out = HERE.parent / "toggle.gif"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", "10", "-i", str(frames / "f%04d.png"),
                    "-vf", "split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
                    "-loop", "0", str(out)], check=True)
    print("wrote", out, out.stat().st_size // 1024, "KB,", n[0], "frames")
    srv.shutdown()
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
