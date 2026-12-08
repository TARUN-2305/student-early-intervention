"""Build the Review 2 internship report from the college template.

    .venv\\Scripts\\python.exe report/build_report.py

1. Copies wanted!!!/Format for Internship report.docx (never edits the original) and fills its placeholders:
   cover, certificate, acknowledgement, executive summary, contents, list of figures, list of tables.
2. Appends Chapters 1-4 and References in a new section (Arabic page numbers from 1, same page border).
3. Renders with Microsoft Word to PDF, reads where each heading landed, fills the page numbers in the
   contents and lists, and builds again. Output: report/Tarun_R_1RV23CS271_Internship_Report.docx and .pdf.

Facts that need the student's confirmation are marked [VERIFY] and highlighted yellow.
"""

from __future__ import annotations

import copy
import re
import shutil
import subprocess
import sys
from pathlib import Path

import docx
import pymupdf
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import content as C  # noqa: E402

TEMPLATE = HERE.parent / "wanted!!!" / "Format for Internship report.docx"
OUT_DOCX = HERE / "Tarun_R_1RV23CS271_Internship_Report.docx"
OUT_PDF = HERE / "_render" / "word_render.pdf"
RENDER = HERE / "_render" / "render.ps1"
FONT = "Times New Roman"
BLACK = RGBColor(0, 0, 0)
MARK = re.compile(r"(\[(?:VERIFY|PENDING)[^\]]*\])")


# ----------------------------------------------------------------------------- low-level helpers
def own_runs(p):
    """Runs whose nearest paragraph is p (excludes runs of text boxes nested inside p)."""
    return [r for r in p.iter(qn("w:r")) if next(r.iterancestors(qn("w:p")), None) is p]


def own_texts(r):
    """w:t elements of run r itself (a run holding a text box drawing contains other runs' w:t)."""
    return [t for t in r.iter(qn("w:t")) if next(t.iterancestors(qn("w:r")), None) is r]


def run_text(r) -> str:
    return "".join(t.text or "" for t in own_texts(r))


def set_run_text(r, text: str) -> None:
    ts = own_texts(r)
    if not ts:
        t = OxmlElement("w:t")
        r.append(t)
        ts = [t]
    ts[0].text = text
    ts[0].set(qn("xml:space"), "preserve")
    for t in ts[1:]:
        t.text = ""


def set_run_color(r, rgb: str) -> None:
    rpr = r.find(qn("w:rPr"))
    if rpr is None:
        rpr = OxmlElement("w:rPr")
        r.insert(0, rpr)
    c = rpr.find(qn("w:color"))
    if c is None:
        c = OxmlElement("w:color")
        rpr.append(c)
    c.set(qn("w:val"), rgb)


def replace_in_paragraph(p, old: str, new: str, color: str | None = None) -> bool:
    runs = own_runs(p)
    texts = [run_text(r) for r in runs]
    full = "".join(texts)
    i = full.find(old)
    if i < 0:
        return False
    j = i + len(old)
    pos = 0
    first = True
    for r, t in zip(runs, texts):
        a, b = pos, pos + len(t)
        pos = b
        if b <= i or a >= j:
            continue
        keep_before = t[: max(0, i - a)]
        keep_after = t[max(0, j - a):] if j < b else ""
        if first:
            set_run_text(r, keep_before + new + keep_after)
            if color:
                set_run_color(r, color)
            first = False
        else:
            set_run_text(r, keep_after)
    return True


def replace_everywhere(document, old: str, new: str, color: str | None = None) -> int:
    n = 0
    for p in document.element.body.iter(qn("w:p")):
        while replace_in_paragraph(p, old, new, color):
            n += 1
    return n


def para_text(p) -> str:
    return "".join(run_text(r) for r in own_runs(p))


def add_runs_with_marks(par, text: str, bold: bool = False, size: float | None = None) -> None:
    for part in MARK.split(text):
        if not part:
            continue
        run = par.add_run(part)
        run.bold = bold
        run.font.name = FONT
        run.font.color.rgb = BLACK
        if size:
            run.font.size = Pt(size)
        if MARK.fullmatch(part):
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW


