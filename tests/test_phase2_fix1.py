"""ชุดทดสอบเพิ่มเติมสำหรับใบงานแก้ไขเฟส 2 (รอบที่ 2): ข้อ 1, 2, 3, 7, 8"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from hypothesis_help.runner import run_test
from hypothesis_help.stats.parametric import (
    levene_test,
    manova,
    one_way_anova,
    paired_t_test,
    repeated_measures_anova,
    welch_anova,
)


def test_fix1_paired_recommends_wilcoxon_when_diff_non_normal() -> None:
    """ข้อ 1: Paired t-Test ต้องเสนอ Wilcoxon Signed-Rank Test เมื่อผลต่างไม่เป็น Normal"""
    before = np.array([10] * 10, dtype=float)
    after = np.array([11, 11, 11, 12, 12, 12, 13, 13, 13, 70], dtype=float)
    res = paired_t_test(before, after)
    assert res.normality is not None
    assert res.normality["recommended_test"] == "Wilcoxon Signed-Rank Test"
    assert res.normality["reason"] != ""


def test_fix2_levene_and_manova_normality() -> None:
    """ข้อ 2: Levene's Test และ MANOVA ต้องมีผล Normality"""
    g1 = np.array([10.1, 10.2, 9.9, 10.0, 10.3, 9.8, 10.1, 10.2])
    g2 = np.array([12.1, 12.2, 11.9, 12.0, 12.3, 11.8, 12.1, 12.2])
    res_lev2 = levene_test([g1, g2], ["G1", "G2"])
    assert res_lev2.normality is not None
    assert res_lev2.normality["recommended_test"] == "F-Test"

    g3 = np.array([15.0, 15.1, 14.9, 15.2, 14.8, 15.0, 15.1, 15.2])
    res_lev3 = levene_test([g1, g2, g3], ["G1", "G2", "G3"])
    assert res_lev3.normality is not None
    assert res_lev3.normality["recommended_test"] == "Levene's Test"

    # MANOVA กับ residual ที่ไม่เป็น Normal (มี outlier ชัดเจน)
    df_mv = pd.DataFrame(
        {
            "y1": [10, 10, 10, 10, 10, 10, 10, 100, 20, 20, 20, 20, 20, 20, 20, 20],
            "y2": [5, 6, 5, 6, 5, 6, 5, 6, 15, 16, 15, 16, 15, 16, 15, 16],
            "grp": ["A"] * 8 + ["B"] * 8,
        }
    )
    res_mv = manova(df_mv, y_cols=["y1", "y2"], group_col="grp")
    assert res_mv.normality is not None
    assert res_mv.normality["recommended_test"] == "MANOVA"
    assert res_mv.normality["all_normal"] is False
    assert any("ระมัดระวัง" in w for w in res_mv.warnings)


def test_fix3_anova_checks_residual_normality() -> None:
    """ข้อ 3: One-way, Welch และ Repeated Measures ANOVA ตรวจ Normality ของ residual"""
    g1 = np.array([10.1, 10.2, 9.9, 10.0, 10.3, 9.8])
    g2 = np.array([12.1, 12.2, 11.9, 12.0, 12.3, 11.8])
    g3 = np.array([14.1, 14.2, 13.9, 14.0, 14.3, 13.8])

    res_ow = one_way_anova([g1, g2, g3], ["A", "B", "C"])
    assert res_ow.normality is not None
    assert len(res_ow.normality["per_group"]) == 1
    assert res_ow.normality["per_group"][0]["group"] == "Residuals"
    assert res_ow.normality["per_group"][0]["n"] == 18

    res_w = welch_anova([g1, g2, g3], ["A", "B", "C"])
    assert res_w.normality is not None
    assert res_w.normality["per_group"][0]["group"] == "Residuals"

    df_rm = pd.DataFrame(
        {
            "t1": [10.0, 11.0, 12.0, 13.0, 14.0, 15.0],
            "t2": [12.0, 13.1, 13.9, 15.2, 16.0, 17.1],
            "t3": [14.0, 15.0, 16.1, 17.0, 18.2, 19.0],
        }
    )
    res_rm = repeated_measures_anova(df_rm)
    assert res_rm.normality is not None
    assert len(res_rm.normality["per_group"]) == 1
    assert res_rm.normality["per_group"][0]["group"] == "Residuals"
    assert res_rm.normality["per_group"][0]["n"] == 18


def test_fix7_event_value_matching_and_missing_error() -> None:
    """ข้อ 7: เปรียบเทียบ '1' กับ '1.0' ได้ และแจ้ง error ภาษาไทยพร้อมค่าที่มีเมื่อไม่พบ"""
    df_prop = pd.DataFrame({"y": [1.0, 0.0, 1.0, 1.0, np.nan], "g": ["A", "A", "B", "B", "B"]})
    res1 = run_test("1 Proportion (Binomial)", df_prop, {"y_col": "y", "event_value": "1", "target": 0.5})
    assert res1.extra["successes"] == 3

    res2 = run_test(
        "2 Proportions",
        df_prop,
        {"y_col": "y", "group_col": "g", "event_value": "1"},
    )
    assert res2.statistic is not None

    with pytest.raises(ValueError, match="ค่าที่มี"):
        run_test("1 Proportion (Binomial)", df_prop, {"y_col": "y", "event_value": "99", "target": 0.5})

    df_pair = pd.DataFrame({"c1": ["1.0", "0.0", "1.0", "0.0"], "c2": ["1", "1", "0", "0"]})
    res_mc = run_test("McNemar's Test", df_pair, {"cols": ["c1", "c2"], "event_value": "1"})
    assert res_mc.p_value is not None

    df_coch = pd.DataFrame({"c1": ["1.0", "0"], "c2": ["1", "0"], "c3": ["0.0", "1.0"]})
    with pytest.raises(ValueError, match="ค่าที่มี"):
        run_test("Cochran's Q Test", df_coch, {"cols": ["c1", "c2", "c3"], "event_value": "9"})


def test_fix8_missing_rows_warning() -> None:
    """ข้อ 8: เตือนจำนวนแถวที่ตัดเพราะค่าว่าง (รวม '')"""
    df = pd.DataFrame(
        {
            "y": ["1", "0", "", None, "1", "0"],
            "g": ["A", "A", "A", "B", "B", "B"],
        }
    )
    for test_name, cfg in [
        ("1 Proportion (Binomial)", {"y_col": "y", "event_value": "1", "target": 0.5}),
        ("2 Proportions", {"y_col": "y", "group_col": "g", "event_value": "1"}),
        ("Chi-Square Test", {"row_col": "y", "col_col": "g"}),
        ("Fisher's Exact Test", {"row_col": "y", "col_col": "g"}),
        ("Frequency Table", {"y_col": "y"}),
    ]:
        res = run_test(test_name, df, cfg)
        assert any("2 แถว" in w for w in res.warnings), f"{test_name} missing warning"
