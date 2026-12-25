"""การทดสอบทางสถิติแบบ Parametric (ห้าม import PySide6)"""

from __future__ import annotations

from typing import Any, Optional

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.multivariate.manova import MANOVA
from statsmodels.stats.anova import AnovaRM
from statsmodels.stats.oneway import anova_oneway

from hypothesis_help.stats.base import StatResult, summarize_numeric_group
from hypothesis_help.stats.normality import assess_normality_and_recommend


def _format_tukey_or_games_howell(res: Any, names: list[str]) -> list[dict[str, Any]]:
    """แปลงผลลัพธ์จาก scipy.stats.tukey_hsd เป็นรายการ dict"""
    rows: list[dict[str, Any]] = []
    k = len(names)
    for i in range(k):
        for j in range(i + 1, k):
            rows.append(
                {
                    "group_1": names[i],
                    "group_2": names[j],
                    "statistic": float(res.statistic[i, j]),
                    "p_value": float(res.pvalue[i, j]),
                }
            )
    return rows


def one_sample_t_test(
    data: np.ndarray,
    target: float = 0.0,
    alpha: float = 0.05,
    group_name: str = "Sample",
) -> StatResult:
    """1-Sample t-Test เปรียบเทียบค่าเฉลี่ย 1 กลุ่มกับค่าเป้าหมาย (two-sided)"""
    arr = np.asarray(data, dtype=float)
    arr = arr[~np.isnan(arr)]
    if len(arr) < 2:
        raise ValueError("1 t-Test ต้องมีข้อมูลอย่างน้อย 2 ค่า")

    res = stats.ttest_1samp(arr, popmean=target, alternative="two-sided")
    sd = float(np.std(arr, ddof=1))
    cohens_d = float((np.mean(arr) - target) / sd) if sd > 0 else 0.0
    norm = assess_normality_and_recommend("1 t-Test", [arr], [group_name], alpha=alpha)

    return StatResult(
        test_name="1 t-Test",
        h0=f"μ = {target}",
        h1=f"μ ≠ {target}",
        statistic=float(res.statistic),
        df=int(len(arr) - 1),
        p_value=float(res.pvalue),
        alpha=alpha,
        effect_size=cohens_d,
        effect_size_name="Cohen's d",
        group_summaries=[summarize_numeric_group(group_name, arr)],
        normality=norm,
        warnings=list(norm["warnings"]),
    )


