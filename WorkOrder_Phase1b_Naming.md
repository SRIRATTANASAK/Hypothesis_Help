# ใบงาน 1b: ใช้ภาษาอังกฤษกับคำศัพท์เทคนิค

## กฎ (ใช้กับทุกเฟสต่อจากนี้)

คำศัพท์เทคนิคบนหน้าจอใช้ภาษาอังกฤษ คำอธิบายทั่วไปยังเป็นภาษาไทย

## แก้ไฟล์เท่านี้

`hypothesis_help/rules.py`, `tests/test_rules.py` และ `hypothesis_help/ui.py` (เฉพาะข้อความ) ห้ามเปลี่ยนกฎการเลือก เส้นทาง หรือ key ของตัวเลือก

## ชื่อการทดสอบ (test_name, alternatives)

| เดิม | ใหม่ |
|---|---|
| 1-Sample t-test | 1 t-Test |
| Independent t-test | 2 t-Test |
| Welch t-test | Welch's t-Test |
| Paired t-test | Paired t-Test |
| 1-Proportion (Binomial) | 1 Proportion (Binomial) |
| 2-Proportions | 2 Proportions |
| F-test | F-Test |
| Levene | Levene's Test |
| McNemar | McNemar's Test |
| Cochran's Q | Cochran's Q Test |
| Chi-square | Chi-Square Test |
| Chi-square 2x2 | Chi-Square Test 2x2 |
| Fisher's exact | Fisher's Exact Test |
| Mann-Whitney U | Mann-Whitney U Test |
| Wilcoxon signed-rank | Wilcoxon Signed-Rank Test |
| Kruskal-Wallis | Kruskal-Wallis Test |
| Friedman | Friedman Test |
| 1-Sample Poisson rate | 1-Sample Poisson Rate |
| 2-Sample Poisson rate | 2-Sample Poisson Rate |
| Pearson correlation / Spearman correlation | Pearson Correlation / Spearman Correlation |
| Linear / Multiple / Binary logistic / Multinomial logistic regression | ขึ้นต้นคำด้วยตัวใหญ่ เช่น Linear Regression |
| Repeated measures ANOVA | Repeated Measures ANOVA |
| Frequency table | Frequency Table (คำในวงเล็บเป็น Percent, Proportion) |

ชื่ออื่นคงเดิม ข้อความในวงเล็บที่เป็นศัพท์เทคนิคให้เป็นอังกฤษ เช่น (Unequal Variances), (Non-Normal), (Expected Count < 5)

## ชื่อตัวเลือก (label)

| เดิม | ใหม่ |
|---|---|
| เปรียบเทียบค่ากลาง | Compare Means / Medians |
| เปรียบเทียบความแปรปรวน | Compare Variances |
| หาความสัมพันธ์ (ทั้งสองกลุ่มข้อมูล) | Correlation / Association |
| ทำนาย | Regression (Prediction) |
| สรุปข้อมูล | Descriptive Statistics |
| ตรวจการแจกแจงปกติ | Normality Test |
| 1 กลุ่มเทียบเป้าหมาย | 1 Sample vs Target |
| 2 กลุ่มอิสระ | 2 Independent Samples |
| 2 กลุ่มจับคู่ / 2 ครั้งจับคู่ | Paired Samples |
| มากกว่า 2 กลุ่มอิสระ | > 2 Independent Samples |
| มากกว่า 2 ครั้งวัดซ้ำ | > 2 Repeated Measures |
| ตัวแปร Y หลายตัว | Multiple Y Variables |
| 2 กลุ่ม / มากกว่า 2 กลุ่ม | 2 Groups / > 2 Groups |
| ตัวทำนาย 1 ตัว / หลายตัว | 1 Predictor / Multiple Predictors |
| 2 ค่า | Binary |
| หลายประเภท | Nominal |
| อันดับ | Ordinal |
| จำนวนตำหนิ | Defect Count |
| เปรียบเทียบ | Compare |

`เปรียบเทียบ` ใน attr_goal เท่านั้นที่เป็น Compare ตัวเลือก "ไม่แน่ใจ", "วัดด้วยเครื่องมือ", "นับหรือแยกประเภท" และ Variable / Attribute คงเดิม

ในคำถาม คำอธิบาย และเหตุผล ให้ใช้คำอังกฤษแทนศัพท์เทคนิคภาษาไทย เช่น Mean, Median, Variance, Proportion, Normal, Correlation, Predictor, Effect Size (แทน "ขนาดอิทธิพล")

## เกณฑ์ผ่าน

`python -m pytest -q` ผ่านทั้งหมด จำนวนเส้นทางเท่าเดิม
