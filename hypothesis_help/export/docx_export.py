"""ส่งออกรายงานเป็นไฟล์ Microsoft Word (.docx) พร้อมฟอนต์ภาษาไทยและ complex script (w:cs)"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from hypothesis_help import CREDIT_TEXT
from hypothesis_help.report import (
    SECTION_CHARTS,
    SECTION_EXPLAIN,
    SECTION_HYPOTHESIS,
    SECTION_NORMALITY,
    SECTION_STATS,
    SECTION_TABLES,
    SECTION_TITLE,
    SECTION_WARNINGS,
    Report,
)

THAI_FONT = "Leelawadee UI"
DOC_AUTHOR = "Sakorn Srirattanasak"


def _apply_thai_font_to_rpr(rpr, font_name: str = THAI_FONT) -> None:
    rFonts = rpr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rpr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:cs"), font_name)
    rFonts.set(qn("w:eastAsia"), font_name)


def _set_run_font(run, font_name: str = THAI_FONT, size_pt: int | None = None, bold: bool = False, color: RGBColor | None = None) -> None:
    run.font.name = font_name
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    _apply_thai_font_to_rpr(rpr, font_name)


def _configure_document_styles(doc: Document) -> None:
    for style_name in ("Normal", "Heading 1", "Heading 2", "Heading 3"):
        if style_name in doc.styles:
            style = doc.styles[style_name]
            style.font.name = THAI_FONT
            rpr = style._element.get_or_add_rPr()
            _apply_thai_font_to_rpr(rpr, THAI_FONT)


def _add_heading_text(doc: Document, text: str, level: int = 1, color: RGBColor | None = None) -> None:
    p = doc.add_heading(level=level)
    run = p.add_run(text)
    size = 16 if level == 1 else (13 if level == 2 else 11)
    _set_run_font(run, size_pt=size, bold=True, color=color)


def _add_paragraph_text(
    doc: Document,
    text: str,
    size_pt: int = 11,
    bold: bool = False,
    color: RGBColor | None = None,
) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text)
    _set_run_font(run, size_pt=size_pt, bold=bold, color=color)


def _add_footer_credit(doc: Document) -> None:
    for section in doc.sections:
        footer = section.footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(CREDIT_TEXT)
        _set_run_font(run, size_pt=9, color=RGBColor(0x6B, 0x72, 0x80))


def export_docx(report: Report, output_path: str | Path) -> Path:
    """ส่งออก Report เป็นไฟล์ .docx"""
    out = Path(output_path)
    doc = Document()
    doc.core_properties.author = DOC_AUTHOR
    _configure_document_styles(doc)
    _add_footer_credit(doc)

    if report.has_section(SECTION_TITLE):
        _add_heading_text(doc, report.test_name, level=1, color=RGBColor(0x1D, 0x4E, 0xD8))

    if report.has_section(SECTION_HYPOTHESIS):
        has_h = (report.h0 and report.h0 != "-") or (report.h1 and report.h1 != "-")
        if has_h:
            _add_heading_text(doc, "สมมติฐาน (Hypotheses)", level=2)
            if report.h0 and report.h0 != "-":
                _add_paragraph_text(doc, f"H0: {report.h0}")
            if report.h1 and report.h1 != "-":
                _add_paragraph_text(doc, f"H1: {report.h1}")

    if report.has_section(SECTION_STATS):
        if not report.is_summary_only:
            _add_heading_text(doc, "ค่าสถิติและผลตัดสิน", level=2)
            _add_paragraph_text(
                doc,
                f"ค่าสถิติ: {report.statistic_str}   |   df: {report.df_str}   |   p-value: {report.p_value_str}   |   α = {report.alpha_str}",
                bold=True,
            )
        if report.decision_text:
            dec_color = RGBColor(0xB9, 0x1C, 0x1C) if report.reject_h0 else RGBColor(0x04, 0x78, 0x57)
            _add_paragraph_text(doc, report.decision_text, bold=True, color=dec_color)
        if report.effect_size_text:
            _add_paragraph_text(doc, report.effect_size_text)
        for note in report.extra_notes:
            _add_paragraph_text(doc, note)

    if report.has_section(SECTION_WARNINGS) and report.warnings:
        _add_heading_text(doc, "คำเตือน", level=2, color=RGBColor(0x92, 0x40, 0x0E))
        for w in report.warnings:
            _add_paragraph_text(doc, f"• {w}", color=RGBColor(0x78, 0x35, 0x0F))

    if report.has_section(SECTION_NORMALITY) and report.normality_lines:
        _add_heading_text(doc, "การตรวจสอบ Normality อัตโนมัติ (Anderson-Darling)", level=2, color=RGBColor(0x1E, 0x40, 0xAF))
        for line in report.normality_lines:
            _add_paragraph_text(doc, line)

    if report.has_section(SECTION_EXPLAIN) and report.explanations:
        _add_heading_text(doc, "คำอธิบายผล", level=2, color=RGBColor(0x16, 0x65, 0x34))
        for sec_title, sec_body in report.explanations:
            _add_paragraph_text(doc, sec_title, bold=True, color=RGBColor(0x14, 0x53, 0x2D))
            _add_paragraph_text(doc, sec_body)

    if report.has_section(SECTION_TABLES) and report.tables:
        for tbl in report.tables:
            _add_heading_text(doc, tbl.title, level=2)
            word_table = doc.add_table(rows=1 + len(tbl.rows), cols=len(tbl.headers))
            word_table.style = "Table Grid"
            for c, h in enumerate(tbl.headers):
                cell = word_table.rows[0].cells[c]
                cell.text = ""
                run = cell.paragraphs[0].add_run(h)
                _set_run_font(run, size_pt=10, bold=True)
            for r_idx, row_vals in enumerate(tbl.rows, start=1):
                for c, val in enumerate(row_vals):
                    cell = word_table.rows[r_idx].cells[c]
                    cell.text = ""
                    run = cell.paragraphs[0].add_run(val)
                    _set_run_font(run, size_pt=10)
            doc.add_paragraph()

    if report.has_section(SECTION_CHARTS) and report.figures:
        for fig_title, fig in report.figures:
            _add_heading_text(doc, fig_title, level=2)
            buf = BytesIO()
            fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
            buf.seek(0)
            doc.add_picture(buf, width=Inches(6.2))

    doc.save(str(out))
    return out
