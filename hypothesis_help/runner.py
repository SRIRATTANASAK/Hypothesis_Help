"""ตัวจับคู่เส้นทางแบบสอบถาม (rules.py) กับฟังก์ชันคำนวณสถิติ (ห้าม import PySide6)"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

import numpy as np
import pandas as pd

from hypothesis_help.data import (
    extract_independent_groups,
    extract_paired_or_repeated,
    prepare_dataframe,
)
from hypothesis_help.rules import Questionnaire
from hypothesis_help.stats import (
    StatResult,
    binary_logistic_regression,
    chi_square_test,
    cochran_q_test,
    descriptive_stats,
    f_test_variance,
    fisher_exact_test,
    frequency_table,
    friedman_test,
    kruskal_wallis,
    levene_test,
    linear_regression,
    mann_whitney_u,
    manova,
    mcnemar_exact_test,
    multinomial_logistic_regression,
    multiple_regression,
    normality_test,
    one_proportion_test,
    one_sample_poisson_rate,
    one_sample_t_test,
    one_way_anova,
    paired_t_test,
    pearson_correlation,
    repeated_measures_anova,
    spearman_correlation,
    two_proportions_test,
    two_sample_poisson_rate,
    two_sample_t_test,
    welch_anova,
    welch_t_test,
    wilcoxon_signed_rank,
)

PHASE3_MESSAGE = "จะรองรับในเฟส 3"

PHASE3_TESTS: set[str] = set()


@dataclass(frozen=True)
class TestSpec:
    """ข้อมูลจำเพาะของคอลัมน์และค่าที่ต้องใช้สำหรับการทดสอบแต่ละชนิด"""

    test_name: str
    input_mode: str  # '1_sample', '2_indep', 'gt2_indep', 'paired', 'repeated', 'manova', 'contingency', 'poisson_1', 'poisson_2', 'summarize', 'normality', 'phase3'
    required_fields: tuple[str, ...]
    description: str
    supported_in_phase2: bool = True


TEST_SPECS: dict[str, TestSpec] = {
    "1 t-Test": TestSpec("1 t-Test", "1_sample", ("y_col", "target"), "เลือก 1 คอลัมน์ตัวเลข และระบุค่าเป้าหมาย (Target)"),
    "2 t-Test": TestSpec("2 t-Test", "2_indep", ("mode", "y_col/group_col หรือ group_cols"), "เลือกข้อมูล 2 กลุ่มอิสระ (Stacked หรือ Unstacked)"),
    "Welch's t-Test": TestSpec("Welch's t-Test", "2_indep", ("mode", "y_col/group_col หรือ group_cols"), "เลือกข้อมูล 2 กลุ่มอิสระ (Stacked หรือ Unstacked)"),
    "Paired t-Test": TestSpec("Paired t-Test", "paired", ("cols",), "เลือก 2 คอลัมน์ที่จับคู่กัน (1 แถวต่อตัวอย่าง)"),
    "One-way ANOVA": TestSpec("One-way ANOVA", "gt2_indep", ("mode", "y_col/group_col หรือ group_cols"), "เลือกข้อมูลมากกว่า 2 กลุ่มอิสระ (Stacked หรือ Unstacked)"),
    "Welch ANOVA": TestSpec("Welch ANOVA", "gt2_indep", ("mode", "y_col/group_col หรือ group_cols"), "เลือกข้อมูลมากกว่า 2 กลุ่มอิสระ (Stacked หรือ Unstacked)"),
    "Repeated Measures ANOVA": TestSpec("Repeated Measures ANOVA", "repeated", ("cols",), "เลือกคอลัมน์ที่วัดซ้ำ >= 2 ครั้ง (1 แถวต่อตัวอย่าง)"),
    "MANOVA": TestSpec("MANOVA", "manova", ("y_cols", "group_col"), "เลือกคอลัมน์ Y หลายคอลัมน์ และคอลัมน์กลุ่ม 1 คอลัมน์"),
    "F-Test": TestSpec("F-Test", "2_indep", ("mode", "y_col/group_col หรือ group_cols"), "เลือกข้อมูล 2 กลุ่มอิสระ (Stacked หรือ Unstacked)"),
    "Levene's Test": TestSpec("Levene's Test", "gt2_indep", ("mode", "y_col/group_col หรือ group_cols"), "เลือกข้อมูล >= 2 กลุ่มอิสระ (Stacked หรือ Unstacked)"),
    "Normality Test (Anderson-Darling, Shapiro-Wilk)": TestSpec("Normality Test (Anderson-Darling, Shapiro-Wilk)", "normality", ("cols",), "เลือกคอลัมน์ตัวเลขอย่างน้อย 1 คอลัมน์"),
    "Descriptive Statistics (Mean, Median, SD, Variance, Range, IQR, Z-score)": TestSpec("Descriptive Statistics (Mean, Median, SD, Variance, Range, IQR, Z-score)", "summarize", ("y_col",), "เลือกคอลัมน์ตัวเลข 1 คอลัมน์"),
    "Wilcoxon Signed-Rank Test": TestSpec("Wilcoxon Signed-Rank Test", "paired_or_1sample", ("cols หรือ y_col+target",), "เลือก 2 คอลัมน์จับคู่ หรือ 1 คอลัมน์เทียบ Target"),
    "Mann-Whitney U Test": TestSpec("Mann-Whitney U Test", "2_indep", ("mode", "y_col/group_col หรือ group_cols"), "เลือกข้อมูล 2 กลุ่มอิสระ (Stacked หรือ Unstacked)"),
    "Kruskal-Wallis Test": TestSpec("Kruskal-Wallis Test", "gt2_indep", ("mode", "y_col/group_col หรือ group_cols"), "เลือกข้อมูล >= 2 กลุ่มอิสระ (Stacked หรือ Unstacked)"),
    "Friedman Test": TestSpec("Friedman Test", "repeated", ("cols",), "เลือกคอลัมน์ที่วัดซ้ำ >= 3 ครั้ง (1 แถวต่อตัวอย่าง)"),
    "1 Proportion (Binomial)": TestSpec("1 Proportion (Binomial)", "1_prop", ("y_col", "event_value", "target"), "เลือกคอลัมน์ Binary, ค่าที่เป็น Event และค่าเป้าหมาย (0-1)"),
    "2 Proportions": TestSpec("2 Proportions", "2_prop", ("y_col", "group_col", "event_value"), "เลือกคอลัมน์ Binary, คอลัมน์กลุ่ม และค่าที่เป็น Event"),
    "Chi-Square Test": TestSpec("Chi-Square Test", "contingency", ("row_col", "col_col"), "เลือก 2 คอลัมน์เชิงกลุ่มสำหรับสร้างตาราง Contingency"),
    "Fisher's Exact Test": TestSpec("Fisher's Exact Test", "contingency", ("row_col", "col_col"), "เลือก 2 คอลัมน์เชิงกลุ่ม (ตาราง 2x2)"),
    "McNemar's Test": TestSpec("McNemar's Test", "mcnemar", ("cols", "event_value"), "เลือก 2 คอลัมน์ Binary ที่จับคู่กัน และค่าที่เป็น Event"),
    "Cochran's Q Test": TestSpec("Cochran's Q Test", "cochran", ("cols", "event_value"), "เลือกคอลัมน์ Binary >= 3 คอลัมน์ และค่าที่เป็น Event"),
    "1-Sample Poisson Rate": TestSpec("1-Sample Poisson Rate", "poisson_1", ("count_col", "exposure_col", "target"), "เลือกคอลัมน์จำนวนตำหนิ, คอลัมน์ Exposure และ Target Rate"),
    "2-Sample Poisson Rate": TestSpec("2-Sample Poisson Rate", "poisson_2", ("count_col", "exposure_col", "group_col"), "เลือกคอลัมน์จำนวนตำหนิ, คอลัมน์ Exposure และคอลัมน์กลุ่ม"),
    "Frequency Table": TestSpec("Frequency Table", "freq", ("y_col",), "เลือกคอลัมน์ข้อมูลเชิงกลุ่ม 1 คอลัมน์"),
    "Frequency Table (Percent, Proportion)": TestSpec("Frequency Table (Percent, Proportion)", "freq", ("y_col",), "เลือกคอลัมน์ข้อมูลเชิงกลุ่ม 1 คอลัมน์"),
    "Pearson Correlation": TestSpec("Pearson Correlation", "correlation", ("cols",), "เลือกคอลัมน์ตัวเลข 2 คอลัมน์"),
    "Spearman Correlation": TestSpec("Spearman Correlation", "correlation", ("cols",), "เลือกคอลัมน์ตัวเลข 2 คอลัมน์"),
    "Linear Regression": TestSpec("Linear Regression", "regression_1", ("y_col", "x_cols"), "เลือกคอลัมน์ Y 1 คอลัมน์ และคอลัมน์ X 1 คอลัมน์"),
    "Multiple Regression": TestSpec("Multiple Regression", "regression_multi", ("y_col", "x_cols"), "เลือกคอลัมน์ Y 1 คอลัมน์ และคอลัมน์ X >= 2 คอลัมน์"),
    "Binary Logistic Regression": TestSpec("Binary Logistic Regression", "logistic", ("y_col", "x_cols", "event_value"), "เลือกคอลัมน์ Y (Binary), คอลัมน์ X >= 1 คอลัมน์ และค่าที่เป็น Event"),
    "Multinomial Logistic Regression": TestSpec("Multinomial Logistic Regression", "multinomial", ("y_col", "x_cols"), "เลือกคอลัมน์ Y (>= 3 หมวด), คอลัมน์ X >= 1 คอลัมน์ และหมวดอ้างอิง (ไม่บังคับ)"),
}


def get_test_spec(test_name: str) -> TestSpec:
    """คืนข้อมูลจำเพาะของคอลัมน์และค่าที่ต้องใช้สำหรับการทดสอบ"""
    if test_name in PHASE3_TESTS:
        return TestSpec(
            test_name=test_name,
            input_mode="phase3",
            required_fields=(),
            description=PHASE3_MESSAGE,
            supported_in_phase2=False,
        )
    if test_name in TEST_SPECS:
        return TEST_SPECS[test_name]
    raise ValueError(f"ไม่รู้จักการทดสอบ '{test_name}'")


def resolve_test_from_answers(answers: dict[str, str]) -> str:
    """คืนชื่อการทดสอบจากลำดับคำตอบใน rules.py โดยไม่แก้กฎเดิม"""
    q = Questionnaire()
    # เดินตามลำดับคำถามจริงของ Questionnaire
    while True:
        curr = q.current_question()
        if curr is None:
            break
        if curr.id not in answers:
            raise ValueError(f"คำตอบไม่ครบ ขาดคำถาม '{curr.id}'")
        q.select(answers[curr.id])
    res = q.current_result()
    if res is None or not res.supported:
        raise ValueError("เส้นทางแบบสอบถามนี้ยังไม่รองรับ")
    return res.test_name


def _normalize_event_str(val: Any) -> str:
    """แปลงค่าเป็น string โดยตัด .0 ท้ายจำนวนเต็มออก เช่น '1.0' -> '1'"""
    s = str(val).strip()
    try:
        f = float(s)
        if f.is_integer():
            return str(int(f))
    except (ValueError, OverflowError):
        pass
    return s


def _match_event(series: pd.Series, event_val: str) -> pd.Series:
    """เปรียบเทียบค่าใน Series กับ event_val โดยรองรับ '1' กับ '1.0'"""
    norm_target = _normalize_event_str(event_val)
    return series.map(_normalize_event_str) == norm_target


def _ensure_event_exists(series_list: list[pd.Series], event_val: str) -> None:
    """ตรวจสอบว่าพบ event_val ในคอลัมน์ที่เลือกหรือไม่ ถ้าไม่พบให้แจ้ง error พร้อมค่าที่มี"""
    total_matches = sum(int(_match_event(s, event_val).sum()) for s in series_list)
    if total_matches == 0:
        avail: list[str] = []
        seen: set[str] = set()
        for s in series_list:
            for v in s:
                nv = _normalize_event_str(v)
                if nv not in seen:
                    seen.add(nv)
                    avail.append(nv)
        avail_str = ", ".join(avail) if avail else "-"
        raise ValueError(
            f"ไม่พบค่า Event '{event_val}' ในคอลัมน์ที่เลือก (ค่าที่มี: {avail_str})"
        )


def _drop_missing_with_warning(
    df_sub: pd.DataFrame,
    cols: list[str],
    test_label: str,
) -> tuple[pd.DataFrame, list[str]]:
    """ตัดแถวที่มีค่าว่าง (NaN, None หรือ '') พร้อมคืนคำเตือนจำนวนแถวที่ถูกตัด"""
    work = df_sub[cols].copy()
    is_missing = work.isna()
    for c in cols:
        is_missing[c] = is_missing[c] | (work[c].astype(str).str.strip() == "")
    row_missing = is_missing.any(axis=1)
    dropped = int(row_missing.sum())
    warnings: list[str] = []
    if dropped > 0:
        warnings.append(f"{test_label}: ตัดข้อมูลที่มีค่าว่างออกจำนวน {dropped} แถว")
    return work[~row_missing].copy(), warnings


def run_test(
    test_name: str,
    df: pd.DataFrame,
    config: Optional[dict[str, Any]] = None,
) -> StatResult:
    """รันการทดสอบทางสถิติจากชื่อการทดสอบและ DataFrame"""
    cfg = dict(config or {})
    alpha = float(cfg.get("alpha", 0.05))

    if test_name in PHASE3_TESTS:
        return StatResult(
            test_name=test_name,
            h0="-",
            h1="-",
            alpha=alpha,
            warnings=[PHASE3_MESSAGE],
            extra={"message": PHASE3_MESSAGE, "supported_in_phase2": False},
        )

    # --- 1-Sample Numeric ---
    if test_name == "1 t-Test":
        y_col = cfg["y_col"]
        target = float(cfg.get("target", 0.0))
        prep = prepare_dataframe(df[[y_col]], numeric_cols=[y_col])
        arr = prep.df[y_col].dropna().to_numpy(dtype=float)
        res = one_sample_t_test(arr, target=target, alpha=alpha, group_name=y_col)
        res.warnings = prep.warnings + res.warnings
        return res

    # --- 2 Independent Numeric ---
    if test_name in ("2 t-Test", "Welch's t-Test", "Mann-Whitney U Test", "F-Test"):
        groups, names, prep_warnings = extract_independent_groups(
            df,
            mode=cfg.get("mode", "unstacked"),
            y_col=cfg.get("y_col"),
            group_col=cfg.get("group_col"),
            group_cols=cfg.get("group_cols"),
        )
        if len(groups) != 2:
            raise ValueError(f"{test_name} ต้องมีข้อมูล exactly 2 กลุ่ม (พบ {len(groups)} กลุ่ม)")
        if test_name == "2 t-Test":
            res = two_sample_t_test(groups[0], groups[1], group_names=names, alpha=alpha)
        elif test_name == "Welch's t-Test":
            res = welch_t_test(groups[0], groups[1], group_names=names, alpha=alpha)
        elif test_name == "Mann-Whitney U Test":
            res = mann_whitney_u(groups[0], groups[1], group_names=names, alpha=alpha)
        else:
            res = f_test_variance(groups[0], groups[1], group_names=names, alpha=alpha)
        res.warnings = prep_warnings + res.warnings
        return res

    # --- >= 2 Independent Numeric ---
    if test_name in ("One-way ANOVA", "Welch ANOVA", "Kruskal-Wallis Test", "Levene's Test"):
        groups, names, prep_warnings = extract_independent_groups(
            df,
            mode=cfg.get("mode", "unstacked"),
            y_col=cfg.get("y_col"),
            group_col=cfg.get("group_col"),
            group_cols=cfg.get("group_cols"),
        )
        if test_name == "One-way ANOVA":
            res = one_way_anova(groups, group_names=names, alpha=alpha)
        elif test_name == "Welch ANOVA":
            res = welch_anova(groups, group_names=names, alpha=alpha)
        elif test_name == "Kruskal-Wallis Test":
            res = kruskal_wallis(groups, group_names=names, alpha=alpha)
        else:
            res = levene_test(groups, group_names=names, alpha=alpha)
        res.warnings = prep_warnings + res.warnings
        return res

    # --- Paired / Repeated Numeric ---
    if test_name in ("Paired t-Test", "Repeated Measures ANOVA", "Friedman Test"):
        cols = cfg["cols"]
        clean_df, prep_warnings = extract_paired_or_repeated(df, cols, numeric=True)
        if test_name == "Paired t-Test":
            if len(cols) != 2:
                raise ValueError("Paired t-Test ต้องเลือก exactly 2 คอลัมน์")
            res = paired_t_test(
                clean_df[cols[0]].to_numpy(dtype=float),
                clean_df[cols[1]].to_numpy(dtype=float),
                group_names=cols,
                alpha=alpha,
            )
        elif test_name == "Repeated Measures ANOVA":
            res = repeated_measures_anova(clean_df, alpha=alpha)
        else:
            res = friedman_test(clean_df, alpha=alpha)
        res.warnings = prep_warnings + res.warnings
        return res

    if test_name == "Wilcoxon Signed-Rank Test":
        if "cols" in cfg and cfg["cols"] and len(cfg["cols"]) == 2:
            cols = cfg["cols"]
            clean_df, prep_warnings = extract_paired_or_repeated(df, cols, numeric=True)
            res = wilcoxon_signed_rank(
                clean_df[cols[0]].to_numpy(dtype=float),
                clean_df[cols[1]].to_numpy(dtype=float),
                group_names=cols,
                alpha=alpha,
            )
        else:
            y_col = cfg["y_col"]
            target = float(cfg.get("target", 0.0))
            prep = prepare_dataframe(df[[y_col]], numeric_cols=[y_col])
            prep_warnings = prep.warnings
            arr = prep.df[y_col].dropna().to_numpy(dtype=float)
            res = wilcoxon_signed_rank(arr, target=target, group_names=[y_col], alpha=alpha)
        res.warnings = prep_warnings + res.warnings
        return res

    if test_name == "MANOVA":
        y_cols = cfg["y_cols"]
        group_col = cfg["group_col"]
        prep = prepare_dataframe(df[y_cols + [group_col]], numeric_cols=y_cols)
        res = manova(prep.df, y_cols=y_cols, group_col=group_col, alpha=alpha)
        res.warnings = prep.warnings + res.warnings
        return res

    # --- Normality & Descriptive ---
    if test_name == "Normality Test (Anderson-Darling, Shapiro-Wilk)":
        cols = cfg.get("cols") or ([cfg["y_col"]] if "y_col" in cfg else [])
        prep = prepare_dataframe(df[cols], numeric_cols=cols)
        groups = [prep.df[c].dropna().to_numpy(dtype=float) for c in cols]
        res = normality_test(groups, group_names=cols, alpha=alpha)
        res.warnings = prep.warnings + res.warnings
        return res

    if test_name == "Descriptive Statistics (Mean, Median, SD, Variance, Range, IQR, Z-score)":
        y_col = cfg["y_col"]
        prep = prepare_dataframe(df[[y_col]], numeric_cols=[y_col])
        arr = prep.df[y_col].dropna().to_numpy(dtype=float)
        res = descriptive_stats(arr, name=y_col, alpha=alpha)
        res.warnings = prep.warnings + res.warnings
        return res

    if test_name in ("Frequency Table", "Frequency Table (Percent, Proportion)"):
        y_col = cfg["y_col"]
        clean_df, prep_warnings = _drop_missing_with_warning(df, [y_col], "Frequency Table")
        res = frequency_table(clean_df[y_col], name=y_col, alpha=alpha)
        res.warnings = prep_warnings + res.warnings
        return res

    # --- Categorical & Poisson ---
    if test_name == "1 Proportion (Binomial)":
        y_col = cfg["y_col"]
        event_val = str(cfg["event_value"])
        target = float(cfg.get("target", 0.5))
        clean_df, prep_warnings = _drop_missing_with_warning(df, [y_col], "1 Proportion (Binomial)")
        clean = clean_df[y_col]
        _ensure_event_exists([clean], event_val)
        successes = int(_match_event(clean, event_val).sum())
        res = one_proportion_test(successes, len(clean), target=target, alpha=alpha)
        res.warnings = prep_warnings + res.warnings
        return res

    if test_name == "2 Proportions":
        y_col = cfg["y_col"]
        group_col = cfg["group_col"]
        event_val = str(cfg["event_value"])
        clean, prep_warnings = _drop_missing_with_warning(df, [y_col, group_col], "2 Proportions")
        _ensure_event_exists([clean[y_col]], event_val)
        grp_names = [str(g) for g in clean[group_col].unique()]
        if len(grp_names) != 2:
            raise ValueError(f"2 Proportions ต้องมี 2 กลุ่ม (พบ {len(grp_names)} กลุ่ม)")
        g1 = clean[clean[group_col].astype(str) == grp_names[0]][y_col]
        g2 = clean[clean[group_col].astype(str) == grp_names[1]][y_col]
        res = two_proportions_test(
            int(_match_event(g1, event_val).sum()),
            len(g1),
            int(_match_event(g2, event_val).sum()),
            len(g2),
            group_names=grp_names,
            alpha=alpha,
        )
        res.warnings = prep_warnings + res.warnings
        return res

    if test_name in ("Chi-Square Test", "Fisher's Exact Test"):
        row_col = cfg["row_col"]
        col_col = cfg["col_col"]
        clean_df, prep_warnings = _drop_missing_with_warning(df, [row_col, col_col], test_name)
        ct = pd.crosstab(clean_df[row_col], clean_df[col_col])
        if test_name == "Chi-Square Test":
            res = chi_square_test(ct.to_numpy(), alpha=alpha)
        else:
            res = fisher_exact_test(ct.to_numpy(), alpha=alpha)
        res.warnings = prep_warnings + res.warnings
        return res

    if test_name == "McNemar's Test":
        cols = cfg["cols"]
        event_val = str(cfg["event_value"])
        clean_df, prep_warnings = extract_paired_or_repeated(df, cols, numeric=False)
        _ensure_event_exists([clean_df[cols[0]], clean_df[cols[1]]], event_val)
        s1 = _match_event(clean_df[cols[0]], event_val)
        s2 = _match_event(clean_df[cols[1]], event_val)
        ct = pd.crosstab(s1, s2).reindex(index=[False, True], columns=[False, True], fill_value=0)
        res = mcnemar_exact_test(table=ct.to_numpy(), alpha=alpha)
        res.warnings = prep_warnings + res.warnings
        return res

    if test_name == "Cochran's Q Test":
        cols = cfg["cols"]
        event_val = str(cfg["event_value"])
        clean_df, prep_warnings = extract_paired_or_repeated(df, cols, numeric=False)
        _ensure_event_exists([clean_df[c] for c in cols], event_val)
        bin_df = clean_df.apply(lambda col: _match_event(col, event_val).astype(int))
        res = cochran_q_test(bin_df, alpha=alpha)
        res.warnings = prep_warnings + res.warnings
        return res

    if test_name == "1-Sample Poisson Rate":
        count_col = cfg["count_col"]
        exposure_col = cfg["exposure_col"]
        target = float(cfg["target"])
        prep = prepare_dataframe(df[[count_col, exposure_col]], numeric_cols=[count_col, exposure_col])
        clean = prep.df.dropna()
        res = one_sample_poisson_rate(
            events=int(clean[count_col].sum()),
            exposure=float(clean[exposure_col].sum()),
            target_rate=target,
            alpha=alpha,
        )
        res.warnings = prep.warnings + res.warnings
        return res

    if test_name == "2-Sample Poisson Rate":
        count_col = cfg["count_col"]
        exposure_col = cfg["exposure_col"]
        group_col = cfg["group_col"]
        prep = prepare_dataframe(df[[count_col, exposure_col, group_col]], numeric_cols=[count_col, exposure_col])
        clean = prep.df.dropna()
        grp_names = [str(g) for g in clean[group_col].unique()]
        if len(grp_names) != 2:
            raise ValueError(f"2-Sample Poisson Rate ต้องมี 2 กลุ่ม (พบ {len(grp_names)} กลุ่ม)")
        g1 = clean[clean[group_col].astype(str) == grp_names[0]]
        g2 = clean[clean[group_col].astype(str) == grp_names[1]]
        res = two_sample_poisson_rate(
            int(g1[count_col].sum()),
            float(g1[exposure_col].sum()),
            int(g2[count_col].sum()),
            float(g2[exposure_col].sum()),
            group_names=grp_names,
            alpha=alpha,
        )
        res.warnings = prep.warnings + res.warnings
        return res

    if test_name in ("Pearson Correlation", "Spearman Correlation"):
        cols = cfg.get("cols", [])
        if len(cols) != 2:
            raise ValueError(f"{test_name} ต้องเลือกคอลัมน์ 2 คอลัมน์")
        if cols[0] == cols[1]:
            raise ValueError("กรุณาเลือกคอลัมน์ที่แตกต่างกัน 2 คอลัมน์")
        work = df[list(cols)].copy()
        for col in cols:
            converted = pd.to_numeric(work[col], errors="coerce")
            non_num = int(converted.isna().sum() - work[col].isna().sum())
            if non_num > 0:
                raise ValueError(f"คอลัมน์ '{col}' ต้องเป็นตัวเลขเท่านั้น")
            work[col] = converted
        x_arr = work[cols[0]].to_numpy(dtype=float)
        y_arr = work[cols[1]].to_numpy(dtype=float)
        if test_name == "Pearson Correlation":
            return pearson_correlation(x_arr, y_arr, x_name=cols[0], y_name=cols[1], alpha=alpha)
        return spearman_correlation(x_arr, y_arr, x_name=cols[0], y_name=cols[1], alpha=alpha)

    if test_name == "Linear Regression":
        return linear_regression(df, cfg.get("y_col", ""), cfg.get("x_cols", []), alpha=alpha)

    if test_name == "Multiple Regression":
        return multiple_regression(df, cfg.get("y_col", ""), cfg.get("x_cols", []), alpha=alpha)

    if test_name == "Binary Logistic Regression":
        return binary_logistic_regression(
            df,
            cfg.get("y_col", ""),
            cfg.get("x_cols", []),
            event_value=str(cfg.get("event_value", "")),
            alpha=alpha,
        )

    if test_name == "Multinomial Logistic Regression":
        return multinomial_logistic_regression(
            df,
            cfg.get("y_col", ""),
            cfg.get("x_cols", []),
            reference=cfg.get("reference"),
            alpha=alpha,
        )

    raise ValueError(f"ไม่รองรับการทดสอบ '{test_name}'")


def run_from_answers(
    answers: dict[str, str],
    df: pd.DataFrame,
    config: Optional[dict[str, Any]] = None,
) -> StatResult:
    """รันการทดสอบโดยเริ่มจากคำตอบแบบสอบถามใน rules.py"""
    test_name = resolve_test_from_answers(answers)
    return run_test(test_name, df, config)
