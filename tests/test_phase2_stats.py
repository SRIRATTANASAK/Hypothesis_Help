"""ชุดทดสอบสำหรับส่วน A: ข้อมูล, สถิติ, runner (ห้ามแก้ค่าอ้างอิงให้ตรงกับผลโค้ด)"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from hypothesis_help.data import load_csv, load_excel, save_csv, save_excel
from hypothesis_help.rules import ATTR_RESULTS, VAR_CENTER_RESULTS, VAR_VARIANCE_RESULTS
from hypothesis_help.runner import get_test_spec, run_test
from hypothesis_help.stats import (
    chi_square_test,
    descriptive_stats,
    levene_test,
    mcnemar_exact_test,
    normality_test,
    one_sample_t_test,
    one_way_anova,
    paired_t_test,
    two_proportions_test,
    two_sample_t_test,
)


def test_reference_1_t_test() -> None:
    res = one_sample_t_test(np.array([1, 2, 3, 4, 5]), target=2.0)
    assert res.statistic == pytest.approx(1.4142, abs=1e-4)
    assert res.df == 4
    assert res.p_value == pytest.approx(0.230, abs=1e-3)


def test_reference_2_t_test() -> None:
    res = two_sample_t_test(np.array([1, 2, 3, 4, 5]), np.array([3, 4, 5, 6, 7]))
    assert res.statistic == pytest.approx(-2.0, abs=1e-4)
    assert res.df == 8
    assert res.p_value == pytest.approx(0.0805, abs=1e-4)
    assert abs(res.effect_size) == pytest.approx(1.2649, abs=1e-4)


def test_reference_paired_t_test() -> None:
    res = paired_t_test(np.array([10, 12, 14, 16, 18]), np.array([11, 14, 17, 20, 23]))
    assert res.statistic == pytest.approx(-4.2426, abs=1e-4)
    assert res.df == 4
    assert res.p_value == pytest.approx(0.0132, abs=1e-4)


def test_reference_one_way_anova() -> None:
    res = one_way_anova([np.array([1, 2, 3]), np.array([2, 3, 4]), np.array([3, 4, 5])])
    assert res.statistic == pytest.approx(3.0, abs=1e-4)
    assert res.df == (2, 6)
    assert res.p_value == pytest.approx(0.125, abs=1e-4)


def test_reference_levene() -> None:
    res = levene_test([np.array([1, 2, 3]), np.array([2, 3, 4]), np.array([3, 4, 5])])
    assert res.statistic == pytest.approx(0.0, abs=1e-6)
    assert res.p_value == pytest.approx(1.0, abs=1e-6)


def test_reference_two_proportions() -> None:
    res = two_proportions_test(15, 100, 30, 100)
    assert abs(res.statistic) == pytest.approx(2.5400, abs=1e-4)
    assert res.p_value == pytest.approx(0.0111, abs=1e-4)


def test_reference_chi_square() -> None:
    res = chi_square_test([[10, 20], [20, 10]])
    assert res.statistic == pytest.approx(6.6667, abs=1e-4)
    assert res.df == 1
    assert res.p_value == pytest.approx(0.0098, abs=1e-4)
    assert res.effect_size == pytest.approx(0.3333, abs=1e-4)


def test_reference_mcnemar_exact() -> None:
    res = mcnemar_exact_test(b=5, c=15)
    assert res.p_value == pytest.approx(0.0414, abs=1e-4)


def test_reference_descriptive() -> None:
    res = descriptive_stats(np.array([2, 4, 4, 4, 5, 5, 7, 9]))
    s = res.group_summaries[0]
    assert s["mean"] == pytest.approx(5.0, abs=1e-4)
    assert s["median"] == pytest.approx(4.5, abs=1e-4)
    assert s["sd"] == pytest.approx(2.1381, abs=1e-4)
    assert s["variance"] == pytest.approx(4.5714, abs=1e-4)
    assert s["range"] == pytest.approx(7.0, abs=1e-4)
    assert s["iqr"] == pytest.approx(2.5, abs=1e-4)


def test_all_compare_routes_have_runner_spec() -> None:
    for res in VAR_CENTER_RESULTS.values():
        spec = get_test_spec(res.test_name)
        assert spec.supported_in_phase2 is True
    for res in VAR_VARIANCE_RESULTS.values():
        spec = get_test_spec(res.test_name)
        assert spec.supported_in_phase2 is True
    for (subtype, goal, _sub), res in ATTR_RESULTS.items():
        if goal == "compare":
            spec = get_test_spec(res.test_name)
            assert spec.supported_in_phase2 is True


def test_csv_excel_import_matches_manual_entry(tmp_path: Path) -> None:
    manual_df = pd.DataFrame({"A": [1, 2, 3, 4, 5], "B": [3, 4, 5, 6, 7]})
    csv_path = tmp_path / "sample.csv"
    xlsx_path = tmp_path / "sample.xlsx"

    save_csv(manual_df, csv_path)
    save_excel(manual_df, xlsx_path)

    csv_df = load_csv(csv_path)
    xlsx_df = load_excel(xlsx_path)

    cfg = {"mode": "unstacked", "group_cols": ["A", "B"]}
    r_manual = run_test("2 t-Test", manual_df, cfg)
    r_csv = run_test("2 t-Test", csv_df, cfg)
    r_xlsx = run_test("2 t-Test", xlsx_df, cfg)

    assert r_manual.statistic == pytest.approx(r_csv.statistic)
    assert r_manual.statistic == pytest.approx(r_xlsx.statistic)
    assert r_manual.p_value == pytest.approx(r_csv.p_value)
    assert r_manual.p_value == pytest.approx(r_xlsx.p_value)


def test_normality_edge_cases_do_not_crash_or_report_normal() -> None:
    res_small = normality_test([np.array([1.0, 2.0])], ["Small"])
    assert res_small.extra["all_normal"] is False
    assert len(res_small.warnings) > 0

    res_const = normality_test([np.array([5.0, 5.0, 5.0, 5.0])], ["Const"])
    assert res_const.extra["all_normal"] is False
    assert len(res_const.warnings) > 0
