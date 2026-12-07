"""Build slides.html from slides_src.html, with every image embedded so the deck is a single file.

Run from the repository root:   .venv/Scripts/python docs/presentation/build_slides.py
Order when something changes:   make_animations.py, make_figures.py, then this script.
"""
import base64
import re
from pathlib import Path

HERE = Path(__file__).parent
MIME = {".png": "image/png", ".gif": "image/gif", ".jpg": "image/jpeg", ".svg": "image/svg+xml"}


def embed(match):
    # {{img:relative/path}} -> data:image/...;base64,....  (paths are relative to this folder)
    path = (HERE / match.group(1)).resolve()
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{MIME[path.suffix.lower()]};base64,{data}"


src = (HERE / "slides_src.html").read_text(encoding="utf-8")
out = re.sub(r"\{\{img:([^}]+)\}\}", embed, src)
(HERE / "slides.html").write_text(out, encoding="utf-8")
print(f"wrote {HERE / 'slides.html'}  ({len(out) / 1e6:.1f} MB, {src.count('{{img:')} images embedded)")
