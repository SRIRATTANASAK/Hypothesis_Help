"""การตรวจสอบ Normality (Anderson-Darling, Shapiro-Wilk) และการเสนอการทดสอบอัตโนมัติ"""

from __future__ import annotations

from typing import Any, Optional

import numpy as np
from scipy import stats
from statsmodels.stats.diagnostic import normal_ad

from hypothesis_help.stats.base import StatResult, summarize_numeric_group


def check_single_group_normality(
    values: np.ndarray,
    group_name: str = "Group",
    alpha: float = 0.05,
) -> dict[str, Any]:
    """ตรวจ Normality ของข้อมูล 1 กลุ่มด้วย Anderson-Darling และ Shapiro-Wilk

    ตัดสินความเป็น Normal ด้วย Anderson-Darling (normal_ad)
    หากข้อมูลน้อยเกินไปหรือค่าเท่ากันทั้งหมด จะแจ้งเตือน ไม่ crash และไม่รายงานว่า Normal
    """
    arr = np.asarray(values, dtype=float)
    arr = arr[~np.isnan(arr)]
    n = len(arr)

    result: dict[str, Any] = {
        "group": group_name,
        "n": n,
        "ad_stat": None,
        "ad_p": None,
        "sw_stat": None,
        "sw_p": None,
        "is_normal": False,
        "warnings": [],
    }

    if n < 3:
        result["warnings"].append(
            f"กลุ่ม '{group_name}' มีข้อมูลน้อยเกินไป (n={n} < 3) ไม่สามารถตรวจ Normality ได้"
        )
        return result

    if np.ptp(arr) == 0:
        result["warnings"].append(
            f"กลุ่ม '{group_name}' มีค่าเท่ากันทั้งหมด (Variance = 0) ไม่สามารถตรวจ Normality ได้"
        )
        return result

    # Anderson-Darling (statsmodels.stats.diagnostic.normal_ad)
    try:
        ad_stat, ad_p = normal_ad(arr)
        result["ad_stat"] = float(ad_stat)
        result["ad_p"] = float(ad_p)
        result["is_normal"] = bool(ad_p >= alpha)
    except Exception as exc:
        result["warnings"].append(f"กลุ่ม '{group_name}' คำนวณ Anderson-Darling ไม่ได้: {exc}")
        result["is_normal"] = False

    # Shapiro-Wilk (scipy.stats.shapiro)
    try:
        sw_res = stats.shapiro(arr)
        result["sw_stat"] = float(sw_res.statistic)
        result["sw_p"] = float(sw_res.pvalue)
    except Exception as exc:
        result["warnings"].append(f"กลุ่ม '{group_name}' คำนวณ Shapiro-Wilk ไม่ได้: {exc}")

    return result


