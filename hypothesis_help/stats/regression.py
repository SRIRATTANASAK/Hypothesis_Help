"""การคำนวณ Regression (Linear, Multiple, Binary Logistic, Multinomial Logistic) (ห้าม import PySide6)"""

from __future__ import annotations

from typing import Any, Optional
import warnings as py_warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.sm_exceptions import PerfectSeparationError, PerfectSeparationWarning

from hypothesis_help.stats.base import StatResult
from hypothesis_help.stats.normality import check_single_group_normality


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


def _validate_regression_inputs(
    df: pd.DataFrame,
    y_col: str,
    x_cols: list[str],
    min_x: int,
    max_x: Optional[int] = None,
    y_must_be_numeric: bool = True,
) -> tuple[pd.DataFrame, list[str]]:
    """ตรวจสอบความถูกต้องของคอลัมน์, แปลงตัวเลข, ตัดค่าว่างพร้อมคำเตือน, และตรวจ rank"""
    if not y_col:
        raise ValueError("กรุณาเลือกคอลัมน์ตัวแปรตาม (Y)")
    if len(x_cols) < min_x:
        raise ValueError(f"จำนวนตัวแปรอิสระ (X) น้อยเกินไป (ต้องการอย่างน้อย {min_x} คอลัมน์)")
    if max_x is not None and len(x_cols) > max_x:
        raise ValueError(f"จำนวนตัวแปรอิสระ (X) มากเกินไป (ต้องการไม่เกิน {max_x} คอลัมน์)")
    if y_col in x_cols:
        raise ValueError(f"คอลัมน์ Y ('{y_col}') ต้องไม่ซ้ำกับคอลัมน์ X")
    if len(set(x_cols)) != len(x_cols):
        raise ValueError("คอลัมน์ X มีชื่อซ้ำกัน")

    cols_needed = [y_col] + list(x_cols)
    work = df[cols_needed].copy()
    warnings: list[str] = []

    # แปลง X เป็นตัวเลขทั้งหมด (และ Y ถ้าต้องการ)
    numeric_targets = list(x_cols) + ([y_col] if y_must_be_numeric else [])
    for col in numeric_targets:
        converted = pd.to_numeric(work[col], errors="coerce")
        non_num = int(converted.isna().sum() - work[col].isna().sum())
        if non_num > 0:
            raise ValueError(f"คอลัมน์ '{col}' ต้องเป็นตัวเลขเท่านั้น (พบค่าที่ไม่ใช่ตัวเลข {non_num} ค่า)")
        work[col] = converted

    n_before = len(work)
    clean = work.dropna(subset=cols_needed).copy()
    dropped = n_before - len(clean)
    if dropped > 0:
        warnings.append(f"ตัดแถวที่มีค่าว่างออก {dropped} แถว (เหลือ {len(clean)} แถว)")

    n = len(clean)
    if n <= len(x_cols) + 1:
        raise ValueError(
            f"ข้อมูลน้อยเกินไปสำหรับ Regression (n={n} ต้องมากกว่าจำนวน predictor + 1 = {len(x_cols) + 1})"
        )

    # ตรวจค่าคงที่
    if y_must_be_numeric and np.ptp(clean[y_col].to_numpy(dtype=float)) == 0:
        raise ValueError(f"คอลัมน์ Y ('{y_col}') มีค่าคงที่ (Variance = 0)")
    for col in x_cols:
        if np.ptp(clean[col].to_numpy(dtype=float)) == 0:
            raise ValueError(f"คอลัมน์ X ('{col}') มีค่าคงที่ (Variance = 0)")

    # ตรวจ design matrix เต็ม rank (predictor ซ้ำซ้อนสมบูรณ์)
    X_mat = clean[x_cols].to_numpy(dtype=float)
    X_const = sm.add_constant(X_mat, has_constant="add")
    if np.linalg.matrix_rank(X_const) < X_const.shape[1]:
        raise ValueError("ตัวแปรอิสระ (X) มีความซ้ำซ้อนสมบูรณ์ (Perfect Multicollinearity / Matrix ไม่เต็ม Rank)")

    return clean, warnings


def _format_equation(y_col: str, terms: list[str], params: np.ndarray) -> str:
    """สร้างสมการถดถอยเชิงเส้น เช่น y = 1.0179 + 1.9988*x1"""
    parts = [f"{float(params[0]):.4f}"]
    for term, coef in zip(terms[1:], params[1:]):
        c = float(coef)
        sign = "+" if c >= 0 else "-"
        parts.append(f"{sign} {abs(c):.4f}*{term}")
    return f"{y_col} = " + " ".join(parts)


