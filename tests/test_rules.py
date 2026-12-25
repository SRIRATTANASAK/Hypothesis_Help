"""ชุดทดสอบกฎการเลือกการทดสอบทางสถิติ (ไม่ต้องใช้ PySide6)"""

import pytest

from hypothesis_help.rules import Questionnaire, TestResult


def _walk(keys: list[str]) -> TestResult:
    q = Questionnaire()
    for key in keys:
        q.select(key)
    res = q.current_result()
    assert res is not None, f"เส้นทาง {keys} ยังไม่จบที่ผลลัพธ์"
    return res


@pytest.mark.parametrize(
    ("path", "expected_test", "expected_alt"),
    [
        (["variable", "compare_center", "1_target"], "1 t-Test", "Wilcoxon Signed-Rank Test"),
        (
            ["variable", "compare_center", "2_indep"],
            "2 t-Test",
            "Welch's t-Test (Unequal Variances), Mann-Whitney U Test (Non-Normal)",
        ),
        (["variable", "compare_center", "2_paired"], "Paired t-Test", "Wilcoxon Signed-Rank Test"),
        (["variable", "compare_center", "gt2_indep"], "One-way ANOVA", "Welch ANOVA, Kruskal-Wallis Test"),
        (["variable", "compare_center", "gt2_repeated"], "Repeated Measures ANOVA", "Friedman Test"),
        (["variable", "compare_center", "multi_y"], "MANOVA", ""),
        (["variable", "compare_variance", "2_groups"], "F-Test", "Levene's Test (Non-Normal)"),
        (["variable", "compare_variance", "gt2_groups"], "Levene's Test", ""),
        (["variable", "correlation"], "Pearson Correlation", "Spearman Correlation"),
        (["variable", "predict", "1_pred"], "Linear Regression", ""),
        (["variable", "predict", "multi_pred"], "Multiple Regression", ""),
        (
            ["variable", "summarize"],
            "Descriptive Statistics (Mean, Median, SD, Variance, Range, IQR, Z-score)",
            "",
        ),
        (["variable", "normality"], "Normality Test (Anderson-Darling, Shapiro-Wilk)", ""),
    ],
)
def test_variable_paths(path: list[str], expected_test: str, expected_alt: str) -> None:
    res = _walk(path)
    assert res.supported is True
    assert res.test_name == expected_test
    assert res.alternatives == expected_alt


@pytest.mark.parametrize(
    ("path", "expected_test", "expected_alt", "expected_eff"),
    [
        # Binary
        (["attribute", "binary", "compare", "1_target"], "1 Proportion (Binomial)", "", ""),
        (
            ["attribute", "binary", "compare", "2_indep"],
            "2 Proportions",
            "Chi-Square Test 2x2, Fisher's Exact Test (Expected Count < 5)",
            "Phi",
        ),
        (["attribute", "binary", "compare", "2_paired"], "McNemar's Test", "", ""),
        (["attribute", "binary", "compare", "gt2_indep"], "Chi-Square Test", "", "Cramér's V"),
        (["attribute", "binary", "compare", "gt2_repeated"], "Cochran's Q Test", "", ""),
        (["attribute", "binary", "correlation"], "Chi-Square Test", "", "Phi / Cramér's V"),
        (["attribute", "binary", "predict"], "Binary Logistic Regression", "", ""),
        (["attribute", "binary", "summarize"], "Frequency Table (Percent, Proportion)", "", ""),
        # Nominal
        (["attribute", "nominal", "compare", "2_indep"], "Chi-Square Test", "", "Cramér's V"),
        (["attribute", "nominal", "compare", "gt2_indep"], "Chi-Square Test", "", "Cramér's V"),
        (["attribute", "nominal", "correlation"], "Chi-Square Test", "", "Cramér's V"),
        (["attribute", "nominal", "predict"], "Multinomial Logistic Regression", "", ""),
        (["attribute", "nominal", "summarize"], "Frequency Table", "", ""),
        # Ordinal
        (["attribute", "ordinal", "compare", "2_indep"], "Mann-Whitney U Test", "", ""),
        (["attribute", "ordinal", "compare", "2_paired"], "Wilcoxon Signed-Rank Test", "", ""),
        (["attribute", "ordinal", "compare", "gt2_indep"], "Kruskal-Wallis Test", "", ""),
        (["attribute", "ordinal", "compare", "gt2_repeated"], "Friedman Test", "", ""),
        (["attribute", "ordinal", "correlation"], "Spearman Correlation", "", ""),
        (["attribute", "ordinal", "summarize"], "Frequency Table", "", ""),
        # Defect Count
        (["attribute", "count", "compare", "1_target"], "1-Sample Poisson Rate", "", ""),
        (["attribute", "count", "compare", "2_indep"], "2-Sample Poisson Rate", "", ""),
        (["attribute", "count", "summarize"], "Frequency Table", "", ""),
    ],
)
def test_attribute_paths(
    path: list[str], expected_test: str, expected_alt: str, expected_eff: str
) -> None:
    res = _walk(path)
    assert res.supported is True
    assert res.test_name == expected_test
    assert res.alternatives == expected_alt
    assert res.effect_size == expected_eff


def test_unsure_helper_routes() -> None:
    res_var = _walk(["unsure", "measured", "normality"])
    assert res_var.supported is True
    assert res_var.test_name == "Normality Test (Anderson-Darling, Shapiro-Wilk)"

    res_attr = _walk(["unsure", "counted", "binary", "summarize"])
    assert res_attr.supported is True
    assert res_attr.test_name == "Frequency Table (Percent, Proportion)"


def test_back_and_reset() -> None:
    q = Questionnaire()
    assert q.back() is False
    q.select("variable")
    q.select("summarize")
    assert q.current_result() is not None
    assert q.back() is True
    assert q.current_result() is None
    assert q.current_question() is not None
    q.reset()
    assert q.breadcrumb() == []
    assert q.current_question() is not None


def test_all_selectable_paths_terminate_cleanly() -> None:
    """ทุกเส้นทางที่เลือกได้จากตัวเลือกต้องจบที่ผลลัพธ์หรือ 'ยังไม่รองรับกรณีนี้' โดยไม่ error"""

    def explore(q: Questionnaire) -> int:
        question = q.current_question()
        if question is None:
            result = q.current_result()
            assert result is not None
            if not result.supported:
                assert result.test_name == "ยังไม่รองรับกรณีนี้"
            return 1

        total = 0
        for opt in question.options:
            q.select(opt.key)
            total += explore(q)
            assert q.back() is True
        return total

    leaves = explore(Questionnaire())
    assert leaves > 0
