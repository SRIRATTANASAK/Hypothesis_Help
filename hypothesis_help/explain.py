"""ระบบช่วยอธิบายผลลัพธ์ทางสถิติเป็นภาษาไทยแบบ offline (ห้าม import PySide6)"""

from __future__ import annotations

import math
from typing import Any, Optional

from hypothesis_help.stats.base import StatResult


def _is_valid_number(val: Any) -> bool:
    if val is None or isinstance(val, bool):
        return False
    try:
        return not math.isnan(float(val))
    except (TypeError, ValueError):
        return False


def _fmt_p(p_val: float) -> str:
    return "p < 0.0001" if p_val < 0.0001 else f"p = {p_val:.4f}"


def _fmt_num(val: float) -> str:
    return f"{val:.4g}"


def _fmt_cols(cols: Any) -> str:
    if not cols:
        return ""
    if isinstance(cols, (list, tuple)):
        items = [str(c) for c in cols if c is not None and str(c).strip()]
        return ", ".join(items)
    return str(cols)


def _get_col_context(result: StatResult, config: Optional[dict[str, Any]]) -> dict[str, str]:
    cfg = config or {}
    extra = result.extra or {}
    groups = [
        str(g.get("group"))
        for g in (result.group_summaries or [])
        if isinstance(g, dict) and g.get("group") is not None
    ]
    real_groups = [g for g in groups if g != "Sample"]

    raw_y_col = cfg.get("y_col") or extra.get("y_col") or extra.get("variable")
    if not raw_y_col and len(real_groups) == 1:
        raw_y_col = real_groups[0]
    y_col = str(raw_y_col) if raw_y_col else "ตัวแปรผลลัพธ์"

    raw_group_col = cfg.get("group_col") or extra.get("group_col")
    group_col = str(raw_group_col) if raw_group_col else "ตัวแปรกลุ่ม"

    raw_x_cols = cfg.get("x_cols") or extra.get("x_cols")
    x_cols = _fmt_cols(raw_x_cols) or "ตัวแปรทำนาย"

    raw_y_cols = cfg.get("y_cols") or extra.get("y_cols")
    y_cols = _fmt_cols(raw_y_cols) or "ตัวแปรตามหลายตัว"

    row_col = str(cfg.get("row_col")) if cfg.get("row_col") else "ตัวแปรแถว"
    col_col = str(cfg.get("col_col")) if cfg.get("col_col") else "ตัวแปรคอลัมน์"
    count_col = str(cfg.get("count_col")) if cfg.get("count_col") else "คอลัมน์จำนวน"
    exposure_col = str(cfg.get("exposure_col")) if cfg.get("exposure_col") else "คอลัมน์ Exposure"
    target = str(cfg.get("target")) if cfg.get("target") is not None else "ค่าเป้าหมาย"

    raw_event = cfg.get("event_value")
    if raw_event is None:
        raw_event = extra.get("event_value")
    event_value = str(raw_event) if raw_event is not None else "ค่า Event"

    raw_cols = cfg.get("cols") or cfg.get("group_cols")
    if not raw_cols and extra.get("x_name") and extra.get("y_name"):
        raw_cols = [extra["x_name"], extra["y_name"]]
    if not raw_cols and real_groups:
        raw_cols = real_groups
    if not raw_cols and raw_y_cols:
        raw_cols = raw_y_cols
    if not raw_cols and cfg.get("row_col") and cfg.get("col_col"):
        raw_cols = [cfg["row_col"], cfg["col_col"]]
    if not raw_cols and raw_y_col:
        raw_cols = [raw_y_col]
    cols = _fmt_cols(raw_cols) or "ตัวแปรที่เลือก"

    if real_groups:
        group_names = ", ".join(real_groups)
    elif cfg.get("row_col") and cfg.get("col_col"):
        group_names = f"{row_col} และ {col_col}"
    elif raw_y_cols:
        group_names = y_cols
    elif raw_y_col:
        group_names = y_col
    elif cfg.get("count_col") and cfg.get("exposure_col"):
        group_names = f"{count_col} ต่อ {exposure_col}"
    else:
        group_names = cols

    return {
        "y_col": y_col,
        "group_col": group_col,
        "cols": cols,
        "x_cols": x_cols,
        "y_cols": y_cols,
        "row_col": row_col,
        "col_col": col_col,
        "count_col": count_col,
        "exposure_col": exposure_col,
        "target": target,
        "event_value": event_value,
        "group_names": group_names,
    }


