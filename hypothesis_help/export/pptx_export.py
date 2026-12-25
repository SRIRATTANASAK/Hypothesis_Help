"""ส่งออกรายงานเป็นไฟล์ Microsoft PowerPoint (.pptx) โดยแบ่งสไลด์อัตโนมัติไม่ให้ล้นขอบ"""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt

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
    ReportTable,
)

THAI_FONT = "Leelawadee UI"
PPTX_AUTHOR = "Sakorn Srirattanasak"
TITLE_FONT_PT = 24
BODY_FONT_PT = 20
TABLE_FONT_PT = 16

# ค่าประมาณสำหรับการแบ่งสไลด์ไม่ให้ล้นขอบ (คิดรวมการตัดบรรทัดของข้อความยาว)
BODY_BOX_TOP_IN = 1.25
BODY_BOX_HEIGHT_IN = 5.85
BODY_CHARS_PER_LINE = 54
BODY_LINE_HEIGHT_PT = 30.0
BODY_PARA_GAP_PT = 8.0
MAX_BODY_HEIGHT_PT = 390.0  # น้อยกว่า 5.85 * 72 = 421.2 pt เพื่อเว้นขอบปลอดภัย

# พื้นที่เครดิตท้ายสไลด์แรก (แยกออกจากกล่องเนื้อหาไม่ให้ซ้อนทับ)
CREDIT_BOX_TOP_IN = 6.55
CREDIT_BOX_HEIGHT_IN = 0.80
FIRST_SLIDE_BODY_BOX_HEIGHT_IN = 5.15
FIRST_SLIDE_MAX_BODY_HEIGHT_PT = 335.0

MAX_TABLE_ROWS_PER_SLIDE = 7
MAX_TABLE_HEIGHT_IN = 5.65


@dataclass(frozen=True)
class _TextItem:
    text: str
    is_bold: bool = False
    keep_with_next: bool = False


def _set_run_font(
    run,
    size_pt: int,
    bold: bool = False,
    color: RGBColor | None = None,
    font_name: str = THAI_FONT,
) -> None:
    """ตั้งค่าฟอนต์ไทย (ทั้ง a:latin และ complex script a:cs) และขนาดตัวอักษรให้ run"""
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color

    rPr = run._r.get_or_add_rPr()
    cs = rPr.find(qn("a:cs"))
    if cs is None:
        cs = parse_xml(f'<a:cs {nsdecls("a")}/>')
        ea = rPr.find(qn("a:ea"))
        latin = rPr.find(qn("a:latin"))
        if ea is not None:
            ea.addnext(cs)
        elif latin is not None:
            latin.addnext(cs)
        else:
            rPr.append(cs)
    cs.set("typeface", font_name)


def _add_blank_slide(prs: Presentation):
    blank_layout = prs.slide_layouts[6]
    return prs.slides.add_slide(blank_layout)


def _add_slide_title(slide, title: str, color: RGBColor = RGBColor(0x1D, 0x4E, 0xD8)) -> None:
    box = slide.shapes.add_textbox(Inches(0.6), Inches(0.3), Inches(12.1), Inches(0.85))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    _set_run_font(run, size_pt=TITLE_FONT_PT, bold=True, color=color)


