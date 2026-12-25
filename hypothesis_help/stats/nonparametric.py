"""การทดสอบทางสถิติแบบ Non-parametric (ห้าม import PySide6)"""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd
from scipy import stats

from hypothesis_help.stats.base import StatResult, summarize_numeric_group


def wilcoxon_signed_rank(
    g1: np.ndarray,
    g2: Optional[np.ndarray] = None,
    target: float = 0.0,
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """Wilcoxon Signed-Rank Test สำหรับ 1 กลุ่มเทียบค่าเป้าหมาย หรือ 2 กลุ่มจับคู่"""
    a1 = np.asarray(g1, dtype=float)
    if g2 is None:
        a1 = a1[~np.isnan(a1)]
        if len(a1) < 1:
            raise ValueError("Wilcoxon Signed-Rank Test ต้องมีข้อมูลอย่างน้อย 1 ค่า")
        diff = a1 - target
        res = stats.wilcoxon(diff, alternative="two-sided")
        name = group_names[0] if group_names else "Sample"
        return StatResult(
            test_name="Wilcoxon Signed-Rank Test",
            h0=f"Median = {target}",
            h1=f"Median ≠ {target}",
            statistic=float(res.statistic),
            df=None,
            p_value=float(res.pvalue),
            alpha=alpha,
            group_summaries=[summarize_numeric_group(name, a1)],
        )

    a2 = np.asarray(g2, dtype=float)
    if len(a1) != len(a2):
        raise ValueError("Wilcoxon Signed-Rank Test แบบจับคู่ต้องมีจำนวนข้อมูลเท่ากัน")
    mask = ~(np.isnan(a1) | np.isnan(a2))
    a1, a2 = a1[mask], a2[mask]
    if len(a1) < 1:
        raise ValueError("Wilcoxon Signed-Rank Test ต้องมีคู่ข้อมูลอย่างน้อย 1 คู่")

    names = group_names or ["Before", "After"]
    res = stats.wilcoxon(a1, a2, alternative="two-sided")
    return StatResult(
        test_name="Wilcoxon Signed-Rank Test",
        h0=f"Median({names[0]} - {names[1]}) = 0",
        h1=f"Median({names[0]} - {names[1]}) ≠ 0",
        statistic=float(res.statistic),
        df=None,
        p_value=float(res.pvalue),
        alpha=alpha,
        group_summaries=[
            summarize_numeric_group(names[0], a1),
            summarize_numeric_group(names[1], a2),
        ],
    )


def mann_whitney_u(
    g1: np.ndarray,
    g2: np.ndarray,
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """Mann-Whitney U Test เปรียบเทียบ 2 กลุ่มอิสระ"""
    a1 = np.asarray(g1, dtype=float)
    a1 = a1[~np.isnan(a1)]
    a2 = np.asarray(g2, dtype=float)
    a2 = a2[~np.isnan(a2)]
    if len(a1) < 1 or len(a2) < 1:
        raise ValueError("Mann-Whitney U Test ต้องมีข้อมูลอย่างน้อยกลุ่มละ 1 ค่า")

    names = group_names or ["Group 1", "Group 2"]
    res = stats.mannwhitneyu(a1, a2, alternative="two-sided")
    return StatResult(
        test_name="Mann-Whitney U Test",
        h0=f"การแจกแจงของ {names[0]} และ {names[1]} เท่ากัน",
        h1=f"การแจกแจงของ {names[0]} และ {names[1]} แตกต่างกัน",
        statistic=float(res.statistic),
        df=None,
        p_value=float(res.pvalue),
        alpha=alpha,
        group_summaries=[
            summarize_numeric_group(names[0], a1),
            summarize_numeric_group(names[1], a2),
        ],
    )


def kruskal_wallis(
    groups: list[np.ndarray],
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """Kruskal-Wallis Test เปรียบเทียบมากกว่า 2 กลุ่มอิสระ"""
    clean_groups = [np.asarray(g, dtype=float)[~np.isnan(np.asarray(g, dtype=float))] for g in groups]
    if len(clean_groups) < 2 or any(len(g) < 1 for g in clean_groups):
        raise ValueError("Kruskal-Wallis Test ต้องมีอย่างน้อย 2 กลุ่ม และแต่ละกลุ่มมีข้อมูลอย่างน้อย 1 ค่า")

    names = group_names or [f"Group {i + 1}" for i in range(len(clean_groups))]
    res = stats.kruskal(*clean_groups)
    return StatResult(
        test_name="Kruskal-Wallis Test",
        h0="การแจกแจงของทุกกลุ่มเท่ากัน",
        h1="มีอย่างน้อย 1 กลุ่มที่มีการแจกแจงแตกต่างจากกลุ่มอื่น",
        statistic=float(res.statistic),
        df=int(len(clean_groups) - 1),
        p_value=float(res.pvalue),
        alpha=alpha,
        group_summaries=[summarize_numeric_group(n, g) for n, g in zip(names, clean_groups)],
    )


def friedman_test(
    df_wide: pd.DataFrame,
    alpha: float = 0.05,
) -> StatResult:
    """Friedman Test สำหรับข้อมูลวัดซ้ำมากกว่า 2 ครั้ง"""
    if df_wide.shape[1] < 3 or df_wide.shape[0] < 2:
        raise ValueError("Friedman Test ต้องมีอย่างน้อย 3 คอลัมน์และ 2 แถว")

    cols = list(df_wide.columns)
    arrays = [df_wide[c].to_numpy(dtype=float) for c in cols]
    res = stats.friedmanchisquare(*arrays)
    return StatResult(
        test_name="Friedman Test",
        h0="การแจกแจงในทุกครั้งที่วัดเท่ากัน",
        h1="มีอย่างน้อย 1 ครั้งที่วัดที่มีการแจกแจงแตกต่างจากครั้งอื่น",
        statistic=float(res.statistic),
        df=int(len(cols) - 1),
        p_value=float(res.pvalue),
        alpha=alpha,
        group_summaries=[summarize_numeric_group(c, a) for c, a in zip(cols, arrays)],
    )
