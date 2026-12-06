"""Build APA Word manuscripts from this repository's paper Markdown.

Build-only requirements: pandoc and tools/requirements-papers.txt.
Run: python tools/build_papers.py --source-commit <exact source commit>
PDF rendering is a separate step; the scoring library has no document dependency.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parents[1]
PAPERS = ("support-rate-implementation", "support-rate-governance")
FONT = "Times New Roman"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def font(run, size=12, name=FONT):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    fonts = run._element.get_or_add_rPr().get_or_add_rFonts()
    for key in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn("w:" + key), name)


def style(doc, name, *, size=12, bold=False, italic=False):
    s = doc.styles[name]
    s.font.name = FONT
    s.font.size = Pt(size)
    s.font.color.rgb = RGBColor(0, 0, 0)
    s.font.bold = bold
    s.font.italic = italic
    pf = s.paragraph_format
    pf.line_spacing = 2
    pf.space_before = pf.space_after = Pt(0)
    pf.first_line_indent = Inches(.5)
    pf.widow_control = True
    pf.keep_together = False
    return s


def text_of(block):
    if isinstance(block, dict):
        kind, value = block.get("t"), block.get("c")
        if kind == "Str":
            return value
        if kind in ("Space", "SoftBreak", "LineBreak"):
            return " "
        return text_of(value)
    if isinstance(block, list):
        return "".join(text_of(x) for x in block)
    return ""


def title_paragraph(doc, text, *, bold=False, before=0):
    p = doc.add_paragraph(style="Title" if bold else "Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = 0
    p.paragraph_format.line_spacing = 2
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = 0
    r = p.add_run(text)
    font(r)
    r.bold = bold
    return p._p


def header(doc, short):
    for section in doc.sections:
        section.page_width, section.page_height = Inches(8.5), Inches(11)
        section.top_margin = section.bottom_margin = Inches(1)
        section.left_margin = section.right_margin = Inches(1)
        section.header_distance = section.footer_distance = Inches(.5)
        section.different_first_page_header_footer = False
        p = section.header.paragraphs[0]
        p.clear()
        p.paragraph_format.first_line_indent = 0
        p.paragraph_format.line_spacing = 1
        p.paragraph_format.tab_stops.add_tab_stop(Inches(6.5), 2)
        font(p.add_run(short + "\t"))
        field = OxmlElement("w:fldSimple")
        field.set(qn("w:instr"), "PAGE")
        r = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.text = "1"
        r.append(t)
        field.append(r)
        p._p.append(field)


def table_format(table):
    cols = len(table.columns)
    widths = {2: [1.45, 5.05], 3: [1.2, 2.65, 2.65],
              4: [2.35, 1.15, 1.05, 1.95]}[cols]
    if table.cell(0, 0).text == "Proposition":
        widths = [3.05, .85, 2.6]
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    for grid, width in zip(table._tbl.tblGrid.gridCol_lst, widths):
        grid.set(qn("w:w"), str(round(width * 1440)))
    pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        item = OxmlElement("w:" + edge)
        item.set(qn("w:val"), "single" if edge in ("top", "bottom") else "nil")
        item.set(qn("w:sz"), "6")
        item.set(qn("w:color"), "000000")
        borders.append(item)
    old = pr.find(qn("w:tblBorders"))
    if old is not None:
        pr.remove(old)
    pr.append(borders)
    for index, row in enumerate(table.rows):
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if index == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for column, cell in enumerate(row.cells):
            cell.width = Inches(widths[column])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            tcpr = cell._tc.get_or_add_tcPr()
            margins = OxmlElement("w:tcMar")
            for edge, value in (("top", 80), ("bottom", 80), ("left", 100), ("right", 100)):
                e = OxmlElement("w:" + edge)
                e.set(qn("w:w"), str(value))
                e.set(qn("w:type"), "dxa")
                margins.append(e)
            tcpr.append(margins)
            if index == 0:
                cb = OxmlElement("w:tcBorders")
                e = OxmlElement("w:bottom")
                e.set(qn("w:val"), "single")
                e.set(qn("w:sz"), "6")
                cb.append(e)
                tcpr.append(cb)
            for p in cell.paragraphs:
                p.paragraph_format.first_line_indent = 0
                p.paragraph_format.line_spacing = 1
                p.paragraph_format.space_before = p.paragraph_format.space_after = 0
                p.paragraph_format.keep_with_next = index == 0
                for r in p.runs:
                    mono = r.style.name == "Verbatim Char" or r.font.name in ("Consolas", "Courier New")
                    font(r, size=9.5 if mono else 11, name="Courier New" if mono else FONT)
                    if index == 0:
                        r.bold = True


def format_docx(path, title, author, institution, date, short):
    doc = Document(path)
    for name in ("Normal", "Body Text", "First Paragraph", "Block Text", "Compact", "Bibliography"):
        if name in doc.styles:
            style(doc, name)
    style(doc, "Title", bold=True).paragraph_format.first_line_indent = 0
    for level in (1, 2, 3):
        s = style(doc, "Heading " + str(level), bold=True, italic=level == 3)
        s.paragraph_format.first_line_indent = 0
        s.paragraph_format.keep_with_next = True
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.LEFT
    if "Hyperlink" in doc.styles:
        doc.styles["Hyperlink"].font.color.rgb = RGBColor(0, 0, 0)
        doc.styles["Hyperlink"].font.underline = False
    header(doc, short)
    abstract = next(p for p in doc.paragraphs if p.text == "Abstract")
    first_body = next(p for p in doc.paragraphs if p.style.name == "Heading 1" and p.text != "Abstract")
    body_title = first_body.insert_paragraph_before(title)
    body_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    body_title.paragraph_format.first_line_indent = 0
    body_title.paragraph_format.page_break_before = True
    body_title.paragraph_format.keep_with_next = True
    for r in body_title.runs:
        font(r)
        r.bold = True
    if first_body.text == "Introduction":
        first_body._p.getparent().remove(first_body._p)
    abstract.paragraph_format.page_break_before = True
    entries = [title_paragraph(doc, title, bold=True, before=72),
               title_paragraph(doc, author, before=24),
               title_paragraph(doc, institution),
               title_paragraph(doc, "Working paper", before=24),
               title_paragraph(doc, date)]
    for element in entries:
        abstract._p.addprevious(element)
    refs = False
    in_abstract = False
    caption_title = False
    for p in doc.paragraphs:
        p.paragraph_format.widow_control = True
        for r in p.runs:
            mono = r.style.name == "Verbatim Char"
            font(r, 10 if mono else 12, "Courier New" if mono else FONT)
        if p.text == "Abstract":
            in_abstract = True
        elif p is body_title or p.text == title:
            in_abstract = False
        elif in_abstract and not p.text.startswith("Keywords:"):
            p.paragraph_format.first_line_indent = 0
        if p.text == "References":
            p.paragraph_format.page_break_before = True
            refs = True
            continue
        if refs:
            p.paragraph_format.left_indent = Inches(.5)
            p.paragraph_format.first_line_indent = Inches(-.5)
            p.paragraph_format.keep_together = False
        elif p._p.pPr is not None and p._p.pPr.pStyle is not None and p._p.pPr.pStyle.val == "SourceCode":
            p.paragraph_format.first_line_indent = 0
            p.paragraph_format.left_indent = p.paragraph_format.right_indent = Inches(.25)
            p.paragraph_format.line_spacing = 1
            p.paragraph_format.keep_together = True
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            for r in p.runs:
                font(r, 10, "Courier New")
        elif p.style.name in ("Block Text", "Block Quote"):
            p.paragraph_format.left_indent = Inches(.5)
            p.paragraph_format.right_indent = 0
            p.paragraph_format.first_line_indent = 0
        if p.text.startswith("Keywords:"):
            text = p.text
            p.clear()
            r = p.add_run("Keywords:")
            font(r)
            r.italic = True
            font(p.add_run(text[len("Keywords:"):]))
        if re.fullmatch(r"Table \d+", p.text):
            p.paragraph_format.first_line_indent = 0
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.bold = True
            caption_title = True
        elif caption_title and p.text.strip():
            p.paragraph_format.first_line_indent = 0
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.italic = True
            caption_title = False
        if re.fullmatch(r"E\d{3}.*", p.text):
            p.paragraph_format.first_line_indent = 0
            p.paragraph_format.keep_with_next = True
        if p._p.find(qn("m:oMathPara")) is not None:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = 0
    for table in doc.tables:
        table_format(table)
        following = table._tbl.getnext()
        if following is not None and following.tag == qn("w:p"):
            Paragraph(following, doc._body).paragraph_format.space_before = Pt(6)
    doc.core_properties.title = title
    doc.core_properties.author = author
    doc.core_properties.last_modified_by = author
    doc.core_properties.subject = "Support Rate working paper"
    doc.save(path)


def build(root, pandoc, source_commit):
    out = root / "papers/rendered"
    out.mkdir(parents=True, exist_ok=True)
    records = []
    for name in PAPERS:
        source = root / "papers" / (name + ".md")
        ast = json.loads(subprocess.check_output([pandoc, "-f", "markdown-smart+tex_math_dollars+pipe_tables+autolink_bare_uris", "-t", "json", str(source)]))
        blocks = ast["blocks"]
        abstract_index = next(i for i, b in enumerate(blocks) if b["t"] == "Header" and text_of(b["c"][2]) == "Abstract")
        title = text_of(blocks[0]["c"][2])
        author, institution = text_of(blocks[1]["c"]), text_of(blocks[2]["c"])
        date = text_of(blocks[3]["c"]).split("—", 1)[1].strip()
        ast["blocks"] = blocks[abstract_index:]
        for b in ast["blocks"]:
            if b["t"] == "Header":
                b["c"][0] = max(1, b["c"][0] - 1)
        target = out / (name + ".docx")
        subprocess.run([pandoc, "-f", "json", "-t", "docx", "--no-highlight", "-o", str(target)], input=json.dumps(ast).encode(), check=True)
        short = "SUPPORT RATE MEASUREMENT" if name.endswith("implementation") else "SUPPORT RATE GOVERNANCE"
        format_docx(target, title, author, institution, date, short)
        records.append({"name": name, "source": str(source.relative_to(root)), "source_sha256": digest(source), "docx": str(target.relative_to(root)), "docx_sha256": digest(target)})
        print(json.dumps({"built": str(target), "source_commit": source_commit}), flush=True)
    return {"schema": "support-rate-paper-build-v1", "source_commit": source_commit,
            "style": "APA journal-neutral working paper; Letter, 1-inch margins, Times New Roman 12, double-spaced body",
            "pandoc": subprocess.check_output([pandoc, "--version"], text=True).splitlines()[0],
            "papers": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--pandoc", default="pandoc")
    parser.add_argument("--source-commit", required=True)
    args = parser.parse_args()
    report = build(args.root.resolve(), args.pandoc, args.source_commit)
    (args.root / "papers/rendered/build-manifest.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