def _explain_why(result: StatResult, ctx: dict[str, str]) -> str:
    test_name = result.test_name
    wilcoxon_why = (
        f"เป็นการทดสอบแบบ Nonparametric ใช้เปรียบเทียบค่ามัธยฐานของ {ctx['cols']} แบบจับคู่ เมื่อข้อมูลไม่ปกติ"
        if len(result.group_summaries or []) == 2 or ctx["target"] == "ค่าเป้าหมาย"
        else f"เป็นการทดสอบแบบ Nonparametric ใช้เปรียบเทียบค่ามัธยฐานของ {ctx['y_col']} เทียบค่าเป้าหมาย ({ctx['target']}) เมื่อข้อมูลไม่ปกติ"
    )
    mapping = {
        "1 t-Test": f"ใช้ทดสอบว่าค่าเฉลี่ยของ {ctx['y_col']} แตกต่างจากค่าเป้าหมาย ({ctx['target']}) หรือไม่ เหมาะกับข้อมูลตัวเลข 1 กลุ่มที่ใกล้เคียงการแจกแจงปกติ",
        "2 t-Test": f"ใช้เปรียบเทียบค่าเฉลี่ยของ {ctx['group_names']} ระหว่าง 2 กลุ่มอิสระ เมื่อข้อมูลใกล้เคียงการแจกแจงปกติและความแปรปรวนใกล้เคียงกัน",
        "Welch's t-Test": f"ใช้เปรียบเทียบค่าเฉลี่ยของ {ctx['group_names']} ระหว่าง 2 กลุ่มอิสระ โดยไม่ต้องสมมติว่าความแปรปรวนของทั้งสองกลุ่มเท่ากัน",
        "Paired t-Test": f"ใช้เปรียบเทียบค่าเฉลี่ยของ {ctx['cols']} ซึ่งเป็นข้อมูลที่จับคู่กันหรือวัดซ้ำ 2 ครั้งในหน่วยตัวอย่างเดียวกัน",
        "One-way ANOVA": f"ใช้เปรียบเทียบค่าเฉลี่ยของ {ctx['group_names']} ที่มีมากกว่า 2 กลุ่มอิสระพร้อมกัน เพื่อลดความคลาดเคลื่อนจากการทดสอบหลายคู่",
        "Welch ANOVA": f"ใช้เปรียบเทียบค่าเฉลี่ยของ {ctx['group_names']} ที่มีมากกว่า 2 กลุ่มอิสระ เมื่อความแปรปรวนของแต่ละกลุ่มไม่เท่ากัน",
        "Repeated Measures ANOVA": f"ใช้เปรียบเทียบค่าเฉลี่ยของ {ctx['cols']} ที่วัดซ้ำมากกว่า 2 ครั้งในหน่วยตัวอย่างเดียวกัน",
        "MANOVA": f"ใช้เปรียบเทียบค่าเฉลี่ยของตัวแปรตามหลายตัว ({ctx['y_cols']}) พร้อมกันระหว่างกลุ่มของ {ctx['group_col']}",
        "F-Test": f"ใช้เปรียบเทียบความแปรปรวนของ {ctx['group_names']} ระหว่าง 2 กลุ่มอิสระ เมื่อข้อมูลทั้งสองกลุ่มใกล้เคียงการแจกแจงปกติ",
        "Levene's Test": f"ใช้ทดสอบว่าความแปรปรวนของ {ctx['group_names']} ตั้งแต่ 2 กลุ่มขึ้นไปเท่ากันหรือไม่ โดยทนทานต่อข้อมูลที่ไม่ปกติ",
        "Normality Test (Anderson-Darling, Shapiro-Wilk)": f"ใช้ตรวจสอบว่าข้อมูลของ {ctx['cols']} มีการแจกแจงใกล้เคียงปกติ (Normal Distribution) หรือไม่",
        "Descriptive Statistics (Mean, Median, SD, Variance, Range, IQR, Z-score)": f"ใช้สรุปภาพรวมการกระจายและค่ากลางของ {ctx['y_col']} โดยไม่มีการทดสอบสมมติฐาน",
        "Wilcoxon Signed-Rank Test": wilcoxon_why,
        "Mann-Whitney U Test": f"เป็นการทดสอบแบบ Nonparametric ใช้เปรียบเทียบการกระจาย/ค่ากลางของ {ctx['group_names']} ระหว่าง 2 กลุ่มอิสระ เมื่อข้อมูลไม่ปกติ",
        "Kruskal-Wallis Test": f"เป็นการทดสอบแบบ Nonparametric ใช้เปรียบเทียบ {ctx['group_names']} ตั้งแต่ 3 กลุ่มอิสระขึ้นไป เมื่อข้อมูลไม่ปกติ",
        "Friedman Test": f"เป็นการทดสอบแบบ Nonparametric ใช้เปรียบเทียบ {ctx['cols']} ที่วัดซ้ำตั้งแต่ 3 ครั้งขึ้นไปในหน่วยตัวอย่างเดียวกัน",
        "1 Proportion (Binomial)": f"ใช้ทดสอบว่าสัดส่วนของเหตุการณ์ '{ctx['event_value']}' ใน {ctx['y_col']} แตกต่างจากค่าเป้าหมาย ({ctx['target']}) หรือไม่",
        "2 Proportions": f"ใช้เปรียบเทียบสัดส่วนของเหตุการณ์ '{ctx['event_value']}' ใน {ctx['y_col']} ระหว่าง 2 กลุ่มของ {ctx['group_col']}",
        "Chi-Square Test": f"ใช้ทดสอบความสัมพันธ์หรือความเป็นอิสระระหว่างตัวแปรเชิงกลุ่ม {ctx['row_col']} และ {ctx['col_col']}",
        "Fisher's Exact Test": f"ใช้ทดสอบความสัมพันธ์ในตาราง 2x2 ระหว่าง {ctx['row_col']} และ {ctx['col_col']} เหมาะเมื่อความถี่คาดหมายมีค่าน้อย",
        "McNemar's Test": f"ใช้เปรียบเทียบสัดส่วนของเหตุการณ์ '{ctx['event_value']}' ในข้อมูลจับคู่ 2 ครั้ง ({ctx['cols']})",
        "Cochran's Q Test": f"ใช้เปรียบเทียบสัดส่วนของเหตุการณ์ '{ctx['event_value']}' ในข้อมูลวัดซ้ำตั้งแต่ 3 ครั้งขึ้นไป ({ctx['cols']})",
        "1-Sample Poisson Rate": f"ใช้ทดสอบว่าอัตราการเกิดเหตุการณ์ ({ctx['count_col']} ต่อ {ctx['exposure_col']}) แตกต่างจากอัตราเป้าหมาย ({ctx['target']}) หรือไม่",
        "2-Sample Poisson Rate": f"ใช้เปรียบเทียบอัตราการเกิดเหตุการณ์ ({ctx['count_col']} ต่อ {ctx['exposure_col']}) ระหว่าง 2 กลุ่มของ {ctx['group_col']}",
        "Frequency Table": f"ใช้สรุปจำนวนความถี่ของแต่ละหมวดหมู่ใน {ctx['y_col']} โดยไม่มีการทดสอบสมมติฐาน",
        "Frequency Table (Percent, Proportion)": f"ใช้สรุปความถี่ ร้อยละ และสัดส่วนของแต่ละหมวดหมู่ใน {ctx['y_col']} โดยไม่มีการทดสอบสมมติฐาน",
        "Pearson Correlation": f"ใช้วัดความสัมพันธ์เชิงเส้นตรงระหว่างตัวแปรตัวเลข 2 ตัว ({ctx['cols']}) เมื่อข้อมูลใกล้เคียงการแจกแจงปกติ",
        "Spearman Correlation": f"ใช้วัดความสัมพันธ์แบบอันดับ (Monotonic) ระหว่าง {ctx['cols']} เหมาะเมื่อข้อมูลไม่ปกติหรือเป็นข้อมูลอันดับ",
        "Linear Regression": f"ใช้สร้างสมการทำนายค่า {ctx['y_col']} จากตัวแปรทำนาย 1 ตัว ({ctx['x_cols']})",
        "Multiple Regression": f"ใช้สร้างสมการทำนายค่า {ctx['y_col']} จากตัวแปรทำนายหลายตัว ({ctx['x_cols']})",
        "Binary Logistic Regression": f"ใช้ทำนายโอกาสเกิดเหตุการณ์ '{ctx['event_value']}' ใน {ctx['y_col']} จากตัวแปรทำนาย ({ctx['x_cols']})",
        "Multinomial Logistic Regression": f"ใช้ทำนายความน่าจะเป็นของหมวดหมู่ใน {ctx['y_col']} (มากกว่า 2 หมวด) จากตัวแปรทำนาย ({ctx['x_cols']})",
    }
    return mapping.get(test_name, f"ใช้การทดสอบ {test_name} เพื่อวิเคราะห์ข้อมูล {ctx['group_names']} ตามลักษณะข้อมูลที่เลือก")


