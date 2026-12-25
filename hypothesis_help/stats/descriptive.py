"""การคำนวณ Descriptive Statistics และ Frequency Table (ห้าม import PySide6)"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from hypothesis_help.stats.base import StatResult


def descriptive_stats(
    data: np.ndarray,
    name: str = "Sample",
    alpha: float = 0.05,
) -> StatResult:
    """คำนวณ Mean, Median, SD, Variance, Range, IQR (แบบ Minitab: method='weibull'), Z-score"""
    arr = np.asarray(data, dtype=float)
    arr = arr[~np.isnan(arr)]
    n = len(arr)
    if n == 0:
        raise ValueError("ไม่มีข้อมูลตัวเลขสำหรับคำนวณ Descriptive Statistics")

    mean_val = float(np.mean(arr))
    median_val = float(np.median(arr))
    sd_val = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    var_val = float(np.var(arr, ddof=1)) if n > 1 else 0.0
    min_val = float(np.min(arr))
    max_val = float(np.max(arr))
    range_val = max_val - min_val

    q1, q3 = np.percentile(arr, [25, 75], method="weibull")
    iqr_val = float(q3 - q1)
    z_scores = ((arr - mean_val) / sd_val).tolist() if sd_val > 0 else [0.0] * n

    summary = {
        "group": name,
        "n": n,
        "mean": mean_val,
        "median": median_val,
        "sd": sd_val,
        "variance": var_val,
        "min": min_val,
        "max": max_val,
        "range": range_val,
        "q1": float(q1),
        "q3": float(q3),
        "iqr": iqr_val,
    }

    return StatResult(
        test_name="Descriptive Statistics (Mean, Median, SD, Variance, Range, IQR, Z-score)",
        h0="-",
        h1="-",
        statistic=mean_val,
        df=None,
        p_value=None,
        alpha=alpha,
        reject_h0=None,
        group_summaries=[summary],
        extra={"values": arr.tolist(), "z_scores": z_scores, **summary},
    )


def frequency_table(
    series: pd.Series,
    name: str = "Variable",
    alpha: float = 0.05,
) -> StatResult:
    """สร้างตารางความถี่ (Count, Percent, Proportion)"""
    clean = series.dropna()
    n = len(clean)
    if n == 0:
        raise ValueError("ไม่มีข้อมูลสำหรับสร้าง Frequency Table")

    counts = clean.value_counts(dropna=True)
    rows: list[dict[str, Any]] = []
    for val, cnt in counts.items():
        prop = float(cnt / n)
        rows.append(
            {
                "value": str(val),
                "count": int(cnt),
                "proportion": prop,
                "percent": prop * 100.0,
            }
        )

    return StatResult(
        test_name="Frequency Table",
        h0="-",
        h1="-",
        statistic=float(n),
        df=None,
        p_value=None,
        alpha=alpha,
        reject_h0=None,
        group_summaries=rows,
        extra={"variable": name, "total_n": n, "rows": rows},
    )
