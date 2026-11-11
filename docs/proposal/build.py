"""Build proposal.docx and proposal.pdf from proposal.md.

Usage:  python build.py [margin_inches]      (default 0.75)

Needs pandoc on PATH, python-docx, and LibreOffice for the PDF step.
Output: Calibri 11 pt, US Letter, two-page body with references after.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph

HERE = Path(__file__).resolve().parent
SRC, DOCX, PDF = HERE / "proposal.md", HERE / "proposal.docx", HERE / "proposal.pdf"
FONT = "Calibri"
MARGIN = float(sys.argv[1]) if len(sys.argv) > 1 else 0.75
SOFFICE_CANDIDATES = [
    "soffice",
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
]
# Relative column widths for each table, keyed by its header row.
TABLE_WIDTHS = {"| Algorithm | Rule |": (22, 78), "| Method | Scope |": (40, 60), "| Dates | Work |": (17, 83)}


def set_style(doc, name, size, bold=False, before=0, after=4, keep_next=False):
    s = next(x for x in doc.styles if x.name and x.name.lower() == name.lower())
    s.font.name, s.font.size, s.font.bold, s.font.italic = FONT, Pt(size), bold, False
    s.font.color.rgb = RGBColor(0, 0, 0)
    fonts = s.element.get_or_add_rPr().find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        s.element.get_or_add_rPr().append(fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), FONT)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        fonts.attrib.pop(qn(attr), None)
    pf = s.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing, pf.keep_with_next = Pt(before), Pt(after), 1.0, keep_next


def build_reference(tmp):
    default = tmp / "ref-default.docx"
    with open(default, "wb") as f:
        subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"], stdout=f, check=True)
    ref = docx.Document(default)
    sec = ref.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(MARGIN))
    for name in ("Normal", "Body Text", "First Paragraph", "Bibliography"):
        set_style(ref, name, 11)
    set_style(ref, "Compact", 11, after=0)
    set_style(ref, "Heading 1", 14, bold=True, after=4, keep_next=True)
    set_style(ref, "Heading 2", 12, bold=True, before=8, after=3, keep_next=True)
    path = tmp / "ref.docx"
    ref.save(path)
    return path


def prepare_markdown(tmp):
    md = SRC.read_text(encoding="utf-8")
    md = md.replace("approach**\n**Author", "approach**\\\n**Author")  # hard line break under the title
    lines = md.splitlines()
    for i, line in enumerate(lines):
        if line.strip() in TABLE_WIDTHS and i + 1 < len(lines):
            a, b = TABLE_WIDTHS[line.strip()]
            lines[i + 1] = "|" + "-" * a + "|" + "-" * b + "|"
    path = tmp / "proposal.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def post_process():
    d = docx.Document(DOCX)
    for t in d.tables:
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{edge}")
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), "4")
            e.set(qn("w:color"), "808080")
            borders.append(e)
        t._tbl.tblPr.append(borders)
        for row_i, row in enumerate(t.rows):
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(1)
                    for r in p.runs:
                        r.font.size = Pt(11)
                        r.font.bold = True if row_i == 0 else r.font.bold
        nxt = t._tbl.getnext()
        if nxt is not None and nxt.tag == qn("w:p"):
            Paragraph(nxt, d).paragraph_format.space_before = Pt(6)
    for p in d.paragraphs[:2]:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    d.save(DOCX)


def to_pdf(tmp):
    exe = next((c for c in SOFFICE_CANDIDATES if shutil.which(c) or Path(c).exists()), None)
    if exe is None:
        print("LibreOffice not found: skipped the PDF")
        return
    subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", str(tmp), str(DOCX)],
                   check=True, capture_output=True)
    shutil.copy(tmp / "proposal.pdf", PDF)


def main():
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        ref = build_reference(tmp)
        md = prepare_markdown(tmp)
        subprocess.run(["pandoc", str(md), "-f", "markdown", "-t", "docx", "--reference-doc", str(ref),
                        "-o", str(DOCX)], check=True)
        post_process()
        to_pdf(tmp)
    print("wrote", DOCX.name, "and", PDF.name if PDF.exists() else "(no PDF)")


if __name__ == "__main__":
    main()
