"""การทดสอบทางสถิติสำหรับข้อมูลเชิงกลุ่มและข้อมูลนับ (ห้าม import PySide6)"""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.contingency_tables import cochrans_q
from statsmodels.stats.proportion import proportions_ztest
from statsmodels.stats.rates import test_poisson, test_poisson_2indep

from hypothesis_help.stats.base import StatResult


def one_proportion_test(
    successes: int,
    n: int,
    target: float = 0.5,
    alpha: float = 0.05,
) -> StatResult:
    """1-Proportion Test (Exact Binomial)"""
    if n <= 0:
        raise ValueError("จำนวนตัวอย่าง (n) ต้องมากกว่า 0")
    if not (0.0 < target < 1.0):
        raise ValueError("ค่าเป้าหมาย (target proportion) ต้องอยู่ระหว่าง 0 ถึง 1")

    res = stats.binomtest(k=successes, n=n, p=target, alternative="two-sided")
    p_hat = successes / n
    return StatResult(
        test_name="1 Proportion (Binomial)",
        h0=f"p = {target}",
        h1=f"p ≠ {target}",
        statistic=float(p_hat),
        df=None,
        p_value=float(res.pvalue),
        alpha=alpha,
        group_summaries=[{"group": "Sample", "n": n, "events": successes, "proportion": p_hat}],
        extra={"successes": successes, "n": n},
    )