def _explain_hypotheses(result: StatResult) -> str:
    if result.p_value is None and (not result.h0 or result.h0 == "-"):
        return "ไม่มีการทดสอบสมมติฐาน (เป็นการสรุปข้อมูลเชิงพรรณนา / ตรวจสอบข้อตกลงเบื้องต้น)"
    h0 = result.h0 if result.h0 and result.h0 != "-" else "ไม่มี"
    h1 = result.h1 if result.h1 and result.h1 != "-" else "ไม่มี"
    return f"H0 (สมมติฐานว่าง): {h0}\nH1 (สมมติฐานทางเลือก): {h1}"


def _explain_assumptions(result: StatResult) -> str:
    parts: list[str] = []
    if result.normality:
        norm = result.normality
        per_group = norm.get("per_group")
        has_untested = isinstance(per_group, list) and any(
            isinstance(g, dict) and not _is_valid_number(g.get("ad_p"))
            for g in per_group
        )
        if "all_normal" in norm:
            norm_flag = norm.get("all_normal")
        else:
            norm_flag = norm.get("is_normal")

        if has_untested or norm_flag is None:
            status = "ไม่สามารถสรุปการแจกแจงปกติได้"
        elif norm_flag:
            status = "ไม่พบหลักฐานว่าผิดจากการแจกแจงปกติ"
        else:
            status = "พบว่าข้อมูลเบี่ยงเบนจากการแจกแจงปกติ"

        reason = norm.get("reason")
        rec = norm.get("recommended_test")
        line = f"• การตรวจ Normality: {status}"
        if reason:
            line += f" ({reason})"
        if rec and rec != result.test_name:
            line += f" — โปรแกรมแนะนำ: {rec}"
        parts.append(line)
    elif result.test_name == "Normality Test (Anderson-Darling, Shapiro-Wilk)":
        extra = result.extra or {}
        per_group = extra.get("per_group")
        if isinstance(per_group, list) and per_group:
            for g in per_group:
                if not isinstance(g, dict):
                    continue
                g_name = str(g.get("group") or "กลุ่ม")
                ad_p = g.get("ad_p")
                sw_p = g.get("sw_p")
                if not _is_valid_number(ad_p):
                    g_status = "ไม่สามารถสรุปการแจกแจงปกติได้"
                elif g.get("is_normal"):
                    g_status = "ไม่พบหลักฐานว่าผิดจากการแจกแจงปกติ"
                else:
                    g_status = "พบว่าข้อมูลเบี่ยงเบนจากการแจกแจงปกติ"
                p_details: list[str] = []
                if _is_valid_number(ad_p):
                    p_details.append(f"AD {_fmt_p(float(ad_p))}")
                if _is_valid_number(sw_p):
                    p_details.append(f"SW {_fmt_p(float(sw_p))}")
                detail_str = f" ({', '.join(p_details)})" if p_details else ""
                parts.append(f"• การตรวจ Normality ของ {g_name}: {g_status}{detail_str}")
        else:
            parts.append("• การตรวจ Normality: ไม่สามารถสรุปการแจกแจงปกติได้")
    else:
        parts.append("• โปรแกรมไม่ได้ตรวจการแจกแจงปกติ (Normality) สำหรับการทดสอบนี้")

    if result.warnings:
        for w in result.warnings:
            if w and str(w).strip():
                parts.append(f"• คำเตือนจากระบบ: {w}")

    parts.append(
        "• สิ่งที่โปรแกรมไม่ได้ตรวจสอบอัตโนมัติ: ความเป็นอิสระของข้อมูล (Independence of observations) "
        "และความเหมาะสมของการสุ่มตัวอย่าง ผู้ใช้ต้องตรวจสอบจากกระบวนการเก็บข้อมูล"
    )
    return "\n".join(parts)


