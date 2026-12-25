"""โมดูลสร้างโครงสร้างรายงานกลาง (Report) สำหรับแสดงผลและส่งออก (ไม่ใช้ PySide6)"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, Optional

import pandas as pd
from matplotlib.figure import Figure

from hypothesis_help.charts import build_figures
from hypothesis_help.explain import explain_result
from hypothesis_help.stats.base import StatResult

SECTION_TITLE = "title"
SECTION_HYPOTHESIS = "hypothesis"
SECTION_STATS = "stats"
SECTION_WARNINGS = "warnings"
SECTION_NORMALITY = "normality"
SECTION_EXPLAIN = "explain"
SECTION_TABLES = "tables"
SECTION_CHARTS = "charts"

ALL_SECTIONS: tuple[str, ...] = (
    SECTION_TITLE,
    SECTION_HYPOTHESIS,
    SECTION_STATS,
    SECTION_WARNINGS,
    SECTION_NORMALITY,
    SECTION_EXPLAIN,
    SECTION_TABLES,
    SECTION_CHARTS,
)

SECTION_LABELS: dict[str, str] = {
    SECTION_TITLE: "โจทย์ / ชื่อการทดสอบ",
    SECTION_HYPOTHESIS: "สมมติฐาน (H0 / H1)",
    SECTION_STATS: "ค่าสถิติและผลตัดสิน",
    SECTION_WARNINGS: "คำเตือน",
    SECTION_NORMALITY: "ผล Normality",
    SECTION_EXPLAIN: "คำอธิบายผล 6 หัวข้อ",
    SECTION_TABLES: "ตารางทั้งหมด",
    SECTION_CHARTS: "กราฟ",
}


def format_cell_value(val: Any, key: Optional[str] = None) -> str:
    """จัดรูปแบบค่าตัวเลขและค่าว่างให้เหมือนหน้าจอผลลัพธ์"""
    if isinstance(val, float):
        if key == "p_value" and val < 0.0001:
            return "< 0.0001"
        return f"{val:.4f}"
    if val is None:
        return "-"
    return str(val)


def format_p_value(p_value: Optional[float]) -> str:
    """จัดรูปแบบค่า p-value ให้เหมือนหน้าจอผลลัพธ์"""
    if p_value is None:
        return "-"
    if p_value < 0.0001:
        return "< 0.0001"
    return f"{p_value:.4f}"


@dataclass
class ReportTable:
    """ตารางข้อมูลในรายงาน"""

    title: str
    headers: list[str]
    rows: list[list[str]]


@dataclass
class Report:
    """โครงสร้างรายงานกลางสำหรับส่งออกหลายรูปแบบ"""

    test_name: str
    h0: str
    h1: str
    is_summary_only: bool
    statistic_str: str
    df_str: str
    p_value_str: str
    alpha_str: str
    decision_text: Optional[str]
    reject_h0: Optional[bool]
    effect_size_text: Optional[str]
    warnings: list[str] = field(default_factory=list)
    normality_lines: list[str] = field(default_factory=list)
    explanations: list[tuple[str, str]] = field(default_factory=list)
    extra_notes: list[str] = field(default_factory=list)
    tables: list[ReportTable] = field(default_factory=list)
    figures: list[tuple[str, Figure]] = field(default_factory=list)
    selected_sections: set[str] = field(default_factory=lambda: set(ALL_SECTIONS))

    def has_section(self, section: str) -> bool:
        return section in self.selected_sections


def _dict_list_to_report_table(title: str, rows: list[dict[str, Any]]) -> ReportTable:
    keys = list(rows[0].keys())
    headers = [str(k) for k in keys]
    formatted_rows: list[list[str]] = []
    for row_dict in rows:
        formatted_rows.append([format_cell_value(row_dict.get(k), key=str(k)) for k in keys])
    return ReportTable(title=title, headers=headers, rows=formatted_rows)


def build_report(
    result: StatResult,
    df: Optional[pd.DataFrame] = None,
    config: Optional[dict[str, Any]] = None,
    selected_sections: Optional[Iterable[str]] = None,
) -> Report:
    """สร้าง Report จาก StatResult, DataFrame และ config"""
    is_summary_only = result.p_value is None and result.h0 == "-" and result.h1 == "-"
    stat_str = f"{result.statistic:.4f}" if result.statistic is not None else "-"
    p_str = format_p_value(result.p_value)
    df_str = str(result.df) if result.df is not None else "-"
    alpha_str = str(result.alpha)

    decision_text: Optional[str] = None
    if result.reject_h0 is not None:
        decision_text = (
            "สรุปผล: Reject H0 (ปฏิเสธสมมติฐานว่าง — มีนัยสำคัญทางสถิติ)"
            if result.reject_h0
            else "สรุปผล: Fail to Reject H0 (ไม่ปฏิเสธสมมติฐานว่าง)"
        )

    effect_size_text: Optional[str] = None
    if result.effect_size is not None:
        effect_size_text = f"{result.effect_size_name}: {result.effect_size:.4f}"

    normality_lines: list[str] = []
    if result.normality:
        rec_test = result.normality.get("recommended_test")
        reason = result.normality.get("reason", "")
        per_group_norm = result.normality.get("per_group", [])
        cannot_conclude = bool(per_group_norm) and any(
            g.get("ad_p") is None for g in per_group_norm
        )
        if cannot_conclude:
            is_normal = None
        else:
            is_normal = result.normality.get("all_normal", result.normality.get("is_normal"))
        status_txt = (
            "ข้อมูลมีการแจกแจงปกติ (Normal)"
            if is_normal is True
            else ("ข้อมูลไม่เป็นการแจกแจงปกติ (Non-Normal)" if is_normal is False else "ไม่สามารถสรุปได้")
        )
        normality_lines.append(f"สถานะ: {status_txt}")
        if rec_test:
            normality_lines.append(f"การทดสอบที่แนะนำ: {rec_test}")
        if reason:
            normality_lines.append(f"เหตุผล: {reason}")

    explanations = explain_result(result, config)

    tables: list[ReportTable] = []
    extra_notes: list[str] = []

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
        tables.append(_dict_list_to_report_table("ผลการทดสอบ Normality รายคอลัมน์", norm_rows))

    if result.group_summaries:
        tables.append(
            _dict_list_to_report_table("ตารางค่าสรุปรายกลุ่ม / รายละเอียด", result.group_summaries)
        )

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
            tables.append(_dict_list_to_report_table("ตารางค่ามาตรฐาน (Z-score รายค่า)", z_rows))

    if result.posthoc:
        tables.append(_dict_list_to_report_table("ผลการเปรียบเทียบรายคู่ (Post-hoc)", result.posthoc))

    if result.extra:
        if "ci_low" in result.extra and result.extra.get("ci_low") is not None:
            ci_l = result.extra["ci_low"]
            ci_h = result.extra["ci_high"]
            extra_notes.append(f"95% Confidence Interval ของ r: ({ci_l:.4f}, {ci_h:.4f})")

        if "equation" in result.extra:
            extra_notes.append(f"สมการถดถอย (Regression Equation): {result.extra['equation']}")

        if "model_stats" in result.extra:
            tables.append(
                _dict_list_to_report_table("สรุปโมเดล (Model Summary)", [result.extra["model_stats"]])
            )

        if "coefficients" in result.extra and result.extra["coefficients"]:
            tables.append(
                _dict_list_to_report_table("ตารางสัมประสิทธิ์ (Coefficients)", result.extra["coefficients"])
            )

        if "confusion" in result.extra and result.extra["confusion"]:
            tables.append(
                _dict_list_to_report_table("ตาราง Confusion Matrix (Cutoff = 0.5)", result.extra["confusion"])
            )

    figures = build_figures(result, df, config)
    sec_set = set(selected_sections) if selected_sections is not None else set(ALL_SECTIONS)

    return Report(
        test_name=result.test_name,
        h0=result.h0,
        h1=result.h1,
        is_summary_only=is_summary_only,
        statistic_str=stat_str,
        df_str=df_str,
        p_value_str=p_str,
        alpha_str=alpha_str,
        decision_text=decision_text,
        reject_h0=result.reject_h0,
        effect_size_text=effect_size_text,
        warnings=list(result.warnings),
        normality_lines=normality_lines,
        explanations=explanations,
        extra_notes=extra_notes,
        tables=tables,
        figures=figures,
        selected_sections=sec_set,
    )