def _estimate_visual_lines(text: str, chars_per_line: int = BODY_CHARS_PER_LINE) -> int:
    """ประมาณจำนวนบรรทัดจริงหลังตัดคำของข้อความ (รวมบรรทัดที่คั่นด้วย \\n)"""
    total = 0
    for raw_line in text.splitlines() or [""]:
        length = max(len(raw_line), 1)
        total += max(1, (length + chars_per_line - 1) // chars_per_line)
    return total


def _estimate_item_height_pt(item: _TextItem) -> float:
    chars_per_line = BODY_CHARS_PER_LINE - 4 if item.is_bold else BODY_CHARS_PER_LINE
    lines = _estimate_visual_lines(item.text, chars_per_line=max(chars_per_line, 20))
    return lines * BODY_LINE_HEIGHT_PT + BODY_PARA_GAP_PT


def _add_bullet_lines(
    slide,
    items: list[_TextItem],
    top_in: float = BODY_BOX_TOP_IN,
    height_in: float = BODY_BOX_HEIGHT_IN,
) -> None:
    box = slide.shapes.add_textbox(
        Inches(0.6), Inches(top_in), Inches(12.1), Inches(height_in)
    )
    tf = box.text_frame
    tf.word_wrap = True
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(6)
        run = p.add_run()
        run.text = item.text
        _set_run_font(
            run,
            size_pt=BODY_FONT_PT,
            bold=item.is_bold,
            color=RGBColor(0x1F, 0x29, 0x37),
        )


def _add_slide_credit(slide) -> None:
    box = slide.shapes.add_textbox(
        Inches(0.6), Inches(CREDIT_BOX_TOP_IN), Inches(12.1), Inches(CREDIT_BOX_HEIGHT_IN)
    )
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = CREDIT_TEXT
    _set_run_font(
        run,
        size_pt=BODY_FONT_PT,
        bold=False,
        color=RGBColor(0x6B, 0x72, 0x80),
    )


def _chunk_text_items(
    items: list[_TextItem],
    max_height_pt: float = MAX_BODY_HEIGHT_PT,
) -> list[list[_TextItem]]:
    """แบ่งรายการข้อความลงสไลด์โดยคำนึงถึงการตัดบรรทัด และไม่ปล่อยหัวข้อย่อยค้างท้ายสไลด์"""
    # จัดกลุ่มรายการที่เชื่อมกันด้วย keep_with_next เป็นหน่วยย่อย (หัวข้อย่อย + เนื้อหาบรรทัดแรก)
    units: list[list[_TextItem]] = []
    i = 0
    n = len(items)
    while i < n:
        unit = [items[i]]
        while unit[-1].keep_with_next and i + 1 < n:
            i += 1
            unit.append(items[i])
        units.append(unit)
        i += 1

    chunks: list[list[_TextItem]] = []
    current: list[_TextItem] = []
    current_h = 0.0

    for unit in units:
        unit_h = sum(_estimate_item_height_pt(it) for it in unit)
        if current and current_h + unit_h > max_height_pt:
            chunks.append(current)
            current = []
            current_h = 0.0
        current.extend(unit)
        current_h += unit_h

    if current:
        chunks.append(current)
    return chunks


def _estimate_table_row_height_in(
    row_vals: list[str],
    n_cols: int,
    is_header: bool = False,
) -> float:
    col_width_in = 12.1 / max(n_cols, 1)
    chars_per_col = max(6, int((col_width_in * 72.0) / (11.5 if is_header else 10.5)))
    max_lines = max(
        (_estimate_visual_lines(str(v), chars_per_line=chars_per_col) for v in row_vals),
        default=1,
    )
    return max_lines * 0.34 + (0.20 if is_header else 0.16)


def _chunk_table_rows(
    headers: list[str],
    rows: list[list[str]],
) -> list[list[list[str]]]:
    n_cols = max(len(headers), 1)
    header_h = _estimate_table_row_height_in(headers, n_cols, is_header=True)
    chunks: list[list[list[str]]] = []
    current: list[list[str]] = []
    current_h = header_h

    for row in rows:
        row_h = _estimate_table_row_height_in(row, n_cols, is_header=False)
        if current and (
            len(current) >= MAX_TABLE_ROWS_PER_SLIDE
            or current_h + row_h > MAX_TABLE_HEIGHT_IN
        ):
            chunks.append(current)
            current = []
            current_h = header_h
        current.append(row)
        current_h += row_h

    if current:
        chunks.append(current)
    return chunks


def _style_table_cell(cell, text: str, bold: bool = False) -> None:
    cell.text = str(text)
    for p in cell.text_frame.paragraphs:
        for run in p.runs:
            _set_run_font(
                run,
                size_pt=TABLE_FONT_PT,
                bold=bold,
                color=RGBColor(0x1F, 0x29, 0x37),
            )


def _add_table_slides(prs: Presentation, tbl: ReportTable) -> None:
    if not tbl.rows:
        return
    row_chunks = _chunk_table_rows(tbl.headers, tbl.rows)
    num_chunks = len(row_chunks)
    n_cols = len(tbl.headers)

    for chunk_idx, sub_rows in enumerate(row_chunks):
        slide = _add_blank_slide(prs)
        suffix = f" ({chunk_idx + 1}/{num_chunks})" if num_chunks > 1 else ""
        _add_slide_title(slide, f"{tbl.title}{suffix}")

        n_rows = 1 + len(sub_rows)
        header_h = _estimate_table_row_height_in(tbl.headers, n_cols, is_header=True)
        row_heights = [
            _estimate_table_row_height_in(r, n_cols, is_header=False) for r in sub_rows
        ]
        total_h = min(MAX_TABLE_HEIGHT_IN, header_h + sum(row_heights))
        table_shape = slide.shapes.add_table(
            n_rows, n_cols, Inches(0.6), Inches(1.25), Inches(12.1), Inches(total_h)
        )
        ppt_table = table_shape.table

        scale = (total_h / (header_h + sum(row_heights))) if (header_h + sum(row_heights)) > total_h else 1.0
        ppt_table.rows[0].height = Inches(header_h * scale)
        for c, h in enumerate(tbl.headers):
            _style_table_cell(ppt_table.cell(0, c), h, bold=True)

        for r_idx, (row_vals, rh) in enumerate(zip(sub_rows, row_heights), start=1):
            ppt_table.rows[r_idx].height = Inches(rh * scale)
            for c, val in enumerate(row_vals):
                _style_table_cell(ppt_table.cell(r_idx, c), val, bold=False)


def export_pptx(report: Report, output_path: str | Path) -> Path:
    """ส่งออก Report เป็นไฟล์ .pptx"""
    out = Path(output_path)
    prs = Presentation()
    prs.core_properties.author = PPTX_AUTHOR
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # สไลด์ 1: โจทย์ / สมมติฐาน / ค่าสถิติและข้อสรุป
    summary_lines: list[_TextItem] = []
    if report.has_section(SECTION_HYPOTHESIS):
        if report.h0 and report.h0 != "-":
            summary_lines.append(_TextItem(f"H0: {report.h0}", is_bold=False))
        if report.h1 and report.h1 != "-":
            summary_lines.append(_TextItem(f"H1: {report.h1}", is_bold=False))

    if report.has_section(SECTION_STATS):
        if not report.is_summary_only:
            summary_lines.append(
                _TextItem(
                    f"ค่าสถิติ: {report.statistic_str}  |  df: {report.df_str}  |  p-value: {report.p_value_str}  |  α = {report.alpha_str}",
                    is_bold=True,
                )
            )
        if report.decision_text:
            summary_lines.append(_TextItem(report.decision_text, is_bold=True))
        if report.effect_size_text:
            summary_lines.append(_TextItem(report.effect_size_text, is_bold=False))
        for note in report.extra_notes:
            summary_lines.append(_TextItem(note, is_bold=False))

    first_slide = _add_blank_slide(prs)
    header = report.test_name if report.has_section(SECTION_TITLE) else "สรุปผลการทดสอบทางสถิติ"
    _add_slide_title(first_slide, header)
    if summary_lines:
        chunks = _chunk_text_items(summary_lines, max_height_pt=FIRST_SLIDE_MAX_BODY_HEIGHT_PT)
        _add_bullet_lines(first_slide, chunks[0], height_in=FIRST_SLIDE_BODY_BOX_HEIGHT_IN)
        for extra_chunk in chunks[1:]:
            cont_slide = _add_blank_slide(prs)
            _add_slide_title(cont_slide, f"{header} (ต่อ)")
            _add_bullet_lines(cont_slide, extra_chunk)
    _add_slide_credit(first_slide)

    # สไลด์คำเตือน & Normality
    extra_lines: list[_TextItem] = []
    if report.has_section(SECTION_WARNINGS) and report.warnings:
        extra_lines.append(_TextItem("คำเตือน:", is_bold=True, keep_with_next=True))
        for w in report.warnings:
            extra_lines.append(_TextItem(f"• {w}", is_bold=False))
    if report.has_section(SECTION_NORMALITY) and report.normality_lines:
        extra_lines.append(
            _TextItem("การตรวจสอบ Normality อัตโนมัติ:", is_bold=True, keep_with_next=True)
        )
        for line in report.normality_lines:
            extra_lines.append(_TextItem(line, is_bold=False))
    if extra_lines:
        chunks = _chunk_text_items(extra_lines)
        for idx, chunk in enumerate(chunks):
            slide = _add_blank_slide(prs)
            suffix = f" ({idx + 1}/{len(chunks)})" if len(chunks) > 1 else ""
            _add_slide_title(slide, f"คำเตือนและผล Normality{suffix}")
            _add_bullet_lines(slide, chunk)

    # สไลด์คำอธิบายผล 6 หัวข้อ
    if report.has_section(SECTION_EXPLAIN) and report.explanations:
        exp_lines: list[_TextItem] = []
        for sec_title, sec_body in report.explanations:
            body_lines = [ln for ln in sec_body.splitlines() if ln.strip()] or [sec_body]
            exp_lines.append(_TextItem(sec_title, is_bold=True, keep_with_next=True))
            for bline in body_lines:
                exp_lines.append(_TextItem(f"  {bline}", is_bold=False))
        chunks = _chunk_text_items(exp_lines)
        for idx, chunk in enumerate(chunks):
            slide = _add_blank_slide(prs)
            suffix = f" ({idx + 1}/{len(chunks)})" if len(chunks) > 1 else ""
            _add_slide_title(slide, f"คำอธิบายผล{suffix}", color=RGBColor(0x16, 0x65, 0x34))
            _add_bullet_lines(slide, chunk)

    # สไลด์ตาราง
    if report.has_section(SECTION_TABLES) and report.tables:
        for tbl in report.tables:
            _add_table_slides(prs, tbl)

    # สไลด์กราฟ
    if report.has_section(SECTION_CHARTS) and report.figures:
        max_w = 12.3
        max_h = 6.0
        top_start = 1.15
        for fig_title, fig in report.figures:
            slide = _add_blank_slide(prs)
            _add_slide_title(slide, fig_title)
            buf = BytesIO()
            fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
            buf.seek(0)
            w_in, h_in = fig.get_size_inches()
            aspect = (w_in / h_in) if h_in > 0 else (16.0 / 9.0)
            if max_w / max_h > aspect:
                pic_h = max_h
                pic_w = max_h * aspect
            else:
                pic_w = max_w
                pic_h = max_w / aspect
            left = (13.333 - pic_w) / 2.0
            top = top_start + (max_h - pic_h) / 2.0
            slide.shapes.add_picture(
                buf, Inches(left), Inches(top), width=Inches(pic_w), height=Inches(pic_h)
            )

    prs.save(str(out))
    return out
