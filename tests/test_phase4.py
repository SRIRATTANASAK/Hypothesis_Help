"""ชุดทดสอบสำหรับ Phase 4: explain.py, examples.py, และ DataEntryPage.apply_config"""

from __future__ import annotations

import os

import pytest

from hypothesis_help.examples import EXAMPLES
from hypothesis_help.explain import explain_result
from hypothesis_help.runner import TEST_SPECS, run_test
from hypothesis_help.stats.base import StatResult

PARAMETRIC_TESTS = {
    "1 t-Test",
    "2 t-Test",
    "Welch's t-Test",
    "Paired t-Test",
    "One-way ANOVA",
    "Welch ANOVA",
    "Repeated Measures ANOVA",
    "MANOVA",
    "F-Test",
    "Pearson Correlation",
    "Linear Regression",
    "Multiple Regression",
}


def test_all_test_specs_have_examples() -> None:
    assert set(EXAMPLES.keys()) == set(TEST_SPECS.keys())


@pytest.mark.parametrize("test_name", list(TEST_SPECS.keys()))
def test_example_runs_and_matches_expected(test_name: str) -> None:
    ex = EXAMPLES[test_name]
    res = run_test(test_name, ex.dataframe(), ex.config)
    assert res.reject_h0 == ex.expected_reject


@pytest.mark.parametrize("test_name", sorted(PARAMETRIC_TESTS))
def test_parametric_examples_recommend_same_test(test_name: str) -> None:
    ex = EXAMPLES[test_name]
    res = run_test(test_name, ex.dataframe(), ex.config)
    if res.normality and res.normality.get("recommended_test"):
        assert res.normality["recommended_test"] == test_name


@pytest.mark.parametrize("test_name", list(TEST_SPECS.keys()))
def test_explain_result_six_sections_deterministic(test_name: str) -> None:
    ex = EXAMPLES[test_name]
    res = run_test(test_name, ex.dataframe(), ex.config)
    sections_1 = explain_result(res, ex.config)
    sections_2 = explain_result(res, ex.config)

    assert sections_1 == sections_2
    assert len(sections_1) == 6

    for title, body in sections_1:
        assert isinstance(title, str) and title.strip() != ""
        assert isinstance(body, str) and body.strip() != ""
        assert "None" not in body
        assert "nan" not in body.lower().split()


def test_data_entry_apply_config_matches_all_examples() -> None:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from hypothesis_help.ui_data import DataEntryPage

    app = QApplication.instance() or QApplication([])
    assert app is not None

    page = DataEntryPage()
    for test_name, ex in EXAMPLES.items():
        page.set_test(test_name)
        page.load_dataframe(ex.dataframe())
        page.apply_config(ex.config)
        built = page._build_config()

        for key, expected_val in ex.config.items():
            if key == "paired_mode":
                continue
            assert key in built, f"{test_name}: missing key {key}"
            assert built[key] == expected_val, f"{test_name}: {key} -> {built[key]} != {expected_val}"


def _extract_real_names(config: dict, result: StatResult) -> list[str]:
    names: list[str] = []
    for key in ("row_col", "col_col", "y_col", "group_col", "count_col", "exposure_col"):
        val = config.get(key)
        if val:
            names.append(str(val))
    for key in ("x_cols", "y_cols", "cols", "group_cols"):
        vals = config.get(key)
        if isinstance(vals, (list, tuple)):
            names.extend(str(v) for v in vals if v)
    for g in result.group_summaries or []:
        if isinstance(g, dict) and g.get("group") and str(g["group"]) != "Sample":
            names.append(str(g["group"]))
    return names


@pytest.mark.parametrize("test_name", list(EXAMPLES.keys()))
def test_explain_assumptions_normality_agrees_with_all_normal(test_name: str) -> None:
    ex = EXAMPLES[test_name]
    res = run_test(test_name, ex.dataframe(), ex.config)
    sections = dict(explain_result(res, ex.config))
    assumptions = sections["ผลตรวจข้อตกลงเบื้องต้น"]

    if res.normality is not None:
        per_group = res.normality.get("per_group") or []
        has_untested = any(isinstance(g, dict) and g.get("ad_p") is None for g in per_group)
        norm_flag = (
            res.normality["all_normal"]
            if "all_normal" in res.normality
            else res.normality.get("is_normal")
        )
        if has_untested or norm_flag is None:
            assert "ไม่สามารถสรุปการแจกแจงปกติได้" in assumptions
        elif norm_flag:
            assert "ไม่พบหลักฐานว่าผิดจากการแจกแจงปกติ" in assumptions
            assert "พบว่าข้อมูลเบี่ยงเบนจากการแจกแจงปกติ" not in assumptions
        else:
            assert "พบว่าข้อมูลเบี่ยงเบนจากการแจกแจงปกติ" in assumptions
            assert "ไม่พบหลักฐานว่าผิดจากการแจกแจงปกติ" not in assumptions
    elif test_name == "Normality Test (Anderson-Darling, Shapiro-Wilk)":
        assert "โปรแกรมไม่ได้ตรวจการแจกแจงปกติ" not in assumptions
        per_group = (res.extra or {}).get("per_group") or []
        assert len(per_group) > 0
        for g in per_group:
            assert str(g["group"]) in assumptions
        if (res.extra or {}).get("all_normal"):
            assert "ไม่พบหลักฐานว่าผิดจากการแจกแจงปกติ" in assumptions
        else:
            assert "พบว่าข้อมูลเบี่ยงเบนจากการแจกแจงปกติ" in assumptions


