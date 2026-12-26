# HANDOFF: Hypothesis Help

ออกแบบและวางแผนการสร้างโดย สาคร ศรีรัตนศักดิ์ (Sakorn Srirattanasak)

เอกสารส่งต่อสำหรับนำแนวคิดนี้ไปเขียนใหม่ด้วย **Rust** (สถานะ ณ 2026-12-25)

อ่านคู่กับ [HANDOFF_Reference_Values.md](HANDOFF_Reference_Values.md) ซึ่งมีข้อมูลและผลลัพธ์ของตัวอย่างทั้ง 32 รายการ

---

## 1. โปรแกรมนี้ทำอะไร

โปรแกรม Windows ที่ช่วยผู้ใช้ **เลือก รัน อธิบาย และรายงาน** การทดสอบสมมติฐานทางสถิติ โดยไม่ต้องต่ออินเทอร์เน็ต

ลำดับการใช้งาน: แบบสอบถาม → ใส่ข้อมูล → ผลการทดสอบพร้อมคำอธิบาย → ส่งออกรายงาน

ต้นแบบความคิดคือผังภาพ "Statistical Tests Overview" (`IMG_2769.PNG` อยู่ในอีเมลของเจ้าของโครงการ ไม่ได้อยู่ใน repository)

## 2. ข้อกำหนด

- คำถามแรกคือข้อมูลเป็น **Variable** หรือ **Attribute** แล้วจึงถามต่อจนได้การทดสอบ
- รันการทดสอบได้ และมีระบบช่วยอธิบายผลเป็นภาษาไทย
- มีตัวอย่างทุกการทดสอบ
- ส่งออกเป็น Word, PowerPoint, PDF และรูปภาพ
- นำเข้า CSV / Excel หรือคีย์ข้อมูลในโปรแกรม
- มี Normality Test และ **ตรวจ Normality อัตโนมัติ** พร้อมเสนอการทดสอบที่เหมาะสม
- คำศัพท์เทคนิคใช้ภาษาอังกฤษ (เช่น 2 t-Test) คำอธิบายทั่วไปใช้ภาษาไทย
- **ไม่รวม:** two-way ANOVA, ANCOVA, การคำนวณขนาดตัวอย่าง, control chart

## 3. โครงสร้างปัจจุบัน (Python)

| ไฟล์ | หน้าที่ | ตอนเขียน Rust |
|---|---|---|
| `hypothesis_help/rules.py` | คำถาม ตัวเลือก และตารางผลการเลือกการทดสอบ | แปลงเป็น `enum` และ `match` ได้ตรง ๆ |
| `hypothesis_help/runner.py` | ชื่อการทดสอบ → คอลัมน์ที่ต้องใช้ → ฟังก์ชัน | แกนกลางของโปรแกรม |
| `hypothesis_help/data.py` | อ่านไฟล์ ตรวจข้อมูล จัดกลุ่ม | |
| `hypothesis_help/stats/` | การคำนวณสถิติทั้งหมด | ส่วนที่เสี่ยงที่สุด |
| `hypothesis_help/explain.py` | แม่แบบคำอธิบาย 6 หัวข้อ | ย้ายข้อความภาษาไทยจากไฟล์นี้ |
| `hypothesis_help/examples.py` | ข้อมูลตัวอย่าง 32 ชุด | ย้ายเป็นไฟล์ข้อมูล (JSON/CSV) |
| `hypothesis_help/report.py` | โครงรายงานกลาง ใช้ร่วมกันทุกรูปแบบส่งออก | ควรคงแนวคิดนี้ |
| `hypothesis_help/charts.py`, `export/` | กราฟ และส่งออก 4 รูปแบบ | |
| `hypothesis_help/ui*.py` | หน้าจอ | เขียนใหม่ทั้งหมด |
| `tests/` | 250 ข้อ | ใช้เป็นแนวกรณีทดสอบ |

**หลักสำคัญที่ควรคงไว้:** ส่วนคำนวณและกฎการเลือกต้องแยกจากหน้าจอโดยเด็ดขาด

## 4. กฎการเลือกการทดสอบ

คำถาม: ประเภทข้อมูล (Variable / Attribute / ไม่แน่ใจ) ถ้าไม่แน่ใจ ถามว่า "วัดด้วยเครื่องมือ" (→ Variable) หรือ "นับหรือแยกประเภท" (→ Attribute) ผู้ใช้ย้อนกลับได้ และเห็นเส้นทางที่เลือกไว้

