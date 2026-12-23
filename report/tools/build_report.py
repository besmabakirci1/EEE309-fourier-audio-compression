"""Build the Word report from report/report_draft.md in the layout of the
course template (Signals_and_Systems_Project_Report_Template.pdf):
A4, Calibri 11, cover page, declaration and abstract, table of contents,
numbered sections, captioned figures and tables, equations as Word equations.

    pip install python-docx lxml latex2mathml
    python report/tools/build_report.py            # writes submission/GROUP13-....docx

Text in [square brackets] that the team still has to fill in is highlighted.
The PDF is exported from Word (File > Save As > PDF, or tools/export_pdf.sh).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from latex2mathml.converter import convert as latex_to_mathml
from lxml import etree

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "report" / "report_draft.md"
NAME = "GROUP13-COMPRESSING SOUND BY THROWING AWAY FOURIER COEFFICIENTS"
OUT = ROOT / "submission" / f"{NAME}.docx"
XSL_CANDIDATES = [Path("/Applications/Microsoft Word.app/Contents/Resources/mathml2omml.xsl"),
                  Path("C:/Program Files/Microsoft Office/root/Office16/MML2OMML.XSL")]
FONT = "Calibri"
FIG_WIDTH = {"coding_chain.png": 14.5, "REAL_snr_vs_fraction_speech_vs_music.png": 10.5,
             "REAL_speech_blocking_before_after.png": 11.5}
TODO = re.compile(r"\[(?:e-mail|DD Month YYYY|Name[^\]]*|Team[^\]]*|[^\]]*own words[^\]]*)\]")
INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*\s][^*]*\*)")


# ----------------------------------------------------------------------------- helpers
def add_runs(par, text, size=None, bold=False):
    """Markdown inline (**bold**, *italic*, `code`) -> runs; TODO brackets highlighted."""
    for part in INLINE.split(text):
        if not part:
            continue
        b, i, code = bold, False, False
        if part.startswith("**") and part.endswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("`") and part.endswith("`"):
            part, code = part[1:-1], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        pos = 0
        for m in TODO.finditer(part):
            _sub_runs(par, part[pos:m.start()], b, i, code, size)
            r = _run(par, m.group(0), b, i, code, size)
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
            pos = m.end()
        _sub_runs(par, part[pos:], b, i, code, size)


SUB = re.compile(r"(?<=[A-Za-zα])_(\{[^}]+\}|[A-Za-z0-9]{1,4})")


def _sub_runs(par, text, bold, italic, code, size):
    """x_k -> x with subscript k (not inside code)."""
    if code or "http" in text:
        urls = list(re.finditer(r"https?://\S+", text)) if not code else []
        if not urls:
            _run(par, text, bold, italic, code, size); return
        pos = 0
        for u in urls:
            _sub_runs(par, text[pos:u.start()], bold, italic, code, size)
            _run(par, u.group(0), bold, italic, code, size)
            pos = u.end()
        _sub_runs(par, text[pos:], bold, italic, code, size)
        return
    pos = 0
    for m in SUB.finditer(text):
        _run(par, text[pos:m.start()], bold, italic, code, size)
        r = _run(par, m.group(1).strip("{}"), bold, italic, code, size)
        r.font.subscript = True
        pos = m.end()
    _run(par, text[pos:], bold, italic, code, size)


def _run(par, text, bold, italic, code, size):
    if not text:
        return None
    r = par.add_run(text)
    r.bold, r.italic = bold or None, italic or None
    if code:
        r.font.name = "Consolas"
        r.font.size = Pt((size or 11) - 1)
    elif size:
        r.font.size = Pt(size)
    return r


def omml(latex, xsl):
    mml = latex_to_mathml(latex)
    mml = mml.replace('<math ', '<math xmlns="http://www.w3.org/1998/Math/MathML" ', 1) \
        if 'xmlns=' not in mml else mml
    res = xsl(etree.fromstring(mml.encode()))
    return etree.tostring(res.getroot()).decode()


def add_equation(doc, latex, xsl):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(6)
    math = parse_xml(omml(latex, xsl))
    para = OxmlElement("m:oMathPara")
    para.append(math)
    p._p.append(para)


def caption(doc, text, above):
    p = doc.add_paragraph(style="Caption")
    add_runs(p, text)
    p.paragraph_format.keep_with_next = above
    return p


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def set_cell_margins(table, top=40, bottom=40, left=80, right=80):
    tblPr = table._tbl.tblPr
    m = OxmlElement("w:tblCellMar")
    for side, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa")
        m.append(e)
    tblPr.append(m)


def add_table(doc, rows, size=9.5, header=True):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{3,}:?", c) for c in r)]
    ncol = max(len(r) for r in cells)
    t = doc.add_table(rows=len(cells), cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_cell_margins(t)
    for i, r in enumerate(cells):
        for j in range(ncol):
            c = t.cell(i, j)
            c.text = ""
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            add_runs(p, r[j] if j < len(r) else "", size=size, bold=header and i == 0)
            if header and i == 0:
                sh = OxmlElement("w:shd")
                sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), "E7E6E6")
                c._tc.get_or_add_tcPr().append(sh)
        trPr_ = t.rows[i]._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr_.append(cs)
        if i < len(cells) - 1:
            for c in t.rows[i].cells:
                for p_ in c.paragraphs:
                    p_.paragraph_format.keep_with_next = True
        if header and i == 0:
            trPr = t.rows[0]._tr.get_or_add_trPr()
            h = OxmlElement("w:tblHeader"); h.set(qn("w:val"), "true"); trPr.append(h)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def add_toc(doc):
    p = doc.add_paragraph()
    for kind, text in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None),
                       (None, "Right-click and choose Update Field to build the table of contents."),
                       ("end", None)):
        r = p.add_run()
        if kind:
            f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), kind)
            if kind == "begin":
                f.set(qn("w:dirty"), "true")
            r._r.append(f)
        elif text.startswith("TOC"):
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = text
            r._r.append(it)
        else:
            r.text = text


def page_number_field(par):
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        r = par.add_run()
        if kind:
            f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), kind); r._r.append(f)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = text
            r._r.append(it)


# ----------------------------------------------------------------------------- styles
def setup(doc):
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.5)
    sec.top_margin, sec.bottom_margin = Cm(2.5), Cm(2.2)
    st = doc.styles
    normal = st["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(11)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.08
    for name, size, before in (("Heading 1", 14, 14), ("Heading 2", 12, 10)):
        h = st[name]
        h.font.name, h.font.size, h.font.bold = FONT, Pt(size), True
        h.font.color.rgb = RGBColor(0x1F, 0x1F, 0x1F)
        h.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
        rf = h.element.rPr.find(qn("w:rFonts"))
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rf is not None and rf.get(qn(a)) is not None:
                del rf.attrib[qn(a)]
        h.paragraph_format.space_before = Pt(before)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
    cap = st["Caption"]
    cap.font.name, cap.font.size, cap.font.italic, cap.font.bold = FONT, Pt(9.5), True, False
    cap.font.color.rgb = RGBColor(0x40, 0x40, 0x40)
    cap.paragraph_format.space_after = Pt(8)
    # header and footer as in the template
    hp = sec.header.paragraphs[0]
    hp.text = "Signals and Systems · Term Project Report"
    hp.runs[0].font.size = Pt(9); hp.runs[0].font.color.rgb = RGBColor(0x60, 0x60, 0x60)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    page_number_field(fp)


# ----------------------------------------------------------------------------- build
def build(md: str, xsl) -> Document:
    doc = Document()
    setup(doc)
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lines = md.splitlines()
    i, para, in_cover = 0, [], True
    for _ in range(4):
        doc.add_paragraph()

    def flush():
        nonlocal para
        if para:
            text = " ".join(x.strip() for x in para)
            p = doc.add_paragraph()
            if in_cover:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_runs(p, text)
            para = []

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("```"):
            flush()
            j = i + 1
            code = []
            while not lines[j].strip().startswith("```"):
                code.append(lines[j]); j += 1
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            for k, c in enumerate(code):
                r = p.add_run(c); r.font.name = "Consolas"; r.font.size = Pt(8)
                if k < len(code) - 1:
                    r.add_break()
            i = j + 1
            continue
        if not s:
            flush(); i += 1; continue
        if s.startswith("$$"):
            flush()
            add_equation(doc, s.strip("$").strip(), xsl)
            i += 1; continue
        if s.startswith("# "):
            flush()
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(36); p.paragraph_format.space_after = Pt(18)
            r = p.add_run(s[2:]); r.bold = True; r.font.size = Pt(24)
            i += 1; continue
        if s.startswith("## ") or s.startswith("### "):
            flush()
            title = s.lstrip("#").strip()
            if title.startswith("Declaration"):
                page_break(doc); in_cover = False
                p = doc.add_paragraph(); r = p.add_run(title); r.bold = True; r.font.size = Pt(14)
            elif title == "Abstract":
                p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(14)
                r = p.add_run(title); r.bold = True; r.font.size = Pt(14)
            else:
                if title.startswith("1 Introduction"):
                    page_break(doc)
                    p = doc.add_paragraph(); r = p.add_run("Table of Contents"); r.bold = True; r.font.size = Pt(14)
                    add_toc(doc)
                    page_break(doc)
                if title.startswith("Appendix"):
                    page_break(doc)
                doc.add_heading(title, level=1 if s.startswith("## ") else 2)
            i += 1; continue
        if s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i]); i += 1
            first = [c.strip() for c in rows[0].strip().strip("|").split("|")]
            cover_table = in_cover or first[:2] == ["Team member", "Signature"]
            t = add_table(doc, rows, size=10 if cover_table else 9.5)
            if first[:2] == ["Team member", "Signature"]:
                for r in t.rows[1:]:
                    r.height = Cm(0.9)
            continue
        if s.startswith("!["):
            flush()
            m = re.match(r"!\[(.*)\]\((.*)\)", s)
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_after = Pt(2)
            p.add_run().add_picture(str(ROOT / m.group(2)), width=Cm(FIG_WIDTH.get(Path(m.group(2)).name, 14.5)))
            caption(doc, m.group(1), above=False)
            i += 1; continue
        if re.match(r"(Table \d+ — )", s):
            flush()
            text = [s]
            i += 1
            while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith("|"):
                text.append(lines[i].strip()); i += 1
            caption(doc, " ".join(text), above=True)
            continue
        m = re.match(r"(\d+)\. (.*)", s)
        if m and not para:
            p = doc.add_paragraph(style="List Number")
            add_runs(p, m.group(2))
            i += 1; continue
        if (s.startswith("* ") or s.startswith("- ")) and not para:
            text = [s[2:]]
            i += 1
            while i < len(lines) and lines[i].startswith("  ") and lines[i].strip():
                text.append(lines[i].strip()); i += 1
            p = doc.add_paragraph(style="List Bullet")
            add_runs(p, " ".join(text))
            continue
        if in_cover or re.match(r"\[\d+\] ", s):
            flush()
            p = doc.add_paragraph()
            if in_cover:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_after = Pt(2)
            else:
                p.paragraph_format.left_indent = Cm(0.8)
                p.paragraph_format.first_line_indent = Cm(-0.8)
            add_runs(p, s)
            i += 1; continue
        para.append(ln)
        i += 1
    flush()
    return doc


def main():
    xsl_path = next((p for p in XSL_CANDIDATES if p.exists()), None)
    if xsl_path is None:
        sys.exit("mathml2omml.xsl from Microsoft Word not found")
    xsl = etree.XSLT(etree.parse(str(xsl_path)))
    doc = build(SRC.read_text(encoding="utf-8"), xsl)
    OUT.parent.mkdir(exist_ok=True)
    doc.core_properties.title = "Compressing Sound by Throwing Away Fourier Coefficients"
    doc.core_properties.author = "Group 13"
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
