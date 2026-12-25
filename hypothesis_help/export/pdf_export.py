"""ส่งออกรายงานเป็นไฟล์ PDF ด้วย Qt (QTextDocument + QPdfWriter) ขนาด A4"""

from __future__ import annotations

import html
from io import BytesIO
from pathlib import Path

from PySide6.QtCore import QByteArray, QMarginsF, QUrl
from PySide6.QtGui import QImage, QPageLayout, QPageSize, QPdfWriter, QTextDocument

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


def _esc_br(text: str) -> str:
    return html.escape(text).replace("\r\n", "\n").replace("\n", "<br>")


def build_report_html(
    report: Report,
    doc: QTextDocument | None = None,
    content_width: int = 660,
    page_break_before_charts: bool = False,
) -> str:
    """สร้าง HTML สำหรับแสดงรายงานใน QTextDocument (ใช้ร่วมกันทั้ง PDF และ PNG สรุปผล)"""
    parts: list[str] = [
        "<html><head><meta charset='utf-8'><style>",
        "body { font-family: 'Leelawadee UI', 'Tahoma', sans-serif; font-size: 10pt; color: #1F2937; }",
        "h1 { color: #1D4ED8; font-size: 16pt; margin-bottom: 6px; }",
        "h2 { color: #111827; font-size: 12pt; margin-top: 12px; margin-bottom: 4px; }",
        "p { margin: 3px 0; }",
        ".warn { background-color: #FEF3C7; padding: 6px; border: 1px solid #F59E0B; }",
        ".norm { background-color: #EFF6FF; padding: 6px; border: 1px solid #93C5FD; }",
        ".explain { background-color: #F0FDF4; padding: 6px; border: 1px solid #86EFAC; }",
        "table { border-collapse: collapse; width: 100%; margin-top: 4px; margin-bottom: 8px; font-size: 8.5pt; }",
        "th, td { border: 1px solid #D1D5DB; padding: 4px 6px; text-align: left; }",
        "th { background-color: #F3F4F6; font-weight: bold; }",
        ".credit { margin-top: 16px; color: #6B7280; font-size: 8.5pt; text-align: center; }",
        "</style></head><body>",
    ]

    if report.has_section(SECTION_TITLE):
        parts.append(f"<h1>{html.escape(report.test_name)}</h1>")

    if report.has_section(SECTION_HYPOTHESIS):
        if report.h0 and report.h0 != "-":
            parts.append(f"<p><b>H0:</b> {_esc_br(report.h0)}</p>")
        if report.h1 and report.h1 != "-":
            parts.append(f"<p><b>H1:</b> {_esc_br(report.h1)}</p>")

    if report.has_section(SECTION_STATS):
        if not report.is_summary_only:
            parts.append(
                f"<p><b>ค่าสถิติ:</b> {html.escape(report.statistic_str)} &nbsp;|&nbsp; "
                f"<b>df:</b> {html.escape(report.df_str)} &nbsp;|&nbsp; "
                f"<b>p-value:</b> {html.escape(report.p_value_str)} &nbsp;|&nbsp; "
                f"<b>α =</b> {html.escape(report.alpha_str)}</p>"
            )
        if report.decision_text:
            color = "#B91C1C" if report.reject_h0 else "#047857"
            parts.append(
                f"<p style='color:{color}; font-weight:bold;'>{_esc_br(report.decision_text)}</p>"
            )
        if report.effect_size_text:
            parts.append(f"<p>{_esc_br(report.effect_size_text)}</p>")
        for note in report.extra_notes:
            parts.append(f"<p>{_esc_br(note)}</p>")

    if report.has_section(SECTION_WARNINGS) and report.warnings:
        parts.append("<div class='warn'><b>คำเตือน:</b>")
        for w in report.warnings:
            parts.append(f"<p>• {_esc_br(w)}</p>")
        parts.append("</div>")

    if report.has_section(SECTION_NORMALITY) and report.normality_lines:
        parts.append("<div class='norm'><b>การตรวจสอบ Normality อัตโนมัติ (Anderson-Darling)</b>")
        for line in report.normality_lines:
            parts.append(f"<p>{_esc_br(line)}</p>")
        parts.append("</div>")

    if report.has_section(SECTION_EXPLAIN) and report.explanations:
        parts.append("<div class='explain'><h2>คำอธิบายผล</h2>")
        for sec_title, sec_body in report.explanations:
            parts.append(f"<p><b>{_esc_br(sec_title)}</b></p>")
            parts.append(f"<p style='margin-left:10px;'>{_esc_br(sec_body)}</p>")
        parts.append("</div>")

    if report.has_section(SECTION_TABLES) and report.tables:
        for tbl in report.tables:
            parts.append(f"<h2>{html.escape(tbl.title)}</h2>")
            parts.append("<table><tr>")
            for h in tbl.headers:
                parts.append(f"<th>{_esc_br(h)}</th>")
            parts.append("</tr>")
            for row in tbl.rows:
                parts.append("<tr>")
                for cell in row:
                    parts.append(f"<td>{_esc_br(cell)}</td>")
                parts.append("</tr>")
            parts.append("</table>")

    if report.has_section(SECTION_CHARTS) and report.figures:
        for idx, (fig_title, fig) in enumerate(report.figures):
            h2_style = " style='page-break-before: always;'" if page_break_before_charts else ""
            parts.append(f"<h2{h2_style}>{_esc_br(fig_title)}</h2>")
            buf = BytesIO()
            fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
            img = QImage.fromData(QByteArray(buf.getvalue()), "PNG")
            res_name = f"chart_{idx}.png"
            if doc is not None:
                doc.addResource(QTextDocument.ResourceType.ImageResource, QUrl(res_name), img)
            img_w = max(content_width, 100)
            if img.width() > 0 and img.height() > 0:
                img_h = int(round(img.height() * img_w / img.width()))
                parts.append(f"<p><img src='{res_name}' width='{img_w}' height='{img_h}'/></p>")
            else:
                parts.append(f"<p><img src='{res_name}' width='{img_w}'/></p>")

    parts.append(f"<p class='credit'>{html.escape(CREDIT_TEXT)}</p>")
    parts.append("</body></html>")
    return "".join(parts)


def export_pdf(report: Report, output_path: str | Path) -> Path:
    """ส่งออก Report เป็นไฟล์ .pdf ขนาด A4"""
    out = Path(output_path)
    writer = QPdfWriter(str(out))
    writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    writer.setPageMargins(QMarginsF(15, 15, 15, 15), QPageLayout.Unit.Millimeter)
    writer.setResolution(96)

    doc = QTextDocument()
    page_size = writer.pageLayout().paintRectPixels(96).size()
    doc.setPageSize(page_size)
    html_str = build_report_html(
        report,
        doc=doc,
        content_width=max(int(page_size.width()) - 16, 400),
        page_break_before_charts=True,
    )
    doc.setHtml(html_str)
    doc.print_(writer)
    return out
