"""ส่งออกรายงานเป็นไฟล์รูปภาพ PNG (เลือกส่งออกเฉพาะกราฟหลายไฟล์ หรือหน้าสรุปผล)"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter, QTextDocument

from hypothesis_help.export.pdf_export import build_report_html
from hypothesis_help.report import SECTION_CHARTS, Report


def export_png(
    report: Report,
    output_path: str | Path,
    mode: str = "summary",
) -> list[Path]:
    """
    ส่งออกเป็นไฟล์ PNG
    - mode="summary": ส่งออกหน้าสรุปผลเป็น 1 ไฟล์ตาม output_path
    - mode="charts": ส่งออกกราฟแต่ละรูปเป็นไฟล์แยก (หากมีหลายกราฟจะเติม _1, _2, ...)
    คืนค่ารายการ Path ของไฟล์ที่สร้างได้
    """
    out = Path(output_path)
    created: list[Path] = []

    if mode == "charts":
        if not report.has_section(SECTION_CHARTS) or not report.figures:
            return created
        stem = out.stem
        suffix = out.suffix or ".png"
        parent = out.parent
        total = len(report.figures)
        for idx, (_title, fig) in enumerate(report.figures, start=1):
            target = out if total == 1 else parent / f"{stem}_{idx}{suffix}"
            fig.savefig(str(target), format="png", dpi=150, bbox_inches="tight")
            created.append(target)
        return created

    # mode == "summary"
    doc = QTextDocument()
    doc.setTextWidth(900)
    html_str = build_report_html(report, doc=doc, content_width=880, page_break_before_charts=False)
    doc.setHtml(html_str)
    size = doc.size().toSize()
    width = max(size.width(), 900)
    height = max(size.height(), 400)

    image = QImage(width, height, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.white)
    painter = QPainter(image)
    doc.drawContents(painter)
    painter.end()

    image.save(str(out), "PNG")
    created.append(out)
    return created
