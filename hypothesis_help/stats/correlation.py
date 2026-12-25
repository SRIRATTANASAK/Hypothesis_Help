"""การคำนวณ Correlation (Pearson และ Spearman) พร้อม Normality อัตโนมัติ (ห้าม import PySide6)"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy import stats

from hypothesis_help.stats.base import StatResult, summarize_numeric_group
from hypothesis_help.stats.normality import check_single_group_normality


def _prepare_pair(
    x: np.ndarray,
    y: np.ndarray,
    x_name: str,
    y_name: str,
) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """จัดเตรียมข้อมูลคู่ (x, y) ตัดแถวที่มีค่าว่างและตรวจสอบความถูกต้อง"""
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    if len(arr_x) != len(arr_y):
        raise ValueError("ความยาวของข้อมูลทั้ง 2 คอลัมน์ไม่เท่ากัน")

    valid_mask = ~(np.isnan(arr_x) | np.isnan(arr_y))
    dropped = int(len(arr_x) - np.sum(valid_mask))
    warnings: list[str] = []
    if dropped > 0:
        warnings.append(f"ตัดแถวที่มีค่าว่างออก {dropped} แถว (เหลือ {int(np.sum(valid_mask))} แถว)")

    clean_x = arr_x[valid_mask]
    clean_y = arr_y[valid_mask]

    if len(clean_x) < 3:
        raise ValueError(f"ข้อมูลน้อยเกินไปสำหรับ Correlation (ต้องการอย่างน้อย 3 แถว พบ {len(clean_x)} แถว)")

    if np.ptp(clean_x) == 0:
        raise ValueError(f"คอลัมน์ '{x_name}' มีค่าคงที่ (Variance = 0) ไม่สามารถคำนวณ Correlation ได้")
    if np.ptp(clean_y) == 0:
        raise ValueError(f"คอลัมน์ '{y_name}' มีค่าคงที่ (Variance = 0) ไม่สามารถคำนวณ Correlation ได้")

    return clean_x, clean_y, warnings


def _correlation_normality(
    clean_x: np.ndarray,
    clean_y: np.ndarray,
    x_name: str,
    y_name: str,
    alpha: float,
) -> tuple[dict[str, Any], list[str]]:
    """ตรวจ Normality ของทั้ง 2 ตัวแปรและแนะนำ Pearson หรือ Spearman"""
    res_x = check_single_group_normality(clean_x, group_name=x_name, alpha=alpha)
    res_y = check_single_group_normality(clean_y, group_name=y_name, alpha=alpha)
    per_group = [res_x, res_y]
    warnings: list[str] = list(res_x["warnings"]) + list(res_y["warnings"])
    all_normal = bool(res_x["is_normal"] and res_y["is_normal"])

    if all_normal:
        recommended = "Pearson Correlation"
        reason = "ตัวแปรทั้งสองมีการแจกแจงแบบ Normal จึงแนะนำ Pearson Correlation"
    else:
        recommended = "Spearman Correlation"
        reason = "มีตัวแปรที่ไม่ได้แจกแจงแบบ Normal จึงแนะนำ Spearman Correlation"

    normality = {
        "per_group": per_group,
        "all_normal": all_normal,
        "recommended_test": recommended,
        "reason": reason,
    }
    return normality, warnings


def _pearson_ci_95(r: float, n: int) -> tuple[float | None, float | None]:
    """คำนวณ 95% Confidence Interval ของ Pearson r ด้วย Fisher z-transformation"""
    if n <= 3:
        return None, None
    if abs(r) >= 1.0:
        return float(r), float(r)
    z = math.atanh(r)
    se = 1.0 / math.sqrt(n - 3)
    z_crit = float(stats.norm.ppf(0.975))
    ci_low = math.tanh(z - z_crit * se)
    ci_high = math.tanh(z + z_crit * se)
    return float(ci_low), float(ci_high)


def pearson_correlation(
    x: np.ndarray,
    y: np.ndarray,
    x_name: str = "X",
    y_name: str = "Y",
    alpha: float = 0.05,
) -> StatResult:
    """คำนวณ Pearson Correlation พร้อม 95% CI และตรวจ Normality อัตโนมัติ"""
    clean_x, clean_y, warnings = _prepare_pair(x, y, x_name, y_name)
    n = len(clean_x)
    res = stats.pearsonr(clean_x, clean_y)
    r = float(res.statistic)
    p_val = float(res.pvalue)
    ci_low, ci_high = _pearson_ci_95(r, n)
    if ci_low is None:
        warnings.append("จำนวนข้อมูลน้อยเกินไปสำหรับคำนวณ 95% CI ของ r (ต้องมี n >= 4)")

    normality, norm_warnings = _correlation_normality(clean_x, clean_y, x_name, y_name, alpha)
    warnings.extend(norm_warnings)

    return StatResult(
        test_name="Pearson Correlation",
        h0=f"ไม่มีความสัมพันธ์เชิงเส้นระหว่าง {x_name} และ {y_name} (ρ = 0)",
        h1=f"มีความสัมพันธ์เชิงเส้นระหว่าง {x_name} และ {y_name} (ρ ≠ 0)",
        statistic=r,
        df=n - 2,
        p_value=p_val,
        alpha=alpha,
        effect_size=r,
        effect_size_name="r",
        group_summaries=[
            summarize_numeric_group(x_name, clean_x),
            summarize_numeric_group(y_name, clean_y),
        ],
        normality=normality,
        warnings=warnings,
        extra={
            "n": n,
            "ci_low": ci_low,
            "ci_high": ci_high,
            "x_name": x_name,
            "y_name": y_name,
        },
    )


def spearman_correlation(
    x: np.ndarray,
    y: np.ndarray,
    x_name: str = "X",
    y_name: str = "Y",
    alpha: float = 0.05,
) -> StatResult:
    """คำนวณ Spearman Rank Correlation พร้อมตรวจ Normality อัตโนมัติ"""
    clean_x, clean_y, warnings = _prepare_pair(x, y, x_name, y_name)
    n = len(clean_x)
    res = stats.spearmanr(clean_x, clean_y)
    rho = float(res.statistic)
    p_val = float(res.pvalue)

    normality, norm_warnings = _correlation_normality(clean_x, clean_y, x_name, y_name, alpha)
    warnings.extend(norm_warnings)

    return StatResult(
        test_name="Spearman Correlation",
        h0=f"ไม่มีความสัมพันธ์แบบลำดับระหว่าง {x_name} และ {y_name} (ρs = 0)",
        h1=f"มีความสัมพันธ์แบบลำดับระหว่าง {x_name} และ {y_name} (ρs ≠ 0)",
        statistic=rho,
        df=None,
        p_value=p_val,
        alpha=alpha,
        effect_size=rho,
        effect_size_name="rho",
        group_summaries=[
            summarize_numeric_group(x_name, clean_x),
            summarize_numeric_group(y_name, clean_y),
        ],
        normality=normality,
        warnings=warnings,
        extra={
            "n": n,
            "x_name": x_name,
            "y_name": y_name,
        },
    )