def _explain_p_value(result: StatResult) -> str:
    if result.p_value is None or (isinstance(result.p_value, float) and math.isnan(result.p_value)):
        return "การทดสอบนี้ไม่มีค่า p-value สำหรับตัดสินสมมติฐาน"
    p_str = _fmt_p(float(result.p_value))
    if result.reject_h0:
        return f"{p_str} น้อยกว่า α = {result.alpha} จึงปฏิเสธ H0 (พบความแตกต่างหรือความสัมพันธ์อย่างมีนัยสำคัญทางสถิติ)"
    return (
        f"{p_str} มากกว่าหรือเท่ากับ α = {result.alpha} จึงไม่ปฏิเสธ H0 — "
        "หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่ามีความแตกต่างหรือความสัมพันธ์ตาม H1 (ไม่ได้แปลว่า H0 เป็นจริง)"
    )


def _cohen_level(val: float, t1: float, t2: float, t3: float) -> str:
    if val < t1:
        return "เล็กมาก (น้อยกว่าเกณฑ์เล็ก)"
    if val < t2:
        return "เล็ก"
    if val < t3:
        return "ปานกลาง"
    return "ใหญ่"


def _explain_effect_size(result: StatResult) -> str:
    es = result.effect_size
    name = (result.effect_size_name or "").strip()
    if es is None or not name or (isinstance(es, float) and math.isnan(es)):
        return "ไม่มีการคำนวณขนาดอิทธิพลสำหรับการทดสอบนี้"

    val = float(es)
    abs_val = abs(val)
    lower_name = name.lower()

    if "mcfadden" in lower_name:
        return f"{name} = {val:.4f} (McFadden R² ไม่ใช่สัดส่วนความแปรปรวนที่อธิบายได้ แต่เป็นค่า pseudo-R² สำหรับประเมินความเหมาะสมของโมเดล logistic)"
    if "r²" in lower_name or "r^2" in lower_name or lower_name == "r2":
        return f"{name} = {val:.4f} (อธิบายว่าเป็นสัดส่วนความแปรปรวนของตัวแปรตามที่โมเดลอธิบายได้ คิดเป็น {val * 100:.2f}%)"
    if "cramér" in lower_name or "cramer" in lower_name:
        return f"{name} = {val:.4f} (แสดงค่าขนาดความสัมพันธ์เชิงหมวดหมู่โดยไม่จัดระดับ)"

    if "partial eta" in lower_name or "eta squared" in lower_name or "eta²" in lower_name:
        lvl = _cohen_level(abs_val, 0.01, 0.06, 0.14)
        return f"{name} = {val:.4f} — ระดับขนาดอิทธิพล: {lvl} (อ้างอิงเกณฑ์ทั่วไปของ Cohen: 0.01 / 0.06 / 0.14)"
    if lower_name in {"cohen's d", "d"} or "cohen's d" in lower_name:
        lvl = _cohen_level(abs_val, 0.2, 0.5, 0.8)
        return f"{name} = {val:.4f} — ระดับขนาดอิทธิพล: {lvl} (อ้างอิงเกณฑ์ทั่วไปของ Cohen: 0.2 / 0.5 / 0.8)"
    if lower_name in {"r", "pearson r", "rho", "spearman rho", "phi", "φ"} or "phi" in lower_name:
        lvl = _cohen_level(abs_val, 0.1, 0.3, 0.5)
        return f"{name} = {val:.4f} — ระดับขนาดอิทธิพล: {lvl} (อ้างอิงเกณฑ์ทั่วไปของ Cohen: 0.1 / 0.3 / 0.5)"

    return f"{name} = {val:.4f}"


def _group_names_list(result: StatResult) -> list[str]:
    return [
        str(g.get("group"))
        for g in (result.group_summaries or [])
        if isinstance(g, dict) and g.get("group") is not None and str(g.get("group")) != "Sample"
    ]


def _pair_names(result: StatResult, fallback_cols: str) -> tuple[str, str]:
    names = _group_names_list(result)
    if len(names) >= 2:
        return names[0], names[1]
    parts = [p.strip() for p in fallback_cols.split(",") if p.strip()]
    if len(parts) >= 2:
        return parts[0], parts[1]
    return fallback_cols, ""


def _compare_two_summaries(
    result: StatResult,
    key: str,
    metric_label: str,
    group_prefix: str = "กลุ่ม ",
) -> str:
    summaries = result.group_summaries or []
    if len(summaries) != 2:
        return ""
    g1, g2 = summaries[0], summaries[1]
    if not (isinstance(g1, dict) and isinstance(g2, dict)):
        return ""
    v1, v2 = g1.get(key), g2.get(key)
    n1, n2 = g1.get("group"), g2.get("group")
    if not (_is_valid_number(v1) and _is_valid_number(v2) and n1 is not None and n2 is not None):
        return ""
    f1, f2 = float(v1), float(v2)
    if group_prefix:
        label1 = f"{group_prefix}{n1}"
        label2 = f"{group_prefix}{n2}"
        if f1 > f2:
            return f" โดย{label1} มี{metric_label}สูงกว่า{label2} ({_fmt_num(f1)} เทียบกับ {_fmt_num(f2)})"
        if f2 > f1:
            return f" โดย{label2} มี{metric_label}สูงกว่า{label1} ({_fmt_num(f2)} เทียบกับ {_fmt_num(f1)})"
        return ""
    if f1 > f2:
        return f" โดย {n1} มี{metric_label}สูงกว่า {n2} ({_fmt_num(f1)} เทียบกับ {_fmt_num(f2)})"
    if f2 > f1:
        return f" โดย {n2} มี{metric_label}สูงกว่า {n1} ({_fmt_num(f2)} เทียบกับ {_fmt_num(f1)})"
    return ""