### 4.1 Variable

| วัตถุประสงค์ | คำถามต่อ | การทดสอบ | ทางเลือกที่บอกผู้ใช้ |
|---|---|---|---|
| Compare Means/Medians | 1 Sample vs Target | 1 t-Test | Wilcoxon Signed-Rank |
| | 2 Independent | 2 t-Test | Welch's t, Mann-Whitney U |
| | Paired | Paired t-Test | Wilcoxon Signed-Rank |
| | >2 Independent | One-way ANOVA | Welch ANOVA, Kruskal-Wallis |
| | >2 Repeated | Repeated Measures ANOVA | Friedman |
| | Multiple Y | MANOVA | |
| Compare Variances | 2 Groups | F-Test | Levene |
| | >2 Groups | Levene's Test | |
| Correlation | | Pearson Correlation | Spearman |
| Regression | 1 Predictor | Linear Regression | |
| | Multiple | Multiple Regression | |
| Descriptive Statistics | | Descriptive Statistics | |
| Normality Test | | Normality Test (AD, Shapiro-Wilk) | |

### 4.2 Attribute (ถามชนิดก่อน แล้วถามวัตถุประสงค์)

| ชนิด | Compare | Correlation | Regression | Descriptive |
|---|---|---|---|---|
| Binary | 1 กลุ่ม: 1 Proportion · 2 อิสระ: 2 Proportions · Paired: McNemar · >2 อิสระ: Chi-Square · >2 ซ้ำ: Cochran's Q | Chi-Square | Binary Logistic | Frequency Table (Percent, Proportion) |
| Nominal | 2 หรือ >2 อิสระ: Chi-Square | Chi-Square | Multinomial Logistic | Frequency Table |
| Ordinal | 2 อิสระ: Mann-Whitney · Paired: Wilcoxon · >2 อิสระ: Kruskal-Wallis · >2 ซ้ำ: Friedman | Spearman | ไม่รองรับ | Frequency Table |
| Defect Count | 1 กลุ่ม: 1-Sample Poisson · 2 กลุ่ม: 2-Sample Poisson | ไม่รองรับ | ไม่รองรับ | Frequency Table |

กรณีที่ไม่รองรับ ให้แจ้งผู้ใช้ว่า "ยังไม่รองรับกรณีนี้"

### 4.3 Fisher's Exact Test

แบบสอบถาม **ไม่ได้พาไปถึง** Fisher's Exact Test โดยตรง จึงไม่อยู่ในตารางข้างบน

- เส้นทาง Binary → Compare → 2 อิสระ ได้ **2 Proportions** โดยแสดง Fisher เป็นข้อความ "ทางเลือกสำรอง" ว่า `Chi-Square Test 2x2, Fisher's Exact Test (Expected Count < 5)`
- Chi-Square Test เมื่อพบ Expected Count < 5 จะเตือนให้พิจารณาใช้ Fisher กับตาราง 2x2 แต่ไม่มีปุ่มให้รัน
- ในเวอร์ชัน Python รัน Fisher ได้ทางเดียว คือเปิดคลังตัวอย่าง เลือก Fisher's Exact Test กด "รันตัวอย่าง" แล้วกลับไปแก้ข้อมูลเป็นของตัวเอง
- ใช้ข้อมูล 2 คอลัมน์เชิงกลุ่ม (`row_col`, `col_col`) และต้องได้ตาราง 2x2 เท่านั้น
- ฉบับ Rust ยังไม่ได้กำหนดว่าจะให้ผู้ใช้เข้าถึง Fisher ทางใด

## 5. รายละเอียดการคำนวณ (ต้องตรงกับของเดิม)

α เริ่มต้น 0.05, ปฏิเสธ H0 เมื่อ p < α เวอร์ชัน Python ทดสอบแบบ two-sided เท่านั้น ส่วนฉบับ Rust เลือกเงื่อนไข H0 ได้ตามข้อ 5.3

