"""กฎการเลือกการทดสอบทางสถิติและโครงสร้างแบบสอบถาม (Pure Python, ห้าม import PySide6)"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class Option:
    """ตัวเลือกในแต่ละคำถาม"""

    key: str
    label: str
    description: str = ""
    example: str = ""


@dataclass(frozen=True)
class Question:
    """คำถามหนึ่งข้อพร้อมตัวเลือก"""

    id: str
    title: str
    subtitle: str
    options: tuple[Option, ...]


@dataclass(frozen=True)
class TestResult:
    """ผลลัพธ์การเลือกการทดสอบ"""

    supported: bool
    test_name: str
    reason: str
    alternatives: str = ""
    effect_size: str = ""


# --- คำนิยามคำถาม ---

Q_DATA_TYPE = Question(
    id="data_type",
    title="ข้อมูลผลลัพธ์ (Y) ที่มีคืออะไร",
    subtitle="เลือกประเภทของข้อมูลผลลัพธ์ที่ต้องการวิเคราะห์",
    options=(
        Option(
            key="variable",
            label="Variable",
            description="ค่าที่ได้จากการวัด มีทศนิยมได้",
            example="เช่น ความยาว น้ำหนัก อุณหภูมิ เวลา",
        ),
        Option(
            key="attribute",
            label="Attribute",
            description="ค่าที่ได้จากการนับหรือจัดกลุ่ม",
            example="เช่น ผ่าน/ไม่ผ่าน ประเภทของเสีย จำนวนตำหนิ",
        ),
        Option(
            key="unsure",
            label="ไม่แน่ใจ",
            description="ให้โปรแกรมช่วยถามเพิ่มเติมเพื่อระบุประเภทข้อมูล",
            example="",
        ),
    ),
)

Q_UNSURE_HELPER = Question(
    id="unsure_helper",
    title="ข้อมูลผลลัพธ์ (Y) ได้มาอย่างไร",
    subtitle="เลือกลักษณะการเก็บข้อมูลของคุณ",
    options=(
        Option(
            key="measured",
            label="วัดด้วยเครื่องมือ",
            description="ได้ค่าตัวเลขต่อเนื่อง เช่น ใช้ไม้บรรทัด เครื่องชั่ง นาฬิกา",
            example="นำไปสู่กลุ่ม Variable",
        ),
        Option(
            key="counted",
            label="นับหรือแยกประเภท",
            description="ได้จากการนับจำนวนครั้ง จำนวนชิ้น หรือจัดเข้ากลุ่ม",
            example="นำไปสู่กลุ่ม Attribute",
        ),
    ),
)

Q_VAR_GOAL = Question(
    id="var_goal",
    title="ต้องการทำอะไรกับข้อมูล Variable นี้",
    subtitle="เลือกวัตถุประสงค์หลักของการวิเคราะห์",
    options=(
        Option(key="compare_center", label="Compare Means / Medians", description="เปรียบเทียบ Mean หรือ Median ระหว่างกลุ่ม"),
        Option(key="compare_variance", label="Compare Variances", description="เปรียบเทียบ Variance หรือความสม่ำเสมอของข้อมูล"),
        Option(key="correlation", label="Correlation / Association", description="ดูว่าตัวแปร 2 ตัวมี Correlation กันหรือไม่"),
        Option(key="predict", label="Regression (Prediction)", description="สร้างสมการทำนายค่า Y จาก Predictor X"),
        Option(key="summarize", label="Descriptive Statistics", description="คำนวณค่าสถิติเชิงพรรณนา"),
        Option(key="normality", label="Normality Test", description="ตรวจสอบว่าข้อมูลมีการแจกแจงแบบ Normal หรือไม่"),
    ),
)

Q_VAR_COMPARE_CENTER = Question(
    id="var_compare_center",
    title="ต้องการเปรียบเทียบ Mean / Median กี่กลุ่ม และมีลักษณะอย่างไร",
    subtitle="เลือกโครงสร้างของกลุ่มข้อมูลที่ต้องการเปรียบเทียบ",
    options=(
        Option(key="1_target", label="1 Sample vs Target", description="เทียบ Mean ของกลุ่มเดียวกับค่ามาตรฐานหรือเป้าหมาย"),
        Option(key="2_indep", label="2 Independent Samples", description="กลุ่มตัวอย่าง 2 กลุ่มที่แยกจากกันอิสระ"),
        Option(key="2_paired", label="Paired Samples", description="วัดซ้ำในตัวอย่างเดิม 2 ครั้ง หรือจับคู่เปรียบเทียบ"),
        Option(key="gt2_indep", label="> 2 Independent Samples", description="กลุ่มตัวอย่าง 3 กลุ่มขึ้นไปที่แยกจากกันอิสระ"),
        Option(key="gt2_repeated", label="> 2 Repeated Measures", description="วัดซ้ำในตัวอย่างเดิม 3 ครั้งขึ้นไป"),
        Option(key="multi_y", label="Multiple Y Variables", description="เปรียบเทียบกลุ่มโดยมีตัวแปรผลลัพธ์มากกว่า 1 ตัวพร้อมกัน"),
    ),
)

Q_VAR_COMPARE_VARIANCE = Question(
    id="var_compare_variance",
    title="ต้องการเปรียบเทียบ Variance กี่กลุ่ม",
    subtitle="เลือกจำนวนกลุ่มที่ต้องการเปรียบเทียบ",
    options=(
        Option(key="2_groups", label="2 Groups"),
        Option(key="gt2_groups", label="> 2 Groups"),
    ),
)

Q_VAR_PREDICT = Question(
    id="var_predict",
    title="มี Predictor (X) กี่ตัว",
    subtitle="เลือกจำนวนตัวแปรอิสระที่ใช้ในการทำนาย",
    options=(
        Option(key="1_pred", label="1 Predictor"),
        Option(key="multi_pred", label="Multiple Predictors"),
    ),
)

Q_ATTR_SUBTYPE = Question(
    id="attr_subtype",
    title="ข้อมูล Attribute เป็นชนิดใด",
    subtitle="เลือกลักษณะของข้อมูลแบบนับหรือจัดกลุ่ม",
    options=(
        Option(key="binary", label="Binary", description="มีเพียง 2 สถานะ", example="เช่น ผ่าน/ไม่ผ่าน, ใช่/ไม่ใช่"),
        Option(key="nominal", label="Nominal", description="มีมากกว่า 2 กลุ่ม โดยไม่มีลำดับสูงต่ำ", example="เช่น ประเภทของเสีย A/B/C, กะทำงาน"),
        Option(key="ordinal", label="Ordinal", description="จัดกลุ่มแบบเรียงลำดับได้", example="เช่น ระดับความพึงพอใจ น้อย/กลาง/มาก"),
        Option(key="count", label="Defect Count", description="จำนวนครั้งหรือจำนวนตำหนิที่นับได้ต่อหน่วย", example="เช่น รอยขีดข่วนต่อแผ่น"),
    ),
)

Q_ATTR_GOAL = Question(
    id="attr_goal",
    title="ต้องการทำอะไรกับข้อมูล Attribute นี้",
    subtitle="เลือกวัตถุประสงค์หลักของการวิเคราะห์",
    options=(
        Option(key="compare", label="Compare", description="เปรียบเทียบ Proportion, ค่ากลาง หรืออัตราตำหนิระหว่างกลุ่ม"),
        Option(key="correlation", label="Correlation / Association", description="ดู Correlation / Association ระหว่างตัวแปร"),
        Option(key="predict", label="Regression (Prediction)", description="สร้างแบบจำลองทำนายผลลัพธ์"),
        Option(key="summarize", label="Descriptive Statistics", description="สรุปความถี่ ร้อยละ และ Proportion"),
    ),
)

Q_ATTR_COMPARE_BINARY = Question(
    id="attr_compare_binary",
    title="ต้องการเปรียบเทียบกี่กลุ่ม และมีลักษณะอย่างไร",
    subtitle="เลือกโครงสร้างของกลุ่มข้อมูล Binary",
    options=(
        Option(key="1_target", label="1 Sample vs Target"),
        Option(key="2_indep", label="2 Independent Samples"),
        Option(key="2_paired", label="Paired Samples"),
        Option(key="gt2_indep", label="> 2 Independent Samples"),
        Option(key="gt2_repeated", label="> 2 Repeated Measures"),
    ),
)

Q_ATTR_COMPARE_NOMINAL = Question(
    id="attr_compare_nominal",
    title="ต้องการเปรียบเทียบกี่กลุ่ม และมีลักษณะอย่างไร",
    subtitle="เลือกโครงสร้างของกลุ่มข้อมูล Nominal",
    options=(
        Option(key="2_indep", label="2 Independent Samples"),
        Option(key="gt2_indep", label="> 2 Independent Samples"),
    ),
)

Q_ATTR_COMPARE_ORDINAL = Question(
    id="attr_compare_ordinal",
    title="ต้องการเปรียบเทียบกี่กลุ่ม และมีลักษณะอย่างไร",
    subtitle="เลือกโครงสร้างของกลุ่มข้อมูล Ordinal",
    options=(
        Option(key="2_indep", label="2 Independent Samples"),
        Option(key="2_paired", label="Paired Samples"),
        Option(key="gt2_indep", label="> 2 Independent Samples"),
        Option(key="gt2_repeated", label="> 2 Repeated Measures"),
    ),
)

Q_ATTR_COMPARE_COUNT = Question(
    id="attr_compare_count",
    title="ต้องการเปรียบเทียบ Defect Count กี่กลุ่ม",
    subtitle="เลือกจำนวนกลุ่มที่ต้องการเปรียบเทียบ",
    options=(
        Option(key="1_target", label="1 Sample vs Target"),
        Option(key="2_indep", label="2 Independent Samples"),
    ),
)

# --- ตารางผลลัพธ์ ---

UNSUPPORTED_RESULT = TestResult(
    supported=False,
    test_name="ยังไม่รองรับกรณีนี้",
    reason="กรณีที่เลือกยังไม่อยู่ในขอบเขตการทดสอบที่โปรแกรมรองรับ",
)

VAR_CENTER_RESULTS: dict[str, TestResult] = {
    "1_target": TestResult(
        supported=True,
        test_name="1 t-Test",
        reason="ใช้เปรียบเทียบ Mean ของข้อมูล 1 กลุ่มกับค่าเป้าหมายที่กำหนด",
        alternatives="Wilcoxon Signed-Rank Test",
    ),
    "2_indep": TestResult(
        supported=True,
        test_name="2 t-Test",
        reason="ใช้เปรียบเทียบ Mean ของข้อมูล 2 กลุ่มที่เป็นอิสระต่อกัน",
        alternatives="Welch's t-Test (Unequal Variances), Mann-Whitney U Test (Non-Normal)",
    ),
    "2_paired": TestResult(
        supported=True,
        test_name="Paired t-Test",
        reason="ใช้เปรียบเทียบ Mean ของข้อมูล 2 กลุ่มที่จับคู่หรือวัดซ้ำในตัวอย่างเดิม",
        alternatives="Wilcoxon Signed-Rank Test",
    ),
    "gt2_indep": TestResult(
        supported=True,
        test_name="One-way ANOVA",
        reason="ใช้เปรียบเทียบ Mean ของข้อมูลอิสระมากกว่า 2 กลุ่ม",
        alternatives="Welch ANOVA, Kruskal-Wallis Test",
    ),
    "gt2_repeated": TestResult(
        supported=True,
        test_name="Repeated Measures ANOVA",
        reason="ใช้เปรียบเทียบ Mean เมื่อวัดซ้ำในตัวอย่างเดิมมากกว่า 2 ครั้ง",
        alternatives="Friedman Test",
    ),
    "multi_y": TestResult(
        supported=True,
        test_name="MANOVA",
        reason="ใช้เปรียบเทียบกลุ่มเมื่อมีตัวแปรผลลัพธ์ (Y) หลายตัวพร้อมกัน",
    ),
}

VAR_VARIANCE_RESULTS: dict[str, TestResult] = {
    "2_groups": TestResult(
        supported=True,
        test_name="F-Test",
        reason="ใช้เปรียบเทียบ Variance ระหว่างข้อมูล 2 กลุ่มเมื่อข้อมูลมีการแจกแจงแบบ Normal",
        alternatives="Levene's Test (Non-Normal)",
    ),
    "gt2_groups": TestResult(
        supported=True,
        test_name="Levene's Test",
        reason="ใช้เปรียบเทียบ Variance ระหว่างข้อมูลมากกว่า 2 กลุ่ม",
    ),
}

VAR_PREDICT_RESULTS: dict[str, TestResult] = {
    "1_pred": TestResult(
        supported=True,
        test_name="Linear Regression",
        reason="ใช้สร้างสมการทำนายค่า Y จาก Predictor X เพียง 1 ตัว",
    ),
    "multi_pred": TestResult(
        supported=True,
        test_name="Multiple Regression",
        reason="ใช้สร้างสมการทำนายค่า Y จาก Predictor X หลายตัวพร้อมกัน",
    ),
}

VAR_DIRECT_RESULTS: dict[str, TestResult] = {
    "correlation": TestResult(
        supported=True,
        test_name="Pearson Correlation",
        reason="ใช้วัด Correlation เชิงเส้นระหว่างตัวแปรตัวเลข 2 ตัว",
        alternatives="Spearman Correlation",
    ),
    "summarize": TestResult(
        supported=True,
        test_name="Descriptive Statistics (Mean, Median, SD, Variance, Range, IQR, Z-score)",
        reason="ใช้สรุปลักษณะการกระจายและค่ากลางของข้อมูลเชิงปริมาณ",
    ),
    "normality": TestResult(
        supported=True,
        test_name="Normality Test (Anderson-Darling, Shapiro-Wilk)",
        reason="ใช้ตรวจสอบว่าข้อมูลมีการแจกแจงแบบ Normal หรือไม่",
    ),
}

ATTR_RESULTS: dict[tuple[str, str, Optional[str]], TestResult] = {
    # Binary
    ("binary", "compare", "1_target"): TestResult(
        supported=True,
        test_name="1 Proportion (Binomial)",
        reason="ใช้เปรียบเทียบ Proportion ของข้อมูล Binary ใน 1 กลุ่มกับค่าเป้าหมาย",
    ),
    ("binary", "compare", "2_indep"): TestResult(
        supported=True,
        test_name="2 Proportions",
        reason="ใช้เปรียบเทียบ Proportion ของข้อมูล Binary ใน 2 กลุ่มที่เป็นอิสระต่อกัน",
        alternatives="Chi-Square Test 2x2, Fisher's Exact Test (Expected Count < 5)",
        effect_size="Phi",
    ),
    ("binary", "compare", "2_paired"): TestResult(
        supported=True,
        test_name="McNemar's Test",
        reason="ใช้เปรียบเทียบ Proportion ของข้อมูล Binary ที่วัดซ้ำหรือจับคู่ 2 ครั้ง",
    ),
    ("binary", "compare", "gt2_indep"): TestResult(
        supported=True,
        test_name="Chi-Square Test",
        reason="ใช้เปรียบเทียบ Proportion ของข้อมูล Binary ในกลุ่มอิสระมากกว่า 2 กลุ่ม",
        effect_size="Cramér's V",
    ),
    ("binary", "compare", "gt2_repeated"): TestResult(
        supported=True,
        test_name="Cochran's Q Test",
        reason="ใช้เปรียบเทียบ Proportion ของข้อมูล Binary เมื่อวัดซ้ำในตัวอย่างเดิมมากกว่า 2 ครั้ง",
    ),
    ("binary", "correlation", None): TestResult(
        supported=True,
        test_name="Chi-Square Test",
        reason="ใช้ทดสอบความสัมพันธ์ระหว่างตัวแปรกลุ่ม Binary",
        effect_size="Phi / Cramér's V",
    ),
    ("binary", "predict", None): TestResult(
        supported=True,
        test_name="Binary Logistic Regression",
        reason="ใช้ทำนายโอกาสเกิดผลลัพธ์แบบ Binary จากตัวแปรอิสระ",
    ),
    ("binary", "summarize", None): TestResult(
        supported=True,
        test_name="Frequency Table (Percent, Proportion)",
        reason="ใช้สรุปจำนวน ร้อยละ และ Proportion ของข้อมูล Binary",
    ),
    # Nominal
    ("nominal", "compare", "2_indep"): TestResult(
        supported=True,
        test_name="Chi-Square Test",
        reason="ใช้เปรียบเทียบการกระจายของข้อมูล Nominal ระหว่าง 2 กลุ่มอิสระ",
        effect_size="Cramér's V",
    ),
    ("nominal", "compare", "gt2_indep"): TestResult(
        supported=True,
        test_name="Chi-Square Test",
        reason="ใช้เปรียบเทียบการกระจายของข้อมูล Nominal ระหว่างมากกว่า 2 กลุ่มอิสระ",
        effect_size="Cramér's V",
    ),
    ("nominal", "correlation", None): TestResult(
        supported=True,
        test_name="Chi-Square Test",
        reason="ใช้ทดสอบความสัมพันธ์ระหว่างตัวแปรกลุ่ม Nominal",
        effect_size="Cramér's V",
    ),
    ("nominal", "predict", None): TestResult(
        supported=True,
        test_name="Multinomial Logistic Regression",
        reason="ใช้ทำนายผลลัพธ์แบบ Nominal จากตัวแปรอิสระ",
    ),
    ("nominal", "summarize", None): TestResult(
        supported=True,
        test_name="Frequency Table",
        reason="ใช้สรุปจำนวนและร้อยละของข้อมูล Nominal",
    ),
    # Ordinal
    ("ordinal", "compare", "2_indep"): TestResult(
        supported=True,
        test_name="Mann-Whitney U Test",
        reason="ใช้เปรียบเทียบข้อมูลแบบ Ordinal ระหว่าง 2 กลุ่มอิสระ",
    ),
    ("ordinal", "compare", "2_paired"): TestResult(
        supported=True,
        test_name="Wilcoxon Signed-Rank Test",
        reason="ใช้เปรียบเทียบข้อมูลแบบ Ordinal ของ 2 กลุ่มที่จับคู่กัน",
    ),
    ("ordinal", "compare", "gt2_indep"): TestResult(
        supported=True,
        test_name="Kruskal-Wallis Test",
        reason="ใช้เปรียบเทียบข้อมูลแบบ Ordinal ระหว่างมากกว่า 2 กลุ่มอิสระ",
    ),
    ("ordinal", "compare", "gt2_repeated"): TestResult(
        supported=True,
        test_name="Friedman Test",
        reason="ใช้เปรียบเทียบข้อมูลแบบ Ordinal เมื่อวัดซ้ำมากกว่า 2 ครั้ง",
    ),
    ("ordinal", "correlation", None): TestResult(
        supported=True,
        test_name="Spearman Correlation",
        reason="ใช้วัด Correlation เชิงลำดับของข้อมูลแบบ Ordinal",
    ),
    ("ordinal", "summarize", None): TestResult(
        supported=True,
        test_name="Frequency Table",
        reason="ใช้สรุปความถี่และร้อยละของข้อมูลแบบ Ordinal",
    ),
    # Defect Count
    ("count", "compare", "1_target"): TestResult(
        supported=True,
        test_name="1-Sample Poisson Rate",
        reason="ใช้เปรียบเทียบอัตราการเกิดตำหนิของ 1 กลุ่มกับค่าเป้าหมาย",
    ),
    ("count", "compare", "2_indep"): TestResult(
        supported=True,
        test_name="2-Sample Poisson Rate",
        reason="ใช้เปรียบเทียบอัตราการเกิดตำหนิระหว่าง 2 กลุ่มอิสระ",
    ),
    ("count", "summarize", None): TestResult(
        supported=True,
        test_name="Frequency Table",
        reason="ใช้สรุปความถี่ของข้อมูล Defect Count",
    ),
}


@dataclass
class _Step:
    question: Question
    selected_key: str
    selected_label: str


@dataclass
class Questionnaire:
    """ตัวจัดการลำดับคำถาม การย้อนกลับ และการสรุปผลลัพธ์"""

    _history: list[_Step] = field(default_factory=list)
    _answers: dict[str, str] = field(default_factory=dict)

    def reset(self) -> None:
        """เริ่มแบบสอบถามใหม่ทั้งหมด"""
        self._history.clear()
        self._answers.clear()

    def back(self) -> bool:
        """ย้อนกลับ 1 ขั้น คืนค่า True ถ้าย้อนกลับได้"""
        if not self._history:
            return False
        last = self._history.pop()
        self._answers.pop(last.question.id, None)
        return True

    def breadcrumb(self) -> list[str]:
        """คืนรายการคำตอบที่เลือกไว้ตามลำดับ"""
        return [step.selected_label for step in self._history]

    def _resolved_data_type(self) -> Optional[str]:
        dt = self._answers.get("data_type")
        if dt in ("variable", "attribute"):
            return dt
        if dt == "unsure":
            helper = self._answers.get("unsure_helper")
            if helper == "measured":
                return "variable"
            if helper == "counted":
                return "attribute"
        return None

    def current_question(self) -> Optional[Question]:
        """คืนคำถามปัจจุบัน หรือ None หากจบแบบสอบถามแล้ว"""
        if "data_type" not in self._answers:
            return Q_DATA_TYPE

        if self._answers.get("data_type") == "unsure" and "unsure_helper" not in self._answers:
            return Q_UNSURE_HELPER

        dt = self._resolved_data_type()
        if dt == "variable":
            if "var_goal" not in self._answers:
                return Q_VAR_GOAL
            goal = self._answers["var_goal"]
            if goal == "compare_center" and "var_compare_center" not in self._answers:
                return Q_VAR_COMPARE_CENTER
            if goal == "compare_variance" and "var_compare_variance" not in self._answers:
                return Q_VAR_COMPARE_VARIANCE
            if goal == "predict" and "var_predict" not in self._answers:
                return Q_VAR_PREDICT
            return None

        if dt == "attribute":
            if "attr_subtype" not in self._answers:
                return Q_ATTR_SUBTYPE
            if "attr_goal" not in self._answers:
                return Q_ATTR_GOAL
            subtype = self._answers["attr_subtype"]
            goal = self._answers["attr_goal"]
            if goal == "compare":
                if subtype == "binary" and "attr_compare_binary" not in self._answers:
                    return Q_ATTR_COMPARE_BINARY
                if subtype == "nominal" and "attr_compare_nominal" not in self._answers:
                    return Q_ATTR_COMPARE_NOMINAL
                if subtype == "ordinal" and "attr_compare_ordinal" not in self._answers:
                    return Q_ATTR_COMPARE_ORDINAL
                if subtype == "count" and "attr_compare_count" not in self._answers:
                    return Q_ATTR_COMPARE_COUNT
            return None

        return None

    def current_result(self) -> Optional[TestResult]:
        """คืนผลลัพธ์เมื่อตอบครบแล้ว หรือ None หากยังมีคำถามถัดไป"""
        if self.current_question() is not None:
            return None

        dt = self._resolved_data_type()
        if dt == "variable":
            goal = self._answers["var_goal"]
            if goal == "compare_center":
                return VAR_CENTER_RESULTS.get(self._answers["var_compare_center"], UNSUPPORTED_RESULT)
            if goal == "compare_variance":
                return VAR_VARIANCE_RESULTS.get(self._answers["var_compare_variance"], UNSUPPORTED_RESULT)
            if goal == "predict":
                return VAR_PREDICT_RESULTS.get(self._answers["var_predict"], UNSUPPORTED_RESULT)
            return VAR_DIRECT_RESULTS.get(goal, UNSUPPORTED_RESULT)

        if dt == "attribute":
            subtype = self._answers["attr_subtype"]
            goal = self._answers["attr_goal"]
            sub_key: Optional[str] = None
            if goal == "compare":
                sub_key = self._answers.get(f"attr_compare_{subtype}")
            return ATTR_RESULTS.get((subtype, goal, sub_key), UNSUPPORTED_RESULT)

        return UNSUPPORTED_RESULT

    def select(self, option_key: str) -> None:
        """เลือกคำตอบสำหรับคำถามปัจจุบัน"""
        q = self.current_question()
        if q is None:
            raise ValueError("แบบสอบถามจบแล้ว ไม่สามารถเลือกคำตอบเพิ่มได้")

        matched = next((opt for opt in q.options if opt.key == option_key), None)
        if matched is None:
            raise ValueError(f"ไม่พบตัวเลือก '{option_key}' ในคำถาม '{q.id}'")

        self._answers[q.id] = matched.key
        self._history.append(_Step(question=q, selected_key=matched.key, selected_label=matched.label))
