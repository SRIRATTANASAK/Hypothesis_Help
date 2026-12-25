"""ชุดทดสอบสำหรับเฟส 3: Correlation และ Regression"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from hypothesis_help.rules import ATTR_RESULTS, VAR_CENTER_RESULTS, VAR_DIRECT_RESULTS, VAR_PREDICT_RESULTS, VAR_VARIANCE_RESULTS
from hypothesis_help.runner import get_test_spec, run_test


def test_pearson_correlation_reference() -> None:
    x1 = [1, 2, 3, 4, 5, 6, 7, 8]
    y = [3.1, 4.9, 7.2, 8.8, 11.1, 13.0, 14.8, 17.2]
    df = pd.DataFrame({"x1": x1, "y": y})
    res = run_test("Pearson Correlation", df, {"cols": ["x1", "y"]})

    assert res.statistic == pytest.approx(0.999438, abs=1e-5)
    assert res.p_value == pytest.approx(4.4304e-10, abs=1e-12)
    assert res.df == 6
    assert res.effect_size == pytest.approx(0.999438, abs=1e-5)
    assert res.extra["ci_low"] == pytest.approx(0.996762, abs=1e-5)
    assert res.extra["ci_high"] == pytest.approx(0.999903, abs=1e-5)


def test_spearman_correlation_reference() -> None:
    x1 = [1, 2, 3, 4, 5, 6, 7, 8]
    y = [1, 2, 4, 3, 7, 6, 8, 20]
    df = pd.DataFrame({"x1": x1, "y": y})
    res = run_test("Spearman Correlation", df, {"cols": ["x1", "y"]})

    assert res.statistic == pytest.approx(0.952381, abs=1e-5)
    assert res.p_value == pytest.approx(2.604e-4, abs=1e-5)
    assert res.effect_size == pytest.approx(0.952381, abs=1e-5)


def test_linear_regression_reference() -> None:
    x1 = [1, 2, 3, 4, 5, 6, 7, 8]
    y = [3.1, 4.9, 7.2, 8.8, 11.1, 13.0, 14.8, 17.2]
    df = pd.DataFrame({"x1": x1, "y": y})
    res = run_test("Linear Regression", df, {"y_col": "y", "x_cols": ["x1"]})

    coefs = res.extra["coefficients"]
    assert coefs[0]["coefficient"] == pytest.approx(1.017857, abs=1e-5)
    assert coefs[1]["coefficient"] == pytest.approx(1.998810, abs=1e-5)
    assert res.extra["model_stats"]["r_squared"] == pytest.approx(0.998877, abs=1e-5)
    assert res.extra["model_stats"]["adj_r_squared"] == pytest.approx(0.998690, abs=1e-5)
    assert res.statistic == pytest.approx(5335.72, abs=1e-1)
    assert res.normality is not None
    assert res.normality["recommended_test"] == "Linear Regression"


def test_multiple_regression_reference() -> None:
    x1 = [1, 2, 3, 4, 5, 6, 7, 8]
    x2 = [2, 1, 4, 3, 6, 5, 8, 9]
    y2 = [5, 5.5, 11, 11.5, 17, 17, 23, 26]
    df = pd.DataFrame({"x1": x1, "x2": x2, "y2": y2})
    res = run_test("Multiple Regression", df, {"y_col": "y2", "x_cols": ["x1", "x2"]})

    coefs = res.extra["coefficients"]
    assert coefs[0]["coefficient"] == pytest.approx(0.774510, abs=1e-5)
    assert coefs[1]["coefficient"] == pytest.approx(1.632353, abs=1e-5)
    assert coefs[2]["coefficient"] == pytest.approx(1.343137, abs=1e-5)
    assert res.extra["model_stats"]["r_squared"] == pytest.approx(0.999653, abs=1e-5)
    assert res.statistic == pytest.approx(7199.05, abs=1e-1)
    assert coefs[1]["vif"] == pytest.approx(7.6176, abs=1e-3)
    assert coefs[2]["vif"] == pytest.approx(7.6176, abs=1e-3)


def test_binary_logistic_regression_reference() -> None:
    x = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    y = [0, 0, 0, 1, 0, 1, 0, 1, 1, 1]
    df = pd.DataFrame({"x": x, "y": y})
    res = run_test("Binary Logistic Regression", df, {"y_col": "y", "x_cols": ["x"], "event_value": "1"})

    coefs = res.extra["coefficients"]
    assert coefs[0]["coefficient"] == pytest.approx(-3.721882, abs=1e-5)
    assert coefs[1]["coefficient"] == pytest.approx(0.676706, abs=1e-5)
    assert coefs[1]["odds_ratio"] == pytest.approx(1.967386, abs=1e-5)
    assert res.statistic == pytest.approx(5.192721, abs=1e-5)
    assert res.p_value == pytest.approx(0.022682, abs=1e-5)
    assert res.effect_size == pytest.approx(0.374576, abs=1e-5)
    counts = res.extra["confusion_counts"]
    assert counts == {"tn": 4, "fp": 1, "fn": 1, "tp": 4}
    assert res.extra["model_stats"]["accuracy"] == pytest.approx(0.8, abs=1e-5)


def test_multinomial_logistic_regression_reference() -> None:
    x = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
    y = [0, 0, 1, 0, 0, 1, 2, 1, 0, 1, 2, 2, 1, 2, 2]
    df = pd.DataFrame({"x": x, "y": y})
    res = run_test("Multinomial Logistic Regression", df, {"y_col": "y", "x_cols": ["x"]})

    coefs = res.extra["coefficients"]
    cat1 = [c for c in coefs if c["category"].startswith("1")]
    cat2 = [c for c in coefs if c["category"].startswith("2")]
    assert cat1[0]["coefficient"] == pytest.approx(-2.165819, abs=1e-5)
    assert cat1[1]["coefficient"] == pytest.approx(0.364830, abs=1e-5)
    assert cat2[0]["coefficient"] == pytest.approx(-5.837284, abs=1e-5)
    assert cat2[1]["coefficient"] == pytest.approx(0.729661, abs=1e-5)
    assert res.statistic == pytest.approx(10.001674, abs=1e-5)
    assert res.p_value == pytest.approx(0.006732, abs=1e-5)
    assert res.effect_size == pytest.approx(0.303464, abs=1e-5)
    assert res.extra["model_stats"]["accuracy"] == pytest.approx(11 / 15, abs=1e-5)


def test_perfect_separation_raises_value_error() -> None:
    df = pd.DataFrame({"x": [1, 2, 3, 4, 5, 6], "y": [0, 0, 0, 1, 1, 1]})
    with pytest.raises(ValueError):
        run_test("Binary Logistic Regression", df, {"y_col": "y", "x_cols": ["x"], "event_value": "1"})


def test_constant_column_raises_value_error() -> None:
    df = pd.DataFrame({"x": [5, 5, 5, 5, 5], "y": [1, 2, 3, 4, 5]})
    with pytest.raises(ValueError, match="ค่าคงที่"):
        run_test("Pearson Correlation", df, {"cols": ["x", "y"]})
    with pytest.raises(ValueError, match="ค่าคงที่"):
        run_test("Linear Regression", df, {"y_col": "y", "x_cols": ["x"]})


def test_missing_values_produce_warning() -> None:
    df = pd.DataFrame({"x": [1, 2, np.nan, 4, 5, 6], "y": [2, 4, 6, 8, 10, 12]})
    res = run_test("Pearson Correlation", df, {"cols": ["x", "y"]})
    assert any("ค่าว่าง" in w for w in res.warnings)


def test_binary_logistic_event_matching_float_str() -> None:
    df = pd.DataFrame({"x": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], "y": ["0.0", "0.0", "0.0", "1.0", "0.0", "1.0", "0.0", "1.0", "1.0", "1.0"]})
    res = run_test("Binary Logistic Regression", df, {"y_col": "y", "x_cols": ["x"], "event_value": "1"})
    assert res.extra["confusion_counts"]["tp"] == 4


def test_correlation_normality_recommends_spearman_when_skewed() -> None:
    x = [1, 1, 1, 1, 1, 1, 2, 2, 3, 100]
    y = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    df = pd.DataFrame({"x": x, "y": y})
    res = run_test("Pearson Correlation", df, {"cols": ["x", "y"]})
    assert res.normality is not None
    assert res.normality["all_normal"] is False
    assert res.normality["recommended_test"] == "Spearman Correlation"


def test_all_rules_routes_have_supported_spec() -> None:
    for res in list(VAR_CENTER_RESULTS.values()) + list(VAR_VARIANCE_RESULTS.values()) + list(VAR_PREDICT_RESULTS.values()) + list(VAR_DIRECT_RESULTS.values()):
        spec = get_test_spec(res.test_name)
        assert spec.supported_in_phase2 is True
    for res in ATTR_RESULTS.values():
        spec = get_test_spec(res.test_name)
        assert spec.supported_in_phase2 is True