def new_paragraph_after(ref_p, document):
    """A new empty python-docx Paragraph inserted right after the oxml paragraph ref_p."""
    p = OxmlElement("w:p")
    ref_p.addnext(p)
    return docx.text.paragraph.Paragraph(p, document._body)


# ----------------------------------------------------------------------------- styles
def ensure_styles(document) -> None:
    st = document.styles

    def pstyle(name, size, bold=False, align=None, before=0, after=6, outline=None, keep=False, line=1.5,
               italic=False):
        s = st[name] if name in [x.name for x in st] else st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = st["Normal"]
        s.font.name, s.font.size, s.font.bold, s.font.italic = FONT, Pt(size), bold, italic
        s.font.color.rgb = BLACK
        pf = s.paragraph_format
        pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line
        pf.keep_with_next = keep
        if align is not None:
            pf.alignment = align
        if outline is not None:
            ppr = s.element.get_or_add_pPr()
            for old in ppr.findall(qn("w:outlineLvl")):
                ppr.remove(old)
            ol = OxmlElement("w:outlineLvl")
            ol.set(qn("w:val"), str(outline))
            ppr.append(ol)
        return s

    pstyle("Rpt Body", 12, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    pstyle("Rpt Bullet", 12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=3)
    pstyle("Rpt Chapter", 16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=18, outline=0, keep=True)
    pstyle("Rpt H2", 14, bold=True, before=12, after=6, outline=1, keep=True)
    pstyle("Rpt H3", 12, bold=True, before=8, after=4, outline=2, keep=True)
    pstyle("Rpt Caption", 11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=4, after=10, line=1.15)
    pstyle("Rpt Table", 10.5, line=1.1, after=0)
    pstyle("Rpt Note", 11, italic=True, after=6, line=1.15)
    front = pstyle("Rpt Front", 12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=8, line=1.3)
    front.paragraph_format.left_indent, front.paragraph_format.right_indent = Cm(1276 / 567), Cm(1077 / 567)


def bullet_numbering(document) -> int:
    """Add one bullet list definition to numbering.xml and return its numId."""
    numbering = document.part.numbering_part.element
    abstract_ids = [int(a.get(qn("w:abstractNumId"))) for a in numbering.findall(qn("w:abstractNum"))]
    num_ids = [int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num"))]
    aid, nid = max(abstract_ids + [0]) + 1, max(num_ids + [0]) + 1
    a = OxmlElement("w:abstractNum")
    a.set(qn("w:abstractNumId"), str(aid))
    lvl = OxmlElement("w:lvl")
    lvl.set(qn("w:ilvl"), "0")
    for tag, val in (("w:start", "1"), ("w:numFmt", "bullet"), ("w:lvlText", ""), ("w:lvlJc", "left")):
        e = OxmlElement(tag)
        e.set(qn("w:val"), val)
        lvl.append(e)
    ppr = OxmlElement("w:pPr")
    ind = OxmlElement("w:ind")
    ind.set(qn("w:left"), "720")
    ind.set(qn("w:hanging"), "360")
    ppr.append(ind)
    lvl.append(ppr)
    rpr = OxmlElement("w:rPr")
    f = OxmlElement("w:rFonts")
    f.set(qn("w:ascii"), "Symbol")
    f.set(qn("w:hAnsi"), "Symbol")
    rpr.append(f)
    lvl.append(rpr)
    a.append(lvl)
    first_num = numbering.find(qn("w:num"))
    if first_num is not None:
        first_num.addprevious(a)
    else:
        numbering.append(a)
    n = OxmlElement("w:num")
    n.set(qn("w:numId"), str(nid))
    ref = OxmlElement("w:abstractNumId")
    ref.set(qn("w:val"), str(aid))
    n.append(ref)
    numbering.append(n)
    return nid


# ----------------------------------------------------------------------------- front matter
def fill_front_matter(document) -> None:
    title_upper = C.TITLE.upper()
    # cover (text boxes, both the drawing and its fallback copy)
    replace_everywhere(document, "TITLE OF SUMMER INTERNSHIP", title_upper)
    replace_everywhere(document, "<Name of the Student>", C.STUDENT)
    replace_everywhere(document, "< USN: 1RV________>", f"USN: {C.USN}")
    # course code: the college slide template gives CS376SI; the report template has the XX placeholder
    replace_everywhere(document, "XX376SI", "CS376SI")
    # certificate
    replace_everywhere(document, "“Title of the Internship”", f"“{C.TITLE}”")
    replace_everywhere(document, "Student Name,", f"{C.STUDENT},")
    replace_everywhere(document, "USN: 1RV………", f"USN: {C.USN}")
    # the two red "NAME" fields under the evaluation committee: Head of Department, then Dean (template order)
    names = iter([C.HOD, C.DEAN])
    for t in document.element.body.iter(qn("w:t")):
        if (t.text or "").strip() == "NAME":
            t.text = next(names, t.text)
    # acknowledgement signature line
    replace_everywhere(document, "Student  Name", C.STUDENT, color="000000")
    for p in document.element.body.iter(qn("w:p")):
        if para_text(p).strip().endswith("USN") and C.STUDENT in para_text(p):
            replace_in_paragraph(p, "         USN", f"         {C.USN}", color="000000")


def paragraphs(document):
    return list(document.paragraphs)


def fill_block(document, anchor_text: str, end_text: str, texts: list[str], lines_per_para: list[int]) -> None:
    """Put `texts` after the paragraph containing anchor_text and delete as many blank spacer paragraphs
    (between it and the page label end_text) as the new text uses lines, so the label stays at the foot."""
    ps = paragraphs(document)
    a = next(i for i, p in enumerate(ps) if anchor_text in p.text)
    e = next(i for i, p in enumerate(ps) if i > a and p.text.strip() == end_text)
    blanks = [p for p in ps[a + 1:e] if not p.text.strip() and not p._p.findall(".//" + qn("w:drawing"))]
    ref = ps[a]._p
    for t in texts:
        par = new_paragraph_after(ref, document)
        par.style = document.styles["Rpt Body"]
        add_runs_with_marks(par, t)
        ref = par._p
    need = sum(lines_per_para)
    for p in blanks[:need]:
        p._p.getparent().remove(p._p)


def estimate_lines(text: str, chars_per_line: int = 88, spacing: float = 1.5) -> int:
    return int((len(text) / chars_per_line + 1) * spacing + 0.99)


def set_cell_text(cell_el, text: str, bold: bool | None = None) -> None:
    ps = cell_el.findall(qn("w:p"))
    for extra in ps[1:]:
        cell_el.remove(extra)
    p = ps[0]
    runs = own_runs(p)
    if runs:
        set_run_text(runs[0], text)
        for r in runs[1:]:
            p.remove(r)
        r = runs[0]
    else:
        r = OxmlElement("w:r")
        p.append(r)
        set_run_text(r, text)
    if bold is not None:
        rpr = r.find(qn("w:rPr"))
        if rpr is None:
            rpr = OxmlElement("w:rPr")
            r.insert(0, rpr)
        b = rpr.find(qn("w:b"))
        if bold and b is None:
            rpr.append(OxmlElement("w:b"))
        if not bold and b is not None:
            rpr.remove(b)


def unique_cells(tr):
    return tr.findall(qn("w:tc"))


def fill_contents(document, toc: list[tuple[str, str, str, str]]) -> None:
    """toc rows: (kind, label, title, page) with kind front|chapter|section."""
    table = document.tables[1]._tbl
    rows = table.findall(qn("w:tr"))
    proto = {"front": rows[0], "chapter": rows[5], "section": rows[6], "refs": rows[-1]}
    for tr in rows:
        table.remove(tr)
    for kind, label, title, page in toc:
        tr = copy.deepcopy(proto[kind])
        cells = unique_cells(tr)
        if kind in ("front", "refs"):
            set_cell_text(cells[0], title)
            if len(cells) > 1:
                set_cell_text(cells[-1], page)
        elif kind == "chapter":
            set_cell_text(cells[0], f"{label}")
            # second line (chapter title) lives in a second paragraph in the template; rebuild it
            tc = cells[0]
            p2 = copy.deepcopy(tc.findall(qn("w:p"))[0])
            set_run_text(own_runs(p2)[0], title)
            tc.append(p2)
            if len(cells) > 1:
                set_cell_text(cells[-1], page)
        else:
            set_cell_text(cells[0], label)
            set_cell_text(cells[1], title)
            set_cell_text(cells[-1], page)
        table.append(tr)


def fill_list_table(document, index: int, items: list[tuple[str, str, str]]) -> None:
    table = document.tables[index]._tbl
    rows = table.findall(qn("w:tr"))
    proto = rows[1]
    for tr in rows[1:]:
        table.remove(tr)
    for no, title, page in items:
        tr = copy.deepcopy(proto)
        cells = unique_cells(tr)
        set_cell_text(cells[0], no)
        set_cell_text(cells[1], title)
        set_cell_text(cells[2], page)
        table.append(tr)


# ----------------------------------------------------------------------------- chapters
def add_page_number_footer(section) -> None:
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0] if section.footer.paragraphs else section.footer.add_paragraph()
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.font.name, run.font.size = FONT, Pt(11)
    for tag, attr in (("w:fldChar", "begin"), ("w:instrText", None), ("w:fldChar", "separate"), ("w:t", None),
                      ("w:fldChar", "end")):
        e = OxmlElement(tag)
        if tag == "w:fldChar":
            e.set(qn("w:fldCharType"), attr)
        elif tag == "w:instrText":
            e.set(qn("xml:space"), "preserve")
            e.text = " PAGE "
        else:
            e.text = "1"
        run._r.append(e)
    sp = section._sectPr
    pg = sp.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sp.append(pg)
    pg.set(qn("w:start"), "1")
    pg.set(qn("w:fmt"), "decimal")


def add_table(document, caption: str, header: list[str], rows: list[list[str]], widths: list[float]) -> None:
    cap = document.add_paragraph(style="Rpt Caption")
    add_runs_with_marks(cap, caption, bold=True, size=11)
    cap.paragraph_format.keep_with_next = True
    t = document.add_table(rows=1 + len(rows), cols=len(header))
    t.style = document.styles["Table Grid"] if "Table Grid" in [s.name for s in document.styles] else None
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate([header] + rows):
        trpr = t.rows[i]._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Cm(widths[j])
            par = cell.paragraphs[0]
            par.style = document.styles["Rpt Table"]
            add_runs_with_marks(par, str(val), bold=(i == 0), size=10.5)
            if i < len(rows):  # keep the whole table (and its caption) on one page
                par.paragraph_format.keep_with_next = True
            if i == 0:
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:color"), "auto")
                shd.set(qn("w:fill"), "E8EDF7")
                cell._tc.get_or_add_tcPr().append(shd)
    if t.style is None:  # draw simple borders
        tblpr = t._tbl.tblPr
        b = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{side}")
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), "4")
            e.set(qn("w:color"), "808080")
            b.append(e)
        tblpr.append(b)
    document.add_paragraph(style="Rpt Body").paragraph_format.space_after = Pt(2)