def _residual_normality(residuals: np.ndarray, test_name: str, alpha: float) -> tuple[dict[str, Any], list[str]]:
    """ตรวจ Normality ของส่วนเหลือ (Residuals) สำหรับ Linear / Multiple Regression"""
    res_norm = check_single_group_normality(residuals, group_name="Residuals", alpha=alpha)
    is_norm = bool(res_norm["is_normal"])
    if is_norm:
        reason = "ส่วนเหลือ (Residuals) มีการแจกแจงแบบ Normal"
    else:
        reason = "ส่วนเหลือ (Residuals) ไม่มีการแจกแจงแบบ Normal แนะนำให้ดูกราฟส่วนเหลือ หรือแปลงข้อมูลแล้วรันใหม่"
    normality = {
        "per_group": [res_norm],
        "all_normal": is_norm,
        "recommended_test": test_name,
        "reason": reason,
    }
    return normality, list(res_norm["warnings"])


def linear_regression(
    df: pd.DataFrame,
    y_col: str,
    x_cols: list[str],
    alpha: float = 0.05,
) -> StatResult:
    """คำนวณ Simple Linear Regression (X 1 ตัวแปร)"""
    clean, warnings = _validate_regression_inputs(df, y_col, x_cols, min_x=1, max_x=1, y_must_be_numeric=True)
    return _fit_ols(clean, y_col, x_cols, "Linear Regression", warnings, alpha)


def multiple_regression(
    df: pd.DataFrame,
    y_col: str,
    x_cols: list[str],
    alpha: float = 0.05,
) -> StatResult:
    """คำนวณ Multiple Linear Regression (X >= 2 ตัวแปร) พร้อมคำนวณ VIF"""
    clean, warnings = _validate_regression_inputs(df, y_col, x_cols, min_x=2, max_x=None, y_must_be_numeric=True)
    return _fit_ols(clean, y_col, x_cols, "Multiple Regression", warnings, alpha)


def _fit_ols(
    clean: pd.DataFrame,
    y_col: str,
    x_cols: list[str],
    test_name: str,
    warnings: list[str],
    alpha: float,
) -> StatResult:
    y = clean[y_col].to_numpy(dtype=float)
    X_raw = clean[x_cols].to_numpy(dtype=float)
    X_const = sm.add_constant(X_raw, has_constant="add")
    model = sm.OLS(y, X_const).fit()

    terms = ["Intercept"] + list(x_cols)
    is_multiple = len(x_cols) >= 2
    coef_rows: list[dict[str, Any]] = []
    for idx, term in enumerate(terms):
        row: dict[str, Any] = {
            "term": term,
            "coefficient": float(model.params[idx]),
            "se": float(model.bse[idx]),
            "p_value": float(model.pvalues[idx]),
        }
        if is_multiple:
            if idx == 0:
                row["vif"] = None
            else:
                vif_val = float(variance_inflation_factor(X_const, idx))
                row["vif"] = vif_val
                if vif_val > 10.0:
                    warnings.append(f"ตัวแปร '{term}' มีค่า VIF = {vif_val:.2f} (> 10) บ่งชี้ภาวะ Multicollinearity")
        coef_rows.append(row)

    fitted = model.fittedvalues.astype(float).tolist()
    residuals = model.resid.astype(float).tolist()
    normality, norm_warnings = _residual_normality(model.resid, test_name, alpha)
    warnings.extend(norm_warnings)

    return StatResult(
        test_name=test_name,
        h0="ตัวแปรอิสระทั้งหมดไม่มีผลต่อตัวแปรตาม (β1 = β2 = ... = 0)",
        h1="มีตัวแปรอิสระอย่างน้อย 1 ตัวที่มีผลต่อตัวแปรตาม",
        statistic=float(model.fvalue),
        df=(int(model.df_model), int(model.df_resid)),
        p_value=float(model.f_pvalue),
        alpha=alpha,
        effect_size=float(model.rsquared),
        effect_size_name="R²",
        normality=normality,
        warnings=warnings,
        extra={
            "equation": _format_equation(y_col, terms, model.params),
            "coefficients": coef_rows,
            "model_stats": {
                "n": int(model.nobs),
                "r_squared": float(model.rsquared),
                "adj_r_squared": float(model.rsquared_adj),
            },
            "fitted": fitted,
            "residuals": residuals,
            "y_col": y_col,
            "x_cols": list(x_cols),
        },
    )


