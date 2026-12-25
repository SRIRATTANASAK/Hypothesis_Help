"""หน้าจอแสดงผลลัพธ์การทดสอบทางสถิติ พร้อม Normality และกราฟ Histogram / Q-Q Plot"""

from __future__ import annotations

from typing import Any, Optional

import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from hypothesis_help.charts import build_figures
from hypothesis_help.explain import explain_result
from hypothesis_help.export import export_docx, export_pdf, export_png, export_pptx
from hypothesis_help.report import build_report, format_cell_value, format_p_value
from hypothesis_help.stats.base import StatResult
from hypothesis_help.ui_export_dialog import ExportDialog


class StatResultPage(QWidget):
    """หน้าจอแสดงผลลัพธ์ StatResult"""

    edit_data_requested = Signal()
    run_recommended_requested = Signal(str)  # recommended_test_name

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._last_result: Optional[StatResult] = None
        self._last_df: Optional[pd.DataFrame] = None
        self._last_config: Optional[dict[str, Any]] = None

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.container = QWidget()
        self.content_layout = QVBoxLayout(self.container)
        self.content_layout.setSpacing(12)
        self.scroll.setWidget(self.container)
        root.addWidget(self.scroll, stretch=1)

        bottom = QHBoxLayout()
        self.edit_btn = QPushButton("กลับไปแก้ไขข้อมูล")
        self.edit_btn.setMinimumHeight(36)
        self.edit_btn.clicked.connect(self.edit_data_requested.emit)
        bottom.addWidget(self.edit_btn)
        bottom.addStretch(1)

        self.export_btn = QPushButton("ส่งออก")
        self.export_btn.setMinimumHeight(36)
        self.export_btn.setEnabled(False)
        self.export_btn.clicked.connect(self._on_export_clicked)
        bottom.addWidget(self.export_btn)
        root.addLayout(bottom)

    def _clear(self) -> None:
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

    def display_result(
        self,
        result: StatResult,
        df: Optional[pd.DataFrame] = None,
        config: Optional[dict[str, Any]] = None,
    ) -> None:
        """แสดงผลลัพธ์ StatResult และกราฟ (สำหรับ Normality Test)"""
        self._clear()
        self._last_result = result
        self._last_df = df
        self._last_config = config
        self.export_btn.setEnabled(True)

        # การ์ดผลลัพธ์หลัก
        card = QFrame()
        card.setObjectName("resultCard")
        card.setStyleSheet(
            "QFrame#resultCard { background-color: #F9FAFB; border: 1px solid #E5E7EB; border-radius: 8px; padding: 8px; }"
        )
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(6, 6, 6, 6)
        card_layout.setSpacing(4)

        title = QLabel(result.test_name)
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1D4ED8; border: none;")
        card_layout.addWidget(title)

        for label_text, raw_val in ((f"H0: {result.h0}", result.h0), (f"H1: {result.h1}", result.h1)):
            if raw_val and raw_val != "-":
                lbl = QLabel(label_text)
                lbl.setWordWrap(True)
                lbl.setStyleSheet("border: none;")
                card_layout.addWidget(lbl)

        is_summary_only = (
            result.p_value is None and result.h0 == "-" and result.h1 == "-"
        )
        if not is_summary_only:
            stat_str = f"{result.statistic:.4f}" if result.statistic is not None else "-"
            p_str = format_p_value(result.p_value)
            df_str = str(result.df) if result.df is not None else "-"

            metrics = QLabel(
                f"ค่าสถิติ: {stat_str}   |   df: {df_str}   |   p-value: {p_str}   |   α = {result.alpha}"
            )
            metrics.setWordWrap(True)
            metrics.setStyleSheet("font-weight: bold; border: none;")
            card_layout.addWidget(metrics)

        if result.reject_h0 is not None:
            decision_text = (
                "สรุปผล: Reject H0 (ปฏิเสธสมมติฐานว่าง — มีนัยสำคัญทางสถิติ)"
                if result.reject_h0
                else "สรุปผล: Fail to Reject H0 (ไม่ปฏิเสธสมมติฐานว่าง)"
            )
            color = "#B91C1C" if result.reject_h0 else "#047857"
            dec_lbl = QLabel(decision_text)
            dec_lbl.setWordWrap(True)
            dec_lbl.setStyleSheet(f"color: {color}; font-weight: bold; border: none;")
            card_layout.addWidget(dec_lbl)

        if result.effect_size is not None:
            eff_lbl = QLabel(f"{result.effect_size_name}: {result.effect_size:.4f}")
            eff_lbl.setStyleSheet("border: none;")
            card_layout.addWidget(eff_lbl)

        self.content_layout.addWidget(card)

        # คำเตือน
        if result.warnings:
            warn_box = QFrame()
            warn_box.setObjectName("warnBox")
            warn_box.setStyleSheet(
                "QFrame#warnBox { background-color: #FEF3C7; border: 1px solid #F59E0B; border-radius: 8px; padding: 8px; }"
            )
            wl = QVBoxLayout(warn_box)
            wl.setContentsMargins(6, 6, 6, 6)
            wl.setSpacing(4)
            w_title = QLabel("คำเตือน:")
            w_title.setStyleSheet("font-weight: bold; color: #92400E; border: none;")
            wl.addWidget(w_title)
            for w in result.warnings:
                lbl = QLabel(f"• {w}")
                lbl.setWordWrap(True)
                lbl.setStyleSheet("color: #78350F; border: none;")
                wl.addWidget(lbl)
            self.content_layout.addWidget(warn_box)

        # ผล Normality และคำแนะนำ
        if result.normality:
            norm_box = QFrame()
            norm_box.setObjectName("normBox")
            norm_box.setStyleSheet(
                "QFrame#normBox { background-color: #EFF6FF; border: 1px solid #93C5FD; border-radius: 8px; padding: 8px; }"
            )
            nl = QVBoxLayout(norm_box)
            nl.setContentsMargins(6, 6, 6, 6)
            nl.setSpacing(4)
            n_title = QLabel("การตรวจสอบ Normality อัตโนมัติ (Anderson-Darling)")
            n_title.setStyleSheet("font-weight: bold; color: #1E40AF; border: none;")
            nl.addWidget(n_title)

            rec_test = result.normality.get("recommended_test")
            reason = result.normality.get("reason", "")
            per_group_norm = result.normality.get("per_group", [])
            cannot_conclude = bool(per_group_norm) and any(
                g.get("ad_p") is None for g in per_group_norm
            )
            if cannot_conclude:
                is_normal = None
            else:
                is_normal = result.normality.get(
                    "all_normal", result.normality.get("is_normal")
                )
            status_txt = (
                "ข้อมูลมีการแจกแจงปกติ (Normal)"
                if is_normal is True
                else ("ข้อมูลไม่เป็นการแจกแจงปกติ (Non-Normal)" if is_normal is False else "ไม่สามารถสรุปได้")
            )
            nl.addWidget(self._plain_label(f"สถานะ: {status_txt}"))
            if rec_test:
                nl.addWidget(self._plain_label(f"การทดสอบที่แนะนำ: {rec_test}"))
            if reason:
                nl.addWidget(self._plain_label(f"เหตุผล: {reason}"))

            if rec_test and rec_test != result.test_name:
                rec_btn = QPushButton(f"รันการทดสอบที่แนะนำ ({rec_test})")
                rec_btn.setStyleSheet(
                    "background-color: #1D4ED8; color: white; font-weight: bold; padding: 6px 14px; border-radius: 6px;"
                )
                rec_btn.clicked.connect(
                    lambda _checked=False, t=rec_test: self.run_recommended_requested.emit(t)
                )
                nl.addWidget(rec_btn)

            self.content_layout.addWidget(norm_box)

        # คำอธิบายผล 6 หัวข้อ
        explain_box = QFrame()
        explain_box.setObjectName("explainBox")
        explain_box.setStyleSheet(
            "QFrame#explainBox { background-color: #F0FDF4; border: 1px solid #86EFAC; border-radius: 8px; padding: 8px; }"
        )
        el = QVBoxLayout(explain_box)
        el.setContentsMargins(6, 6, 6, 6)
        el.setSpacing(6)
        e_title = QLabel("คำอธิบายผล")
        e_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #166534; border: none;")
        el.addWidget(e_title)

        for sec_title, sec_body in explain_result(result, config):
            h_lbl = QLabel(sec_title)
            h_lbl.setWordWrap(True)
            h_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            h_lbl.setStyleSheet("font-weight: bold; color: #14532D; border: none;")
            el.addWidget(h_lbl)

            b_lbl = QLabel(sec_body)
            b_lbl.setWordWrap(True)
            b_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            b_lbl.setStyleSheet("color: #1F2937; border: none; padding-left: 8px;")
            el.addWidget(b_lbl)

        self.content_layout.addWidget(explain_box)

        # ตารางผล Normality รายคอลัมน์ (ข้อ 5)
        if (
            result.test_name == "Normality Test (Anderson-Darling, Shapiro-Wilk)"
            and result.extra
            and result.extra.get("per_group")
        ):
            norm_rows = []
            for g in result.extra["per_group"]:
                if g.get("ad_p") is None:
                    decision = "ไม่สามารถสรุปได้"
                elif g.get("is_normal"):
                    decision = "Normal"
                else:
                    decision = "Non-Normal"
                norm_rows.append(
                    {
                        "คอลัมน์": g.get("group"),
                        "n": g.get("n"),
                        "AD statistic": g.get("ad_stat"),
                        "AD p-value": g.get("ad_p"),
                        "Shapiro-Wilk statistic": g.get("sw_stat"),
                        "Shapiro-Wilk p-value": g.get("sw_p"),
                        "ผลตัดสิน": decision,
                    }
                )
            self.content_layout.addWidget(self._section_label("ผลการทดสอบ Normality รายคอลัมน์"))
            self.content_layout.addWidget(self._dict_list_to_table(norm_rows))

        # ตารางค่าสรุปกลุ่ม
        if result.group_summaries:
            self.content_layout.addWidget(self._section_label("ตารางค่าสรุปรายกลุ่ม / รายละเอียด"))
            self.content_layout.addWidget(self._dict_list_to_table(result.group_summaries))

        # ตาราง Z-score รายค่า สำหรับ Descriptive Statistics (ข้อ 6)
        if result.extra and "z_scores" in result.extra:
            z_scores = result.extra["z_scores"]
            vals = result.extra.get("values", [])
            z_rows = [
                {
                    "ลำดับ": i + 1,
                    "ค่า": vals[i] if i < len(vals) else None,
                    "Z-score": z,
                }
                for i, z in enumerate(z_scores)
            ]
            if z_rows:
                self.content_layout.addWidget(self._section_label("ตารางค่ามาตรฐาน (Z-score รายค่า)"))
                self.content_layout.addWidget(self._dict_list_to_table(z_rows))

        # ตาราง Post-hoc
        if result.posthoc:
            self.content_layout.addWidget(self._section_label("ผลการเปรียบเทียบรายคู่ (Post-hoc)"))
            self.content_layout.addWidget(self._dict_list_to_table(result.posthoc))

        # ผลลัพธ์เฉพาะ Correlation และ Regression (Phase 3)
        if result.extra:
            if "ci_low" in result.extra and result.extra.get("ci_low") is not None:
                ci_l = result.extra["ci_low"]
                ci_h = result.extra["ci_high"]
                self.content_layout.addWidget(
                    self._plain_label(f"95% Confidence Interval ของ r: ({ci_l:.4f}, {ci_h:.4f})")
                )

            if "equation" in result.extra:
                self.content_layout.addWidget(self._section_label("สมการถดถอย (Regression Equation)"))
                eq_lbl = self._plain_label(result.extra["equation"])
                eq_lbl.setStyleSheet("font-weight: bold; color: #1E3A8A; border: none;")
                self.content_layout.addWidget(eq_lbl)

            if "model_stats" in result.extra:
                self.content_layout.addWidget(self._section_label("สรุปโมเดล (Model Summary)"))
                self.content_layout.addWidget(self._dict_list_to_table([result.extra["model_stats"]]))

            if "coefficients" in result.extra and result.extra["coefficients"]:
                self.content_layout.addWidget(self._section_label("ตารางสัมประสิทธิ์ (Coefficients)"))
                self.content_layout.addWidget(self._dict_list_to_table(result.extra["coefficients"]))

            if "confusion" in result.extra and result.extra["confusion"]:
                self.content_layout.addWidget(self._section_label("ตาราง Confusion Matrix (Cutoff = 0.5)"))
                self.content_layout.addWidget(self._dict_list_to_table(result.extra["confusion"]))

        # กราฟทั้งหมด (ใช้ charts.build_figures ร่วมกับการส่งออก)
        figures = build_figures(result, df, config)
        for fig_title, fig in figures:
            self.content_layout.addWidget(self._section_label(fig_title))
            canvas = FigureCanvasQTAgg(fig)
            canvas.setMinimumHeight(max(300, int(fig.get_size_inches()[1] * 100)))
            self.content_layout.addWidget(canvas)

        self.content_layout.addStretch(1)

    def _on_export_clicked(self) -> None:
        if self._last_result is None:
            return
        figures = build_figures(self._last_result, self._last_df, self._last_config)
        dlg = ExportDialog(has_charts=bool(figures), parent=self)
        if dlg.exec() != ExportDialog.DialogCode.Accepted:
            return

        fmt = dlg.selected_format()
        sections = dlg.selected_sections()
        if not sections:
            QMessageBox.warning(self, "ส่งออกรายงาน", "กรุณาเลือกหัวข้ออย่างน้อย 1 หัวข้อ")
            return

        filter_map = {
            "docx": ("Word Document (*.docx)", "report.docx"),
            "pptx": ("PowerPoint Presentation (*.pptx)", "report.pptx"),
            "pdf": ("PDF Document (*.pdf)", "report.pdf"),
            "png_summary": ("PNG Image (*.png)", "report_summary.png"),
            "png_charts": ("PNG Image (*.png)", "chart.png"),
        }
        file_filter, default_name = filter_map[fmt]
        save_path, _ = QFileDialog.getSaveFileName(
            self, "บันทึกไฟล์รายงาน", default_name, file_filter
        )
        if not save_path:
            return

        try:
            report = build_report(
                self._last_result,
                self._last_df,
                self._last_config,
                selected_sections=sections,
            )
            if fmt == "docx":
                export_docx(report, save_path)
            elif fmt == "pptx":
                export_pptx(report, save_path)
            elif fmt == "pdf":
                export_pdf(report, save_path)
            elif fmt == "png_summary":
                export_png(report, save_path, mode="summary")
            elif fmt == "png_charts":
                created = export_png(report, save_path, mode="charts")
                if not created:
                    QMessageBox.warning(
                        self,
                        "ส่งออกรายงาน",
                        "ไม่มีกราฟให้ส่งออก (หรือไม่ได้เลือกหัวข้อกราฟ)",
                    )
                    return

            QMessageBox.information(
                self, "ส่งออกสำเร็จ", f"บันทึกรายงานเรียบร้อยแล้วที่:\n{save_path}"
            )
        except PermissionError:
            QMessageBox.critical(
                self,
                "ไม่สามารถบันทึกไฟล์ได้",
                "ไม่สามารถเขียนไฟล์ได้ อาจเป็นเพราะไฟล์เปิดค้างอยู่ในโปรแกรมอื่น กรุณาปิดไฟล์แล้วลองใหม่อีกครั้ง",
            )
        except Exception as exc:
            QMessageBox.critical(
                self,
                "เกิดข้อผิดพลาดในการส่งออก",
                f"ไม่สามารถส่งออกรายงานได้:\n{exc}",
            )

    def _plain_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        lbl.setStyleSheet("border: none;")
        return lbl

    def _section_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet("font-weight: bold; font-size: 13px; color: #111827;")
        return lbl

    def _dict_list_to_table(self, rows: list[dict[str, Any]]) -> QTableWidget:
        keys = list(rows[0].keys())
        table = QTableWidget(len(rows), len(keys))
        table.setHorizontalHeaderLabels([str(k) for k in keys])
        for r, row_dict in enumerate(rows):
            for c, k in enumerate(keys):
                txt = format_cell_value(row_dict.get(k), key=str(k))
                table.setItem(r, c, QTableWidgetItem(txt))
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        table.horizontalHeader().setStretchLastSection(False)
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        table.setWordWrap(False)
        table.resizeColumnsToContents()
        for c in range(table.columnCount()):
            table.setColumnWidth(c, table.columnWidth(c) + 24)
        table.setMinimumHeight(min(40 + len(rows) * 30, 240))
        return table

    def _add_normality_plots(self, df: pd.DataFrame, cols: list[str]) -> None:
        try:
            prep = prepare_dataframe(df[cols], numeric_cols=cols)
            valid_cols = [c for c in cols if len(prep.df[c].dropna()) >= 2]
            if not valid_cols:
                return

            self.content_layout.addWidget(self._section_label("กราฟ Histogram และ Q-Q Plot"))
            fig = Figure(figsize=(8, 3.2 * len(valid_cols)), dpi=100)
            for idx, col in enumerate(valid_cols):
                arr = prep.df[col].dropna().to_numpy(dtype=float)

                ax_hist = fig.add_subplot(len(valid_cols), 2, idx * 2 + 1)
                ax_hist.hist(arr, bins="auto", color="#3B82F6", edgecolor="white", alpha=0.85)
                ax_hist.set_title(f"Histogram: {col}")

                ax_qq = fig.add_subplot(len(valid_cols), 2, idx * 2 + 2)
                sp_stats.probplot(arr, dist="norm", plot=ax_qq)
                ax_qq.set_title(f"Q-Q Plot: {col}")

            fig.tight_layout()
            canvas = FigureCanvasQTAgg(fig)
            canvas.setMinimumHeight(280 * len(valid_cols))
            self.content_layout.addWidget(canvas)
        except Exception:
            pass

    def _add_phase3_plots(self, result: StatResult, df: pd.DataFrame) -> None:
        """วาดกราฟสำหรับ Correlation และ Regression"""
        try:
            tname = result.test_name
            extra = result.extra

            if tname in ("Pearson Correlation", "Spearman Correlation"):
                x_name = extra.get("x_name")
                y_name = extra.get("y_name")
                if not x_name or not y_name:
                    return
                prep = prepare_dataframe(df[[x_name, y_name]], numeric_cols=[x_name, y_name])
                clean = prep.df.dropna()
                if clean.empty:
                    return
                self.content_layout.addWidget(self._section_label("กราฟการกระจาย (Scatter Plot)"))
                fig = Figure(figsize=(6, 3.6), dpi=100)
                ax = fig.add_subplot(1, 1, 1)
                ax.scatter(clean[x_name], clean[y_name], color="#3B82F6", alpha=0.8)
                ax.set_xlabel(x_name)
                ax.set_ylabel(y_name)
                ax.set_title(f"{tname}: {x_name} vs {y_name}")
                fig.tight_layout()
                canvas = FigureCanvasQTAgg(fig)
                canvas.setMinimumHeight(300)
                self.content_layout.addWidget(canvas)

            elif tname in ("Linear Regression", "Multiple Regression"):
                fitted = np.asarray(extra.get("fitted", []), dtype=float)
                residuals = np.asarray(extra.get("residuals", []), dtype=float)
                y_col = extra.get("y_col", "Y")
                x_cols = extra.get("x_cols", [])
                if len(fitted) == 0 or len(residuals) == 0:
                    return

                self.content_layout.addWidget(self._section_label("กราฟวิเคราะห์การถดถอย (Regression Plots)"))
                n_plots = 3 if (tname == "Linear Regression" and len(x_cols) == 1) else 2
                fig = Figure(figsize=(4.5 * n_plots, 3.4), dpi=100)
                plot_idx = 1

                if n_plots == 3:
                    x_col = x_cols[0]
                    prep = prepare_dataframe(df[[x_col, y_col]], numeric_cols=[x_col, y_col])
                    clean = prep.df.dropna()
                    ax_fit = fig.add_subplot(1, n_plots, plot_idx)
                    ax_fit.scatter(clean[x_col], clean[y_col], color="#3B82F6", alpha=0.8, label="Data")
                    order = np.argsort(clean[x_col].to_numpy(dtype=float))
                    ax_fit.plot(
                        clean[x_col].to_numpy(dtype=float)[order],
                        fitted[order],
                        color="#EF4444",
                        linewidth=2,
                        label="Fitted line",
                    )
                    ax_fit.set_xlabel(x_col)
                    ax_fit.set_ylabel(y_col)
                    ax_fit.set_title("Scatter & Fitted Line")
                    ax_fit.legend()
                    plot_idx += 1

                ax_res = fig.add_subplot(1, n_plots, plot_idx)
                ax_res.scatter(fitted, residuals, color="#10B981", alpha=0.8)
                ax_res.axhline(0, color="#6B7280", linestyle="--", linewidth=1)
                ax_res.set_xlabel("Fitted Values")
                ax_res.set_ylabel("Residuals")
                ax_res.set_title("Residuals vs Fitted")
                plot_idx += 1

                ax_qq = fig.add_subplot(1, n_plots, plot_idx)
                sp_stats.probplot(residuals, dist="norm", plot=ax_qq)
                ax_qq.set_title("Q-Q Plot of Residuals")

                fig.tight_layout()
                canvas = FigureCanvasQTAgg(fig)
                canvas.setMinimumHeight(300)
                self.content_layout.addWidget(canvas)

            elif tname == "Binary Logistic Regression":
                x_cols = extra.get("x_cols", [])
                y_col = extra.get("y_col", "Y")
                coefs = extra.get("coefficients", [])
                if len(x_cols) != 1 or len(coefs) < 2:
                    return
                x_col = x_cols[0]
                b0 = float(coefs[0]["coefficient"])
                b1 = float(coefs[1]["coefficient"])
                x_vals = pd.to_numeric(df[x_col], errors="coerce").dropna().to_numpy(dtype=float)
                if len(x_vals) == 0:
                    return
                x_grid = np.linspace(float(np.min(x_vals)), float(np.max(x_vals)), 200)
                probs = 1.0 / (1.0 + np.exp(-(b0 + b1 * x_grid)))

                self.content_layout.addWidget(self._section_label("กราฟความน่าจะเป็น (Logistic Probability Curve)"))
                fig = Figure(figsize=(6, 3.6), dpi=100)
                ax = fig.add_subplot(1, 1, 1)
                ax.plot(x_grid, probs, color="#2563EB", linewidth=2, label="P(Event)")
                ax.set_xlabel(x_col)
                ax.set_ylabel(f"P({y_col} = Event)")
                ax.set_ylim(-0.05, 1.05)
                ax.set_title(f"Binary Logistic Curve: {y_col} ~ {x_col}")
                ax.legend()
                fig.tight_layout()
                canvas = FigureCanvasQTAgg(fig)
                canvas.setMinimumHeight(300)
                self.content_layout.addWidget(canvas)
        except Exception:
            pass