def add_figure(document, path: Path, caption: str, width_cm: float) -> None:
    p = document.add_paragraph(style="Rpt Caption")
    p.paragraph_format.keep_with_next = True
    if path and Path(path).exists():
        p.add_run().add_picture(str(path), width=Cm(width_cm))
    else:
        add_runs_with_marks(p, f"[PENDING figure: {Path(path).name if path else 'missing'}]")
    cap = document.add_paragraph(style="Rpt Caption")
    add_runs_with_marks(cap, caption, bold=True, size=11)


def write_blocks(document, blocks: list[tuple], bullet_id: int, first_chapter: bool) -> None:
    for b in blocks:
        kind = b[0]
        if kind == "chapter":
            if not first_chapter:
                document.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            first_chapter = False
            p = document.add_paragraph(style="Rpt Chapter")
            add_runs_with_marks(p, f"Chapter {b[1]}", bold=True, size=16)
            p.add_run().add_break()
            add_runs_with_marks(p, b[2], bold=True, size=16)
        elif kind == "heading":
            document.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            p = document.add_paragraph(style="Rpt Chapter")
            add_runs_with_marks(p, b[1], bold=True, size=16)
        elif kind in ("h2", "h3"):
            p = document.add_paragraph(style="Rpt H2" if kind == "h2" else "Rpt H3")
            add_runs_with_marks(p, b[1], bold=True)
        elif kind == "h4":
            p = document.add_paragraph(style="Rpt Body")
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_before = Pt(6)
            run = p.add_run(b[1])
            run.bold, run.italic = True, True
            run.font.name, run.font.color.rgb = FONT, BLACK
        elif kind == "p":
            add_runs_with_marks(document.add_paragraph(style="Rpt Body"), b[1])
        elif kind == "note":
            discussion = getattr(C, "DISCUSSION", {})
            if b[1] in discussion:  # a named discussion written once results exist
                for t in discussion[b[1]]():
                    add_runs_with_marks(document.add_paragraph(style="Rpt Body"), t)
            elif re.fullmatch(r"[A-Z_]+", b[1]):
                add_runs_with_marks(document.add_paragraph(style="Rpt Note"), f"[PENDING: {b[1]}]")
            else:
                add_runs_with_marks(document.add_paragraph(style="Rpt Note"), b[1])
        elif kind == "bullets":
            for item in b[1]:
                p = document.add_paragraph(style="Rpt Bullet")
                numpr = p._p.get_or_add_pPr().get_or_add_numPr()
                numpr.get_or_add_ilvl().val = 0
                numpr.get_or_add_numId().val = bullet_id
                add_runs_with_marks(p, item)
        elif kind == "table":
            add_table(document, b[1], b[2], b[3], b[4])
        elif kind == "figure":
            add_figure(document, b[1], b[2], b[3])
        elif kind == "qr":  # small, uncaptioned: not a figure, so it stays out of the list of figures
            p = document.add_paragraph(style="Rpt Caption")
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_after = Pt(2)
            p.add_run().add_picture(str(b[1]), width=Cm(3.2))
            add_runs_with_marks(document.add_paragraph(style="Rpt Caption"), b[2], size=10)
        elif kind == "numbered":
            for i, item in enumerate(b[1], 1):
                p = document.add_paragraph(style="Rpt Body")
                p.paragraph_format.left_indent = Cm(1.0)
                p.paragraph_format.first_line_indent = Cm(-1.0)
                add_runs_with_marks(p, f"[{i}]\t{item}")