def two_sample_t_test(
    g1: np.ndarray,
    g2: np.ndarray,
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """2-Sample t-Test (Equal Variances) เปรียบเทียบค่าเฉลี่ย 2 กลุ่มอิสระ"""
    a1 = np.asarray(g1, dtype=float)
    a1 = a1[~np.isnan(a1)]
    a2 = np.asarray(g2, dtype=float)
    a2 = a2[~np.isnan(a2)]
    if len(a1) < 2 or len(a2) < 2:
        raise ValueError("2 t-Test ต้องมีข้อมูลอย่างน้อยกลุ่มละ 2 ค่า")

    names = group_names or ["Group 1", "Group 2"]
    res = stats.ttest_ind(a1, a2, equal_var=True, alternative="two-sided")
    n1, n2 = len(a1), len(a2)
    s1, s2 = np.var(a1, ddof=1), np.var(a2, ddof=1)
    pooled_sd = np.sqrt(((n1 - 1) * s1 + (n2 - 1) * s2) / (n1 + n2 - 2))
    cohens_d = float((np.mean(a1) - np.mean(a2)) / pooled_sd) if pooled_sd > 0 else 0.0
    norm = assess_normality_and_recommend("2 t-Test", [a1, a2], names, alpha=alpha)

    return StatResult(
        test_name="2 t-Test",
        h0=f"μ({names[0]}) = μ({names[1]})",
        h1=f"μ({names[0]}) ≠ μ({names[1]})",
        statistic=float(res.statistic),
        df=int(n1 + n2 - 2),
        p_value=float(res.pvalue),
        alpha=alpha,
        effect_size=cohens_d,
        effect_size_name="Cohen's d",
        group_summaries=[
            summarize_numeric_group(names[0], a1),
            summarize_numeric_group(names[1], a2),
        ],
        normality=norm,
        warnings=list(norm["warnings"]),
    )


def welch_t_test(
    g1: np.ndarray,
    g2: np.ndarray,
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """Welch's t-Test (Unequal Variances) เปรียบเทียบค่าเฉลี่ย 2 กลุ่มอิสระ"""
    a1 = np.asarray(g1, dtype=float)
    a1 = a1[~np.isnan(a1)]
    a2 = np.asarray(g2, dtype=float)
    a2 = a2[~np.isnan(a2)]
    if len(a1) < 2 or len(a2) < 2:
        raise ValueError("Welch's t-Test ต้องมีข้อมูลอย่างน้อยกลุ่มละ 2 ค่า")

    names = group_names or ["Group 1", "Group 2"]
    res = stats.ttest_ind(a1, a2, equal_var=False, alternative="two-sided")
    s1, s2 = np.var(a1, ddof=1), np.var(a2, ddof=1)
    avg_sd = np.sqrt((s1 + s2) / 2.0)
    cohens_d = float((np.mean(a1) - np.mean(a2)) / avg_sd) if avg_sd > 0 else 0.0
    norm = assess_normality_and_recommend("Welch's t-Test", [a1, a2], names, alpha=alpha)

    return StatResult(
        test_name="Welch's t-Test",
        h0=f"μ({names[0]}) = μ({names[1]})",
        h1=f"μ({names[0]}) ≠ μ({names[1]})",
        statistic=float(res.statistic),
        df=float(res.df),
        p_value=float(res.pvalue),
        alpha=alpha,
        effect_size=cohens_d,
        effect_size_name="Cohen's d",
        group_summaries=[
            summarize_numeric_group(names[0], a1),
            summarize_numeric_group(names[1], a2),
        ],
        normality=norm,
        warnings=list(norm["warnings"]),
    )


def paired_t_test(
    g1: np.ndarray,
    g2: np.ndarray,
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """Paired t-Test เปรียบเทียบค่าเฉลี่ย 2 กลุ่มที่จับคู่หรือวัดซ้ำ"""
    a1 = np.asarray(g1, dtype=float)
    a2 = np.asarray(g2, dtype=float)
    if len(a1) != len(a2):
        raise ValueError("Paired t-Test ต้องมีจำนวนข้อมูลเท่ากันทั้ง 2 กลุ่ม")
    mask = ~(np.isnan(a1) | np.isnan(a2))
    a1, a2 = a1[mask], a2[mask]
    if len(a1) < 2:
        raise ValueError("Paired t-Test ต้องมีคู่ข้อมูลอย่างน้อย 2 คู่")

    names = group_names or ["Before", "After"]
    diff = a1 - a2
    res = stats.ttest_rel(a1, a2, alternative="two-sided")
    sd_diff = float(np.std(diff, ddof=1))
    cohens_d = float(np.mean(diff) / sd_diff) if sd_diff > 0 else 0.0
    norm = assess_normality_and_recommend("Paired t-Test", [diff], ["Difference"], alpha=alpha)

    return StatResult(
        test_name="Paired t-Test",
        h0=f"μ({names[0]} - {names[1]}) = 0",
        h1=f"μ({names[0]} - {names[1]}) ≠ 0",
        statistic=float(res.statistic),
        df=int(len(diff) - 1),
        p_value=float(res.pvalue),
        alpha=alpha,
        effect_size=cohens_d,
        effect_size_name="Cohen's d",
        group_summaries=[
            summarize_numeric_group(names[0], a1),
            summarize_numeric_group(names[1], a2),
        ],
        normality=norm,
        warnings=list(norm["warnings"]),
    )


def one_way_anova(
    groups: list[np.ndarray],
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """One-way ANOVA พร้อม Tukey HSD และ Eta Squared"""
    clean_groups = [np.asarray(g, dtype=float)[~np.isnan(np.asarray(g, dtype=float))] for g in groups]
    if len(clean_groups) < 2 or any(len(g) < 2 for g in clean_groups):
        raise ValueError("One-way ANOVA ต้องมีอย่างน้อย 2 กลุ่ม และแต่ละกลุ่มมีอย่างน้อย 2 ค่า")

    names = group_names or [f"Group {i + 1}" for i in range(len(clean_groups))]
    res = stats.f_oneway(*clean_groups)
    all_vals = np.concatenate(clean_groups)
    grand_mean = np.mean(all_vals)
    ss_between = sum(len(g) * (np.mean(g) - grand_mean) ** 2 for g in clean_groups)
    ss_total = np.sum((all_vals - grand_mean) ** 2)
    eta_sq = float(ss_between / ss_total) if ss_total > 0 else 0.0

    df_between = len(clean_groups) - 1
    df_within = len(all_vals) - len(clean_groups)

    tukey = stats.tukey_hsd(*clean_groups)
    posthoc = _format_tukey_or_games_howell(tukey, names)
    norm = assess_normality_and_recommend("One-way ANOVA", clean_groups, names, alpha=alpha)

    return StatResult(
        test_name="One-way ANOVA",
        h0="ค่าเฉลี่ยของทุกกลุ่มเท่ากัน",
        h1="มีอย่างน้อย 1 กลุ่มที่มีค่าเฉลี่ยแตกต่างจากกลุ่มอื่น",
        statistic=float(res.statistic),
        df=(int(df_between), int(df_within)),
        p_value=float(res.pvalue),
        alpha=alpha,
        effect_size=eta_sq,
        effect_size_name="Eta Squared",
        group_summaries=[summarize_numeric_group(n, g) for n, g in zip(names, clean_groups)],
        posthoc=posthoc,
        normality=norm,
        warnings=list(norm["warnings"]),
    )


def welch_anova(
    groups: list[np.ndarray],
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """Welch ANOVA พร้อม Games-Howell (scipy.stats.tukey_hsd(equal_var=False))"""
    clean_groups = [np.asarray(g, dtype=float)[~np.isnan(np.asarray(g, dtype=float))] for g in groups]
    if len(clean_groups) < 2 or any(len(g) < 2 for g in clean_groups):
        raise ValueError("Welch ANOVA ต้องมีอย่างน้อย 2 กลุ่ม และแต่ละกลุ่มมีอย่างน้อย 2 ค่า")

    names = group_names or [f"Group {i + 1}" for i in range(len(clean_groups))]
    res = anova_oneway(clean_groups, use_var="unequal")
    all_vals = np.concatenate(clean_groups)
    grand_mean = np.mean(all_vals)
    ss_between = sum(len(g) * (np.mean(g) - grand_mean) ** 2 for g in clean_groups)
    ss_total = np.sum((all_vals - grand_mean) ** 2)
    eta_sq = float(ss_between / ss_total) if ss_total > 0 else 0.0

    gh = stats.tukey_hsd(*clean_groups, equal_var=False)
    posthoc = _format_tukey_or_games_howell(gh, names)
    norm = assess_normality_and_recommend("Welch ANOVA", clean_groups, names, alpha=alpha)

    return StatResult(
        test_name="Welch ANOVA",
        h0="ค่าเฉลี่ยของทุกกลุ่มเท่ากัน",
        h1="มีอย่างน้อย 1 กลุ่มที่มีค่าเฉลี่ยแตกต่างจากกลุ่มอื่น",
        statistic=float(res.statistic),
        df=(float(res.df_num), float(res.df_denom)),
        p_value=float(res.pvalue),
        alpha=alpha,
        effect_size=eta_sq,
        effect_size_name="Eta Squared",
        group_summaries=[summarize_numeric_group(n, g) for n, g in zip(names, clean_groups)],
        posthoc=posthoc,
        normality=norm,
        warnings=list(norm["warnings"]),
    )


def repeated_measures_anova(
    df_wide: pd.DataFrame,
    alpha: float = 0.05,
) -> StatResult:
    """Repeated Measures ANOVA (1 แถวต่อตัวอย่าง, 1 คอลัมน์ต่อครั้งที่วัด)"""
    if df_wide.shape[1] < 2 or df_wide.shape[0] < 2:
        raise ValueError("Repeated Measures ANOVA ต้องมีอย่างน้อย 2 คอลัมน์และ 2 แถว")

    cols = list(df_wide.columns)
    long_df = df_wide.copy()
    long_df["_subject"] = np.arange(len(long_df))
    melted = long_df.melt(id_vars=["_subject"], value_vars=cols, var_name="_time", value_name="_y")
    rm = AnovaRM(melted, depvar="_y", subject="_subject", within=["_time"]).fit()
    table = rm.anova_table
    f_val = float(table["F Value"].iloc[0])
    p_val = float(table["Pr > F"].iloc[0])
    df_num = float(table["Num DF"].iloc[0])
    df_den = float(table["Den DF"].iloc[0])

    # Partial Eta Squared = (F * df_num) / (F * df_num + df_den)
    eta_sq = float((f_val * df_num) / (f_val * df_num + df_den)) if (f_val * df_num + df_den) > 0 else 0.0

    groups = [df_wide[c].to_numpy(dtype=float) for c in cols]
    norm = assess_normality_and_recommend("Repeated Measures ANOVA", groups, cols, alpha=alpha)

    return StatResult(
        test_name="Repeated Measures ANOVA",
        h0="ค่าเฉลี่ยในทุกครั้งที่วัดเท่ากัน",
        h1="มีอย่างน้อย 1 ครั้งที่วัดที่มีค่าเฉลี่ยแตกต่างจากครั้งอื่น",
        statistic=f_val,
        df=(df_num, df_den),
        p_value=p_val,
        alpha=alpha,
        effect_size=eta_sq,
        effect_size_name="Partial Eta Squared",
        group_summaries=[summarize_numeric_group(c, df_wide[c].to_numpy(dtype=float)) for c in cols],
        normality=norm,
        warnings=list(norm["warnings"]),
    )


def manova(
    df: pd.DataFrame,
    y_cols: list[str],
    group_col: str,
    alpha: float = 0.05,
) -> StatResult:
    """MANOVA (Multivariate ANOVA) สำหรับตัวแปรตาม Y หลายตัว"""
    if len(y_cols) < 2:
        raise ValueError("MANOVA ต้องเลือกตัวแปรผลลัพธ์ (Y) อย่างน้อย 2 คอลัมน์")

    clean_df = df[y_cols + [group_col]].dropna().copy()
    clean_df[group_col] = clean_df[group_col].astype(str)
    # สร้างชื่อคอลัมน์ปลอดภัยสำหรับสูตร Patsy
    safe_y = [f"y_{i}" for i in range(len(y_cols))]
    rename_map = dict(zip(y_cols, safe_y))
    rename_map[group_col] = "grp"
    work_df = clean_df.rename(columns=rename_map)

    formula = f"{' + '.join(safe_y)} ~ C(grp)"
    mv = MANOVA.from_formula(formula, data=work_df)
    mv_res = mv.mv_test()
    stat_table = mv_res.results["C(grp)"]["stat"]
    wilks_row = stat_table.loc["Wilks' lambda"]

    f_val = float(wilks_row["F Value"])
    p_val = float(wilks_row["Pr > F"])
    df_num = float(wilks_row["Num DF"])
    df_den = float(wilks_row["Den DF"])

    residuals = [
        (clean_df[c] - clean_df.groupby(group_col)[c].transform("mean")).to_numpy(dtype=float)
        for c in y_cols
    ]
    norm = assess_normality_and_recommend(
        "MANOVA",
        residuals,
        [f"Residual({c})" for c in y_cols],
        alpha=alpha,
    )

    return StatResult(
        test_name="MANOVA",
        h0="เวกเตอร์ค่าเฉลี่ยของตัวแปรตามทุกตัวเท่ากันในทุกกลุ่ม",
        h1="มีอย่างน้อย 1 กลุ่มที่เวกเตอร์ค่าเฉลี่ยแตกต่างจากกลุ่มอื่น",
        statistic=f_val,
        df=(df_num, df_den),
        p_value=p_val,
        alpha=alpha,
        normality=norm,
        warnings=list(norm["warnings"]),
        extra={"wilks_lambda": float(wilks_row["Value"]), "y_cols": y_cols, "group_col": group_col},
    )


def f_test_variance(
    g1: np.ndarray,
    g2: np.ndarray,
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """F-Test เปรียบเทียบความแปรปรวนของข้อมูล 2 กลุ่ม (two-sided)"""
    a1 = np.asarray(g1, dtype=float)
    a1 = a1[~np.isnan(a1)]
    a2 = np.asarray(g2, dtype=float)
    a2 = a2[~np.isnan(a2)]
    if len(a1) < 2 or len(a2) < 2:
        raise ValueError("F-Test ต้องมีข้อมูลอย่างน้อยกลุ่มละ 2 ค่า")

    names = group_names or ["Group 1", "Group 2"]
    v1 = float(np.var(a1, ddof=1))
    v2 = float(np.var(a2, ddof=1))
    if v2 == 0:
        raise ValueError("ความแปรปรวนของกลุ่มที่ 2 เป็น 0 ไม่สามารถคำนวณ F-Test ได้")

    f_stat = v1 / v2
    df1, df2 = len(a1) - 1, len(a2) - 1
    cdf_val = stats.f.cdf(f_stat, df1, df2)
    p_val = float(2.0 * min(cdf_val, 1.0 - cdf_val))
    norm = assess_normality_and_recommend("F-Test", [a1, a2], names, alpha=alpha)

    return StatResult(
        test_name="F-Test",
        h0=f"σ²({names[0]}) = σ²({names[1]})",
        h1=f"σ²({names[0]}) ≠ σ²({names[1]})",
        statistic=float(f_stat),
        df=(df1, df2),
        p_value=p_val,
        alpha=alpha,
        group_summaries=[
            summarize_numeric_group(names[0], a1),
            summarize_numeric_group(names[1], a2),
        ],
        normality=norm,
        warnings=list(norm["warnings"]),
    )


def levene_test(
    groups: list[np.ndarray],
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """Levene's Test (center='median') เปรียบเทียบความแปรปรวนระหว่างกลุ่ม"""
    clean_groups = [np.asarray(g, dtype=float)[~np.isnan(np.asarray(g, dtype=float))] for g in groups]
    if len(clean_groups) < 2 or any(len(g) < 2 for g in clean_groups):
        raise ValueError("Levene's Test ต้องมีอย่างน้อย 2 กลุ่ม และแต่ละกลุ่มมีอย่างน้อย 2 ค่า")

    names = group_names or [f"Group {i + 1}" for i in range(len(clean_groups))]
    res = stats.levene(*clean_groups, center="median")
    df1 = len(clean_groups) - 1
    df2 = sum(len(g) for g in clean_groups) - len(clean_groups)
    norm = assess_normality_and_recommend("Levene's Test", clean_groups, names, alpha=alpha)

    return StatResult(
        test_name="Levene's Test",
        h0="ความแปรปรวนของทุกกลุ่มเท่ากัน",
        h1="มีอย่างน้อย 1 กลุ่มที่มีความแปรปรวนแตกต่างจากกลุ่มอื่น",
        statistic=float(res.statistic),
        df=(df1, df2),
        p_value=float(res.pvalue),
        alpha=alpha,
        group_summaries=[summarize_numeric_group(n, g) for n, g in zip(names, clean_groups)],
        normality=norm,
        warnings=list(norm["warnings"]),
    )