def binary_logistic_regression(
    df: pd.DataFrame,
    y_col: str,
    x_cols: list[str],
    event_value: str,
    alpha: float = 0.05,
) -> StatResult:
    """คำนวณ Binary Logistic Regression พร้อม Odds Ratio และ Confusion Matrix ที่ cutoff 0.5"""
    clean, warnings = _validate_regression_inputs(df, y_col, x_cols, min_x=1, max_x=None, y_must_be_numeric=False)

    unique_norm = {_normalize_event_str(v) for v in clean[y_col].unique()}
    if len(unique_norm) != 2:
        raise ValueError(f"Binary Logistic Regression ต้องมีค่า Y พอดี 2 ค่า (พบ {len(unique_norm)} ค่า)")

    target_norm = _normalize_event_str(event_value)
    if target_norm not in unique_norm:
        raise ValueError(f"ไม่พบค่า Event '{event_value}' ในคอลัมน์ '{y_col}'")

    y_bin = (clean[y_col].map(_normalize_event_str) == target_norm).astype(int).to_numpy()
    n_events = int(np.sum(y_bin == 1))
    n_non_events = int(np.sum(y_bin == 0))
    if min(n_events, n_non_events) / len(x_cols) < 10:
        warnings.append(
            f"จำนวนเหตุการณ์ต่อตัวแปรอิสระน้อยกว่า 10 (min={min(n_events, n_non_events)}, predictors={len(x_cols)})"
        )

    X_raw = clean[x_cols].to_numpy(dtype=float)
    X_const = sm.add_constant(X_raw, has_constant="add")

    try:
        with py_warnings.catch_warnings(record=True) as caught_warnings:
            py_warnings.simplefilter("always", PerfectSeparationWarning)
            model = sm.Logit(y_bin, X_const).fit(disp=False)
        if any(issubclass(w.category, PerfectSeparationWarning) for w in caught_warnings):
            raise ValueError("ไม่สามารถประมาณค่าโมเดล Logistic ได้ (เกิด Perfect Separation)")
    except (PerfectSeparationError, np.linalg.LinAlgError) as exc:
        raise ValueError(f"ไม่สามารถประมาณค่าโมเดล Logistic ได้ (อาจเกิด Perfect Separation): {exc}") from exc

    if not model.mle_retvals.get("converged", True):
        raise ValueError("โมเดล Binary Logistic Regression ไม่ลู่เข้า (Did not converge)")

    terms = ["Intercept"] + list(x_cols)
    coef_rows: list[dict[str, Any]] = []
    for idx, term in enumerate(terms):
        coef_val = float(model.params[idx])
        coef_rows.append(
            {
                "term": term,
                "coefficient": coef_val,
                "se": float(model.bse[idx]),
                "p_value": float(model.pvalues[idx]),
                "odds_ratio": None if idx == 0 else float(np.exp(coef_val)),
            }
        )

    probs = model.predict(X_const)
    preds = (probs >= 0.5).astype(int)
    tn = int(np.sum((y_bin == 0) & (preds == 0)))
    fp = int(np.sum((y_bin == 0) & (preds == 1)))
    fn = int(np.sum((y_bin == 1) & (preds == 0)))
    tp = int(np.sum((y_bin == 1) & (preds == 1)))
    accuracy = float((tn + tp) / len(y_bin))

    confusion = [
        {"Actual \\ Predicted": "0 (Non-Event)", "Predicted 0": tn, "Predicted 1": fp},
        {"Actual \\ Predicted": "1 (Event)", "Predicted 0": fn, "Predicted 1": tp},
    ]

    return StatResult(
        test_name="Binary Logistic Regression",
        h0="ตัวแปรอิสระทั้งหมดไม่มีผลต่อความน่าจะเป็นของการเกิด Event (β1 = β2 = ... = 0)",
        h1="มีตัวแปรอิสระอย่างน้อย 1 ตัวที่มีผลต่อความน่าจะเป็นของการเกิด Event",
        statistic=float(model.llr),
        df=int(model.df_model),
        p_value=float(model.llr_pvalue),
        alpha=alpha,
        effect_size=float(model.prsquared),
        effect_size_name="McFadden R²",
        normality=None,
        warnings=warnings,
        extra={
            "coefficients": coef_rows,
            "confusion": confusion,
            "confusion_counts": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
            "model_stats": {
                "n": int(model.nobs),
                "mcfadden_r2": float(model.prsquared),
                "accuracy": accuracy,
            },
            "y_col": y_col,
            "x_cols": list(x_cols),
            "event_value": event_value,
        },
    )