# ----------------------------------------------------------------------------- front pages (ii)-(vi)
def _set_pbb(p_el) -> None:
    docx.text.paragraph.Paragraph(p_el, None).paragraph_format.page_break_before = True


def _frame_at_foot(p_el) -> None:
    """Pin a page label to the foot of its page, so content length cannot move it."""
    ppr = p_el.get_or_add_pPr()
    for old in ppr.findall(qn("w:framePr")):
        ppr.remove(old)
    fr = OxmlElement("w:framePr")
    for k, v in (("w:w", "2000"), ("w:wrap", "around"), ("w:vAnchor", "page"), ("w:hAnchor", "margin"),
                 ("w:xAlign", "center"), ("w:y", "15500")):
        fr.set(qn(k), v)
    after = [qn(t) for t in ("w:pStyle", "w:keepNext", "w:keepLines", "w:pageBreakBefore")]
    idx = 0
    for i, ch in enumerate(ppr):
        if ch.tag in after:
            idx = i + 1
    ppr.insert(idx, fr)


def _label(proto, text: str):
    p = copy.deepcopy(proto)
    runs = own_runs(p)
    set_run_text(runs[0], text)
    for r in runs[1:]:
        p.remove(r)
    _frame_at_foot(p)
    return p


def _body_para(document, text: str):
    par = docx.text.paragraph.Paragraph(OxmlElement("w:p"), document._body)
    par.style = document.styles["Rpt Front"]
    add_runs_with_marks(par, text)
    return par._p