def _compare_two_variances(result: StatResult) -> str:
    summaries = result.group_summaries or []
    if len(summaries) != 2:
        return ""
    g1, g2 = summaries[0], summaries[1]
    if not (isinstance(g1, dict) and isinstance(g2, dict)):
        return ""
    sd1, sd2 = g1.get("sd"), g2.get("sd")
    n1, n2 = g1.get("group"), g2.get("group")
    if not (_is_valid_number(sd1) and _is_valid_number(sd2) and n1 is not None and n2 is not None):
        return ""
    v1, v2 = float(sd1) ** 2, float(sd2) ** 2
    if v1 > v2:
        return f" โดยกลุ่ม {n1} มีความแปรปรวนสูงกว่ากลุ่ม {n2} ({_fmt_num(v1)} เทียบกับ {_fmt_num(v2)})"
    if v2 > v1:
        return f" โดยกลุ่ม {n2} มีความแปรปรวนสูงกว่ากลุ่ม {n1} ({_fmt_num(v2)} เทียบกับ {_fmt_num(v1)})"
    return ""


def _compare_one_to_target(
    result: StatResult,
    key: str,
    metric_label: str,
    target_str: str,
) -> str:
    summaries = result.group_summaries or []
    if len(summaries) != 1 or not isinstance(summaries[0], dict):
        return ""
    val = summaries[0].get(key)
    if not (_is_valid_number(val) and _is_valid_number(target_str)):
        return ""
    fv, ft = float(val), float(target_str)
    if fv > ft:
        return f" โดย{metric_label} ({_fmt_num(fv)}) สูงกว่าค่าเป้าหมาย ({target_str})"
    if fv < ft:
        return f" โดย{metric_label} ({_fmt_num(fv)}) ต่ำกว่าค่าเป้าหมาย ({target_str})"
    return ""


def _with_y_prefix(y_col: str, groups_label: str) -> str:
    if y_col and y_col != "ตัวแปรผลลัพธ์":
        sep = "ระหว่าง" if groups_label.startswith("กลุ่ม") else "ระหว่าง "
        return f"{y_col} {sep}{groups_label}"
    return groups_label