def normality_test(
    groups: list[np.ndarray],
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """รันการทดสอบ Normality (Anderson-Darling และ Shapiro-Wilk) สำหรับ 1 หรือหลายกลุ่ม"""
    if not groups:
        raise ValueError("ไม่มีข้อมูลสำหรับตรวจ Normality")

    names = group_names or [f"Group {i + 1}" for i in range(len(groups))]
    per_group: list[dict[str, Any]] = []
    warnings: list[str] = []
    summaries: list[dict[str, Any]] = []

    for name, arr in zip(names, groups):
        clean = np.asarray(arr, dtype=float)
        clean = clean[~np.isnan(clean)]
        summaries.append(summarize_numeric_group(name, clean))
        res = check_single_group_normality(clean, group_name=name, alpha=alpha)
        per_group.append(res)
        warnings.extend(res["warnings"])

    all_normal = all(g["is_normal"] for g in per_group)
    first = per_group[0]

    return StatResult(
        test_name="Normality Test (Anderson-Darling, Shapiro-Wilk)",
        h0="ข้อมูลมีการแจกแจงแบบ Normal",
        h1="ข้อมูลไม่มีการแจกแจงแบบ Normal",
        statistic=first["ad_stat"],
        df=None,
        p_value=first["ad_p"],
        alpha=alpha,
        reject_h0=not all_normal if first["ad_p"] is not None else None,
        group_summaries=summaries,
        warnings=warnings,
        extra={
            "per_group": per_group,
            "all_normal": all_normal,
        },
    )


def assess_normality_and_recommend(
    selected_test: str,
    groups: list[np.ndarray],
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """ตรวจ Normality อัตโนมัติ (ด้วย Anderson-Darling) และ Levene เพื่อเสนอการทดสอบที่เหมาะสม

    ไม่เปลี่ยนการทดสอบที่ผู้ใช้เลือกเอง คืนผล Normality พร้อมชื่อการทดสอบที่เสนอและเหตุผล
    """
    names = group_names or [f"Group {i + 1}" for i in range(len(groups))]

    # ข้อ 3: ANOVA (One-way, Welch, Kruskal-Wallis) และ Repeated Measures ANOVA ตรวจ Normality ของ Residual
    if selected_test in ("One-way ANOVA", "Welch ANOVA", "Kruskal-Wallis Test") and len(groups) >= 2:
        res_parts = []
        for g in groups:
            arr = np.asarray(g, dtype=float)
            arr = arr[~np.isnan(arr)]
            if len(arr) > 0:
                res_parts.append(arr - np.mean(arr))
        residuals = np.concatenate(res_parts) if res_parts else np.array([], dtype=float)
        per_group = [check_single_group_normality(residuals, group_name="Residuals", alpha=alpha)]
    elif selected_test in ("Repeated Measures ANOVA", "Friedman Test") and len(groups) >= 2:
        lengths = [len(g) for g in groups]
        if len(set(lengths)) == 1 and lengths[0] > 0:
            mat = np.column_stack([np.asarray(g, dtype=float) for g in groups])
            subject_means = np.mean(mat, axis=1, keepdims=True)
            time_means = np.mean(mat, axis=0, keepdims=True)
            grand_mean = np.mean(mat)
            residuals = (mat - subject_means - time_means + grand_mean).ravel()
            per_group = [check_single_group_normality(residuals, group_name="Residuals", alpha=alpha)]
        else:
            per_group = [
                check_single_group_normality(arr, group_name=name, alpha=alpha)
                for name, arr in zip(names, groups)
            ]
    else:
        per_group = [
            check_single_group_normality(arr, group_name=name, alpha=alpha)
            for name, arr in zip(names, groups)
        ]

    warnings: list[str] = []
    for g in per_group:
        warnings.extend(g["warnings"])

    all_normal = all(g["is_normal"] for g in per_group)

    recommended = selected_test
    reason = ""

    if selected_test in ("1 t-Test", "Wilcoxon Signed-Rank Test") and len(groups) == 1:
        if all_normal:
            recommended = "1 t-Test"
            reason = "ข้อมูลมีการแจกแจงแบบ Normal (Anderson-Darling p >= alpha) จึงเหมาะกับ 1 t-Test"
        else:
            recommended = "Wilcoxon Signed-Rank Test"
            reason = "ข้อมูลไม่เป็น Normal (หรือตรวจไม่ได้) จึงแนะนำ Wilcoxon Signed-Rank Test"

    elif selected_test == "Paired t-Test" and len(groups) in (1, 2):
        if all_normal:
            recommended = "Paired t-Test"
            reason = "ผลต่างของข้อมูลมีการแจกแจงแบบ Normal จึงเหมาะกับ Paired t-Test"
        else:
            recommended = "Wilcoxon Signed-Rank Test"
            reason = "ผลต่างของข้อมูลไม่เป็น Normal (หรือตรวจไม่ได้) จึงแนะนำ Wilcoxon Signed-Rank Test"

    elif selected_test in ("Paired t-Test", "Wilcoxon Signed-Rank Test") and len(groups) == 2:
        if all_normal:
            recommended = "Paired t-Test"
            reason = "ผลต่างของข้อมูลมีการแจกแจงแบบ Normal จึงเหมาะกับ Paired t-Test"
        else:
            recommended = "Wilcoxon Signed-Rank Test"
            reason = "ผลต่างของข้อมูลไม่เป็น Normal (หรือตรวจไม่ได้) จึงแนะนำ Wilcoxon Signed-Rank Test"

    elif selected_test in ("2 t-Test", "Welch's t-Test", "Mann-Whitney U Test") and len(groups) == 2:
        if not all_normal:
            recommended = "Mann-Whitney U Test"
            reason = "มีกลุ่มที่ข้อมูลไม่เป็น Normal (หรือตรวจไม่ได้) จึงแนะนำ Mann-Whitney U Test"
        else:
            try:
                lev = stats.levene(*groups, center="median")
                if lev.pvalue < alpha:
                    recommended = "Welch's t-Test"
                    reason = "ข้อมูลเป็น Normal แต่ Variance ไม่เท่ากัน (Levene p < alpha) จึงแนะนำ Welch's t-Test"
                else:
                    recommended = "2 t-Test"
                    reason = "ข้อมูลเป็น Normal และ Variance เท่ากัน (Levene p >= alpha) จึงเหมาะกับ 2 t-Test"
            except Exception:
                recommended = "Welch's t-Test"
                reason = "ข้อมูลเป็น Normal แต่ไม่สามารถตรวจ Levene ได้ จึงแนะนำ Welch's t-Test เพื่อความปลอดภัย"

    elif selected_test in ("One-way ANOVA", "Welch ANOVA", "Kruskal-Wallis Test") and len(groups) >= 2:
        if not all_normal:
            recommended = "Kruskal-Wallis Test"
            reason = "มีกลุ่มที่ข้อมูลไม่เป็น Normal (หรือตรวจไม่ได้) จึงแนะนำ Kruskal-Wallis Test"
        else:
            try:
                lev = stats.levene(*groups, center="median")
                if lev.pvalue < alpha:
                    recommended = "Welch ANOVA"
                    reason = "ข้อมูลเป็น Normal แต่ Variance ไม่เท่ากัน (Levene p < alpha) จึงแนะนำ Welch ANOVA"
                else:
                    recommended = "One-way ANOVA"
                    reason = "ข้อมูลเป็น Normal และ Variance เท่ากัน (Levene p >= alpha) จึงเหมาะกับ One-way ANOVA"
            except Exception:
                recommended = "Welch ANOVA"
                reason = "ข้อมูลเป็น Normal แต่ไม่สามารถตรวจ Levene ได้ จึงแนะนำ Welch ANOVA"

    elif selected_test in ("Repeated Measures ANOVA", "Friedman Test"):
        if all_normal:
            recommended = "Repeated Measures ANOVA"
            reason = "ข้อมูลทุกครั้งที่วัดมีการแจกแจงแบบ Normal จึงเหมาะกับ Repeated Measures ANOVA"
        else:
            recommended = "Friedman Test"
            reason = "มีกลุ่มที่ข้อมูลไม่เป็น Normal (หรือตรวจไม่ได้) จึงแนะนำ Friedman Test"

    elif selected_test in ("F-Test", "Levene's Test"):
        if all_normal and len(groups) == 2:
            recommended = "F-Test"
            reason = "ข้อมูลทั้ง 2 กลุ่มเป็น Normal จึงเหมาะกับ F-Test"
        elif all_normal and len(groups) > 2:
            recommended = "Levene's Test"
            reason = f"ข้อมูลเป็น Normal แต่มี {len(groups)} กลุ่ม (มากกว่า 2 กลุ่ม) ซึ่ง F-Test รองรับเฉพาะ 2 กลุ่ม จึงแนะนำ Levene's Test"
        elif not all_normal and len(groups) > 2:
            recommended = "Levene's Test"
            reason = f"ข้อมูลไม่เป็น Normal (หรือตรวจไม่ได้) และมี {len(groups)} กลุ่ม (มากกว่า 2 กลุ่ม) จึงแนะนำ Levene's Test"
        else:
            recommended = "Levene's Test"
            reason = "ข้อมูลไม่เป็น Normal (หรือตรวจไม่ได้) จึงแนะนำ Levene's Test"

    elif selected_test == "MANOVA":
        recommended = "MANOVA"
        if all_normal:
            reason = "Residual ของตัวแปรตามทุกตัวมีการแจกแจงแบบ Normal จึงเหมาะกับ MANOVA"
        else:
            reason = "Residual ของตัวแปรตามบางตัวไม่เป็น Normal (หรือตรวจไม่ได้) ควรแปลผล MANOVA อย่างระมัดระวัง"
            warnings.append(reason)

    return {
        "all_normal": all_normal,
        "per_group": per_group,
        "recommended_test": recommended,
        "reason": reason,
        "warnings": warnings,
    }