| การทดสอบ | วิธีที่ใช้ | ขนาดอิทธิพล |
|---|---|---|
| 1 t-Test | `scipy.ttest_1samp` | d = (mean − target) / sd |
| 2 t-Test | pooled variance | d ใช้ pooled SD |
| Welch's t | df แบบ Welch-Satterthwaite | d ใช้ √((s1² + s2²)/2) |
| Paired t | ผลต่าง = คอลัมน์ 1 − คอลัมน์ 2 | d = mean(diff) / sd(diff) |
| One-way ANOVA | F ปกติ + post-hoc **Tukey HSD** | Eta² = SSb/SSt |
| Welch ANOVA | `anova_oneway(use_var="unequal")` + post-hoc **Games-Howell** | Eta² |
| Repeated Measures ANOVA | `AnovaRM` **ไม่มีการแก้ sphericity** | Partial Eta² = F·df1/(F·df1+df2) |
| MANOVA | **Wilks' lambda** และค่า F ประมาณ | ไม่มี |
| F-Test | F = var1/var2, p = 2·min(CDF, 1−CDF) | ไม่มี |
| Levene | center = **median** | ไม่มี |
| Wilcoxon | `scipy.wilcoxon` ค่าเริ่มต้น | ไม่มี |
| Mann-Whitney U | `scipy.mannwhitneyu` ค่าเริ่มต้น | ไม่มี |
| Kruskal-Wallis, Friedman | SciPy (มีการแก้ค่าซ้ำ) | ไม่มี |
| 1 Proportion | exact binomial, ค่าสถิติที่แสดงคือ p̂ | ไม่มี |
| 2 Proportions | pooled z-test | Phi = \|z\|/√N |
| Chi-Square | **ไม่ใช้ Yates** เตือนเมื่อ expected < 5 | 2×2: Phi, อื่น ๆ: Cramér's V |
| Fisher | ค่าสถิติคือ odds ratio | Phi |
| McNemar | exact binomial บนคู่ที่ผลต่างกัน, ค่าสถิติ = min(b,c), ถ้า b+c = 0 ให้ p = 1 | ไม่มี |
| Cochran's Q | `statsmodels.cochrans_q` | ไม่มี |
| 1-Sample Poisson | `test_poisson(method="exact-c")` (ต้องระบุ method) | ไม่มี |
| 2-Sample Poisson | `test_poisson_2indep` ค่าเริ่มต้น | ไม่มี |
| Pearson | พร้อม 95% CI ด้วย Fisher z (ต้อง n ≥ 4) | r |
| Spearman | `scipy.spearmanr` | rho |
| Linear / Multiple Regression | OLS มี intercept, VIF เมื่อ X ≥ 2 (เตือนเมื่อ > 10) | R² |
| Binary Logistic | MLE, likelihood ratio test, odds ratio, confusion matrix ที่ cutoff 0.5 | McFadden R² |
| Multinomial Logistic | หมวดอ้างอิง = ค่าแรกเมื่อเรียงลำดับ (เลือกเองได้) | McFadden R² |

**"ค่าเริ่มต้น" ของ SciPy/statsmodels** เลือกวิธี exact หรือ asymptotic ตามขนาดข้อมูลและค่าซ้ำ ให้อ่านเอกสารของ SciPy 1.16 และ statsmodels 0.15 ก่อนเขียนเอง โดยเฉพาะ Wilcoxon, Mann-Whitney และ 2-Sample Poisson

### 5.1 Descriptive Statistics

mean, median, SD และ Variance (หาร n−1), min, max, range, Q1, Q3, IQR, Z-score
Quartile ใช้ตำแหน่ง **(n+1)p** แบบ Minitab (NumPy `method="weibull"`)

### 5.2 Anderson-Darling (ตัวตัดสิน Normality)

คำนวณ A² โดยประมาณ mean และ SD (หาร n−1) จากข้อมูล แล้วใช้
`A* = A² · (1 + 0.75/n + 2.25/n²)`

| ช่วง A* | p-value |
|---|---|
| < 0.200 | 1 − exp(−13.436 + 101.14·A* − 223.73·A*²) |
| < 0.340 | 1 − exp(−8.318 + 42.796·A* − 59.938·A*²) |
| < 0.600 | exp(0.9177 − 4.279·A* − 1.38·A*²) |
| ≤ 13 | exp(1.2937 − 5.709·A* + 0.0186·A*²) |
| > 13 | 0 |

- Normal เมื่อ p ≥ α
- n < 3 หรือค่าเท่ากันทั้งหมด: เตือน และถือว่า **ไม่ Normal** ห้ามโปรแกรมล่ม
- แสดง Shapiro-Wilk ประกอบ แต่ไม่ใช้ตัดสิน