def rebuild_front_pages(document) -> None:
    body = document.element.body
    kids = list(body)

    def find(pred):
        return next(k for k in kids if k.tag == qn("w:p") and pred(para_text(k).strip()))

    ack_h = find(lambda t: t == "ACKNOWLEDGEMENT")
    sig = find(lambda t: t.startswith(C.STUDENT) and t.endswith(C.USN))
    exec_h = find(lambda t: t == "Executive Summary")
    toc_h = find(lambda t: t == "Table of Contents")
    lot_h = find(lambda t: t == "List of Tables")
    label_proto = find(lambda t: t == "(v)")
    last = find(lambda t: t == "(vi)")
    tables = [t._tbl for t in document.tables[1:4]]
    protos = {k: copy.deepcopy(v) for k, v in
              dict(ack=ack_h, sig=sig, exec=exec_h, toc=toc_h, lot=lot_h, label=label_proto).items()}
    start, end = kids.index(ack_h), kids.index(last)
    anchor = kids[start - 1]
    for k in kids[start:end + 1]:
        if k.tag == qn("w:sectPr"):
            continue
        body.remove(k)

    def heading(proto, text=None):
        h = copy.deepcopy(proto)
        if text:
            runs = own_runs(h)
            set_run_text(runs[0], text)
            for r in runs[1:]:
                h.remove(r)
        _set_pbb(h)
        return h

    ack_heading = heading(protos["ack"])
    # page (i) already ends with its own break, so the acknowledgement must not add another
    docx.text.paragraph.Paragraph(ack_heading, None).paragraph_format.page_break_before = False
    seq = [ack_heading]
    seq += [_body_para(document, t) for t in C.ACKNOWLEDGEMENT]
    seq += [copy.deepcopy(protos["sig"]), _label(protos["label"], "(ii)")]
    seq += [heading(protos["exec"])] + [_body_para(document, t) for t in C.executive_summary()]
    seq += [_label(protos["label"], "(iii)")]
    seq += [heading(protos["toc"]), tables[0], _label(protos["label"], "(iv)")]
    seq += [heading(protos["lot"], "List of Figures"), tables[1], _label(protos["label"], "(v)")]
    seq += [heading(protos["lot"]), tables[2], _label(protos["label"], "(vi)")]
    for el in seq:
        anchor.addnext(el)
        anchor = el


