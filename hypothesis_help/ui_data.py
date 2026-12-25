"""หน้าจอสำหรับกรอก นำเข้า/ส่งออกข้อมูล และตั้งค่าพารามิเตอร์ก่อนรันการทดสอบ"""

from __future__ import annotations

from typing import Any, Optional

import numpy as np
import pandas as pd
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from hypothesis_help.data import (
    get_excel_sheets,
    load_csv,
    load_excel,
    save_csv,
    save_excel,
)
from hypothesis_help.runner import get_test_spec


class ExcelImportDialog(QDialog):
    """หน้าต่างเลือกแผ่นงานและแถวหัวตารางสำหรับไฟล์ Excel"""

    def __init__(self, sheets: list[str], parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("นำเข้าไฟล์ Excel")
        self.resize(360, 160)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.sheet_combo = QComboBox()
        self.sheet_combo.addItems(sheets)
        form.addRow("เลือกแผ่นงาน (Sheet):", self.sheet_combo)

        self.header_spin = QSpinBox()
        self.header_spin.setMinimum(1)
        self.header_spin.setMaximum(100)
        self.header_spin.setValue(1)
        form.addRow("แถวหัวตาราง (เริ่มที่ 1):", self.header_spin)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def selected_sheet(self) -> str:
        return self.sheet_combo.currentText()

    def selected_header_row(self) -> int:
        return self.header_spin.value() - 1


class DataEntryPage(QWidget):
    """หน้าจอตารางข้อมูลและตัวเลือกคอลัมน์สำหรับรันการทดสอบ"""

    back_requested = Signal()
    run_requested = Signal(str, object, dict)  # test_name, pd.DataFrame, config

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._test_name: str = ""
        self._param_widgets: dict[str, Any] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)

        # หัวข้อ
        self.header_label = QLabel("ข้อมูลและการตั้งค่าการทดสอบ")
        self.header_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #1E3A8A;")
        root.addWidget(self.header_label)

        self.desc_label = QLabel("")
        self.desc_label.setWordWrap(True)
        self.desc_label.setStyleSheet("color: #4B5563;")
        root.addWidget(self.desc_label)

        # แถบเครื่องมือตาราง
        toolbar = QHBoxLayout()
        self.add_row_btn = QPushButton("+ แถว")
        self.del_row_btn = QPushButton("- แถว")
        self.add_col_btn = QPushButton("+ คอลัมน์")
        self.del_col_btn = QPushButton("- คอลัมน์")
        self.rename_col_btn = QPushButton("ตั้งชื่อคอลัมน์")
        self.import_btn = QPushButton("นำเข้า CSV/Excel")
        self.save_btn = QPushButton("บันทึก CSV/Excel")
        self.load_example_btn = QPushButton("โหลดตัวอย่าง")

        for btn in (
            self.add_row_btn,
            self.del_row_btn,
            self.add_col_btn,
            self.del_col_btn,
            self.rename_col_btn,
            self.import_btn,
            self.save_btn,
            self.load_example_btn,
        ):
            toolbar.addWidget(btn)
        toolbar.addStretch(1)
        root.addLayout(toolbar)

        # ตารางข้อมูล
        self.table = QTableWidget(10, 3)
        self.table.setHorizontalHeaderLabels(["Col1", "Col2", "Col3"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().sectionDoubleClicked.connect(self._rename_column)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        root.addWidget(self.table, stretch=1)

        # รองรับ Ctrl+V วางจาก Excel
        paste_shortcut = QShortcut(QKeySequence.StandardKey.Paste, self.table)
        paste_shortcut.activated.connect(self._paste_from_clipboard)

        # กล่องตั้งค่าพารามิเตอร์
        self.param_group = QGroupBox("ตั้งค่าคอลัมน์และพารามิเตอร์")
        self.param_layout = QVBoxLayout(self.param_group)
        root.addWidget(self.param_group)

        # ปุ่มล่าง
        bottom = QHBoxLayout()
        self.back_btn = QPushButton("กลับไปหน้าผลแบบสอบถาม")
        self.back_btn.setMinimumHeight(36)
        self.back_btn.clicked.connect(self.back_requested.emit)

        self.run_btn = QPushButton("รัน")
        self.run_btn.setMinimumHeight(36)
        self.run_btn.setStyleSheet(
            "background-color: #2563EB; color: white; font-weight: bold; padding: 6px 20px; border-radius: 6px;"
        )
        self.run_btn.clicked.connect(self._on_run_clicked)

        bottom.addWidget(self.back_btn)
        bottom.addStretch(1)
        bottom.addWidget(self.run_btn)
        root.addLayout(bottom)

        # เชื่อมปุ่มจัดการตาราง
        self.add_row_btn.clicked.connect(self._add_row)
        self.del_row_btn.clicked.connect(self._del_row)
        self.add_col_btn.clicked.connect(self._add_col)
        self.del_col_btn.clicked.connect(self._del_col)
        self.rename_col_btn.clicked.connect(self._rename_selected_col)
        self.import_btn.clicked.connect(self._import_file)
        self.save_btn.clicked.connect(self._save_file)
        self.load_example_btn.clicked.connect(self._on_load_example)

    def set_test(self, test_name: str) -> None:
        """กำหนดการทดสอบที่จะรันและสร้างฟอร์มเลือกคอลัมน์"""
        self._test_name = test_name
        spec = get_test_spec(test_name)
        self.header_label.setText(f"ใส่ข้อมูลและรันการทดสอบ: {test_name}")
        self.desc_label.setText(spec.description)
        self._rebuild_param_form()

    def _column_names(self) -> list[str]:
        names: list[str] = []
        for c in range(self.table.columnCount()):
            item = self.table.horizontalHeaderItem(c)
            names.append(item.text().strip() if item and item.text().strip() else f"Col{c + 1}")
        return names

    def to_dataframe(self) -> pd.DataFrame:
        """แปลงข้อมูลในตารางเป็น DataFrame (ตัดแถวว่างท้ายตาราง)"""
        cols = self._column_names()
        rows: list[list[Any]] = []
        for r in range(self.table.rowCount()):
            row_vals: list[Any] = []
            has_value = False
            for c in range(self.table.columnCount()):
                item = self.table.item(r, c)
                txt = item.text().strip() if item is not None else ""
                if txt != "":
                    has_value = True
                row_vals.append(txt if txt != "" else None)
            if has_value:
                rows.append(row_vals)
        return pd.DataFrame(rows, columns=cols)

    def load_dataframe(self, df: pd.DataFrame) -> None:
        """นำ DataFrame มาแสดงในตาราง"""
        self.table.clear()
        self.table.setRowCount(max(len(df), 1))
        self.table.setColumnCount(max(len(df.columns), 1))
        self.table.setHorizontalHeaderLabels([str(c) for c in df.columns])

        for r in range(len(df)):
            for c in range(len(df.columns)):
                val = df.iat[r, c]
                if pd.isna(val):
                    text = ""
                elif isinstance(val, (float, np.floating)) and float(val).is_integer():
                    text = str(int(val))
                else:
                    text = str(val)
                self.table.setItem(r, c, QTableWidgetItem(text))

        self._rebuild_param_form()

    def _add_row(self) -> None:
        self.table.insertRow(self.table.rowCount())

    def _del_row(self) -> None:
        if self.table.rowCount() <= 1:
            return
        selected = sorted({idx.row() for idx in self.table.selectedIndexes()}, reverse=True)
        if selected:
            for r in selected:
                if self.table.rowCount() > 1:
                    self.table.removeRow(r)
        else:
            self.table.removeRow(self.table.rowCount() - 1)

    def _add_col(self) -> None:
        c = self.table.columnCount()
        self.table.insertColumn(c)
        self.table.setHorizontalHeaderItem(c, QTableWidgetItem(f"Col{c + 1}"))
        self._rebuild_param_form()

    def _del_col(self) -> None:
        if self.table.columnCount() <= 1:
            return
        col = self.table.currentColumn()
        if col < 0:
            col = self.table.columnCount() - 1
        self.table.removeColumn(col)
        self._rebuild_param_form()

    def _rename_selected_col(self) -> None:
        col = self.table.currentColumn()
        if col < 0:
            col = 0
        self._rename_column(col)

    def _rename_column(self, col: int) -> None:
        curr = self._column_names()[col]
        new_name, ok = QInputDialog.getText(self, "ตั้งชื่อคอลัมน์", "ชื่อคอลัมน์ใหม่:", text=curr)
        if ok and new_name.strip():
            self.table.setHorizontalHeaderItem(col, QTableWidgetItem(new_name.strip()))
            self._rebuild_param_form()

    def _paste_from_clipboard(self) -> None:
        from PySide6.QtWidgets import QApplication

        text = QApplication.clipboard().text()
        if not text:
            return
        lines = [line for line in text.splitlines() if line != ""]
        if not lines:
            return

        start_row = max(self.table.currentRow(), 0)
        start_col = max(self.table.currentColumn(), 0)

        parsed = [line.split("\t") for line in lines]
        needed_rows = start_row + len(parsed)
        needed_cols = start_col + max(len(r) for r in parsed)

        while self.table.rowCount() < needed_rows:
            self.table.insertRow(self.table.rowCount())
        while self.table.columnCount() < needed_cols:
            c = self.table.columnCount()
            self.table.insertColumn(c)
            self.table.setHorizontalHeaderItem(c, QTableWidgetItem(f"Col{c + 1}"))

        for r_idx, row_vals in enumerate(parsed):
            for c_idx, val in enumerate(row_vals):
                self.table.setItem(start_row + r_idx, start_col + c_idx, QTableWidgetItem(val.strip()))

        self._rebuild_param_form()

    def _import_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "นำเข้าไฟล์ข้อมูล",
            "",
            "Data Files (*.csv *.xlsx *.xls);;CSV (*.csv);;Excel (*.xlsx *.xls)",
        )
        if not path:
            return
        try:
            lower = path.lower()
            if lower.endswith(".csv"):
                df = load_csv(path)
            else:
                sheets = get_excel_sheets(path)
                dlg = ExcelImportDialog(sheets, self)
                if dlg.exec() != QDialog.DialogCode.Accepted:
                    return
                df = load_excel(
                    path,
                    sheet_name=dlg.selected_sheet(),
                    header=dlg.selected_header_row(),
                )
            self.load_dataframe(df)
        except Exception as exc:
            QMessageBox.warning(self, "นำเข้าไฟล์ไม่สำเร็จ", f"เกิดข้อผิดพลาดในการอ่านไฟล์:\n{exc}")

    def _save_file(self) -> None:
        path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "บันทึกไฟล์ข้อมูล",
            "data.xlsx",
            "Excel (*.xlsx);;CSV (*.csv)",
        )
        if not path:
            return
        try:
            df = self.to_dataframe()
            if path.lower().endswith(".csv") or "CSV" in selected_filter and not path.lower().endswith(".xlsx"):
                save_csv(df, path)
            else:
                save_excel(df, path)
            QMessageBox.information(self, "บันทึกสำเร็จ", "บันทึกไฟล์ข้อมูลเรียบร้อยแล้วค่ะ")
        except Exception as exc:
            QMessageBox.warning(self, "บันทึกไฟล์ไม่สำเร็จ", f"เกิดข้อผิดพลาดในการบันทึกไฟล์:\n{exc}")

    def _clear_param_form(self) -> None:
        self._param_widgets.clear()
        while self.param_layout.count():
            item = self.param_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
            elif item.layout() is not None:
                self._clear_sublayout(item.layout())

    def _clear_sublayout(self, layout: Any) -> None:
        while layout.count():
            item = layout.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
            elif item.layout() is not None:
                self._clear_sublayout(item.layout())

    def _make_col_combo(self, cols: list[str]) -> QComboBox:
        cb = QComboBox()
        cb.addItems(cols)
        return cb

    def _make_multi_list(self, cols: list[str]) -> QListWidget:
        lw = QListWidget()
        lw.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        lw.setMaximumHeight(95)
        for c in cols:
            lw.addItem(QListWidgetItem(c))
        return lw

    def _rebuild_param_form(self) -> None:
        self._clear_param_form()
        if not self._test_name:
            return

        cols = self._column_names()
        spec = get_test_spec(self._test_name)
        mode = spec.input_mode

        form = QFormLayout()

        # Alpha
        alpha_spin = QDoubleSpinBox()
        alpha_spin.setRange(0.001, 0.500)
        alpha_spin.setSingleStep(0.01)
        alpha_spin.setDecimals(3)
        alpha_spin.setValue(0.05)
        self._param_widgets["alpha"] = alpha_spin
        form.addRow("ระดับนัยสำคัญ (α):", alpha_spin)

        if mode == "1_sample":
            y_cb = self._make_col_combo(cols)
            target_edit = QLineEdit("0")
            self._param_widgets["y_col"] = y_cb
            self._param_widgets["target"] = target_edit
            form.addRow("คอลัมน์ข้อมูล (Y):", y_cb)
            form.addRow("ค่าเป้าหมาย (Target):", target_edit)

        elif mode in ("2_indep", "gt2_indep"):
            rb_unstacked = QRadioButton("Unstacked (1 คอลัมน์ต่อ 1 กลุ่ม)")
            rb_stacked = QRadioButton("Stacked (คอลัมน์ Y + คอลัมน์กลุ่ม)")
            mode_group = QButtonGroup(rb_unstacked)
            mode_group.addButton(rb_unstacked)
            mode_group.addButton(rb_stacked)
            rb_unstacked.setChecked(True)
            mode_box = QHBoxLayout()
            mode_box.addWidget(rb_unstacked)
            mode_box.addWidget(rb_stacked)
            form.addRow("รูปแบบข้อมูล:", mode_box)

            group_cols_lw = self._make_multi_list(cols)
            y_cb = self._make_col_combo(cols)
            grp_cb = self._make_col_combo(cols)
            if len(cols) >= 2:
                grp_cb.setCurrentIndex(1)

            form.addRow("เลือกคอลัมน์กลุ่ม (Unstacked):", group_cols_lw)
            form.addRow("คอลัมน์ Y (Stacked):", y_cb)
            form.addRow("คอลัมน์กลุ่ม (Stacked):", grp_cb)

            def _toggle() -> None:
                unstacked = rb_unstacked.isChecked()
                group_cols_lw.setEnabled(unstacked)
                y_cb.setEnabled(not unstacked)
                grp_cb.setEnabled(not unstacked)

            rb_unstacked.toggled.connect(_toggle)
            _toggle()

            self._param_widgets["rb_unstacked"] = rb_unstacked
            self._param_widgets["rb_stacked"] = rb_stacked
            self._param_widgets["group_cols"] = group_cols_lw
            self._param_widgets["y_col"] = y_cb
            self._param_widgets["group_col"] = grp_cb

        elif mode in ("paired", "repeated", "normality"):
            cols_lw = self._make_multi_list(cols)
            self._param_widgets["cols"] = cols_lw
            form.addRow("เลือกคอลัมน์:", cols_lw)

        elif mode == "paired_or_1sample":
            rb_paired = QRadioButton("จับคู่ 2 คอลัมน์")
            rb_one = QRadioButton("1 คอลัมน์เทียบ Target")
            mode_group = QButtonGroup(rb_paired)
            mode_group.addButton(rb_paired)
            mode_group.addButton(rb_one)
            rb_paired.setChecked(True)
            mode_box = QHBoxLayout()
            mode_box.addWidget(rb_paired)
            mode_box.addWidget(rb_one)
            form.addRow("รูปแบบข้อมูล:", mode_box)

            cols_lw = self._make_multi_list(cols)
            y_cb = self._make_col_combo(cols)
            target_edit = QLineEdit("0")
            form.addRow("เลือก 2 คอลัมน์:", cols_lw)
            form.addRow("คอลัมน์ Y (1-Sample):", y_cb)
            form.addRow("ค่าเป้าหมาย (Target):", target_edit)

            def _toggle_w() -> None:
                paired = rb_paired.isChecked()
                cols_lw.setEnabled(paired)
                y_cb.setEnabled(not paired)
                target_edit.setEnabled(not paired)

            rb_paired.toggled.connect(_toggle_w)
            _toggle_w()

            self._param_widgets["rb_paired"] = rb_paired
            self._param_widgets["rb_1sample"] = rb_one
            self._param_widgets["cols"] = cols_lw
            self._param_widgets["y_col"] = y_cb
            self._param_widgets["target"] = target_edit

        elif mode == "manova":
            y_cols_lw = self._make_multi_list(cols)
            grp_cb = self._make_col_combo(cols)
            self._param_widgets["y_cols"] = y_cols_lw
            self._param_widgets["group_col"] = grp_cb
            form.addRow("คอลัมน์ Y (หลายคอลัมน์):", y_cols_lw)
            form.addRow("คอลัมน์กลุ่ม:", grp_cb)

        elif mode in ("summarize", "freq"):
            y_cb = self._make_col_combo(cols)
            self._param_widgets["y_col"] = y_cb
            form.addRow("เลือกคอลัมน์:", y_cb)

        elif mode == "1_prop":
            y_cb = self._make_col_combo(cols)
            event_edit = QLineEdit("1")
            target_edit = QLineEdit("0.5")
            self._param_widgets["y_col"] = y_cb
            self._param_widgets["event_value"] = event_edit
            self._param_widgets["target"] = target_edit
            form.addRow("คอลัมน์ข้อมูล:", y_cb)
            form.addRow("ค่าที่เป็น Event:", event_edit)
            form.addRow("สัดส่วนเป้าหมาย (0-1):", target_edit)

        elif mode == "2_prop":
            y_cb = self._make_col_combo(cols)
            grp_cb = self._make_col_combo(cols)
            if len(cols) >= 2:
                grp_cb.setCurrentIndex(1)
            event_edit = QLineEdit("1")
            self._param_widgets["y_col"] = y_cb
            self._param_widgets["group_col"] = grp_cb
            self._param_widgets["event_value"] = event_edit
            form.addRow("คอลัมน์ผลลัพธ์ (Binary):", y_cb)
            form.addRow("คอลัมน์กลุ่ม:", grp_cb)
            form.addRow("ค่าที่เป็น Event:", event_edit)

        elif mode == "contingency":
            row_cb = self._make_col_combo(cols)
            col_cb = self._make_col_combo(cols)
            if len(cols) >= 2:
                col_cb.setCurrentIndex(1)
            self._param_widgets["row_col"] = row_cb
            self._param_widgets["col_col"] = col_cb
            form.addRow("คอลัมน์แถว:", row_cb)
            form.addRow("คอลัมน์หลัก:", col_cb)

        elif mode in ("mcnemar", "cochran"):
            cols_lw = self._make_multi_list(cols)
            event_edit = QLineEdit("1")
            self._param_widgets["cols"] = cols_lw
            self._param_widgets["event_value"] = event_edit
            form.addRow("เลือกคอลัมน์:", cols_lw)
            form.addRow("ค่าที่เป็น Event:", event_edit)

        elif mode == "poisson_1":
            cnt_cb = self._make_col_combo(cols)
            exp_cb = self._make_col_combo(cols)
            if len(cols) >= 2:
                exp_cb.setCurrentIndex(1)
            target_edit = QLineEdit("1.0")
            self._param_widgets["count_col"] = cnt_cb
            self._param_widgets["exposure_col"] = exp_cb
            self._param_widgets["target"] = target_edit
            form.addRow("คอลัมน์จำนวนเหตุการณ์:", cnt_cb)
            form.addRow("คอลัมน์ Exposure:", exp_cb)
            form.addRow("อัตราเป้าหมาย (Target Rate):", target_edit)

        elif mode == "poisson_2":
            cnt_cb = self._make_col_combo(cols)
            exp_cb = self._make_col_combo(cols)
            grp_cb = self._make_col_combo(cols)
            if len(cols) >= 2:
                exp_cb.setCurrentIndex(1)
            if len(cols) >= 3:
                grp_cb.setCurrentIndex(2)
            self._param_widgets["count_col"] = cnt_cb
            self._param_widgets["exposure_col"] = exp_cb
            self._param_widgets["group_col"] = grp_cb
            form.addRow("คอลัมน์จำนวนเหตุการณ์:", cnt_cb)
            form.addRow("คอลัมน์ Exposure:", exp_cb)
            form.addRow("คอลัมน์กลุ่ม:", grp_cb)

        elif mode == "correlation":
            x_cb = self._make_col_combo(cols)
            y_cb = self._make_col_combo(cols)
            if len(cols) >= 2:
                y_cb.setCurrentIndex(1)
            self._param_widgets["corr_x"] = x_cb
            self._param_widgets["corr_y"] = y_cb
            form.addRow("คอลัมน์ที่ 1 (X):", x_cb)
            form.addRow("คอลัมน์ที่ 2 (Y):", y_cb)

        elif mode in ("regression_1", "regression_multi", "logistic", "multinomial"):
            y_cb = self._make_col_combo(cols)
            x_lw = self._make_multi_list(cols)
            self._param_widgets["y_col"] = y_cb
            self._param_widgets["x_cols"] = x_lw
            form.addRow("คอลัมน์ตัวแปรตาม (Y):", y_cb)
            form.addRow("คอลัมน์ตัวแปรอิสระ (X):", x_lw)
            if mode == "logistic":
                ev_edit = QLineEdit("1")
                self._param_widgets["event_value"] = ev_edit
                form.addRow("ค่าที่เป็น Event:", ev_edit)
            elif mode == "multinomial":
                ref_edit = QLineEdit("")
                ref_edit.setPlaceholderText("เว้นว่าง = ใช้ค่าแรกเมื่อเรียงลำดับ")
                self._param_widgets["reference"] = ref_edit
                form.addRow("หมวดอ้างอิง (Reference):", ref_edit)

        self.param_layout.addLayout(form)

    def _build_config(self) -> dict[str, Any]:
        spec = get_test_spec(self._test_name)
        mode = spec.input_mode
        cfg: dict[str, Any] = {"alpha": float(self._param_widgets["alpha"].value())}

        if mode == "1_sample":
            cfg["y_col"] = self._param_widgets["y_col"].currentText()
            cfg["target"] = float(self._param_widgets["target"].text().strip())

        elif mode in ("2_indep", "gt2_indep"):
            if self._param_widgets["rb_unstacked"].isChecked():
                cfg["mode"] = "unstacked"
                cfg["group_cols"] = [
                    item.text() for item in self._param_widgets["group_cols"].selectedItems()
                ]
            else:
                cfg["mode"] = "stacked"
                cfg["y_col"] = self._param_widgets["y_col"].currentText()
                cfg["group_col"] = self._param_widgets["group_col"].currentText()

        elif mode in ("paired", "repeated", "normality"):
            cfg["cols"] = [item.text() for item in self._param_widgets["cols"].selectedItems()]

        elif mode == "paired_or_1sample":
            if self._param_widgets["rb_paired"].isChecked():
                cfg["cols"] = [item.text() for item in self._param_widgets["cols"].selectedItems()]
            else:
                cfg["y_col"] = self._param_widgets["y_col"].currentText()
                cfg["target"] = float(self._param_widgets["target"].text().strip())

        elif mode == "manova":
            cfg["y_cols"] = [item.text() for item in self._param_widgets["y_cols"].selectedItems()]
            cfg["group_col"] = self._param_widgets["group_col"].currentText()

        elif mode in ("summarize", "freq"):
            cfg["y_col"] = self._param_widgets["y_col"].currentText()

        elif mode == "1_prop":
            cfg["y_col"] = self._param_widgets["y_col"].currentText()
            cfg["event_value"] = self._param_widgets["event_value"].text().strip()
            cfg["target"] = float(self._param_widgets["target"].text().strip())

        elif mode == "2_prop":
            cfg["y_col"] = self._param_widgets["y_col"].currentText()
            cfg["group_col"] = self._param_widgets["group_col"].currentText()
            cfg["event_value"] = self._param_widgets["event_value"].text().strip()

        elif mode == "contingency":
            cfg["row_col"] = self._param_widgets["row_col"].currentText()
            cfg["col_col"] = self._param_widgets["col_col"].currentText()

        elif mode in ("mcnemar", "cochran"):
            cfg["cols"] = [item.text() for item in self._param_widgets["cols"].selectedItems()]
            cfg["event_value"] = self._param_widgets["event_value"].text().strip()

        elif mode == "poisson_1":
            cfg["count_col"] = self._param_widgets["count_col"].currentText()
            cfg["exposure_col"] = self._param_widgets["exposure_col"].currentText()
            cfg["target"] = float(self._param_widgets["target"].text().strip())

        elif mode == "poisson_2":
            cfg["count_col"] = self._param_widgets["count_col"].currentText()
            cfg["exposure_col"] = self._param_widgets["exposure_col"].currentText()
            cfg["group_col"] = self._param_widgets["group_col"].currentText()

        elif mode == "correlation":
            cfg["cols"] = [
                self._param_widgets["corr_x"].currentText(),
                self._param_widgets["corr_y"].currentText(),
            ]

        elif mode in ("regression_1", "regression_multi", "logistic", "multinomial"):
            cfg["y_col"] = self._param_widgets["y_col"].currentText()
            cfg["x_cols"] = [item.text() for item in self._param_widgets["x_cols"].selectedItems()]
            if mode == "logistic":
                cfg["event_value"] = self._param_widgets["event_value"].text().strip()
            elif mode == "multinomial":
                ref_txt = self._param_widgets["reference"].text().strip()
                if ref_txt:
                    cfg["reference"] = ref_txt

        return cfg

    def _has_table_data(self) -> bool:
        for r in range(self.table.rowCount()):
            for c in range(self.table.columnCount()):
                item = self.table.item(r, c)
                if item is not None and item.text().strip():
                    return True
        return False

    def load_dataframe(self, df: pd.DataFrame) -> None:
        """นำ DataFrame เข้าสู่ตารางข้อมูลและอัปเดตฟอร์มคอลัมน์"""
        self.table.clear()
        self.table.setRowCount(len(df))
        self.table.setColumnCount(len(df.columns))
        self.table.setHorizontalHeaderLabels([str(c) for c in df.columns])
        for r in range(len(df)):
            for c in range(len(df.columns)):
                val = df.iloc[r, c]
                txt = "" if pd.isna(val) else str(val)
                self.table.setItem(r, c, QTableWidgetItem(txt))
        self._rebuild_param_form()

    def _select_list_items(self, lw: QListWidget, targets: list[str]) -> None:
        target_set = set(targets)
        lw.clearSelection()
        for i in range(lw.count()):
            item = lw.item(i)
            if item.text() in target_set:
                item.setSelected(True)

    def apply_config(self, config: dict[str, Any]) -> None:
        """ตั้งค่าฟอร์มให้ตรงกับ config ครบทุก input_mode"""
        if not self._test_name:
            return
        spec = get_test_spec(self._test_name)
        mode = spec.input_mode

        if "alpha" in config and "alpha" in self._param_widgets:
            self._param_widgets["alpha"].setValue(float(config["alpha"]))

        if mode == "1_sample":
            if "y_col" in config:
                self._param_widgets["y_col"].setCurrentText(str(config["y_col"]))
            if "target" in config:
                self._param_widgets["target"].setText(str(config["target"]))

        elif mode in ("2_indep", "gt2_indep"):
            if config.get("mode") == "unstacked":
                self._param_widgets["rb_unstacked"].setChecked(True)
                self._select_list_items(
                    self._param_widgets["group_cols"],
                    [str(c) for c in config.get("group_cols", [])],
                )
            else:
                self._param_widgets["rb_stacked"].setChecked(True)
                if "y_col" in config:
                    self._param_widgets["y_col"].setCurrentText(str(config["y_col"]))
                if "group_col" in config:
                    self._param_widgets["group_col"].setCurrentText(str(config["group_col"]))

        elif mode in ("paired", "repeated", "normality"):
            self._select_list_items(
                self._param_widgets["cols"],
                [str(c) for c in config.get("cols", [])],
            )

        elif mode == "paired_or_1sample":
            if "cols" in config and config.get("paired_mode", "paired") == "paired":
                self._param_widgets["rb_paired"].setChecked(True)
                self._select_list_items(
                    self._param_widgets["cols"],
                    [str(c) for c in config.get("cols", [])],
                )
            else:
                self._param_widgets["rb_1sample"].setChecked(True)
                if "y_col" in config:
                    self._param_widgets["y_col"].setCurrentText(str(config["y_col"]))
                if "target" in config:
                    self._param_widgets["target"].setText(str(config["target"]))

        elif mode == "manova":
            self._select_list_items(
                self._param_widgets["y_cols"],
                [str(c) for c in config.get("y_cols", [])],
            )
            if "group_col" in config:
                self._param_widgets["group_col"].setCurrentText(str(config["group_col"]))

        elif mode in ("summarize", "freq"):
            if "y_col" in config:
                self._param_widgets["y_col"].setCurrentText(str(config["y_col"]))

        elif mode == "1_prop":
            if "y_col" in config:
                self._param_widgets["y_col"].setCurrentText(str(config["y_col"]))
            if "event_value" in config:
                self._param_widgets["event_value"].setText(str(config["event_value"]))
            if "target" in config:
                self._param_widgets["target"].setText(str(config["target"]))

        elif mode == "2_prop":
            if "y_col" in config:
                self._param_widgets["y_col"].setCurrentText(str(config["y_col"]))
            if "group_col" in config:
                self._param_widgets["group_col"].setCurrentText(str(config["group_col"]))
            if "event_value" in config:
                self._param_widgets["event_value"].setText(str(config["event_value"]))

        elif mode == "contingency":
            if "row_col" in config:
                self._param_widgets["row_col"].setCurrentText(str(config["row_col"]))
            if "col_col" in config:
                self._param_widgets["col_col"].setCurrentText(str(config["col_col"]))

        elif mode in ("mcnemar", "cochran"):
            self._select_list_items(
                self._param_widgets["cols"],
                [str(c) for c in config.get("cols", [])],
            )
            if "event_value" in config:
                self._param_widgets["event_value"].setText(str(config["event_value"]))

        elif mode == "poisson_1":
            if "count_col" in config:
                self._param_widgets["count_col"].setCurrentText(str(config["count_col"]))
            if "exposure_col" in config:
                self._param_widgets["exposure_col"].setCurrentText(str(config["exposure_col"]))
            if "target" in config:
                self._param_widgets["target"].setText(str(config["target"]))

        elif mode == "poisson_2":
            if "count_col" in config:
                self._param_widgets["count_col"].setCurrentText(str(config["count_col"]))
            if "exposure_col" in config:
                self._param_widgets["exposure_col"].setCurrentText(str(config["exposure_col"]))
            if "group_col" in config:
                self._param_widgets["group_col"].setCurrentText(str(config["group_col"]))

        elif mode == "correlation":
            cols = [str(c) for c in config.get("cols", [])]
            if len(cols) >= 1:
                self._param_widgets["corr_x"].setCurrentText(cols[0])
            if len(cols) >= 2:
                self._param_widgets["corr_y"].setCurrentText(cols[1])

        elif mode in ("regression_1", "regression_multi", "logistic", "multinomial"):
            if "y_col" in config:
                self._param_widgets["y_col"].setCurrentText(str(config["y_col"]))
            self._select_list_items(
                self._param_widgets["x_cols"],
                [str(c) for c in config.get("x_cols", [])],
            )
            if mode == "logistic" and "event_value" in config:
                self._param_widgets["event_value"].setText(str(config["event_value"]))
            elif mode == "multinomial":
                self._param_widgets["reference"].setText(str(config.get("reference", "")))

    def _on_load_example(self) -> None:
        from hypothesis_help.examples import EXAMPLES

        ex = EXAMPLES.get(self._test_name)
        if ex is None:
            QMessageBox.information(self, "ไม่พบตัวอย่าง", f"ยังไม่มีตัวอย่างสำหรับ {self._test_name}")
            return
        if self._has_table_data():
            ans = QMessageBox.question(
                self,
                "ยืนยันการโหลดตัวอย่าง",
                "ตารางมีข้อมูลอยู่แล้ว ต้องการแทนที่ด้วยข้อมูลตัวอย่างหรือไม่?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if ans != QMessageBox.StandardButton.Yes:
                return
        self.load_dataframe(ex.dataframe())
        self.apply_config(ex.config)

    def _on_run_clicked(self) -> None:
        try:
            df = self.to_dataframe()
            if df.empty:
                raise ValueError("กรุณากรอกหรือนำเข้าข้อมูลอย่างน้อย 1 แถวก่อนรันการทดสอบ")
            cfg = self._build_config()
            self.run_requested.emit(self._test_name, df, cfg)
        except ValueError as exc:
            QMessageBox.warning(self, "ข้อมูลไม่ครบถ้วนหรือรูปแบบไม่ถูกต้อง", str(exc))
        except Exception as exc:
            QMessageBox.warning(self, "เกิดข้อผิดพลาด", f"ไม่สามารถเตรียมข้อมูลได้:\n{exc}")