### 5.3 เงื่อนไข H0 (เฉพาะฉบับ Rust)

ข้อกำหนดเพิ่มเมื่อ 2026-12-26: ทุกการทดสอบที่มีทิศทางต้องเลือก H0 แบบ =, ≤ หรือ ≥ ได้ เวอร์ชัน Python ไม่ต้องแก้

| ตัวเลือก | H0 | H1 |
|---|---|---|
| Two-sided (ค่าเริ่มต้น) | = | ≠ |
| Greater | ≤ | > |
| Less | ≥ | < |

- ทิศทางอ้างอิงกลุ่มแรก: Greater หมายถึงกลุ่ม 1 มากกว่ากลุ่ม 2 (หรือมากกว่า target, ผลต่างเป็นบวก, var1 > var2)
- ทำแล้ว: 1 t, 2 t, Welch, Paired t, F-Test, Wilcoxon (1 กลุ่มและจับคู่), Mann-Whitney
- ต้องมีเมื่อเขียนเพิ่ม: Proportion, Fisher, McNemar, Poisson, Correlation
- ไม่มีทิศทาง: ANOVA, Kruskal-Wallis, Friedman, Levene, Chi-Square, Cochran's Q, MANOVA
- Regression และ Logistic ยังไม่ได้กำหนด
- Wilcoxon แบบด้านเดียวรายงานค่าสถิติเป็น R+ ส่วนสองด้านเป็น min(R+, R−)
- หน้าจอต้องมีตัวเลือก และคำอธิบายกับรายงานต้องแสดง H0/H1 ตามทิศทางที่เลือก
- ค่าอ้างอิง 32 รายการเป็นแบบ two-sided ทั้งหมด ค่าอ้างอิงแบบด้านเดียวอยู่ในโปรเจกต์ Rust ไฟล์ `reference_extra_R5.txt`

## 6. การตรวจ Normality อัตโนมัติและการแนะนำ

โปรแกรม **รันการทดสอบที่ผู้ใช้เลือกก่อนเสมอ** แล้วแสดงคำแนะนำ พร้อมปุ่ม "รันการทดสอบที่แนะนำ" โปรแกรมไม่เปลี่ยนการทดสอบเอง

| การทดสอบที่เลือก | ตรวจอะไร | Normal | ไม่ Normal |
|---|---|---|---|
| 1 t-Test | ข้อมูล | 1 t-Test | Wilcoxon |
| 2 t / Welch / Mann-Whitney | ทีละกลุ่ม | Levene p ≥ α: 2 t-Test, p < α: Welch | Mann-Whitney |
| Paired t | ผลต่าง | Paired t | Wilcoxon |
| One-way / Welch / Kruskal | residual รวม (ค่า − mean กลุ่ม) | Levene p ≥ α: One-way, p < α: Welch ANOVA | Kruskal-Wallis |
| Repeated Measures | residual สองทาง (ค่า − mean คน − mean ครั้ง + mean รวม) | RM ANOVA | Friedman |
| F-Test / Levene | ทีละกลุ่ม | 2 กลุ่ม: F-Test, >2: Levene | Levene |
| MANOVA | residual ของแต่ละ Y | MANOVA | MANOVA พร้อมคำเตือน |
| Pearson / Spearman | ทั้งสองตัวแปร | Pearson | Spearman |
| Linear / Multiple | residual | ใช้ผลได้ | ดูกราฟ residual หรือแปลงข้อมูล |

การทดสอบ non-parametric ที่เลือกโดยตรง (Mann-Whitney, Kruskal, Wilcoxon, Friedman) ในโค้ดปัจจุบัน **ไม่แนบผล Normality** ในผลลัพธ์

## 7. ข้อมูลนำเข้า

