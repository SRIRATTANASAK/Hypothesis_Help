"""โมดูลสร้างกราฟ matplotlib สำหรับหน้าจอผลลัพธ์และการส่งออกรายงาน (ไม่ใช้ PySide6)"""

from __future__ import annotations

from typing import Any, Optional

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from scipy import stats as sp_stats

from hypothesis_help.data import prepare_dataframe
from hypothesis_help.stats.base import StatResult


def _build_normality_figures(df: pd.DataFrame, cols: list[str]) -> list[tuple[str, Figure]]:
    figures: list[tuple[str, Figure]] = []
    try:
        prep = prepare_dataframe(df[cols], numeric_cols=cols)
        valid_cols = [c for c in cols if len(prep.df[c].dropna()) >= 2]
        if not valid_cols:
            return figures

        fig = Figure(figsize=(8.0, 3.4 * len(valid_cols)), dpi=100, constrained_layout=True)
        for idx, col in enumerate(valid_cols):
            arr = prep.df[col].dropna().to_numpy(dtype=float)

            ax_hist = fig.add_subplot(len(valid_cols), 2, idx * 2 + 1)
            ax_hist.hist(arr, bins="auto", color="#3B82F6", edgecolor="white", alpha=0.85)
            ax_hist.set_title(f"Histogram: {col}")

            ax_qq = fig.add_subplot(len(valid_cols), 2, idx * 2 + 2)
            sp_stats.probplot(arr, dist="norm", plot=ax_qq)
            ax_qq.set_title(f"Q-Q Plot: {col}")

        figures.append(("กราฟ Histogram และ Q-Q Plot", fig))
    except Exception:
        pass
    return figures


def _build_phase3_figures(result: StatResult, df: pd.DataFrame) -> list[tuple[str, Figure]]:
    figures: list[tuple[str, Figure]] = []
    try:
        tname = result.test_name
        extra = result.extra or {}

        if tname in ("Pearson Correlation", "Spearman Correlation"):
            x_name = extra.get("x_name")
            y_name = extra.get("y_name")
            if not x_name or not y_name:
                return figures
            prep = prepare_dataframe(df[[x_name, y_name]], numeric_cols=[x_name, y_name])
            clean = prep.df.dropna()
            if clean.empty:
                return figures
            fig = Figure(figsize=(6.4, 3.8), dpi=100, constrained_layout=True)
            ax = fig.add_subplot(1, 1, 1)
            ax.scatter(clean[x_name], clean[y_name], color="#3B82F6", alpha=0.8)
            ax.set_xlabel(x_name)
            ax.set_ylabel(y_name)
            ax.set_title(f"{tname}: {x_name} vs {y_name}")
            figures.append(("กราฟการกระจาย (Scatter Plot)", fig))

        elif tname in ("Linear Regression", "Multiple Regression"):
            fitted = np.asarray(extra.get("fitted", []), dtype=float)
            residuals = np.asarray(extra.get("residuals", []), dtype=float)
            y_col = extra.get("y_col", "Y")
            x_cols = extra.get("x_cols", [])
            if len(fitted) == 0 or len(residuals) == 0:
                return figures

            n_plots = 3 if (tname == "Linear Regression" and len(x_cols) == 1) else 2
            if n_plots == 3:
                fig = Figure(figsize=(8.0, 5.6), dpi=100, constrained_layout=True)
                gs = fig.add_gridspec(2, 2)
                x_col = x_cols[0]
                prep = prepare_dataframe(df[[x_col, y_col]], numeric_cols=[x_col, y_col])
                clean = prep.df.dropna()
                ax_fit = fig.add_subplot(gs[0, :])
                ax_fit.scatter(clean[x_col], clean[y_col], color="#3B82F6", alpha=0.8, label="Data")
                order = np.argsort(clean[x_col].to_numpy(dtype=float))
                ax_fit.plot(
                    clean[x_col].to_numpy(dtype=float)[order],
                    fitted[order],
                    color="#EF4444",
                    linewidth=2,
                    label="Fitted line",
                )
                ax_fit.set_xlabel(x_col)
                ax_fit.set_ylabel(y_col)
                ax_fit.set_title("Scatter & Fitted Line")
                ax_fit.legend()

                ax_res = fig.add_subplot(gs[1, 0])
                ax_qq = fig.add_subplot(gs[1, 1])
            else:
                fig = Figure(figsize=(8.0, 3.6), dpi=100, constrained_layout=True)
                ax_res = fig.add_subplot(1, 2, 1)
                ax_qq = fig.add_subplot(1, 2, 2)

            ax_res.scatter(fitted, residuals, color="#10B981", alpha=0.8)
            ax_res.axhline(0, color="#6B7280", linestyle="--", linewidth=1)
            ax_res.set_xlabel("Fitted Values")
            ax_res.set_ylabel("Residuals")
            ax_res.set_title("Residuals vs Fitted")

            sp_stats.probplot(residuals, dist="norm", plot=ax_qq)
            ax_qq.set_title("Q-Q Plot of Residuals")

            figures.append(("กราฟวิเคราะห์การถดถอย (Regression Plots)", fig))

        elif tname == "Binary Logistic Regression":
            x_cols = extra.get("x_cols", [])
            y_col = extra.get("y_col", "Y")
            coefs = extra.get("coefficients", [])
            if len(x_cols) != 1 or len(coefs) < 2:
                return figures
            x_col = x_cols[0]
            b0 = float(coefs[0]["coefficient"])
            b1 = float(coefs[1]["coefficient"])
            x_vals = pd.to_numeric(df[x_col], errors="coerce").dropna().to_numpy(dtype=float)
            if len(x_vals) == 0:
                return figures
            x_grid = np.linspace(float(np.min(x_vals)), float(np.max(x_vals)), 200)
            probs = 1.0 / (1.0 + np.exp(-(b0 + b1 * x_grid)))

            fig = Figure(figsize=(6.4, 3.8), dpi=100, constrained_layout=True)
            ax = fig.add_subplot(1, 1, 1)
            ax.plot(x_grid, probs, color="#2563EB", linewidth=2, label="P(Event)")
            ax.set_xlabel(x_col)
            ax.set_ylabel(f"P({y_col} = Event)")
            ax.set_ylim(-0.05, 1.05)
            ax.set_title(f"Binary Logistic Curve: {y_col} ~ {x_col}")
            ax.legend()
            figures.append(("กราฟความน่าจะเป็น (Logistic Probability Curve)", fig))
    except Exception:
        pass
    return figures


def build_figures(
    result: StatResult,
    df: Optional[pd.DataFrame] = None,
    config: Optional[dict[str, Any]] = None,
) -> list[tuple[str, Figure]]:
    """สร้างรายการกราฟ (title, Figure) จากผลลัพธ์ทางสถิติและข้อมูล"""
    figures: list[tuple[str, Figure]] = []
    if df is None:
        return figures

    if (
        result.test_name == "Normality Test (Anderson-Darling, Shapiro-Wilk)"
        and config is not None
    ):
        cols = config.get("cols") or ([config["y_col"]] if "y_col" in config else [])
        if cols:
            figures.extend(_build_normality_figures(df, cols))

    if result.extra:
        figures.extend(_build_phase3_figures(result, df))

    return figures