def two_proportions_test(
    s1: int,
    n1: int,
    s2: int,
    n2: int,
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """2-Proportions Test (Pooled Z-test) พร้อม Phi"""
    if n1 <= 0 or n2 <= 0:
        raise ValueError("จำนวนตัวอย่างของทั้ง 2 กลุ่มต้องมากกว่า 0")

    names = group_names or ["Group 1", "Group 2"]
    z_stat, p_val = proportions_ztest([s1, s2], [n1, n2], alternative="two-sided")
    total_n = n1 + n2
    phi = float(abs(z_stat) / np.sqrt(total_n)) if total_n > 0 else 0.0

    return StatResult(
        test_name="2 Proportions",
        h0=f"p({names[0]}) = p({names[1]})",
        h1=f"p({names[0]}) ≠ p({names[1]})",
        statistic=float(z_stat),
        df=None,
        p_value=float(p_val),
        alpha=alpha,
        effect_size=phi,
        effect_size_name="Phi",
        group_summaries=[
            {"group": names[0], "n": n1, "events": s1, "proportion": s1 / n1},
            {"group": names[1], "n": n2, "events": s2, "proportion": s2 / n2},
        ],
    )


def chi_square_test(
    table: np.ndarray | list[list[int]],
    alpha: float = 0.05,
) -> StatResult:
    """Chi-Square Test (ไม่ใช้ Yates' correction, เตือนเมื่อ Expected Count < 5)"""
    arr = np.asarray(table, dtype=float)
    if arr.ndim != 2 or arr.shape[0] < 2 or arr.shape[1] < 2:
        raise ValueError("ตาราง Contingency ต้องมีอย่างน้อย 2x2")

    chi2, p_val, dof, expected = stats.chi2_contingency(arr, correction=False)
    n_total = float(np.sum(arr))
    min_dim = min(arr.shape[0] - 1, arr.shape[1] - 1)
    if arr.shape == (2, 2):
        eff_name = "Phi"
        eff_val = float(np.sqrt(chi2 / n_total)) if n_total > 0 else 0.0
    else:
        eff_name = "Cramér's V"
        eff_val = float(np.sqrt(chi2 / (n_total * min_dim))) if (n_total * min_dim) > 0 else 0.0

    warnings: list[str] = []
    low_expected = int(np.sum(expected < 5))
    if low_expected > 0:
        warnings.append(
            f"พบช่องที่มี Expected Count < 5 จำนวน {low_expected} ช่อง (ควรพิจารณาใช้ Fisher's Exact Test สำหรับตาราง 2x2)"
        )

    return StatResult(
        test_name="Chi-Square Test",
        h0="ตัวแปรทั้งสองเป็นอิสระต่อกัน (ไม่มีความสัมพันธ์)",
        h1="ตัวแปรทั้งสองมีความสัมพันธ์กัน",
        statistic=float(chi2),
        df=int(dof),
        p_value=float(p_val),
        alpha=alpha,
        effect_size=eff_val,
        effect_size_name=eff_name,
        warnings=warnings,
        extra={"expected": expected.tolist(), "observed": arr.tolist()},
    )


def fisher_exact_test(
    table: np.ndarray | list[list[int]],
    alpha: float = 0.05,
) -> StatResult:
    """Fisher's Exact Test สำหรับตาราง 2x2"""
    arr = np.asarray(table, dtype=int)
    if arr.shape != (2, 2):
        raise ValueError("Fisher's Exact Test รองรับเฉพาะตาราง 2x2")

    odds_ratio, p_val = stats.fisher_exact(arr, alternative="two-sided")
    n_total = float(np.sum(arr))
    chi2, _, _, _ = stats.chi2_contingency(arr, correction=False)
    phi = float(np.sqrt(chi2 / n_total)) if n_total > 0 else 0.0

    return StatResult(
        test_name="Fisher's Exact Test",
        h0="ตัวแปรทั้งสองเป็นอิสระต่อกัน",
        h1="ตัวแปรทั้งสองมีความสัมพันธ์กัน",
        statistic=float(odds_ratio),
        df=None,
        p_value=float(p_val),
        alpha=alpha,
        effect_size=phi,
        effect_size_name="Phi",
        extra={"observed": arr.tolist()},
    )


def mcnemar_exact_test(
    table: Optional[np.ndarray | list[list[int]]] = None,
    b: Optional[int] = None,
    c: Optional[int] = None,
    alpha: float = 0.05,
) -> StatResult:
    """McNemar's Test (Exact Binomial บนคู่ discordant b และ c)"""
    if table is not None:
        arr = np.asarray(table, dtype=int)
        if arr.shape != (2, 2):
            raise ValueError("McNemar's Test ต้องใช้ตาราง 2x2")
        b_val = int(arr[0, 1])
        c_val = int(arr[1, 0])
    elif b is not None and c is not None:
        b_val = int(b)
        c_val = int(c)
    else:
        raise ValueError("ต้องระบุตาราง 2x2 หรือค่า discordant (b, c)")

    n_disc = b_val + c_val
    if n_disc == 0:
        p_val = 1.0
    else:
        p_val = float(stats.binomtest(k=min(b_val, c_val), n=n_disc, p=0.5, alternative="two-sided").pvalue)

    return StatResult(
        test_name="McNemar's Test",
        h0="สัดส่วนการเปลี่ยนแปลงทั้งสองทิศทางเท่ากัน (p_b = p_c)",
        h1="สัดส่วนการเปลี่ยนแปลงทั้งสองทิศทางไม่เท่ากัน (p_b ≠ p_c)",
        statistic=float(min(b_val, c_val)),
        df=None,
        p_value=p_val,
        alpha=alpha,
        extra={"b": b_val, "c": c_val, "n_discordant": n_disc},
    )


def cochran_q_test(
    df_binary_wide: pd.DataFrame,
    alpha: float = 0.05,
) -> StatResult:
    """Cochran's Q Test สำหรับข้อมูล Binary ที่วัดซ้ำมากกว่า 2 ครั้ง"""
    if df_binary_wide.shape[1] < 3 or df_binary_wide.shape[0] < 2:
        raise ValueError("Cochran's Q Test ต้องมีอย่างน้อย 3 คอลัมน์และ 2 แถว")

    arr = df_binary_wide.to_numpy(dtype=int)
    res = cochrans_q(arr)
    return StatResult(
        test_name="Cochran's Q Test",
        h0="สัดส่วน Event ในทุกครั้งที่วัดเท่ากัน",
        h1="มีอย่างน้อย 1 ครั้งที่วัดที่มีสัดส่วน Event แตกต่างจากครั้งอื่น",
        statistic=float(res.statistic),
        df=int(res.df),
        p_value=float(res.pvalue),
        alpha=alpha,
    )


def one_sample_poisson_rate(
    events: int,
    exposure: float,
    target_rate: float,
    alpha: float = 0.05,
) -> StatResult:
    """1-Sample Poisson Rate Test"""
    if exposure <= 0:
        raise ValueError("Exposure ต้องมากกว่า 0")
    if target_rate <= 0:
        raise ValueError("Target rate ต้องมากกว่า 0")

    res = test_poisson(count=events, nobs=exposure, value=target_rate, alternative="two-sided", method="exact-c")
    rate = events / exposure
    return StatResult(
        test_name="1-Sample Poisson Rate",
        h0=f"λ = {target_rate}",
        h1=f"λ ≠ {target_rate}",
        statistic=float(res.statistic),
        df=None,
        p_value=float(res.pvalue),
        alpha=alpha,
        group_summaries=[{"group": "Sample", "events": events, "exposure": exposure, "rate": rate}],
    )


def two_sample_poisson_rate(
    e1: int,
    n1: float,
    e2: int,
    n2: float,
    group_names: Optional[list[str]] = None,
    alpha: float = 0.05,
) -> StatResult:
    """2-Sample Poisson Rate Test"""
    if n1 <= 0 or n2 <= 0:
        raise ValueError("Exposure ของทั้ง 2 กลุ่มต้องมากกว่า 0")

    names = group_names or ["Group 1", "Group 2"]
    res = test_poisson_2indep(count1=e1, exposure1=n1, count2=e2, exposure2=n2, alternative="two-sided")
    return StatResult(
        test_name="2-Sample Poisson Rate",
        h0=f"λ({names[0]}) = λ({names[1]})",
        h1=f"λ({names[0]}) ≠ λ({names[1]})",
        statistic=float(res.statistic),
        df=None,
        p_value=float(res.pvalue),
        alpha=alpha,
        group_summaries=[
            {"group": names[0], "events": e1, "exposure": n1, "rate": e1 / n1},
            {"group": names[1], "events": e2, "exposure": n2, "rate": e2 / n2},
        ],
    )