def _explain_conclusion(result: StatResult, ctx: dict[str, str]) -> str:
    test_name = result.test_name
    alpha = result.alpha
    rejected = bool(result.reject_h0)

    if test_name == "1 t-Test":
        if rejected:
            dir_text = _compare_one_to_target(result, "mean", "ค่าเฉลี่ย", ctx["target"])
            conclusion = f"สรุปผล: ค่าเฉลี่ยของ {ctx['y_col']} แตกต่างจากค่าเป้าหมาย ({ctx['target']}) อย่างมีนัยสำคัญทางสถิติที่ α = {alpha}{dir_text}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าค่าเฉลี่ยของ {ctx['y_col']} แตกต่างจากค่าเป้าหมาย ({ctx['target']}) ที่ α = {alpha}"

    elif test_name in {"2 t-Test", "Welch's t-Test"}:
        g1, g2 = _pair_names(result, ctx["group_names"])
        pair_label = f"{g1} และ {g2}" if g2 else g1
        target_label = _with_y_prefix(ctx["y_col"], pair_label)
        if rejected:
            dir_text = _compare_two_summaries(result, "mean", "ค่าเฉลี่ย")
            conclusion = f"สรุปผล: ค่าเฉลี่ยของ {target_label} แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}{dir_text}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าค่าเฉลี่ยของ {target_label} แตกต่างกันที่ α = {alpha}"

    elif test_name == "Paired t-Test":
        c1, c2 = _pair_names(result, ctx["cols"])
        pair_label = f"{c1} และ {c2}" if c2 else ctx["cols"]
        if rejected:
            dir_text = _compare_two_summaries(result, "mean", "ค่าเฉลี่ย", group_prefix="")
            conclusion = f"สรุปผล: ค่าเฉลี่ยแบบจับคู่ระหว่าง {pair_label} แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}{dir_text}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าค่าเฉลี่ยแบบจับคู่ระหว่าง {pair_label} แตกต่างกันที่ α = {alpha}"

    elif test_name in {"One-way ANOVA", "Welch ANOVA"}:
        target_label = _with_y_prefix(ctx["y_col"], f"กลุ่ม ({ctx['group_names']})")
        if rejected:
            conclusion = f"สรุปผล: ค่าเฉลี่ยของ {target_label} มีอย่างน้อย 1 คู่ที่แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าค่าเฉลี่ยของ {target_label} แตกต่างกันที่ α = {alpha}"

    elif test_name == "Repeated Measures ANOVA":
        if rejected:
            conclusion = f"สรุปผล: ค่าเฉลี่ยของการวัดซ้ำใน {ctx['cols']} มีอย่างน้อย 1 คู่ที่แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าค่าเฉลี่ยของการวัดซ้ำใน {ctx['cols']} แตกต่างกันที่ α = {alpha}"

    elif test_name == "MANOVA":
        if rejected:
            conclusion = f"สรุปผล: ค่าเฉลี่ยร่วมของ {ctx['y_cols']} ระหว่างกลุ่มของ {ctx['group_col']} มีอย่างน้อย 1 กลุ่มที่แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าค่าเฉลี่ยร่วมของ {ctx['y_cols']} ระหว่างกลุ่มของ {ctx['group_col']} แตกต่างกันที่ α = {alpha}"

    elif test_name == "F-Test":
        g1, g2 = _pair_names(result, ctx["group_names"])
        pair_label = f"{g1} และ {g2}" if g2 else g1
        target_label = _with_y_prefix(ctx["y_col"], pair_label)
        if rejected:
            dir_text = _compare_two_variances(result)
            conclusion = f"สรุปผล: ความแปรปรวนของ {target_label} แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}{dir_text}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าความแปรปรวนของ {target_label} แตกต่างกันที่ α = {alpha}"

    elif test_name == "Levene's Test":
        target_label = _with_y_prefix(ctx["y_col"], f"กลุ่ม ({ctx['group_names']})")
        if rejected:
            conclusion = f"สรุปผล: ความแปรปรวนของ {target_label} มีอย่างน้อย 1 คู่ที่แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าความแปรปรวนของ {target_label} แตกต่างกันที่ α = {alpha}"

    elif test_name == "Normality Test (Anderson-Darling, Shapiro-Wilk)":
        extra = result.extra or {}
        per_group = extra.get("per_group")
        has_untested = isinstance(per_group, list) and any(
            isinstance(g, dict) and not _is_valid_number(g.get("ad_p"))
            for g in per_group
        )
        if has_untested or result.reject_h0 is None:
            conclusion = f"สรุปผล: ไม่สามารถสรุปได้ว่าข้อมูลของ {ctx['cols']} เบี่ยงเบนจากการแจกแจงปกติหรือไม่"
        elif rejected:
            conclusion = f"สรุปผล: พบหลักฐานว่าข้อมูลของ {ctx['cols']} เบี่ยงเบนจากการแจกแจงปกติอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าข้อมูลของ {ctx['cols']} เบี่ยงเบนจากการแจกแจงปกติที่ α = {alpha}"

    elif test_name == "Descriptive Statistics (Mean, Median, SD, Variance, Range, IQR, Z-score)":
        summaries = result.group_summaries or []
        if summaries and isinstance(summaries[0], dict):
            s0 = summaries[0]
            mean_v, med_v, sd_v = s0.get("mean"), s0.get("median"), s0.get("sd")
            if _is_valid_number(mean_v) and _is_valid_number(med_v) and _is_valid_number(sd_v):
                conclusion = (
                    f"สรุปผล: ได้สรุปค่าสถิติเชิงพรรณนาของ {ctx['y_col']} แล้ว "
                    f"(ค่าเฉลี่ย = {_fmt_num(float(mean_v))}, มัธยฐาน = {_fmt_num(float(med_v))}, "
                    f"SD = {_fmt_num(float(sd_v))}) โดยไม่มีการทดสอบสมมติฐาน"
                )
            else:
                conclusion = f"สรุปผล: ได้สรุปค่าสถิติเชิงพรรณนาของ {ctx['y_col']} เรียบร้อยแล้ว โดยไม่มีการทดสอบสมมติฐาน"
        else:
            conclusion = f"สรุปผล: ได้สรุปค่าสถิติเชิงพรรณนาของ {ctx['y_col']} เรียบร้อยแล้ว โดยไม่มีการทดสอบสมมติฐาน"

    elif test_name == "Wilcoxon Signed-Rank Test":
        if len(result.group_summaries or []) == 2:
            c1, c2 = _pair_names(result, ctx["cols"])
            pair_label = f"{c1} และ {c2}" if c2 else ctx["cols"]
            if rejected:
                dir_text = _compare_two_summaries(result, "median", "ค่ามัธยฐาน", group_prefix="")
                conclusion = f"สรุปผล: ค่ามัธยฐานและอันดับของผลต่างแบบจับคู่ระหว่าง {pair_label} แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}{dir_text}"
            else:
                conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าค่ามัธยฐานหรืออันดับแบบจับคู่ระหว่าง {pair_label} แตกต่างกันที่ α = {alpha}"
        else:
            if rejected:
                dir_text = _compare_one_to_target(result, "median", "ค่ามัธยฐาน", ctx["target"])
                conclusion = f"สรุปผล: ค่ามัธยฐานของ {ctx['y_col']} แตกต่างจากค่าเป้าหมาย ({ctx['target']}) อย่างมีนัยสำคัญทางสถิติที่ α = {alpha}{dir_text}"
            else:
                conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าค่ามัธยฐานของ {ctx['y_col']} แตกต่างจากค่าเป้าหมาย ({ctx['target']}) ที่ α = {alpha}"

    elif test_name == "Mann-Whitney U Test":
        g1, g2 = _pair_names(result, ctx["group_names"])
        pair_label = f"{g1} และ {g2}" if g2 else g1
        target_label = _with_y_prefix(ctx["y_col"], pair_label)
        if rejected:
            dir_text = _compare_two_summaries(result, "median", "ค่ามัธยฐาน")
            conclusion = f"สรุปผล: การแจกแจงอันดับและค่ามัธยฐานของ {target_label} แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}{dir_text}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าการแจกแจงอันดับหรือค่ามัธยฐานของ {target_label} แตกต่างกันที่ α = {alpha}"

    elif test_name == "Kruskal-Wallis Test":
        target_label = _with_y_prefix(ctx["y_col"], f"กลุ่ม ({ctx['group_names']})")
        if rejected:
            conclusion = f"สรุปผล: การแจกแจงอันดับและค่ามัธยฐานของ {target_label} มีอย่างน้อย 1 คู่ที่แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าการแจกแจงอันดับหรือค่ามัธยฐานของ {target_label} แตกต่างกันที่ α = {alpha}"

    elif test_name == "Friedman Test":
        if rejected:
            conclusion = f"สรุปผล: การแจกแจงอันดับและค่ามัธยฐานของการวัดซ้ำใน {ctx['cols']} มีอย่างน้อย 1 คู่ที่แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าการแจกแจงอันดับหรือค่ามัธยฐานของการวัดซ้ำใน {ctx['cols']} แตกต่างกันที่ α = {alpha}"

    elif test_name == "1 Proportion (Binomial)":
        if rejected:
            dir_text = _compare_one_to_target(result, "proportion", "สัดส่วนที่พบ", ctx["target"])
            conclusion = f"สรุปผล: สัดส่วนของเหตุการณ์ '{ctx['event_value']}' ใน {ctx['y_col']} แตกต่างจากค่าเป้าหมาย ({ctx['target']}) อย่างมีนัยสำคัญทางสถิติที่ α = {alpha}{dir_text}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าสัดส่วนของเหตุการณ์ '{ctx['event_value']}' ใน {ctx['y_col']} แตกต่างจากค่าเป้าหมาย ({ctx['target']}) ที่ α = {alpha}"

    elif test_name == "2 Proportions":
        g1, g2 = _pair_names(result, ctx["group_names"])
        pair_label = f"{g1} และ {g2}" if g2 else ctx["group_col"]
        if rejected:
            dir_text = _compare_two_summaries(result, "proportion", "สัดส่วน")
            conclusion = f"สรุปผล: สัดส่วนของเหตุการณ์ '{ctx['event_value']}' ใน {ctx['y_col']} ระหว่าง {pair_label} แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}{dir_text}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าสัดส่วนของเหตุการณ์ '{ctx['event_value']}' ใน {ctx['y_col']} ระหว่าง {pair_label} แตกต่างกันที่ α = {alpha}"

    elif test_name in {"Chi-Square Test", "Fisher's Exact Test"}:
        if rejected:
            conclusion = f"สรุปผล: ตัวแปร {ctx['row_col']} และ {ctx['col_col']} มีความสัมพันธ์กันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่า {ctx['row_col']} และ {ctx['col_col']} มีความสัมพันธ์กันที่ α = {alpha}"

    elif test_name == "McNemar's Test":
        if rejected:
            conclusion = f"สรุปผล: สัดส่วนของเหตุการณ์ '{ctx['event_value']}' แบบจับคู่ระหว่าง {ctx['cols']} แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าสัดส่วนของเหตุการณ์ '{ctx['event_value']}' แบบจับคู่ระหว่าง {ctx['cols']} แตกต่างกันที่ α = {alpha}"

    elif test_name == "Cochran's Q Test":
        if rejected:
            conclusion = f"สรุปผล: สัดส่วนของเหตุการณ์ '{ctx['event_value']}' ในการวัดซ้ำ ({ctx['cols']}) มีอย่างน้อย 1 คู่ที่แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าสัดส่วนของเหตุการณ์ '{ctx['event_value']}' ในการวัดซ้ำ ({ctx['cols']}) แตกต่างกันที่ α = {alpha}"

    elif test_name == "1-Sample Poisson Rate":
        if rejected:
            dir_text = _compare_one_to_target(result, "rate", "อัตราที่พบ", ctx["target"])
            conclusion = f"สรุปผล: อัตราการเกิดเหตุการณ์ ({ctx['count_col']} ต่อ {ctx['exposure_col']}) แตกต่างจากอัตราเป้าหมาย ({ctx['target']}) อย่างมีนัยสำคัญทางสถิติที่ α = {alpha}{dir_text}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าอัตราการเกิดเหตุการณ์ ({ctx['count_col']} ต่อ {ctx['exposure_col']}) แตกต่างจากอัตราเป้าหมาย ({ctx['target']}) ที่ α = {alpha}"

    elif test_name == "2-Sample Poisson Rate":
        g1, g2 = _pair_names(result, ctx["group_names"])
        pair_label = f"{g1} และ {g2}" if g2 else ctx["group_col"]
        if rejected:
            dir_text = _compare_two_summaries(result, "rate", "อัตราการเกิดเหตุการณ์")
            conclusion = f"สรุปผล: อัตราการเกิดเหตุการณ์ ({ctx['count_col']} ต่อ {ctx['exposure_col']}) ระหว่าง {pair_label} แตกต่างกันอย่างมีนัยสำคัญทางสถิติที่ α = {alpha}{dir_text}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าอัตราการเกิดเหตุการณ์ ({ctx['count_col']} ต่อ {ctx['exposure_col']}) ระหว่าง {pair_label} แตกต่างกันที่ α = {alpha}"

    elif test_name in {"Frequency Table", "Frequency Table (Percent, Proportion)"}:
        extra = result.extra or {}
        total_n = extra.get("total_n")
        summaries = result.group_summaries or []
        if total_n is not None and summaries and isinstance(summaries[0], dict) and "value" in summaries[0]:
            top = summaries[0]
            pct = top.get("percent")
            pct_str = f" หรือ {float(pct):.1f}%" if _is_valid_number(pct) else ""
            conclusion = (
                f"สรุปผล: ได้สรุปตารางความถี่ของ {ctx['y_col']} แล้ว "
                f"(ทั้งหมด {total_n} รายการ โดยหมวดที่พบบ่อยที่สุดคือ '{top['value']}' จำนวน {top.get('count', 0)} รายการ{pct_str}) "
                "โดยไม่มีการทดสอบสมมติฐาน"
            )
        else:
            conclusion = f"สรุปผล: ได้สรุปตารางความถี่ของ {ctx['y_col']} เรียบร้อยแล้ว โดยไม่มีการทดสอบสมมติฐาน"

    elif test_name == "Pearson Correlation":
        c1, c2 = _pair_names(result, ctx["cols"])
        pair_label = f"{c1} และ {c2}" if c2 else ctx["cols"]
        if rejected:
            dir_text = ""
            if _is_valid_number(result.statistic):
                r_val = float(result.statistic)
                if r_val > 0:
                    dir_text = "ในทิศทางบวก"
                elif r_val < 0:
                    dir_text = "ในทิศทางลบ"
            conclusion = f"สรุปผล: ตัวแปร {pair_label} มีความสัมพันธ์เชิงเส้นตรงกัน{dir_text}อย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่า {pair_label} มีความสัมพันธ์เชิงเส้นตรงกันที่ α = {alpha}"

    elif test_name == "Spearman Correlation":
        c1, c2 = _pair_names(result, ctx["cols"])
        pair_label = f"{c1} และ {c2}" if c2 else ctx["cols"]
        if rejected:
            dir_text = ""
            if _is_valid_number(result.statistic):
                rho_val = float(result.statistic)
                if rho_val > 0:
                    dir_text = "ในทิศทางบวก"
                elif rho_val < 0:
                    dir_text = "ในทิศทางลบ"
            conclusion = f"สรุปผล: ตัวแปร {pair_label} มีความสัมพันธ์แบบอันดับ (Monotonic) กัน{dir_text}อย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่า {pair_label} มีความสัมพันธ์แบบอันดับ (Monotonic) กันที่ α = {alpha}"

    elif test_name in {"Linear Regression", "Multiple Regression"}:
        if rejected:
            conclusion = f"สรุปผล: ตัวแปรทำนาย ({ctx['x_cols']}) ช่วยทำนาย {ctx['y_col']} ได้อย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าตัวแปรทำนาย ({ctx['x_cols']}) ช่วยทำนาย {ctx['y_col']} ได้ที่ α = {alpha}"

    elif test_name == "Binary Logistic Regression":
        if rejected:
            conclusion = f"สรุปผล: ตัวแปรทำนาย ({ctx['x_cols']}) ช่วยทำนายโอกาสเกิดเหตุการณ์ '{ctx['event_value']}' ใน {ctx['y_col']} ได้อย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าตัวแปรทำนาย ({ctx['x_cols']}) ช่วยทำนายโอกาสเกิดเหตุการณ์ '{ctx['event_value']}' ใน {ctx['y_col']} ได้ที่ α = {alpha}"

    elif test_name == "Multinomial Logistic Regression":
        if rejected:
            conclusion = f"สรุปผล: ตัวแปรทำนาย ({ctx['x_cols']}) ช่วยทำนายหมวดหมู่ของ {ctx['y_col']} ได้อย่างมีนัยสำคัญทางสถิติที่ α = {alpha}"
        else:
            conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปว่าตัวแปรทำนาย ({ctx['x_cols']}) ช่วยทำนายหมวดหมู่ของ {ctx['y_col']} ได้ที่ α = {alpha}"

    elif result.p_value is None or (isinstance(result.p_value, float) and math.isnan(result.p_value)):
        conclusion = f"สรุปผล: ได้ข้อมูลสรุปของ {ctx['group_names']} จาก {test_name} เรียบร้อยแล้ว"
    elif rejected:
        conclusion = f"สรุปผล: จากการทดสอบ {test_name} พบความแตกต่างหรือความสัมพันธ์อย่างมีนัยสำคัญทางสถิติสำหรับ {ctx['group_names']} ที่ α = {alpha}"
    else:
        conclusion = f"สรุปผล: หลักฐานทางสถิติยังไม่เพียงพอที่จะสรุปความแตกต่างหรือความสัมพันธ์สำหรับ {ctx['group_names']} จาก {test_name} ที่ α = {alpha}"

    cautions: list[str] = []
    if test_name in {"Pearson Correlation", "Spearman Correlation"}:
        cautions.append("สหสัมพันธ์ไม่ได้หมายความว่าเป็นเหตุและผล (Correlation does not imply causation)")
    elif test_name in {"One-way ANOVA", "Welch ANOVA", "Repeated Measures ANOVA", "Kruskal-Wallis Test", "Friedman Test"}:
        cautions.append("การทดสอบนี้บอกไม่ได้ว่าคู่ใดแตกต่างกันบ้างหากไม่ดูผลเปรียบเทียบรายคู่ (Post-hoc)")
    elif test_name == "Normality Test (Anderson-Darling, Shapiro-Wilk)":
        cautions.append("ค่า p >= α ไม่ได้พิสูจน์ว่าข้อมูลเป็น Normal อย่างสมบูรณ์ เพียงแต่ยังไม่พบหลักฐานว่าผิดจากการแจกแจงปกติ")
    elif "Regression" in test_name:
        cautions.append("ไม่ควรนำสมการไปทำนายนอกช่วงข้อมูลที่ใช้สร้างโมเดล (Extrapolation)")

    cautions.append("ควรพิจารณาร่วมกับขนาดตัวอย่างและบริบททางปฏิบัติจริงเสมอ")
    return conclusion + "\nข้อควรระวัง: " + " และ".join(cautions)


def explain_result(result: StatResult, config: Optional[dict[str, Any]] = None) -> list[tuple[str, str]]:
    """คืนคำอธิบายผลลัพธ์ทางสถิติครบ 6 หัวข้อตามลำดับ"""
    ctx = _get_col_context(result, config)
    return [
        ("ทำไมจึงใช้การทดสอบนี้", _explain_why(result, ctx)),
        ("สมมติฐาน H0 / H1", _explain_hypotheses(result)),
        ("ผลตรวจข้อตกลงเบื้องต้น", _explain_assumptions(result)),
        ("ความหมายของ p-value เทียบ α", _explain_p_value(result)),
        ("ขนาดอิทธิพล", _explain_effect_size(result)),
        ("ข้อสรุปและข้อควรระวัง", _explain_conclusion(result, ctx)),
    ]