CERT = HERE / "assets" / "industry_certificate.png"


def fill_industry_certificate(document) -> None:
    """Put the internship certificate on page (i), in place of the template's letterhead placeholder."""
    if not CERT.exists():
        return
    paras = document.paragraphs
    start = next(i for i, p in enumerate(paras) if "LETTERHEAD" in p.text)
    label = next(i for i in range(start, len(paras)) if paras[i].text.strip() == "(i)")
    first, lab = paras[start], paras[label]
    for p in paras[start + 1:label]:
        p._p.getparent().remove(p._p)
    for r in list(first.runs):
        r._r.getparent().remove(r._r)
    first.alignment = WD_ALIGN_PARAGRAPH.CENTER
    first.paragraph_format.space_before = first.paragraph_format.space_after = Pt(0)
    first.add_run().add_picture(str(CERT), width=Cm(15.0))
    # The template's own "(i)" paragraph does not print inside a foot frame (heading style, wide indent), so it is
    # replaced by a copy of the template's "(v)" label, the same way the other front-page labels are made.
    proto = next(p for p in document.paragraphs if p.text.strip() == "(v)")
    new = _label(proto._p, "(i)")
    lab._p.addprevious(new)
    lab._p.getparent().remove(lab._p)


# ----------------------------------------------------------------------------- build
def all_blocks() -> list[tuple]:
    return C.all_blocks()


