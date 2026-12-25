"""คลังตัวอย่างข้อมูลสมมติเพื่อการเรียนรู้สำหรับทุกการทดสอบใน TEST_SPECS (ห้าม import PySide6)"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

import pandas as pd


@dataclass(frozen=True)
class Example:
    """ข้อมูลตัวอย่างสำหรับการทดสอบทางสถิติ 1 ชนิด"""

    test_name: str
    title: str
    problem: str
    path: list[str]
    data: dict[str, list[Any]]
    config: dict[str, Any]
    expected_reject: Optional[bool]

    def dataframe(self) -> pd.DataFrame:
        return pd.DataFrame(self.data)


EXAMPLES: dict[str, Example] = {
    "1 t-Test": Example(
        test_name="1 t-Test",
        title="ความยาวชิ้นงานเทียบค่ามาตรฐาน 50 มม.",
        problem="ความยาวชิ้นงานเฉลี่ยเท่ากับ 50 มม. หรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "เปรียบเทียบค่ากลาง", "1 กลุ่มเทียบค่าเป้าหมาย"],
        data={"Length_mm": [51.2, 51.5, 51.8, 52.0, 51.4, 51.6, 51.9, 51.3, 51.7, 51.6]},
        config={"alpha": 0.05, "y_col": "Length_mm", "target": 50.0},
        expected_reject=True,
    ),
    "2 t-Test": Example(
        test_name="2 t-Test",
        title="ความหนาชิ้นงานจากเครื่อง A กับ B",
        problem="ความหนาจากเครื่อง A กับ B ต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "เปรียบเทียบค่ากลาง", "2 กลุ่มอิสระ"],
        data={
            "Machine": ["A"] * 10 + ["B"] * 10,
            "Thickness": [
                10.1, 10.2, 10.0, 10.3, 9.9, 10.1, 10.2, 10.0, 10.1, 10.2,
                12.1, 12.2, 12.0, 12.3, 11.9, 12.1, 12.2, 12.0, 12.1, 12.2,
            ],
        },
        config={"alpha": 0.05, "mode": "stacked", "y_col": "Thickness", "group_col": "Machine"},
        expected_reject=True,
    ),
    "Welch's t-Test": Example(
        test_name="Welch's t-Test",
        title="ความหนาจากเครื่อง A กับ B (ความแปรปรวนต่างกัน)",
        problem="ความหนาจากเครื่อง A กับ B ต่างกันหรือไม่ เมื่อการกระจายตัวของทั้งสองเครื่องต่างกัน (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["ทางเลือกแนะนำจาก 2 t-Test เมื่อความแปรปรวน 2 กลุ่มไม่เท่ากัน"],
        data={
            "Machine": ["A"] * 10 + ["B"] * 10,
            "Thickness": [
                10.038, 9.9, 10.155, 9.962, 10.012, 9.845, 10.066, 9.988, 10.1, 9.934,
                12.0, 14.5, 11.0, 15.0, 13.5, 12.5, 14.0, 11.5, 13.0, 14.8,
            ],
        },
        config={"alpha": 0.05, "mode": "stacked", "y_col": "Thickness", "group_col": "Machine"},
        expected_reject=True,
    ),
    "Paired t-Test": Example(
        test_name="Paired t-Test",
        title="ค่าก่อนและหลังปรับเครื่อง",
        problem="ค่าก่อนและหลังปรับเครื่องต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "เปรียบเทียบค่ากลาง", "2 กลุ่มจับคู่"],
        data={
            "Before": [20.1, 21.0, 19.8, 20.5, 20.3, 21.2, 19.9, 20.7, 20.4, 20.8],
            "After": [17.024, 18.2, 16.49, 17.576, 17.276, 18.51, 16.768, 17.724, 17.2, 17.932],
        },
        config={"alpha": 0.05, "cols": ["Before", "After"]},
        expected_reject=True,
    ),
    "One-way ANOVA": Example(
        test_name="One-way ANOVA",
        title="ผลผลิตของ 3 กะ",
        problem="ผลผลิตของ 3 กะต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "เปรียบเทียบค่ากลาง", ">2 กลุ่มอิสระ"],
        data={
            "Shift": ["Morning"] * 8 + ["Afternoon"] * 8 + ["Night"] * 8,
            "Output": [
                100, 102, 99, 101, 100, 103, 98, 101,
                110, 112, 109, 111, 110, 113, 108, 111,
                120, 122, 119, 121, 120, 123, 118, 121,
            ],
        },
        config={"alpha": 0.05, "mode": "stacked", "y_col": "Output", "group_col": "Shift"},
        expected_reject=True,
    ),
    "Welch ANOVA": Example(
        test_name="Welch ANOVA",
        title="ผลผลิตของ 3 กะ (ความแปรปรวนต่างกัน)",
        problem="ผลผลิตของ 3 กะต่างกันหรือไม่ เมื่อความแปรปรวนของแต่ละกะไม่เท่ากัน (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["ทางเลือกแนะนำจาก One-way ANOVA เมื่อความแปรปรวนไม่เท่ากัน"],
        data={
            "Shift": ["Morning"] * 8 + ["Afternoon"] * 8 + ["Night"] * 8,
            "Output": [
                100.0, 100.2, 99.8, 100.1, 100.0, 100.3, 99.9, 100.1,
                110.0, 115.0, 105.0, 112.0, 108.0, 114.0, 106.0, 111.0,
                120.0, 130.0, 115.0, 125.0, 118.0, 128.0, 116.0, 124.0,
            ],
        },
        config={"alpha": 0.05, "mode": "stacked", "y_col": "Output", "group_col": "Shift"},
        expected_reject=True,
    ),
    "Repeated Measures ANOVA": Example(
        test_name="Repeated Measures ANOVA",
        title="ชิ้นงานเดิมวัด 3 ช่วงเวลา",
        problem="ชิ้นงานเดิมวัด 3 ช่วงเวลา ค่าเปลี่ยนหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "เปรียบเทียบค่ากลาง", ">2 ครั้งวัดซ้ำ"],
        data={
            "T1": [10.1, 10.4, 9.9, 10.2, 10.5, 10.0, 10.3, 10.1],
            "T2": [12.1, 12.5, 11.8, 12.3, 12.6, 12.0, 12.2, 12.1],
            "T3": [14.2, 14.5, 13.9, 14.3, 14.7, 14.0, 14.4, 14.1],
        },
        config={"alpha": 0.05, "cols": ["T1", "T2", "T3"]},
        expected_reject=True,
    ),
    "MANOVA": Example(
        test_name="MANOVA",
        title="เปรียบเทียบความแข็งและความหนาของ 3 สูตร",
        problem="3 สูตรให้ความแข็งและความหนาต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "เปรียบเทียบค่ากลาง", "หลายตัวแปร Y"],
        data={
            "Formula": ["F1"] * 8 + ["F2"] * 8 + ["F3"] * 8,
            "Hardness": [
                50.63, 51.73, 50.95, 49.76, 52.24, 50.27, 51.05, 51.37,
                60.52, 61.88, 60.84, 59.50, 62.50, 60.12, 61.16, 61.48,
                70.40, 72.04, 70.74, 69.05, 72.95, 69.96, 71.26, 71.60,
            ],
            "Thickness": [
                2.104, 1.940, 2.195, 2.026, 1.896, 2.060, 1.805, 1.974,
                2.573, 2.463, 2.624, 2.505, 2.427, 2.537, 2.376, 2.495,
                3.088, 2.952, 3.150, 3.016, 2.912, 3.048, 2.850, 2.984,
            ],
        },
        config={"alpha": 0.05, "y_cols": ["Hardness", "Thickness"], "group_col": "Formula"},
        expected_reject=True,
    ),
    "F-Test": Example(
        test_name="F-Test",
        title="เปรียบเทียบความแปรปรวน 2 เครื่อง",
        problem="เครื่อง 2 เครื่องแกว่งเท่ากันหรือไม่ (ข้อมูลปกติ, ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["ทางเลือกแนะนำจาก Levene's Test เมื่อมี 2 กลุ่มและข้อมูลปกติ"],
        data={
            "Machine": ["M1"] * 10 + ["M2"] * 10,
            "Value": [
                10.038, 9.9, 10.155, 9.962, 10.012, 9.845, 10.066, 9.988, 10.1, 9.934,
                10.0, 12.0, 8.0, 11.5, 8.5, 12.5, 7.5, 11.0, 9.0, 10.5,
            ],
        },
        config={"alpha": 0.05, "mode": "stacked", "y_col": "Value", "group_col": "Machine"},
        expected_reject=True,
    ),
    "Levene's Test": Example(
        test_name="Levene's Test",
        title="เปรียบเทียบความแปรปรวน 3 เครื่อง",
        problem="เครื่อง 3 เครื่องแกว่งเท่ากันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "เปรียบเทียบความแปรปรวน"],
        data={
            "Machine": ["M1"] * 8 + ["M2"] * 8 + ["M3"] * 8,
            "Value": [
                10.0, 10.1, 9.9, 10.0, 10.1, 9.9, 10.0, 10.1,
                10.0, 12.0, 8.0, 11.5, 8.5, 12.5, 7.5, 11.0,
                10.0, 14.0, 6.0, 13.5, 6.5, 14.5, 5.5, 13.0,
            ],
        },
        config={"alpha": 0.05, "mode": "stacked", "y_col": "Value", "group_col": "Machine"},
        expected_reject=True,
    ),
    "Normality Test (Anderson-Darling, Shapiro-Wilk)": Example(
        test_name="Normality Test (Anderson-Darling, Shapiro-Wilk)",
        title="ตรวจสอบการแจกแจงปกติของความหนาชิ้นงาน",
        problem="ค่าความหนาของชิ้นงานแจกแจงแบบปกติหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "ตรวจการแจกแจงปกติ"],
        data={
            "Thickness": [
                10.1, 10.3, 9.8, 10.0, 10.2, 9.9, 10.4, 10.1, 9.7, 10.2,
                10.0, 10.1, 9.9, 10.3, 10.0, 10.2, 9.8, 10.1, 10.0, 10.2,
            ]
        },
        config={"alpha": 0.05, "cols": ["Thickness"]},
        expected_reject=False,
    ),
    "Descriptive Statistics (Mean, Median, SD, Variance, Range, IQR, Z-score)": Example(
        test_name="Descriptive Statistics (Mean, Median, SD, Variance, Range, IQR, Z-score)",
        title="สรุปค่าสถิติพื้นฐานของน้ำหนักชิ้นงาน",
        problem="สรุปค่าสถิติเชิงพรรณนาของน้ำหนักชิ้นงาน (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "สรุปข้อมูล"],
        data={"Weight_g": [100.2, 101.5, 99.8, 100.7, 102.1, 98.9, 100.4, 101.0, 99.5, 100.8]},
        config={"alpha": 0.05, "y_col": "Weight_g"},
        expected_reject=None,
    ),
    "Wilcoxon Signed-Rank Test": Example(
        test_name="Wilcoxon Signed-Rank Test",
        title="ค่าก่อนและหลังปรับเครื่อง (ข้อมูลเบ้/มีค่าผิดปกติ)",
        problem="ค่าก่อนและหลังปรับเครื่องต่างกันหรือไม่ เมื่อข้อมูลมีค่าผิดปกติ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["ทางเลือก Nonparametric ของ Paired t-Test / 1 t-Test"],
        data={
            "Before": [20.0, 20.1, 20.2, 20.3, 20.4, 20.5, 20.6, 20.7, 45.0, 60.0],
            "After": [15.0, 15.1, 15.2, 15.3, 15.4, 15.5, 15.6, 15.7, 16.0, 16.5],
        },
        config={"alpha": 0.05, "paired_mode": "paired", "cols": ["Before", "After"]},
        expected_reject=True,
    ),
    "Mann-Whitney U Test": Example(
        test_name="Mann-Whitney U Test",
        title="ความหนาจากเครื่อง A กับ B (ข้อมูลเบ้/มีค่าผิดปกติ)",
        problem="ความหนาจากเครื่อง A กับ B ต่างกันหรือไม่ เมื่อข้อมูลเบ้ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["ทางเลือก Nonparametric ของ 2 t-Test"],
        data={
            "Machine": ["A"] * 10 + ["B"] * 10,
            "Thickness": [
                10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 10.7, 10.8, 35.0, 50.0,
                20.1, 20.2, 20.3, 20.4, 20.5, 20.6, 20.7, 20.8, 65.0, 80.0,
            ],
        },
        config={"alpha": 0.05, "mode": "stacked", "y_col": "Thickness", "group_col": "Machine"},
        expected_reject=True,
    ),
    "Kruskal-Wallis Test": Example(
        test_name="Kruskal-Wallis Test",
        title="ผลผลิตของ 3 กะ (ข้อมูลเบ้/มีค่าผิดปกติ)",
        problem="ผลผลิตของ 3 กะต่างกันหรือไม่ เมื่อข้อมูลมีค่าผิดปกติ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["ทางเลือก Nonparametric ของ One-way ANOVA"],
        data={
            "Shift": ["Morning"] * 8 + ["Afternoon"] * 8 + ["Night"] * 8,
            "Output": [
                10, 11, 12, 11, 10, 12, 50, 70,
                30, 31, 32, 31, 30, 32, 90, 110,
                50, 51, 52, 51, 50, 52, 130, 150,
            ],
        },
        config={"alpha": 0.05, "mode": "stacked", "y_col": "Output", "group_col": "Shift"},
        expected_reject=True,
    ),
    "Friedman Test": Example(
        test_name="Friedman Test",
        title="ชิ้นงานเดิมวัด 3 ช่วงเวลา (ข้อมูลเบ้/มีค่าผิดปกติ)",
        problem="ชิ้นงานเดิมวัด 3 ช่วงเวลา ค่าเปลี่ยนหรือไม่ เมื่อข้อมูลไม่ปกติ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["ทางเลือก Nonparametric ของ Repeated Measures ANOVA"],
        data={
            "T1": [10, 11, 10, 12, 11, 10, 11, 50],
            "T2": [20, 21, 20, 22, 21, 20, 21, 80],
            "T3": [30, 31, 30, 32, 31, 30, 31, 120],
        },
        config={"alpha": 0.05, "cols": ["T1", "T2", "T3"]},
        expected_reject=True,
    ),
    "1 Proportion (Binomial)": Example(
        test_name="1 Proportion (Binomial)",
        title="อัตราของเสียเทียบเป้าหมาย 2%",
        problem="อัตราของเสียเกิน 2% หรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "2 ค่า", "1 กลุ่มเทียบค่าเป้าหมาย"],
        data={"Result": ["Fail"] * 8 + ["Pass"] * 32},
        config={"alpha": 0.05, "y_col": "Result", "event_value": "Fail", "target": 0.02},
        expected_reject=True,
    ),
    "2 Proportions": Example(
        test_name="2 Proportions",
        title="อัตราของเสียของ 2 สายการผลิต",
        problem="อัตราของเสียของ 2 สายการผลิตต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "2 ค่า", "2 กลุ่มอิสระ"],
        data={
            "Line": ["Line1"] * 20 + ["Line2"] * 20,
            "Status": ["Fail"] * 1 + ["Pass"] * 19 + ["Fail"] * 12 + ["Pass"] * 8,
        },
        config={"alpha": 0.05, "y_col": "Status", "group_col": "Line", "event_value": "Fail"},
        expected_reject=True,
    ),
    "Chi-Square Test": Example(
        test_name="Chi-Square Test",
        title="ประเภทของเสียสัมพันธ์กับกะหรือไม่",
        problem="ประเภทของเสียสัมพันธ์กับกะหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "หลายประเภท", "หาความสัมพันธ์ / หลายกลุ่ม"],
        data={
            "Shift": ["Day"] * 15 + ["Night"] * 15,
            "Defect": ["Scratch"] * 12 + ["Dent"] * 3 + ["Scratch"] * 2 + ["Dent"] * 13,
        },
        config={"alpha": 0.05, "row_col": "Shift", "col_col": "Defect"},
        expected_reject=True,
    ),
    "Fisher's Exact Test": Example(
        test_name="Fisher's Exact Test",
        title="อัตราของเสียของ 2 สายการผลิต (ตัวอย่างขนาดเล็ก)",
        problem="อัตราของเสียของ 2 สายการผลิตต่างกันหรือไม่ เมื่อขนาดตัวอย่างน้อย (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "2 ค่า", "2 กลุ่มอิสระ (ทางเลือกสำหรับตาราง 2x2 ขนาดเล็ก)"],
        data={
            "Line": ["Line1"] * 8 + ["Line2"] * 8,
            "Status": ["Fail"] * 0 + ["Pass"] * 8 + ["Fail"] * 6 + ["Pass"] * 2,
        },
        config={"alpha": 0.05, "row_col": "Line", "col_col": "Status"},
        expected_reject=True,
    ),
    "McNemar's Test": Example(
        test_name="McNemar's Test",
        title="ผลผ่าน/ไม่ผ่านก่อนและหลังอบรม",
        problem="ผลผ่าน/ไม่ผ่านก่อนและหลังอบรมต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "2 ค่า", "2 ครั้งจับคู่"],
        data={
            "Before": ["Fail"] * 14 + ["Pass"] * 4,
            "After": ["Pass"] * 12 + ["Fail"] * 2 + ["Pass"] * 4,
        },
        config={"alpha": 0.05, "cols": ["Before", "After"], "event_value": "Pass"},
        expected_reject=True,
    ),
    "Cochran's Q Test": Example(
        test_name="Cochran's Q Test",
        title="ผู้ตรวจ 3 คนตัดสินชิ้นงานเดียวกัน",
        problem="ผู้ตรวจ 3 คนตัดสินชิ้นงานเดียวกันต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "2 ค่า", ">2 ครั้งวัดซ้ำ"],
        data={
            "Inspector1": ["Pass"] * 12 + ["Fail"] * 3,
            "Inspector2": ["Pass"] * 10 + ["Fail"] * 5,
            "Inspector3": ["Fail"] * 13 + ["Pass"] * 2,
        },
        config={"alpha": 0.05, "cols": ["Inspector1", "Inspector2", "Inspector3"], "event_value": "Pass"},
        expected_reject=True,
    ),
    "1-Sample Poisson Rate": Example(
        test_name="1-Sample Poisson Rate",
        title="จำนวนตำหนิต่อแผ่นเทียบเป้าหมาย",
        problem="อัตราตำหนิต่อแผ่นแตกต่างจากเป้าหมาย 1.0 ตำหนิ/แผ่นหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "จำนวนตำหนิ", "1 กลุ่มเทียบค่าเป้าหมาย"],
        data={"Defects": [3, 4, 2, 5, 3, 4, 3, 4, 2, 5], "Sheets": [1] * 10},
        config={"alpha": 0.05, "count_col": "Defects", "exposure_col": "Sheets", "target": 1.0},
        expected_reject=True,
    ),
    "2-Sample Poisson Rate": Example(
        test_name="2-Sample Poisson Rate",
        title="จำนวนตำหนิต่อแผ่นของ 2 ผู้ส่งมอบ",
        problem="จำนวนตำหนิต่อแผ่นของ 2 ผู้ส่งมอบต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "จำนวนตำหนิ", "2 กลุ่ม"],
        data={
            "Supplier": ["S1"] * 8 + ["S2"] * 8,
            "Defects": [1, 0, 1, 2, 1, 0, 1, 1, 6, 7, 5, 8, 6, 7, 5, 6],
            "Sheets": [1] * 16,
        },
        config={"alpha": 0.05, "count_col": "Defects", "exposure_col": "Sheets", "group_col": "Supplier"},
        expected_reject=True,
    ),
    "Frequency Table": Example(
        test_name="Frequency Table",
        title="ตารางความถี่ประเภทของเสีย",
        problem="สรุปจำนวนความถี่ของประเภทของเสียแต่ละชนิด (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "สรุปข้อมูล"],
        data={"DefectType": ["Scratch", "Dent", "Scratch", "Crack", "Scratch", "Dent", "Crack", "Scratch", "Dent", "Scratch"]},
        config={"alpha": 0.05, "y_col": "DefectType"},
        expected_reject=None,
    ),
    "Frequency Table (Percent, Proportion)": Example(
        test_name="Frequency Table (Percent, Proportion)",
        title="ตารางความถี่ ร้อยละ และสัดส่วนของเสีย",
        problem="สรุปความถี่ ร้อยละ และสัดส่วนของประเภทของเสียแต่ละชนิด (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "สรุปข้อมูล"],
        data={"DefectType": ["Scratch", "Dent", "Scratch", "Crack", "Scratch", "Dent", "Crack", "Scratch", "Dent", "Scratch"]},
        config={"alpha": 0.05, "y_col": "DefectType"},
        expected_reject=None,
    ),
    "Pearson Correlation": Example(
        test_name="Pearson Correlation",
        title="ความสัมพันธ์ระหว่างอุณหภูมิกับความแข็ง",
        problem="อุณหภูมิสัมพันธ์กับความแข็งหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "หาความสัมพันธ์"],
        data={
            "Temp_C": [150, 155, 160, 165, 170, 175, 180, 185, 190, 195],
            "Hardness": [41, 44, 46, 50, 52, 55, 58, 60, 63, 66],
        },
        config={"alpha": 0.05, "cols": ["Temp_C", "Hardness"]},
        expected_reject=True,
    ),
    "Spearman Correlation": Example(
        test_name="Spearman Correlation",
        title="ความสัมพันธ์ระหว่างอุณหภูมิกับความแข็ง (ข้อมูลไม่ปกติ)",
        problem="อุณหภูมิสัมพันธ์กับความแข็งหรือไม่ เมื่อข้อมูลไม่ปกติ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["ทางเลือก Nonparametric ของ Pearson Correlation"],
        data={
            "Temp_C": [150, 152, 154, 156, 158, 160, 162, 164, 220, 260],
            "Hardness": [40, 42, 43, 45, 47, 48, 50, 52, 85, 95],
        },
        config={"alpha": 0.05, "cols": ["Temp_C", "Hardness"]},
        expected_reject=True,
    ),
    "Linear Regression": Example(
        test_name="Linear Regression",
        title="ทำนายความแข็งจากอุณหภูมิ",
        problem="ทำนายความแข็งจากอุณหภูมิ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "ทำนาย", "ตัวทำนาย 1 ตัว"],
        data={
            "Temp_C": [150, 155, 160, 165, 170, 175, 180, 185, 190, 195],
            "Hardness": [40.5, 43.2, 46.1, 49.0, 51.8, 54.9, 57.7, 60.5, 63.4, 66.2],
        },
        config={"alpha": 0.05, "y_col": "Hardness", "x_cols": ["Temp_C"]},
        expected_reject=True,
    ),
    "Multiple Regression": Example(
        test_name="Multiple Regression",
        title="ทำนายความแข็งจากอุณหภูมิและเวลา",
        problem="ทำนายความแข็งจากอุณหภูมิและเวลา (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Variable", "ทำนาย", "ตัวทำนายหลายตัว"],
        data={
            "Temp_C": [150, 160, 170, 180, 190, 155, 165, 175, 185, 195, 152, 178],
            "Time_min": [10, 12, 14, 16, 18, 15, 11, 17, 13, 19, 18, 12],
            "Hardness": [45, 51, 57, 63, 69, 52, 50, 62, 60, 71, 54, 59],
        },
        config={"alpha": 0.05, "y_col": "Hardness", "x_cols": ["Temp_C", "Time_min"]},
        expected_reject=True,
    ),
    "Binary Logistic Regression": Example(
        test_name="Binary Logistic Regression",
        title="ทำนายผ่าน/ไม่ผ่านจากอุณหภูมิ",
        problem="ทำนายผ่าน/ไม่ผ่านจากอุณหภูมิ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "2 ค่า", "ทำนาย"],
        data={
            "Temp_C": [140, 145, 150, 155, 160, 162, 165, 168, 170, 175, 180, 185, 190, 195, 200, 205],
            "Status": ["Fail", "Fail", "Fail", "Fail", "Pass", "Fail", "Fail", "Pass", "Fail", "Pass", "Pass", "Pass", "Pass", "Pass", "Pass", "Pass"],
        },
        config={"alpha": 0.05, "y_col": "Status", "x_cols": ["Temp_C"], "event_value": "Pass"},
        expected_reject=True,
    ),
    "Multinomial Logistic Regression": Example(
        test_name="Multinomial Logistic Regression",
        title="ทำนายประเภทของเสียจากค่าการผลิต",
        problem="ทำนายประเภทของเสียจากค่าการผลิต (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)",
        path=["Attribute", "หลายประเภท", "ทำนาย"],
        data={
            "Pressure": [
                10, 12, 14, 15, 16, 17, 18, 20, 22, 24,
                16, 18, 20, 21, 22, 23, 24, 26, 28, 30,
                22, 24, 26, 27, 28, 29, 30, 32, 34, 36,
            ],
            "Defect": ["A"] * 10 + ["B"] * 10 + ["C"] * 10,
        },
        config={"alpha": 0.05, "y_col": "Defect", "x_cols": ["Pressure"], "reference": "A"},
        expected_reject=True,
    ),
}