- CSV: ลอง UTF-8 (มี BOM) ก่อน แล้วค่อย CP874 (ไฟล์ภาษาไทยจาก Excel)
- Excel: `.xlsx` และ `.xls` เลือกแผ่นงานและแถวหัวตารางได้
- ตารางในโปรแกรม: เพิ่ม/ลบแถวและคอลัมน์ ตั้งชื่อ วางจาก Excel บันทึกเป็น CSV/Excel
- **ห้ามทิ้งข้อมูลเงียบ ๆ:** ช่องว่างหรือตัวอักษรปนต้องเตือน พร้อมจำนวนและเลขแถว
- ข้อมูลกลุ่มอิสระรับได้ 2 แบบ: **Stacked** (คอลัมน์ค่า + คอลัมน์กลุ่ม) และ **Unstacked** (คอลัมน์ละกลุ่ม)
- ข้อมูลจับคู่/วัดซ้ำ: 1 แถวต่อตัวอย่าง ตัดทั้งแถวเมื่อขาดค่า
- ค่า Event: ถือว่า `1` กับ `1.0` เป็นค่าเดียวกัน ถ้าไม่พบให้บอกค่าที่มีอยู่

## 8. คำอธิบายผลและการแสดงผล

หัวข้อ 6 ข้อ ตามลำดับ:
1. ทำไมจึงใช้การทดสอบนี้
2. สมมติฐาน H0 / H1
3. ผลตรวจข้อตกลงเบื้องต้น (บอกด้วยว่าอะไรที่โปรแกรม **ไม่ได้** ตรวจ เช่น ความเป็นอิสระของข้อมูล)
4. ความหมายของ p-value เทียบ α
5. ขนาดอิทธิพล
6. ข้อสรุปและข้อควรระวัง (ใช้ **ชื่อคอลัมน์/กลุ่มจริง** และบอกว่าฝั่งไหนสูงกว่า)

เป็นแม่แบบข้อความ ไม่ใช้ AI ข้อมูลเดิมได้คำอธิบายเดิม

| ขนาดอิทธิพล | เกณฑ์ เล็ก / ปานกลาง / ใหญ่ |
|---|---|
| Cohen's d | 0.2 / 0.5 / 0.8 |
| Eta², Partial Eta² | 0.01 / 0.06 / 0.14 |
| r, rho, Phi | 0.1 / 0.3 / 0.5 |

ค่าต่ำกว่าเกณฑ์เล็กให้เรียกว่า "เล็กมาก" ตัวเลขแสดง 4 ตำแหน่ง, p < 0.0001 แสดง `< 0.0001`, ไม่มีค่าแสดง `-`

## 9. ส่งออกรายงาน

สร้างโครงรายงานกลางครั้งเดียว แล้วให้ตัวส่งออกทุกรูปแบบใช้ร่วมกัน ผู้ใช้เลือกหัวข้อได้: ชื่อการทดสอบ, สมมติฐาน, ค่าสถิติ, คำเตือน, Normality, คำอธิบาย, ตาราง, กราฟ

| รูปแบบ | สิ่งที่ต้องทำ |
|---|---|
| Word | รายงานเต็ม เครดิตที่ footer ตั้ง author |
| PowerPoint | สไลด์สรุป เครดิตสไลด์แรก ตั้ง author |
| PDF | A4 รายงานเต็ม เครดิตท้ายรายงาน |
| PNG | หน้าสรุปผล หรือเฉพาะกราฟ (ไม่ใส่เครดิต) |

เครดิตแสดงเสมอแม้ไม่เลือกบางหัวข้อ

กราฟ: Histogram และ Q-Q plot (Normality), scatter (correlation), fitted line, residuals vs fitted, Q-Q ของ residual (regression)

## 10. บทเรียนจากการสร้างรอบนี้

| ปัญหาที่เจอจริง | ป้องกันใน Rust |
|---|---|
| สัมประสิทธิ์ Multinomial สลับแถว/คอลัมน์ | ใช้ชนิดข้อมูลที่ระบุ (หมวด, ตัวแปร) ชัดเจน |
| 1-Sample Poisson ล่มเพราะไม่ได้ระบุ method และไม่มีชุดทดสอบครอบ | ทุกการทดสอบต้องมีชุดทดสอบอย่างน้อย 1 ข้อ |
| คำอธิบายอ่านชื่อ field ผิด ข้อมูล Normal ถูกบอกว่าไม่ Normal | ใช้ `struct` แทน dictionary คอมไพเลอร์จะจับได้ |
| Logistic ที่แยกข้อมูลได้สมบูรณ์ (Perfect Separation) | ตรวจและคืน error เป็นภาษาไทย |
| ภาษาไทยในกราฟ/PDF เป็นกล่องสี่เหลี่ยม | ฝังหรือระบุฟอนต์ไทย และเปิดไฟล์ดูจริง |
| สไลด์ล้นขอบ หัวข้อค้างท้ายหน้า | คิดการตัดบรรทัดตั้งแต่ออกแบบ |
| ชุดทดสอบผ่าน แต่ไฟล์หน้าตาใช้ไม่ได้ | ตรวจด้วยตาทุกรูปแบบส่งออก |

