"""หน้าจอ PySide6 สำหรับแบบสอบถามเลือกการทดสอบทางสถิติ"""

from __future__ import annotations

import sys
from typing import Any, Optional

import pandas as pd
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from hypothesis_help import CREDIT_TEXT
from hypothesis_help.examples import EXAMPLES
from hypothesis_help.rules import Option, Question, Questionnaire, TestResult
from hypothesis_help.runner import PHASE3_MESSAGE, get_test_spec, run_test
from hypothesis_help.ui_data import DataEntryPage
from hypothesis_help.ui_examples import ExamplesPage
from hypothesis_help.ui_result import StatResultPage


class MainWindow(QMainWindow):
    """หน้าต่างหลักของโปรแกรม Hypothesis Help"""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Hypothesis Help - ช่วยเลือกและรันการทดสอบทางสถิติ")
        self.resize(920, 680)

        self.questionnaire = Questionnaire()
        self._last_df: Optional[pd.DataFrame] = None
        self._last_config: Optional[dict[str, Any]] = None

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # หน้า 0: แบบสอบถาม
        self.questionnaire_page = QWidget()
        root_layout = QVBoxLayout(self.questionnaire_page)
        root_layout.setContentsMargins(24, 20, 24, 20)
        root_layout.setSpacing(14)

        # แถบเส้นทางคำตอบ (Breadcrumb)
        self.breadcrumb_label = QLabel()
        self.breadcrumb_label.setWordWrap(True)
        self.breadcrumb_label.setStyleSheet(
            "color: #374151; background-color: #F3F4F6; padding: 8px 12px; border-radius: 6px;"
        )
        root_layout.addWidget(self.breadcrumb_label)

        # พื้นที่เนื้อหาหลัก (คำถาม หรือ ผลลัพธ์)
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(4, 4, 4, 4)
        self.content_layout.setSpacing(12)
        self.scroll_area.setWidget(self.content_widget)
        root_layout.addWidget(self.scroll_area, stretch=1)

        # แถบปุ่มควบคุมด้านล่าง
        nav_layout = QHBoxLayout()
        self.back_btn = QPushButton("ย้อนกลับ")
        self.back_btn.setMinimumHeight(38)
        self.back_btn.clicked.connect(self._on_back)

        self.examples_btn = QPushButton("คลังตัวอย่าง")
        self.examples_btn.setMinimumHeight(38)
        self.examples_btn.clicked.connect(lambda: self.stack.setCurrentIndex(3))

        self.reset_btn = QPushButton("เริ่มใหม่")
        self.reset_btn.setMinimumHeight(38)
        self.reset_btn.clicked.connect(self._on_reset)

        nav_layout.addWidget(self.back_btn)
        nav_layout.addWidget(self.examples_btn)
        nav_layout.addStretch(1)
        nav_layout.addWidget(self.reset_btn)
        root_layout.addLayout(nav_layout)

        # หน้า 1: กรอก/นำเข้าข้อมูล
        self.data_page = DataEntryPage()
        self.data_page.setContentsMargins(20, 16, 20, 16)
        self.data_page.back_requested.connect(lambda: self.stack.setCurrentIndex(0))
        self.data_page.run_requested.connect(self._on_run_test)

        # หน้า 2: แสดงผลลัพธ์
        self.result_page = StatResultPage()
        self.result_page.setContentsMargins(20, 16, 20, 16)
        self.result_page.edit_data_requested.connect(lambda: self.stack.setCurrentIndex(1))
        self.result_page.run_recommended_requested.connect(self._on_run_recommended)

        # หน้า 3: คลังตัวอย่าง
        self.examples_page = ExamplesPage()
        self.examples_page.setContentsMargins(20, 16, 20, 16)
        self.examples_page.back_requested.connect(lambda: self.stack.setCurrentIndex(0))
        self.examples_page.run_example_requested.connect(self._on_run_example)

        self.stack.addWidget(self.questionnaire_page)
        self.stack.addWidget(self.data_page)
        self.stack.addWidget(self.result_page)
        self.stack.addWidget(self.examples_page)

        # แถบเครดิตด้านล่างของหน้าต่างหลัก (มองเห็นทุกหน้า)
        status_bar = self.statusBar()
        status_bar.setSizeGripEnabled(False)
        status_bar.setStyleSheet(
            "QStatusBar { border-top: 1px solid #E5E7EB; background-color: #F9FAFB; }"
            "QStatusBar::item { border: none; }"
        )
        self.credit_label = QLabel(CREDIT_TEXT)
        self.credit_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.credit_label.setStyleSheet("color: #6B7280; font-size: 11px; padding: 2px 8px;")
        status_bar.addWidget(self.credit_label, 1)

        self._render()

    def _clear_content(self) -> None:
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _render(self) -> None:
        self._clear_content()

        crumbs = self.questionnaire.breadcrumb()
        if crumbs:
            self.breadcrumb_label.setText("เส้นทางที่เลือก: " + "  >  ".join(crumbs))
        else:
            self.breadcrumb_label.setText("เส้นทางที่เลือก: (เริ่มต้น)")

        self.back_btn.setEnabled(bool(crumbs))

        question: Optional[Question] = self.questionnaire.current_question()
        if question is not None:
            self._render_question(question)
        else:
            result = self.questionnaire.current_result()
            if result is not None:
                self._render_result(result)

    def _render_question(self, question: Question) -> None:
        title_lbl = QLabel(question.title)
        title_lbl.setWordWrap(True)
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_lbl.setFont(title_font)
        self.content_layout.addWidget(title_lbl)

        if question.subtitle:
            sub_lbl = QLabel(question.subtitle)
            sub_lbl.setWordWrap(True)
            sub_lbl.setStyleSheet("color: #4B5563;")
            self.content_layout.addWidget(sub_lbl)

        for opt in question.options:
            btn = self._create_option_button(opt)
            self.content_layout.addWidget(btn)

        self.content_layout.addStretch(1)

    def _create_option_button(self, opt: Option) -> QPushButton:
        parts = [opt.label]
        if opt.description:
            parts.append(opt.description)
        if opt.example:
            parts.append(opt.example)
        text = "\n".join(parts)

        btn = QPushButton(text)
        btn.setStyleSheet(
            """
            QPushButton {
                text-align: left;
                padding: 12px 16px;
                border: 1px solid #D1D5DB;
                border-radius: 8px;
                background-color: #FFFFFF;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #EFF6FF;
                border-color: #3B82F6;
            }
            """
        )
        btn.clicked.connect(lambda _checked=False, k=opt.key: self._on_select(k))
        return btn

    def _render_result(self, result: TestResult) -> None:
        card = QFrame()
        card.setObjectName("resultCard")
        card.setStyleSheet(
            "QFrame#resultCard { background-color: #F9FAFB; border: 1px solid #E5E7EB; border-radius: 10px; padding: 16px; }"
        )
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(10)

        header = QLabel("ผลการแนะนำการทดสอบ" if result.supported else "แจ้งเตือน")
        header.setStyleSheet("color: #6B7280; font-size: 12px;")
        card_layout.addWidget(header)

        name_lbl = QLabel(result.test_name)
        name_lbl.setWordWrap(True)
        name_font = QFont()
        name_font.setPointSize(16)
        name_font.setBold(True)
        name_lbl.setFont(name_font)
        if not result.supported:
            name_lbl.setStyleSheet("color: #B91C1C;")
        else:
            name_lbl.setStyleSheet("color: #1D4ED8;")
        card_layout.addWidget(name_lbl)

        reason_lbl = QLabel(f"เหตุผล: {result.reason}")
        reason_lbl.setWordWrap(True)
        card_layout.addWidget(reason_lbl)

        if result.alternatives:
            alt_lbl = QLabel(f"ทางเลือกสำรอง: {result.alternatives}")
            alt_lbl.setWordWrap(True)
            card_layout.addWidget(alt_lbl)

        if result.effect_size:
            eff_lbl = QLabel(f"Effect Size: {result.effect_size}")
            eff_lbl.setWordWrap(True)
            card_layout.addWidget(eff_lbl)

        if result.supported:
            spec = get_test_spec(result.test_name)
            if spec.supported_in_phase2:
                enter_btn = QPushButton("ใส่ข้อมูลและรันการทดสอบ")
                enter_btn.setMinimumHeight(40)
                enter_btn.setStyleSheet(
                    "background-color: #2563EB; color: white; font-weight: bold; border-radius: 6px; padding: 8px 16px;"
                )
                enter_btn.clicked.connect(
                    lambda _checked=False, name=result.test_name: self._open_data_page(name)
                )
                card_layout.addWidget(enter_btn)
            else:
                phase3_lbl = QLabel(PHASE3_MESSAGE)
                phase3_lbl.setStyleSheet("color: #B45309; font-weight: bold;")
                card_layout.addWidget(phase3_lbl)

        self.content_layout.addWidget(card)
        self.content_layout.addStretch(1)

    def _open_data_page(self, test_name: str) -> None:
        self.data_page.set_test(test_name)
        self.stack.setCurrentIndex(1)

    def _on_run_test(self, test_name: str, df: pd.DataFrame, config: dict[str, Any]) -> None:
        try:
            res = run_test(test_name, df, config)
            self._last_df = df
            self._last_config = config
            self.result_page.display_result(res, df=df, config=config)
            self.stack.setCurrentIndex(2)
        except Exception as exc:
            QMessageBox.warning(self, "ไม่สามารถรันการทดสอบได้", f"เกิดข้อผิดพลาด:\n{exc}")

    def _on_run_recommended(self, recommended_test: str) -> None:
        if self._last_df is None or self._last_config is None:
            return
        self._on_run_test(recommended_test, self._last_df, self._last_config)

    def _on_run_example(self, test_name: str) -> None:
        ex = EXAMPLES[test_name]
        self.data_page.set_test(test_name)
        self.data_page.load_dataframe(ex.dataframe())
        self.data_page.apply_config(ex.config)
        self._on_run_test(test_name, self.data_page.to_dataframe(), self.data_page._build_config())

    def _on_select(self, option_key: str) -> None:
        self.questionnaire.select(option_key)
        self._render()

    def _on_back(self) -> None:
        if self.questionnaire.back():
            self._render()

    def _on_reset(self) -> None:
        self.questionnaire.reset()
        self._render()


def main() -> int:
    """เปิดหน้าต่างโปรแกรม"""
    app = QApplication.instance() or QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()
