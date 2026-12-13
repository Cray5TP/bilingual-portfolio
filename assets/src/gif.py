"""Renders the terminal GIF. The commands are run for real (build + tests) and their output is typed into terminal.html."""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
FPS = 12
FFMPEG = shutil.which("ffmpeg") or r"C:\ffmpeg\ffmpeg.exe"
CMDS = ["python build.py", "python -m pytest -q"]


def real_output(cmd):
    r = subprocess.run(cmd.split(), cwd=ROOT, capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()


def make():
    lines = []
    for c in CMDS:
        out = real_output(c)
        lines += [["cmd", c], ["out", out]]
    html = (HERE / "terminal.html").read_text(encoding="utf-8").replace("/*LINES*/", "const L=" + json.dumps(lines) + ";")
    page_file = HERE / "_terminal.html"
    page_file.write_text(html, encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        b = p.chromium.launch(); page = b.new_page(viewport={"width": 960, "height": 300})
        page.goto(page_file.as_uri()); page.wait_for_load_state("networkidle"); page.evaluate("document.fonts.ready")
        dur = page.evaluate("TOTAL")
        for i in range(int(dur * FPS)):
            page.evaluate(f"render({i / FPS})")
            page.screenshot(path=f"{tmp}/f{i:04d}.png")
        b.close()
        out = HERE.parent / "terminal.gif"
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%04d.png",
                        "-vf", "split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle",
                        "-loop", "0", str(out)], check=True)
    page_file.unlink()
    print("wrote", out, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    make()
