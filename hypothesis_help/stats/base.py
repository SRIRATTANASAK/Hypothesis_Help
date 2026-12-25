"""โครงสร้างผลลัพธ์มาตรฐานและฟังก์ชันช่วยคำนวณสถิติพื้นฐาน (ห้าม import PySide6)"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional, Union

import numpy as np


@dataclass
class StatResult:
    """โครงสร้างผลลัพธ์มาตรฐานสำหรับทุกการทดสอบทางสถิติ"""

    test_name: str
    h0: str
    h1: str
    statistic: Optional[float] = None
    df: Optional[Union[float, int, tuple[float, float], str]] = None
    p_value: Optional[float] = None
    alpha: float = 0.05
    reject_h0: Optional[bool] = None
    effect_size: Optional[float] = None
    effect_size_name: str = ""
    group_summaries: list[dict[str, Any]] = field(default_factory=list)
    posthoc: Optional[list[dict[str, Any]]] = None
    normality: Optional[dict[str, Any]] = None
    warnings: list[str] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.reject_h0 is None and self.p_value is not None and not np.isnan(self.p_value):
            self.reject_h0 = bool(self.p_value < self.alpha)


def summarize_numeric_group(name: str, values: np.ndarray) -> dict[str, Any]:
    """สรุปค่าสถิติพื้นฐานของกลุ่มตัวเลข (Mean, Median, SD, Min, Max, N)"""
    arr = np.asarray(values, dtype=float)
    arr = arr[~np.isnan(arr)]
    n = int(len(arr))
    if n == 0:
        return {"group": name, "n": 0, "mean": None, "median": None, "sd": None}
    sd = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    return {
        "group": name,
        "n": n,
        "mean": float(np.mean(arr)),
        "median": float(np.median(arr)),
        "sd": sd,
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
    }
