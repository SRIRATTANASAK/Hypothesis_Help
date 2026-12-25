"""หน้าจอคลังตัวอย่างสำหรับทุกการทดสอบทางสถิติ"""

from __future__ import annotations

from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from hypothesis_help.examples import EXAMPLES, Example


class ExamplesPage(QWidget):
    """หน้าจอคลังตัวอย่าง"""

    back_requested = Signal()
    run_example_requested = Signal(str)  # test_name

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._current_test: Optional[str] = None

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)

        header = QLabel("คลังตัวอย่างการทดสอบทางสถิติ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)")
        header.setStyleSheet("font-size: 16px; font-weight: bold; color: #1E3A8A;")
        root.addWidget(header)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        self.test_list = QListWidget()
        self.test_list.setMinimumWidth(260)
        for name in EXAMPLES:
            self.test_list.addItem(QListWidgetItem(name))
        self.test_list.currentTextChanged.connect(self._on_test_selected)
        splitter.addWidget(self.test_list)

        detail_widget = QWidget()
        detail_layout = QVBoxLayout(detail_widget)
        detail_layout.setContentsMargins(8, 0, 0, 0)
        detail_layout.setSpacing(8)

        info_card = QFrame()
        info_card.setObjectName("exampleInfoCard")
        info_card.setStyleSheet(
            "QFrame#exampleInfoCard { background-color: #F9FAFB; border: 1px solid #E5E7EB; border-radius: 8px; padding: 8px; }"
        )
        info_layout = QVBoxLayout(info_card)
        info_layout.setSpacing(4)

        self.title_label = QLabel("")
        self.title_label.setWordWrap(True)
        self.title_label.setStyleSheet("font-size: 15px; font-weight: bold; color: #1D4ED8; border: none;")
        info_layout.addWidget(self.title_label)

        self.problem_label = QLabel("")
        self.problem_label.setWordWrap(True)
        self.problem_label.setStyleSheet("border: none;")
        info_layout.addWidget(self.problem_label)

        self.path_label = QLabel("")
        self.path_label.setWordWrap(True)
        self.path_label.setStyleSheet("color: #4B5563; border: none;")
        info_layout.addWidget(self.path_label)

        detail_layout.addWidget(info_card)

        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        detail_layout.addWidget(self.table, stretch=1)

        splitter.addWidget(detail_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        root.addWidget(splitter, stretch=1)

        bottom = QHBoxLayout()
        self.back_btn = QPushButton("กลับ")
        self.back_btn.setMinimumHeight(36)
        self.back_btn.clicked.connect(self.back_requested.emit)
        bottom.addWidget(self.back_btn)

        bottom.addStretch(1)

        self.run_btn = QPushButton("รันตัวอย่าง")
        self.run_btn.setMinimumHeight(36)
        self.run_btn.setStyleSheet(
            "background-color: #2563EB; color: white; font-weight: bold; padding: 6px 18px; border-radius: 6px;"
        )
        self.run_btn.clicked.connect(self._on_run_clicked)
        bottom.addWidget(self.run_btn)
        root.addLayout(bottom)

        if self.test_list.count() > 0:
            self.test_list.setCurrentRow(0)

    def _on_test_selected(self, test_name: str) -> None:
        ex: Optional[Example] = EXAMPLES.get(test_name)
        if ex is None:
            return
        self._current_test = test_name
        self.title_label.setText(f"{ex.test_name}: {ex.title}")
        self.problem_label.setText(f"โจทย์: {ex.problem}")
        self.path_label.setText("เส้นทางคำตอบ: " + "  >  ".join(ex.path))

        df = ex.dataframe()
        self.table.clear()
        self.table.setRowCount(len(df))
        self.table.setColumnCount(len(df.columns))
        self.table.setHorizontalHeaderLabels([str(c) for c in df.columns])
        for r in range(len(df)):
            for c in range(len(df.columns)):
                val = df.iloc[r, c]
                self.table.setItem(r, c, QTableWidgetItem("" if val is None else str(val)))

    def _on_run_clicked(self) -> None:
        if self._current_test:
            self.run_example_requested.emit(self._current_test)