def build(pages: dict[str, str]) -> None:
    shutil.copyfile(TEMPLATE, OUT_DOCX)
    document = docx.Document(str(OUT_DOCX))
    ensure_styles(document)
    bullet_id = bullet_numbering(document)
    fill_front_matter(document)
    fill_industry_certificate(document)

    blocks = all_blocks()
    toc = [("front", "", "Certificate from Industry/Organization", "(i)"), ("front", "", "Acknowledgement", "(ii)"),
           ("front", "", "Executive Summary", "(iii)"), ("front", "", "List of Figures", "(v)"),
           ("front", "", "List of Tables", "(vi)")]
    for b in blocks:
        if b[0] == "chapter":
            toc.append(("chapter", f"Chapter {b[1]}", b[2], pages.get(f"Chapter {b[1]}", "")))
        elif b[0] == "h2" and re.match(r"\d+\.\d+ ", b[1]):
            num, title = b[1].split(" ", 1)
            toc.append(("section", num, title, pages.get(b[1], "")))
        elif b[0] == "heading":
            toc.append(("refs", "", "References and Annexures", pages.get(b[1], "")))
    fill_contents(document, toc)
    figs = [(b[2].split(":")[0].replace("Figure ", ""), b[2].split(": ", 1)[1], pages.get(b[2], ""))
            for b in blocks if b[0] == "figure"]
    tabs = [(b[1].split(":")[0].replace("Table ", ""), b[1].split(": ", 1)[1], pages.get(b[1], ""))
            for b in blocks if b[0] == "table"]
    fill_list_table(document, 2, figs)
    fill_list_table(document, 3, tabs)
    rebuild_front_pages(document)

    sec = document.add_section(WD_SECTION.NEW_PAGE)
    sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3.0), Cm(2.2), Cm(2.5), Cm(2.3)
    sec.header.is_linked_to_previous = False
    add_page_number_footer(sec)
    # the new section starts with an empty paragraph; reuse it for the first chapter
    write_blocks(document, blocks, bullet_id, first_chapter=True)
    document.save(str(OUT_DOCX))


def render() -> None:
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(RENDER),
                    "-In", str(OUT_DOCX), "-Out", str(OUT_PDF)], check=True)


def find_pages() -> dict[str, str]:
    """Map heading/caption text to its printed page number in the chapters section."""
    pdf = pymupdf.open(str(OUT_PDF))
    texts = [" ".join(p.get_text().split()) for p in pdf]
    start = next(i for i, t in enumerate(texts) if "Chapter 1 Profile of the Organization" in t
                 and "Table of Contents" not in t)
    pages: dict[str, str] = {}
    keys = []
    for b in all_blocks():
        if b[0] == "chapter":
            keys.append((f"Chapter {b[1]}", f"Chapter {b[1]} {b[2]}"))
        elif b[0] == "h2" and re.match(r"\d+\.\d+ ", b[1]):
            keys.append((b[1], b[1]))
        elif b[0] == "heading":
            keys.append((b[1], b[1]))
        elif b[0] == "figure":
            keys.append((b[2], b[2]))
        elif b[0] == "table":
            keys.append((b[1], b[1]))
    for key, needle in keys:
        needle = " ".join(needle.split())
        for i in range(start, len(texts)):
            if needle in texts[i]:
                pages[key] = str(i - start + 1)
                break
    return pages


def main() -> None:
    build({})
    render()
    pages = find_pages()
    build(pages)
    render()
    missing = [k for k, v in find_pages().items() if not v]
    print(f"wrote {OUT_DOCX} and {OUT_PDF} ({len(pymupdf.open(str(OUT_PDF)))} pages)", "missing:", missing)


if __name__ == "__main__":
    main()
