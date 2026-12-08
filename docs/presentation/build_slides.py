"""Build slides.html from slides_src.html, with every image embedded so the deck is a single file.

The speaker notes of the main slides come from speaker-notes.md: section "## N. ..." becomes the notes of
slide N (shown with the N key). Backup slides keep the notes written in slides_src.html.

If submission.local.json exists (name, student ID, course code; kept out of git), it also writes the copy to
hand in, submission/<course>_<name>_<ID>_slides.html and .pdf: the same deck with the name and course code at the
foot of every slide and the student ID on the title slide. The PDF is printed with Microsoft Edge.

Run from the repository root:   .venv/Scripts/python docs/presentation/build_slides.py
Order when something changes:   make_animations.py, make_figures.py, then this script.
"""
import base64
import html
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
MIME = {".png": "image/png", ".gif": "image/gif", ".jpg": "image/jpeg", ".svg": "image/svg+xml"}


def embed(match):
    # {{img:relative/path}} -> data:image/...;base64,....  (paths are relative to this folder)
    path = (HERE / match.group(1)).resolve()
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{MIME[path.suffix.lower()]};base64,{data}"


def read_notes():
    # Returns {slide number: notes as an HTML list}, from the "## N. title (time)" sections of speaker-notes.md.
    notes, number, items = {}, None, []
    for line in (HERE / "speaker-notes.md").read_text(encoding="utf-8").splitlines() + ["## end"]:
        if line.startswith("## "):
            if number is not None:
                notes[number] = "<ul>" + "".join(f"<li>{item}</li>" for item in items) + "</ul>"
            heading = re.match(r"## (\d+)\.", line)
            number, items = (int(heading.group(1)) if heading else None), []
        elif number is None:
            continue
        elif line.startswith("- "):                        # a new bullet
            items.append(html.escape(line[2:], quote=False))
        elif line.strip().startswith("- "):                # a sub-bullet joins its parent on a new line
            items[-1] += "<br>– " + html.escape(line.strip()[2:], quote=False)
        elif line.strip():                                 # a wrapped line continues the last bullet
            items[-1] += " " + html.escape(line.strip(), quote=False)
    return notes


def fill_notes(page, notes):
    # Replace the <aside class="notes"> of the N-th main slide (not a backup) with speaker-notes.md's section N.
    parts = re.split(r'(<section class="slide[^"]*"[^>]*>.*?</section>)', page, flags=re.S)
    number = 0
    for i, part in enumerate(parts):
        if part.startswith("<section") and "backup-tag" not in part:
            number += 1
            if number in notes:
                parts[i] = re.sub(r'<aside class="notes">.*?</aside>',
                                  lambda _: f'<aside class="notes">{notes[number]}</aside>', part, flags=re.S)
    return "".join(parts)


src = (HERE / "slides_src.html").read_text(encoding="utf-8")
notes = read_notes()
out = re.sub(r"\{\{img:([^}]+)\}\}", embed, fill_notes(src, notes))
(HERE / "slides.html").write_text(out, encoding="utf-8")
print(f"wrote {HERE / 'slides.html'}  ({len(out) / 1e6:.1f} MB, {src.count('{{img:')} images embedded, notes for {len(notes)} slides)")


def submission_copy(page, who):
    # The hand-in copy: the student ID on the title slide, "name · course" at the foot of every other slide.
    name, course = html.escape(who["name"]), html.escape(who["course_code"])
    page = page.replace(f"<p class=\"who\"><b>{name}</b><br>",
                        f"<p class=\"who\"><b>{name}</b><br>Student ID {html.escape(who['student_id'])}<br>", 1)
    style = ("<style>.byline { position: absolute; left: 88px; bottom: 22px; font-size: 15px; color: var(--ink3); }"
             "</style>\n</head>")
    page = page.replace("</head>", style, 1)
    page = re.sub(r"<title>[^<]*</title>",                  # the browser tab shows who and which course
                  f"<title>{course} slides: {name}, {html.escape(who['student_id'])}</title>", page, count=1)
    byline = f'<div class="byline">{name} · {course}</div>'
    return re.sub(r'(<section class="slide(?! title-slide)[^"]*"[^>]*>)', lambda m: m.group(1) + byline, page)


def print_pdf(html_path, pdf_path):
    # Headless Edge prints one slide per page (the deck's print styles); skipped if Edge is not found.
    for edge in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                 r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"):
        if Path(edge).exists():
            subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                            "--virtual-time-budget=5000", f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()],
                           capture_output=True, timeout=180)
            return pdf_path.exists()
    return False


who_file = HERE / "submission.local.json"
if who_file.exists():
    who = json.loads(who_file.read_text(encoding="utf-8"))
    folder = HERE / "submission"
    folder.mkdir(exist_ok=True)
    for old in folder.glob("*slides.*"):                     # only the current copy stays in the folder
        old.unlink()
    stem = f"{who['course_code']}_{who['name'].replace(' ', '_')}_{who['student_id']}_slides"
    copy = folder / f"{stem}.html"
    copy.write_text(submission_copy(out, who), encoding="utf-8")
    printed = print_pdf(copy, folder / f"{stem}.pdf")
    print(f"wrote {copy}" + (" and the PDF" if printed else " (PDF not printed: Edge not found)"))
