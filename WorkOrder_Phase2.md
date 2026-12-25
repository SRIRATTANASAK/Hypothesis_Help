# ใบงานเฟส 2: ข้อมูล + Normality + การทดสอบเปรียบเทียบ + Descriptive Statistics

อ้างอิง: `Design_Hypothesis_Help.md`, `WorkOrder_Phase1b_Naming.md` (ศัพท์เทคนิคเป็นภาษาอังกฤษ คำอธิบายเป็นภาษาไทย)

ห้ามแก้ไฟล์ .md เดิม ห้ามติดตั้งแพ็กเกจ ห้ามรันคำสั่ง terminal เขียนไฟล์ในโฟลเดอร์นี้เท่านั้น

ไลบรารี: pandas, numpy, scipy (>=1.16), statsmodels, openpyxl, xlrd, matplotlib, PySide6 **ห้ามใช้ pingouin**

## ส่วน A: ข้อมูลและการคำนวณ (ห้าม import PySide6)

- `hypothesis_help/data.py`: อ่าน CSV (utf-8-sig แล้ว fallback cp874), Excel .xlsx/.xls (เลือกแผ่นงานและแถวหัวตาราง), บันทึก CSV/Excel, ตรวจช่องว่างและตัวอักษรปนในคอลัมน์ตัวเลขแล้วคืนคำเตือน (ระบุคอลัมน์และแถว) ห้ามทิ้งข้อมูลเงียบ ๆ ข้อมูลที่คีย์กับข้อมูลที่นำเข้าต้องผ่านตัวแปลงเดียวกัน
- `hypothesis_help/stats/`: ฟังก์ชันคำนวณ คืนผลเป็นโครงสร้างเดียวกัน (ชื่อการทดสอบ, H0, H1, statistic, df, p-value, effect size, ค่าสรุปรายกลุ่ม, คำเตือน)
- `hypothesis_help/runner.py`: จับคู่เส้นทางแบบสอบถาม (ใช้ key เดิมใน rules.py ห้ามเปลี่ยนกฎ) กับฟังก์ชัน พร้อมบอกว่าต้องเลือกคอลัมน์และค่าอะไรบ้าง

### การทดสอบที่ต้องมี (ทุกเส้นทาง Compare, Normality, Descriptive Statistics)

1 t-Test, 2 t-Test, Welch's t-Test, Paired t-Test, One-way ANOVA (+Tukey), Welch ANOVA (+Games-Howell ด้วย `scipy.stats.tukey_hsd(equal_var=False)`), Repeated Measures ANOVA, MANOVA, F-Test, Levene's Test (median), Normality (Anderson-Darling ด้วย `statsmodels` normal_ad และ Shapiro-Wilk), Wilcoxon Signed-Rank, Mann-Whitney U, Kruskal-Wallis, Friedman, 1 Proportion (exact binomial), 2 Proportions (pooled z), Chi-Square (ไม่ใช้ Yates, เตือนเมื่อ Expected Count < 5), Fisher's Exact (2x2), McNemar's (exact), Cochran's Q, 1-Sample และ 2-Sample Poisson Rate, Descriptive (Mean, Median, SD, Variance, Range, IQR, Z-score), Frequency Table

- Effect size: Cohen's d (t-test), Eta Squared (ANOVA), Phi (2x2), Cramér's V
- Quartile ใช้วิธี (n+1)p แบบ Minitab (`numpy` method="weibull")
- เส้นทางความสัมพันธ์และทำนายเป็นเฟส 3: แสดง "จะรองรับในเฟส 3"

### ข้อมูลเข้า

- กลุ่มอิสระ: เลือกได้ทั้งแบบ Stacked (คอลัมน์ Y + คอลัมน์กลุ่ม) และ Unstacked (หนึ่งคอลัมน์ต่อกลุ่ม)
- จับคู่/วัดซ้ำ: หนึ่งคอลัมน์ต่อครั้ง หนึ่งแถวต่อตัวอย่าง ตัดทั้งแถวเมื่อขาดค่า และแจ้งจำนวนที่ตัด
- Binary: ผู้ใช้เลือกว่าค่าใดคือ "Event"
- 1-sample: ใส่ค่าเป้าหมาย (hypothesized value) ได้
- α ค่าเริ่มต้น 0.05 ผู้ใช้แก้ได้ Alternative เป็น two-sided