@pytest.mark.parametrize("test_name", list(EXAMPLES.keys()))
def test_explain_no_placeholders_and_conclusion_names_real_columns_or_groups(test_name: str) -> None:
    ex = EXAMPLES[test_name]
    res = run_test(test_name, ex.dataframe(), ex.config)
    sections = explain_result(res, ex.config)
    full_text = "\n".join(body for _, body in sections)

    for placeholder in ("ตัวแปรที่เลือก", "ตัวแปรผลลัพธ์"):
        assert placeholder not in full_text, f"{test_name}: found placeholder '{placeholder}'"

    conclusion = sections[-1][1]
    real_names = _extract_real_names(ex.config, res)
    assert real_names, f"{test_name}: expected at least one real column or group name"
    assert any(name in conclusion for name in real_names), (
        f"{test_name}: conclusion missing real names {real_names}: {conclusion}"
    )


def test_explain_assumptions_handles_untested_missing_flag_and_fallback() -> None:
    res_untested = StatResult(
        test_name="1 t-Test",
        h0="μ = 0",
        h1="μ ≠ 0",
        p_value=0.01,
        normality={
            "all_normal": False,
            "per_group": [{"group": "X", "ad_p": None, "is_normal": False}],
        },
    )
    assumptions_untested = dict(explain_result(res_untested, {"y_col": "X", "target": 0}))[
        "ผลตรวจข้อตกลงเบื้องต้น"
    ]
    assert "ไม่สามารถสรุปการแจกแจงปกติได้" in assumptions_untested

    res_missing_flag = StatResult(
        test_name="1 t-Test",
        h0="μ = 0",
        h1="μ ≠ 0",
        p_value=0.01,
        normality={"per_group": [{"group": "X", "ad_p": 0.5}]},
    )
    assumptions_missing = dict(explain_result(res_missing_flag, {"y_col": "X", "target": 0}))[
        "ผลตรวจข้อตกลงเบื้องต้น"
    ]
    assert "ไม่สามารถสรุปการแจกแจงปกติได้" in assumptions_missing

    res_fallback = StatResult(
        test_name="1 t-Test",
        h0="μ = 0",
        h1="μ ≠ 0",
        p_value=0.01,
        normality={"is_normal": True},
    )
    assumptions_fallback = dict(explain_result(res_fallback, {"y_col": "X", "target": 0}))[
        "ผลตรวจข้อตกลงเบื้องต้น"
    ]
    assert "ไม่พบหลักฐานว่าผิดจากการแจกแจงปกติ" in assumptions_fallback


def test_explain_conclusion_non_reject_and_nonparametric_wording() -> None:
    res_not_rej = StatResult(
        test_name="2 t-Test",
        h0="μ(A) = μ(B)",
        h1="μ(A) ≠ μ(B)",
        p_value=0.42,
        alpha=0.05,
        reject_h0=False,
        group_summaries=[
            {"group": "A", "n": 10, "mean": 10.1, "median": 10.0, "sd": 0.5},
            {"group": "B", "n": 10, "mean": 10.2, "median": 10.1, "sd": 0.5},
        ],
    )
    conclusion_not_rej = dict(
        explain_result(res_not_rej, {"y_col": "Thickness", "group_col": "Machine"})
    )["ข้อสรุปและข้อควรระวัง"]
    assert "ยังไม่เพียงพอ" in conclusion_not_rej
    assert "A" in conclusion_not_rej and "B" in conclusion_not_rej

    for np_test in (
        "Wilcoxon Signed-Rank Test",
        "Mann-Whitney U Test",
        "Kruskal-Wallis Test",
        "Friedman Test",
        "Spearman Correlation",
    ):
        ex = EXAMPLES[np_test]
        res_np = run_test(np_test, ex.dataframe(), ex.config)
        conclusion_np = dict(explain_result(res_np, ex.config))["ข้อสรุปและข้อควรระวัง"]
        assert ("มัธยฐาน" in conclusion_np) or ("อันดับ" in conclusion_np), f"{np_test}: {conclusion_np}"
        assert "ค่าเฉลี่ย" not in conclusion_np, f"{np_test}: {conclusion_np}"