def multinomial_logistic_regression(
    df: pd.DataFrame,
    y_col: str,
    x_cols: list[str],
    reference: Optional[str] = None,
    alpha: float = 0.05,
) -> StatResult:
    """คำนวณ Multinomial Logistic Regression เทียบกับหมวดอ้างอิง (Reference)"""
    clean, warnings = _validate_regression_inputs(df, y_col, x_cols, min_x=1, max_x=None, y_must_be_numeric=False)

    y_strs = clean[y_col].map(_normalize_event_str)
    unique_cats = sorted(y_strs.unique().tolist())
    if len(unique_cats) < 3:
        raise ValueError(f"Multinomial Logistic Regression ต้องมีค่า Y อย่างน้อย 3 หมวด (พบ {len(unique_cats)} หมวด)")

    if reference is not None and str(reference).strip() != "":
        ref_str = _normalize_event_str(reference)
        if ref_str not in unique_cats:
            raise ValueError(f"ไม่พบหมวดอ้างอิง '{reference}' ในคอลัมน์ '{y_col}'")
    else:
        ref_str = unique_cats[0]

    other_cats = [c for c in unique_cats if c != ref_str]
    cat_order = [ref_str] + other_cats
    cat_to_code = {cat: idx for idx, cat in enumerate(cat_order)}
    y_codes = y_strs.map(cat_to_code).to_numpy(dtype=int)

    X_raw = clean[x_cols].to_numpy(dtype=float)
    X_const = sm.add_constant(X_raw, has_constant="add")

    try:
        with py_warnings.catch_warnings(record=True) as caught_warnings:
            py_warnings.simplefilter("always", PerfectSeparationWarning)
            model = sm.MNLogit(y_codes, X_const).fit(disp=False)
        if any(issubclass(w.category, PerfectSeparationWarning) for w in caught_warnings):
            raise ValueError("ไม่สามารถประมาณค่าโมเดล Multinomial Logistic ได้ (เกิด Perfect Separation)")
    except (PerfectSeparationError, np.linalg.LinAlgError) as exc:
        raise ValueError(f"ไม่สามารถประมาณค่าโมเดล Multinomial Logistic ได้: {exc}") from exc

    if not model.mle_retvals.get("converged", True):
        raise ValueError("โมเดล Multinomial Logistic Regression ไม่ลู่เข้า (Did not converge)")

    terms = ["Intercept"] + list(x_cols)
    params_df = model.params
    bse_df = model.bse
    pvals_df = model.pvalues

    coef_rows: list[dict[str, Any]] = []
    for col_idx, cat_name in enumerate(other_cats):
        for row_idx, term in enumerate(terms):
            coef_val = float(params_df[row_idx, col_idx])
            coef_rows.append(
                {
                    "category": f"{cat_name} (vs {ref_str})",
                    "term": term,
                    "coefficient": coef_val,
                    "se": float(bse_df[row_idx, col_idx]),
                    "p_value": float(pvals_df[row_idx, col_idx]),
                    "odds_ratio": None if row_idx == 0 else float(np.exp(coef_val)),
                }
            )

    probs = model.predict(X_const)
    pred_codes = np.argmax(probs, axis=1)
    accuracy = float(np.mean(pred_codes == y_codes))

    return StatResult(
        test_name="Multinomial Logistic Regression",
        h0="ตัวแปรอิสระทั้งหมดไม่มีผลต่อการจำแนกหมวดหมู่ (β = 0)",
        h1="มีตัวแปรอิสระอย่างน้อย 1 ตัวที่มีผลต่อการจำแนกหมวดหมู่",
        statistic=float(model.llr),
        df=int(model.df_model),
        p_value=float(model.llr_pvalue),
        alpha=alpha,
        effect_size=float(model.prsquared),
        effect_size_name="McFadden R²",
        normality=None,
        warnings=warnings,
        extra={
            "coefficients": coef_rows,
            "model_stats": {
                "n": int(model.nobs),
                "mcfadden_r2": float(model.prsquared),
                "accuracy": accuracy,
                "reference": ref_str,
            },
            "y_col": y_col,
            "x_cols": list(x_cols),
            "reference": ref_str,
        },
    )