### Normality อัตโนมัติ

ตามตารางในแบบร่างข้อ 3: รันการทดสอบที่เลือก ตรวจ Normality (ตัดสินด้วย Anderson-Darling, มีกลุ่มใดไม่ Normal ถือว่าไม่ Normal) แล้วเสนอการทดสอบที่เหมาะสมพร้อมเหตุผลทุกครั้ง ไม่เปลี่ยนการทดสอบเอง ความแปรปรวนใช้ Levene ตัดสินว่าเสนอ Welch หรือไม่ เมื่อข้อมูลน้อยหรือค่าเท่ากันทั้งหมดจนคำนวณไม่ได้ ให้แจ้งเตือน ห้าม crash และห้ามรายงานว่า Normal

### ชุดทดสอบ `tests/` ต้องมีค่าอ้างอิงเหล่านี้ (ใส่ค่าตามนี้ ห้ามแก้ค่าให้ตรงกับผลโค้ด)

| กรณี | ข้อมูล | ค่าที่คาด |
|---|---|---|
| 1 t-Test | 1,2,3,4,5 เป้าหมาย 2 | t=1.4142, df=4, p≈0.230 |
| 2 t-Test | 1,2,3,4,5 และ 3,4,5,6,7 | t=-2.0, df=8, p≈0.0805, \|d\|=1.2649 |
| Paired t | 10,12,14,16,18 และ 11,14,17,20,23 | t=-4.2426, df=4, p≈0.0132 |
| One-way ANOVA | 1,2,3 / 2,3,4 / 3,4,5 | F=3.0, df=2,6, p=0.125 |
| Levene | ข้อมูลชุด ANOVA | statistic=0, p=1 |
| 2 Proportions | 15/100 และ 30/100 | \|z\|=2.5400, p≈0.0111 |
| Chi-Square | [[10,20],[20,10]] | chi2=6.6667, df=1, p≈0.0098, Phi=0.3333 |
| McNemar exact | discordant 5 และ 15 | p≈0.0414 |
| Descriptive | 2,4,4,4,5,5,7,9 | Mean=5, Median=4.5, SD=2.1381, Variance=4.5714, Range=7, IQR=2.5 |

เพิ่มการทดสอบ: ทุกเส้นทางเปรียบเทียบใน rules.py มีฟังก์ชันรันได้, นำเข้า CSV/Excel กับคีย์ข้อมูลให้ผลเดียวกัน

## ส่วน B: หน้าจอ

- ต่อจากหน้าผลแบบสอบถาม มีปุ่ม "ใส่ข้อมูลและรันการทดสอบ"
- หน้าข้อมูล: ตารางคีย์ได้ เพิ่ม/ลบแถวและคอลัมน์ ตั้งชื่อคอลัมน์ วางจาก Excel (Ctrl+V), ปุ่มนำเข้า CSV/Excel (เลือกแผ่นงานและแถวหัวตาราง), บันทึก CSV/Excel
- เลือกคอลัมน์ ค่าที่ต้องใช้ และ α แล้วกด "รัน"
- หน้าผล: H0, H1, ค่าสถิติ, p-value, ตัดสินใจ (Reject / Fail to Reject H0), Effect Size, ตารางค่าสรุป, คำเตือน, ผล Normality พร้อมการทดสอบที่เสนอ และปุ่ม "รันการทดสอบที่แนะนำ" เมื่อต่างจากที่รัน
- Normality Test แสดง Histogram และ Q-Q plot
- กลับไปแก้ข้อมูลได้โดยข้อมูลไม่หาย ข้อผิดพลาดแสดงเป็นข้อความภาษาไทย ห้าม crash
- ยังไม่ต้องทำ: ระบบอธิบายผลแบบเต็ม คลังตัวอย่าง การส่งออกรายงาน
- อัปเดต `requirements.txt` และ `README.md`