## 11. แนวทางสำหรับ Rust

รายชื่อไลบรารีด้านล่างเป็น **ตัวเลือกที่ต้องตรวจสอบเอง** สีนวลยังไม่ได้ทดลองคอมไพล์หรือตรวจเวอร์ชันปัจจุบัน

| งาน | ตัวเลือก |
|---|---|
| หน้าจอ | **Tauri** (แนะนำ เพราะ WebView2 แสดงภาษาไทยได้ดี) หรือ Slint / egui (ต้องทดสอบการวางสระและวรรณยุกต์) |
| การแจกแจงความน่าจะเป็น | `statrs` |
| เมทริกซ์ / regression | `nalgebra` |
| อ่าน CSV / Excel | `csv`, `encoding_rs` (CP874), `calamine` |
| เขียน Excel | `rust_xlsxwriter` |
| กราฟ | `plotters` หรือวาดใน WebView |
| Word | `docx-rs` |
| PowerPoint | ยังไม่ทราบไลบรารีที่พร้อมใช้ อาจต้องสร้าง OOXML เองด้วย `zip` |
| PDF ภาษาไทย | `typst` หรือพิมพ์จาก WebView |

**ส่วนที่คาดว่ายาก:** Tukey และ Games-Howell (studentized range distribution), Shapiro-Wilk (อัลกอริทึม AS R94), วิธี exact ของ Wilcoxon / Mann-Whitney, MANOVA, Logistic แบบ Multinomial

### ลำดับที่แนะนำ

1. **ทดลองความเสี่ยงก่อน:** Anderson-Darling, 2 t-Test, One-way ANOVA + Tukey, และ PDF ภาษาไทย 1 หน้า แล้ววัดขนาดไฟล์จริง ถ้าไม่คุ้มให้หยุดตรงนี้
2. กฎการเลือกการทดสอบ
3. การคำนวณที่เหลือ เทียบกับค่าอ้างอิงทีละตัว
4. คำอธิบายและตัวอย่าง
5. หน้าจอ
6. ส่งออก

### เกณฑ์ผ่านที่เสนอ

- ผลต่างจากค่าอ้างอิงไม่เกิน `1e-6` แบบ relative (การทดสอบที่วนหาคำตอบ เช่น logistic อาจใช้ `1e-4`)
- ตัวอย่างครบ 32 รายการตัดสิน reject / ไม่ reject ตรงกัน
- สุ่มเทียบกับ Minitab หรือ JMP อย่างน้อย 5 การทดสอบ

## 12. ข้อจำกัดของเวอร์ชันปัจจุบัน

- **ยังไม่ได้เทียบผลกับ Minitab หรือ JMP**
- ค่าอ้างอิงมาจาก SciPy / statsmodels ของโปรแกรมนี้เอง จึงยืนยันได้แค่ว่าตรงกับของเดิม
- ข้อมูลตัวอย่างสร้างขึ้นเพื่อให้เห็นผลชัด บางชุดดูสมบูรณ์เกินจริง (เช่น R² = 0.9999 และ Normality ของ MANOVA p ≈ 0.9999) จึงไม่พอสำหรับทดสอบกรณีขอบ ควรเพิ่มข้อมูลที่มีค่าซ้ำ ค่าผิดปกติ และกลุ่มขนาดไม่เท่ากัน
- ไม่มี post-hoc สำหรับ Kruskal-Wallis, Friedman และ RM ANOVA
- Repeated Measures ANOVA ไม่ตรวจและไม่แก้ sphericity
- ขนาดโฟลเดอร์ `.exe` ประมาณ 351 MB

## 13. รันเวอร์ชันเดิมเพื่อเปรียบเทียบ

```powershell
python -m pip install -r requirements.txt
```

```powershell
python -m hypothesis_help
```

```powershell
python -m pytest -q
```

## 14. เอกสารอื่นใน repository

- `Design_Hypothesis_Help.md`: แบบร่างที่ใช้สร้าง
- `WorkOrder_*.md`: ใบงานแต่ละเฟส
- `README.md`: วิธีใช้และวิธีสร้าง `.exe`
