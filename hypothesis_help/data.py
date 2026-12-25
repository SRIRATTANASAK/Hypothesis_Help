"""ชั้นจัดการข้อมูล การนำเข้า/ส่งออก และการตรวจสอบความถูกต้อง (ห้าม import PySide6)"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional, Union

import numpy as np
import pandas as pd


@dataclass
class DataPrepResult:
    """ผลลัพธ์การเตรียมข้อมูลพร้อมคำเตือน"""

    df: pd.DataFrame
    warnings: list[str] = field(default_factory=list)


def load_csv(path: Union[str, Path]) -> pd.DataFrame:
    """อ่านไฟล์ CSV โดยลอง utf-8-sig ก่อนแล้ว fallback เป็น cp874"""
    p = Path(path)
    try:
        return pd.read_csv(p, encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(p, encoding="cp874")


def load_excel(
    path: Union[str, Path],
    sheet_name: Union[str, int] = 0,
    header: int = 0,
) -> pd.DataFrame:
    """อ่านไฟล์ Excel (.xlsx / .xls) โดยระบุแผ่นงานและแถวหัวตารางได้"""
    p = Path(path)
    return pd.read_excel(p, sheet_name=sheet_name, header=header)


def get_excel_sheets(path: Union[str, Path]) -> list[str]:
    """คืนรายชื่อแผ่นงานทั้งหมดในไฟล์ Excel"""
    p = Path(path)
    with pd.ExcelFile(p) as xf:
        return [str(s) for s in xf.sheet_names]


def save_csv(df: pd.DataFrame, path: Union[str, Path]) -> None:
    """บันทึก DataFrame เป็นไฟล์ CSV (utf-8-sig)"""
    df.to_csv(Path(path), index=False, encoding="utf-8-sig")


def save_excel(
    df: pd.DataFrame,
    path: Union[str, Path],
    sheet_name: str = "Sheet1",
) -> None:
    """บันทึก DataFrame เป็นไฟล์ Excel (.xlsx)"""
    df.to_excel(Path(path), index=False, sheet_name=sheet_name)


def parse_numeric_series(
    series: pd.Series,
    col_name: str,
) -> tuple[pd.Series, list[str]]:
    """แปลงคอลัมน์เป็นตัวเลข พร้อมตรวจช่องว่างและตัวอักษรปน (ห้ามทิ้งข้อมูลเงียบ ๆ)

    คืนค่า (Series ที่แปลงเป็น float64 โดยค่าที่แปลงไม่ได้จะเป็น NaN, รายการคำเตือน)
    """
    warnings: list[str] = []
    blank_rows: list[int] = []
    non_numeric_rows: list[int] = []
    parsed_values: list[float] = []

    for idx, val in enumerate(series):
        row_num = idx + 1
        if pd.isna(val):
            blank_rows.append(row_num)
            parsed_values.append(np.nan)
            continue

        if isinstance(val, (int, float, np.number)) and not isinstance(val, bool):
            if np.isnan(val):
                blank_rows.append(row_num)
                parsed_values.append(np.nan)
            else:
                parsed_values.append(float(val))
            continue

        text = str(val).strip()
        if text == "":
            blank_rows.append(row_num)
            parsed_values.append(np.nan)
            continue

        try:
            parsed_values.append(float(text))
        except ValueError:
            non_numeric_rows.append(row_num)
            parsed_values.append(np.nan)

    if blank_rows:
        rows_str = ", ".join(str(r) for r in blank_rows[:10])
        suffix = "..." if len(blank_rows) > 10 else ""
        warnings.append(
            f"คอลัมน์ '{col_name}' พบช่องว่าง/ค่าว่าง {len(blank_rows)} แถว (แถวที่ {rows_str}{suffix})"
        )
    if non_numeric_rows:
        rows_str = ", ".join(str(r) for r in non_numeric_rows[:10])
        suffix = "..." if len(non_numeric_rows) > 10 else ""
        warnings.append(
            f"คอลัมน์ '{col_name}' พบตัวอักษรปนหรือไม่ใช่ตัวเลข {len(non_numeric_rows)} แถว (แถวที่ {rows_str}{suffix})"
        )

    return pd.Series(parsed_values, index=series.index, dtype="float64"), warnings


def prepare_dataframe(
    data: Union[pd.DataFrame, dict[str, list[Any]]],
    numeric_cols: Optional[list[str]] = None,
) -> DataPrepResult:
    """ตัวแปลงกลางสำหรับข้อมูลทั้งที่คีย์เองและที่นำเข้าจากไฟล์"""
    df = data.copy() if isinstance(data, pd.DataFrame) else pd.DataFrame(data)
    df.columns = [str(c).strip() for c in df.columns]
    warnings: list[str] = []

    if numeric_cols:
        for col in numeric_cols:
            if col not in df.columns:
                raise ValueError(f"ไม่พบคอลัมน์ '{col}' ในข้อมูล")
            parsed, col_warnings = parse_numeric_series(df[col], col)
            df[col] = parsed
            warnings.extend(col_warnings)

    return DataPrepResult(df=df, warnings=warnings)


def extract_independent_groups(
    df: pd.DataFrame,
    mode: str,
    y_col: Optional[str] = None,
    group_col: Optional[str] = None,
    group_cols: Optional[list[str]] = None,
) -> tuple[list[np.ndarray], list[str], list[str]]:
    """ดึงข้อมูลกลุ่มอิสระทั้งแบบ Stacked และ Unstacked

    คืนค่า (รายการ array ของแต่ละกลุ่ม, ชื่อกลุ่ม, คำเตือน)
    """
    warnings: list[str] = []
    groups: list[np.ndarray] = []
    names: list[str] = []

    if mode == "stacked":
        if not y_col or not group_col:
            raise ValueError("โหมด Stacked ต้องระบุทั้งคอลัมน์ Y และคอลัมน์กลุ่ม")
        prep = prepare_dataframe(df[[y_col, group_col]], numeric_cols=[y_col])
        warnings.extend(prep.warnings)
        clean_df = prep.df.dropna(subset=[y_col, group_col])
        dropped = len(prep.df) - len(clean_df)
        if dropped > 0 and not prep.warnings:
            warnings.append(f"ตัดข้อมูลที่มีค่าว่างออก {dropped} แถว")

        for grp_name, sub in clean_df.groupby(group_col, sort=False):
            arr = sub[y_col].to_numpy(dtype=float)
            if len(arr) > 0:
                groups.append(arr)
                names.append(str(grp_name))
    elif mode == "unstacked":
        if not group_cols:
            raise ValueError("โหมด Unstacked ต้องระบุคอลัมน์ของแต่ละกลุ่ม")
        prep = prepare_dataframe(df[group_cols], numeric_cols=group_cols)
        warnings.extend(prep.warnings)
        for col in group_cols:
            arr = prep.df[col].dropna().to_numpy(dtype=float)
            groups.append(arr)
            names.append(str(col))
    else:
        raise ValueError(f"ไม่รู้จักโหมดข้อมูลกลุ่มอิสระ '{mode}' (รองรับ 'stacked' หรือ 'unstacked')")

    return groups, names, warnings


def extract_paired_or_repeated(
    df: pd.DataFrame,
    cols: list[str],
    numeric: bool = True,
) -> tuple[pd.DataFrame, list[str]]:
    """ดึงข้อมูลแบบจับคู่/วัดซ้ำ (1 คอลัมน์ต่อครั้ง, 1 แถวต่อตัวอย่าง)

    ตัดทั้งแถวเมื่อขาดค่า และแจ้งจำนวนแถวที่ตัด
    """
    if len(cols) < 2:
        raise ValueError("ต้องเลือกอย่างน้อย 2 คอลัมน์สำหรับข้อมูลจับคู่หรือวัดซ้ำ")

    warnings: list[str] = []
    if numeric:
        prep = prepare_dataframe(df[cols], numeric_cols=cols)
        work_df = prep.df
        warnings.extend(prep.warnings)
    else:
        work_df = df[cols].copy()
        for c in cols:
            work_df[c] = work_df[c].apply(
                lambda v: np.nan if pd.isna(v) or str(v).strip() == "" else v
            )

    before = len(work_df)
    clean_df = work_df.dropna(how="any").reset_index(drop=True)
    dropped = before - len(clean_df)
    if dropped > 0:
        warnings.append(f"ตัดแถวที่มีข้อมูลไม่ครบออก {dropped} แถว (เหลือ {len(clean_df)} แถว)")

    return clean_df, warnings
