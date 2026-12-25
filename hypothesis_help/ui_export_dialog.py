"""หน้าต่างเลือกรูปแบบและหัวข้อสำหรับส่งออกรายงาน"""

from __future__ import annotations

from typing import Optional

from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QGroupBox,
    QHBoxLayout,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from hypothesis_help.report import ALL_SECTIONS, SECTION_LABELS


class ExportDialog(QDialog):
    """หน้าต่างเลือกรูปแบบไฟล์ (Word / PowerPoint / PDF / รูปภาพ) และหัวข้อที่จะส่งออก"""

    def __init__(self, has_charts: bool = True, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("ส่งออกรายงาน")
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # กลุ่มเลือกรูปแบบ
        fmt_group = QGroupBox("เลือกรูปแบบไฟล์")
        fmt_layout = QVBoxLayout(fmt_group)
        self.fmt_buttons = QButtonGroup(self)

        self.rb_docx = QRadioButton("Microsoft Word (.docx)")
        self.rb_pptx = QRadioButton("Microsoft PowerPoint (.pptx)")
        self.rb_pdf = QRadioButton("PDF (.pdf)")
        self.rb_png_summary = QRadioButton("รูปภาพ PNG — หน้าสรุปผล (.png)")
        self.rb_png_charts = QRadioButton("รูปภาพ PNG — เฉพาะกราฟ (หลายไฟล์หากมีหลายกราฟ)")

        self.rb_docx.setChecked(True)
        if not has_charts:
            self.rb_png_charts.setEnabled(False)

        for idx, rb in enumerate(
            [self.rb_docx, self.rb_pptx, self.rb_pdf, self.rb_png_summary, self.rb_png_charts]
        ):
            self.fmt_buttons.addButton(rb, idx)
            fmt_layout.addWidget(rb)

        layout.addWidget(fmt_group)

        # กลุ่มเลือกหัวข้อ
        sec_group = QGroupBox("เลือกหัวข้อที่ต้องการส่งออก")
        sec_layout = QVBoxLayout(sec_group)
        self.section_checks: dict[str, QCheckBox] = {}
        for sec_key in ALL_SECTIONS:
            cb = QCheckBox(SECTION_LABELS[sec_key])
            cb.setChecked(True)
            self.section_checks[sec_key] = cb
            sec_layout.addWidget(cb)

        layout.addWidget(sec_group)

        # ปุ่มตกลง / ยกเลิก
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("ถัดไป...")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("ยกเลิก")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        btn_row.addWidget(buttons)
        layout.addLayout(btn_row)

    def selected_format(self) -> str:
        """คืนค่ารูปแบบที่เลือก: 'docx', 'pptx', 'pdf', 'png_summary', 'png_charts'"""
        if self.rb_pptx.isChecked():
            return "pptx"
        if self.rb_pdf.isChecked():
            return "pdf"
        if self.rb_png_summary.isChecked():
            return "png_summary"
        if self.rb_png_charts.isChecked():
            return "png_charts"
        return "docx"

    def selected_sections(self) -> list[str]:
        """คืนค่ารายการ key ของหัวข้อที่เลือก"""
        return [k for k, cb in self.section_checks.items() if cb.isChecked()]
