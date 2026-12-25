# ค่าอ้างอิงของตัวอย่างทั้ง 32 รายการ

ใช้คู่กับ `HANDOFF.md` เพื่อตรวจผลของโปรแกรมที่เขียนใหม่ ข้อมูลทุกชุดเป็นข้อมูลสมมติ
ค่าคำนวณด้วย SciPy 1.16.2, statsmodels 0.15.0, numpy 2.3.3 (ยังไม่ได้เทียบกับ Minitab)
ข้อมูลเขียนแบบ CSV ค่าสถิติแสดง 10 เลขนัยสำคัญ

สร้างไฟล์นี้จากโค้ด Python โดยตรง ไม่ได้พิมพ์ตัวเลขเอง

## 1. 1 t-Test

ความยาวชิ้นงานเทียบค่ามาตรฐาน 50 มม.

โจทย์: ความยาวชิ้นงานเฉลี่ยเท่ากับ 50 มม. หรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "y_col": "Length_mm", "target": 50.0}`

```csv
Length_mm
51.2
51.5
51.8
52.0
51.4
51.6
51.9
51.3
51.7
51.6
```

- statistic: `19.59591794`
- df: `9`
- p_value: `1.086960254e-08`
- alpha: `0.05`
- reject_h0: `true`
- Cohen's d: `6.196773354`
- group_summaries: `[{"group": "Length_mm", "n": 10, "mean": 51.6, "median": 51.6, "sd": 0.2581988897, "min": 51.2, "max": 52.0}]`
- normality: all_normal=`true` recommended=`1 t-Test`
- normality per_group: `[{"group": "Length_mm", "n": 10, "ad_stat": 0.124641877, "ad_p": 0.9773411805, "sw_stat": 0.9795909356, "sw_p": 0.9629412944}]`

## 2. 2 t-Test

ความหนาชิ้นงานจากเครื่อง A กับ B

โจทย์: ความหนาจากเครื่อง A กับ B ต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "mode": "stacked", "y_col": "Thickness", "group_col": "Machine"}`

```csv
Machine,Thickness
A,10.1
A,10.2
A,10.0
A,10.3
A,9.9
A,10.1
A,10.2
A,10.0
A,10.1
A,10.2
B,12.1
B,12.2
B,12.0
B,12.3
B,11.9
B,12.1
B,12.2
B,12.0
B,12.1
B,12.2
```

- statistic: `-37.35436838`
- df: `18`
- p_value: `1.644321942e-18`
- alpha: `0.05`
- reject_h0: `true`
- Cohen's d: `-16.70538139`
- group_summaries: `[{"group": "A", "n": 10, "mean": 10.11, "median": 10.1, "sd": 0.1197219, "min": 9.9, "max": 10.3}, {"group": "B", "n": 10, "mean": 12.11, "median": 12.1, "sd": 0.1197219, "min": 11.9, "max": 12.3}]`
- normality: all_normal=`true` recommended=`2 t-Test`
- normality per_group: `[{"group": "A", "n": 10, "ad_stat": 0.3205566234, "ad_p": 0.4683672046, "sw_stat": 0.9519404224, "sw_p": 0.69148902}, {"group": "B", "n": 10, "ad_stat": 0.3205566234, "ad_p": 0.4683672046, "sw_stat": 0.9519404224, "sw_p": 0.69148902}]`

## 3. Welch's t-Test

ความหนาจากเครื่อง A กับ B (ความแปรปรวนต่างกัน)

โจทย์: ความหนาจากเครื่อง A กับ B ต่างกันหรือไม่ เมื่อการกระจายตัวของทั้งสองเครื่องต่างกัน (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "mode": "stacked", "y_col": "Thickness", "group_col": "Machine"}`

```csv
Machine,Thickness
A,10.038
A,9.9
A,10.155
A,9.962
A,10.012
A,9.845
A,10.066
A,9.988
A,10.1
A,9.934
B,12.0
B,14.5
B,11.0
B,15.0
B,13.5
B,12.5
B,14.0
B,11.5
B,13.0
B,14.8
```

- statistic: `-7.111498628`
- df: `9.080311194`
- p_value: `5.348756796e-05`
- alpha: `0.05`
- reject_h0: `true`
- Cohen's d: `-3.180358871`
- group_summaries: `[{"group": "A", "n": 10, "mean": 10.0, "median": 10.0, "sd": 0.09424436323, "min": 9.845, "max": 10.155}, {"group": "B", "n": 10, "mean": 13.18, "median": 13.25, "sd": 1.410909872, "min": 11.0, "max": 15.0}]`
- normality: all_normal=`true` recommended=`Welch's t-Test`
- normality per_group: `[{"group": "A", "n": 10, "ad_stat": 0.07819994404, "ad_p": 0.9983445367, "sw_stat": 0.996471629, "sw_p": 0.9999596773}, {"group": "B", "n": 10, "ad_stat": 0.2101666105, "ad_p": 0.805174426, "sw_stat": 0.9477024969, "sw_p": 0.6414036626}]`

## 4. Paired t-Test

ค่าก่อนและหลังปรับเครื่อง

โจทย์: ค่าก่อนและหลังปรับเครื่องต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "cols": ["Before", "After"]}`

```csv
Before,After
20.1,17.024
21.0,18.2
19.8,16.49
20.5,17.576
20.3,17.276
21.2,18.51
19.9,16.768
20.7,17.724
20.4,17.2
20.8,17.932
```

- statistic: `50.33103655`
- df: `9`
- p_value: `2.421290369e-12`
- alpha: `0.05`
- reject_h0: `true`
- Cohen's d: `15.91607125`
- group_summaries: `[{"group": "Before", "n": 10, "mean": 20.47, "median": 20.45, "sd": 0.462000481, "min": 19.8, "max": 21.2}, {"group": "After", "n": 10, "mean": 17.47, "median": 17.426, "sd": 0.6382573497, "min": 16.49, "max": 18.51}]`
- normality: all_normal=`true` recommended=`Paired t-Test`
- normality per_group: `[{"group": "Difference", "n": 10, "ad_stat": 0.07819994404, "ad_p": 0.9983445367, "sw_stat": 0.996471629, "sw_p": 0.9999596773}]`

## 5. One-way ANOVA

ผลผลิตของ 3 กะ

โจทย์: ผลผลิตของ 3 กะต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "mode": "stacked", "y_col": "Output", "group_col": "Shift"}`

```csv
Shift,Output
Morning,100
Morning,102
Morning,99
Morning,101
Morning,100
Morning,103
Morning,98
Morning,101
Afternoon,110
Afternoon,112
Afternoon,109
Afternoon,111
Afternoon,110
Afternoon,113
Afternoon,108
Afternoon,111
Night,120
Night,122
Night,119
Night,121
Night,120
Night,123
Night,118
Night,121
```

- statistic: `311.1111111`
- df: `[2, 21]`
- p_value: `2.486060386e-16`
- alpha: `0.05`
- reject_h0: `true`
- Eta Squared: `0.9673518742`
- posthoc: `[{"group_1": "Morning", "group_2": "Afternoon", "statistic": -10.0, "p_value": 1.049390574e-10}, {"group_1": "Morning", "group_2": "Night", "statistic": -20.0, "p_value": 2.664535259e-15}, {"group_1": "Afternoon", "group_2": "Night", "statistic": -10.0, "p_value": 1.049390574e-10}]`
- group_summaries: `[{"group": "Morning", "n": 8, "mean": 100.5, "median": 100.5, "sd": 1.603567451, "min": 98.0, "max": 103.0}, {"group": "Afternoon", "n": 8, "mean": 110.5, "median": 110.5, "sd": 1.603567451, "min": 108.0, "max": 113.0}, {"group": "Night", "n": 8, "mean": 120.5, "median": 120.5, "sd": 1.603567451, "min": 118.0, "max": 123.0}]`
- normality: all_normal=`true` recommended=`One-way ANOVA`
- normality per_group: `[{"group": "Residuals", "n": 24, "ad_stat": 0.5123629776, "ad_p": 0.1755257347, "sw_stat": 0.9369981747, "sw_p": 0.1397954384}]`

## 6. Welch ANOVA

ผลผลิตของ 3 กะ (ความแปรปรวนต่างกัน)

โจทย์: ผลผลิตของ 3 กะต่างกันหรือไม่ เมื่อความแปรปรวนของแต่ละกะไม่เท่ากัน (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "mode": "stacked", "y_col": "Output", "group_col": "Shift"}`

```csv
Shift,Output
Morning,100.0
Morning,100.2
Morning,99.8
Morning,100.1
Morning,100.0
Morning,100.3
Morning,99.9
Morning,100.1
Afternoon,110.0
Afternoon,115.0
Afternoon,105.0
Afternoon,112.0
Afternoon,108.0
Afternoon,114.0
Afternoon,106.0
Afternoon,111.0
Night,120.0
Night,130.0
Night,115.0
Night,125.0
Night,118.0
Night,128.0
Night,116.0
Night,124.0
```

- statistic: `86.75400388`
- df: `[2.0, 9.359468443]`
- p_value: `9.099131626e-07`
- alpha: `0.05`
- reject_h0: `true`
- Eta Squared: `0.862065041`
- posthoc: `[{"group_1": "Morning", "group_2": "Afternoon", "statistic": -10.075, "p_value": 0.0002449555493}, {"group_1": "Morning", "group_2": "Night", "statistic": -21.95, "p_value": 2.670635197e-05}, {"group_1": "Afternoon", "group_2": "Night", "statistic": -11.875, "p_value": 0.000765319443}]`
- group_summaries: `[{"group": "Morning", "n": 8, "mean": 100.05, "median": 100.05, "sd": 0.1603567451, "min": 99.8, "max": 100.3}, {"group": "Afternoon", "n": 8, "mean": 110.125, "median": 110.5, "sd": 3.603074084, "min": 105.0, "max": 115.0}, {"group": "Night", "n": 8, "mean": 122.0, "median": 122.0, "sd": 5.580578567, "min": 115.0, "max": 130.0}]`
- normality: all_normal=`true` recommended=`Welch ANOVA`
- normality per_group: `[{"group": "Residuals", "n": 24, "ad_stat": 0.483514093, "ad_p": 0.2081073211, "sw_stat": 0.9645473085, "sw_p": 0.5362915547}]`

## 7. Repeated Measures ANOVA

ชิ้นงานเดิมวัด 3 ช่วงเวลา

โจทย์: ชิ้นงานเดิมวัด 3 ช่วงเวลา ค่าเปลี่ยนหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "cols": ["T1", "T2", "T3"]}`

```csv
T1,T2,T3
10.1,12.1,14.2
10.4,12.5,14.5
9.9,11.8,13.9
10.2,12.3,14.3
10.5,12.6,14.7
10.0,12.0,14.0
10.3,12.2,14.4
10.1,12.1,14.1
```

- statistic: `11387.28571`
- df: `[2.0, 14.0]`
- p_value: `3.302756402e-23`
- alpha: `0.05`
- reject_h0: `true`
- Partial Eta Squared: `0.999385657`
- group_summaries: `[{"group": "T1", "n": 8, "mean": 10.1875, "median": 10.15, "sd": 0.2031009601, "min": 9.9, "max": 10.5}, {"group": "T2", "n": 8, "mean": 12.2, "median": 12.15, "sd": 0.2618614683, "min": 11.8, "max": 12.6}, {"group": "T3", "n": 8, "mean": 14.2625, "median": 14.25, "sd": 0.2669269563, "min": 13.9, "max": 14.7}]`
- normality: all_normal=`true` recommended=`Repeated Measures ANOVA`
- normality per_group: `[{"group": "Residuals", "n": 24, "ad_stat": 0.4135541489, "ad_p": 0.3112948883, "sw_stat": 0.9506456405, "sw_p": 0.2797951474}]`

## 8. MANOVA

เปรียบเทียบความแข็งและความหนาของ 3 สูตร

โจทย์: 3 สูตรให้ความแข็งและความหนาต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "y_cols": ["Hardness", "Thickness"], "group_col": "Formula"}`

```csv
Formula,Hardness,Thickness
F1,50.63,2.104
F1,51.73,1.94
F1,50.95,2.195
F1,49.76,2.026
F1,52.24,1.896
F1,50.27,2.06
F1,51.05,1.805
F1,51.37,1.974
F2,60.52,2.573
F2,61.88,2.463
F2,60.84,2.624
F2,59.5,2.505
F2,62.5,2.427
F2,60.12,2.537
F2,61.16,2.376
F2,61.48,2.495
F3,70.4,3.088
F3,72.04,2.952
F3,70.74,3.15
F3,69.05,3.016
F3,72.95,2.912
F3,69.96,3.048
F3,71.26,2.85
F3,71.6,2.984
```

- statistic: `118.432082`
- df: `[4.0, 40.0]`
- p_value: `1.304029403e-21`
- alpha: `0.05`
- reject_h0: `true`
- normality: all_normal=`true` recommended=`MANOVA`
- normality per_group: `[{"group": "Residual(Hardness)", "n": 24, "ad_stat": 0.03969578371, "ad_p": 0.9999360743, "sw_stat": 0.9974633688, "sw_p": 0.9999999773}, {"group": "Residual(Thickness)", "n": 24, "ad_stat": 0.03969578371, "ad_p": 0.9999360743, "sw_stat": 0.9974633688, "sw_p": 0.9999999773}]`
- extra: `{"wilks_lambda": 0.006062516788, "y_cols": ["Hardness", "Thickness"], "group_col": "Formula"}`

## 9. F-Test

เปรียบเทียบความแปรปรวน 2 เครื่อง

โจทย์: เครื่อง 2 เครื่องแกว่งเท่ากันหรือไม่ (ข้อมูลปกติ, ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "mode": "stacked", "y_col": "Value", "group_col": "Machine"}`

```csv
Machine,Value
M1,10.038
M1,9.9
M1,10.155
M1,9.962
M1,10.012
M1,9.845
M1,10.066
M1,9.988
M1,10.1
M1,9.934
M2,10.0
M2,12.0
M2,8.0
M2,11.5
M2,8.5
M2,12.5
M2,7.5
M2,11.0
M2,9.0
M2,10.5
```

- statistic: `0.002936198347`
- df: `[9, 9]`
- p_value: `5.220461972e-10`
- alpha: `0.05`
- reject_h0: `true`
- group_summaries: `[{"group": "M1", "n": 10, "mean": 10.0, "median": 10.0, "sd": 0.09424436323, "min": 9.845, "max": 10.155}, {"group": "M2", "n": 10, "mean": 10.05, "median": 10.25, "sd": 1.739252713, "min": 7.5, "max": 12.5}]`
- normality: all_normal=`true` recommended=`F-Test`
- normality per_group: `[{"group": "M1", "n": 10, "ad_stat": 0.07819994404, "ad_p": 0.9983445367, "sw_stat": 0.996471629, "sw_p": 0.9999596773}, {"group": "M2", "n": 10, "ad_stat": 0.2081738465, "ad_p": 0.8115762289, "sw_stat": 0.9527983951, "sw_p": 0.7016599049}]`

## 10. Levene's Test

เปรียบเทียบความแปรปรวน 3 เครื่อง

โจทย์: เครื่อง 3 เครื่องแกว่งเท่ากันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "mode": "stacked", "y_col": "Value", "group_col": "Machine"}`

```csv
Machine,Value
M1,10.0
M1,10.1
M1,9.9
M1,10.0
M1,10.1
M1,9.9
M1,10.0
M1,10.1
M2,10.0
M2,12.0
M2,8.0
M2,11.5
M2,8.5
M2,12.5
M2,7.5
M2,11.0
M3,10.0
M3,14.0
M3,6.0
M3,13.5
M3,6.5
M3,14.5
M3,5.5
M3,13.0
```

- statistic: `15.49758556`
- df: `[2, 21]`
- p_value: `7.339913996e-05`
- alpha: `0.05`
- reject_h0: `true`
- group_summaries: `[{"group": "M1", "n": 8, "mean": 10.0125, "median": 10.0, "sd": 0.08345229604, "min": 9.9, "max": 10.1}, {"group": "M2", "n": 8, "mean": 10.125, "median": 10.5, "sd": 1.922609833, "min": 7.5, "max": 12.5}, {"group": "M3", "n": 8, "mean": 10.375, "median": 11.5, "sd": 3.870677312, "min": 5.5, "max": 14.5}]`
- normality: all_normal=`true` recommended=`Levene's Test`
- normality per_group: `[{"group": "M1", "n": 8, "ad_stat": 0.579820521, "ad_p": 0.087577514, "sw_stat": 0.8352135572, "sw_p": 0.06723584279}, {"group": "M2", "n": 8, "ad_stat": 0.3117883656, "ad_p": 0.4679519581, "sw_stat": 0.9174720789, "sw_p": 0.4096890957}, {"group": "M3", "n": 8, "ad_stat": 0.580711861, "ad_p": 0.08707799193, "sw_stat": 0.8373704663, "sw_p": 0.07077237147}]`

## 11. Normality Test (Anderson-Darling, Shapiro-Wilk)

ตรวจสอบการแจกแจงปกติของความหนาชิ้นงาน

โจทย์: ค่าความหนาของชิ้นงานแจกแจงแบบปกติหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "cols": ["Thickness"]}`

```csv
Thickness
10.1
10.3
9.8
10.0
10.2
9.9
10.4
10.1
9.7
10.2
10.0
10.1
9.9
10.3
10.0
10.2
9.8
10.1
10.0
10.2
```

- statistic: `0.2954355954`
- df: `null`
- p_value: `0.5603414762`
- alpha: `0.05`
- reject_h0: `false`
- group_summaries: `[{"group": "Thickness", "n": 20, "mean": 10.065, "median": 10.1, "sd": 0.1843195166, "min": 9.7, "max": 10.4}]`
- extra: `{"per_group": [{"group": "Thickness", "n": 20, "ad_stat": 0.2954355954, "ad_p": 0.5603414762, "sw_stat": 0.9705607231, "sw_p": 0.7666727865}], "all_normal": true}`

## 12. Descriptive Statistics (Mean, Median, SD, Variance, Range, IQR, Z-score)

สรุปค่าสถิติพื้นฐานของน้ำหนักชิ้นงาน

โจทย์: สรุปค่าสถิติเชิงพรรณนาของน้ำหนักชิ้นงาน (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "y_col": "Weight_g"}`

```csv
Weight_g
100.2
101.5
99.8
100.7
102.1
98.9
100.4
101.0
99.5
100.8
```

- statistic: `100.49`
- df: `null`
- p_value: `null`
- alpha: `0.05`
- reject_h0: `null`
- group_summaries: `[{"group": "Weight_g", "n": 10, "mean": 100.49, "median": 100.55, "sd": 0.9480389115, "variance": 0.8987777778, "min": 98.9, "max": 102.1, "range": 3.2, "q1": 99.725, "q3": 101.125, "iqr": 1.4}]`
- extra: `{"z_scores": [-0.3058946173, 1.065357115, -0.7278182273, 0.2215098953, 1.69824253, -1.67714635, -0.09493281226, 0.5379526028, -1.044260935, 0.3269907978], "group": "Weight_g", "n": 10, "mean": 100.49, "median": 100.55, "sd": 0.9480389115, "variance": 0.8987777778, "min": 98.9, "max": 102.1, "range": 3.2, "q1": 99.725, "q3": 101.125, "iqr": 1.4}`

## 13. Wilcoxon Signed-Rank Test

ค่าก่อนและหลังปรับเครื่อง (ข้อมูลเบ้/มีค่าผิดปกติ)

โจทย์: ค่าก่อนและหลังปรับเครื่องต่างกันหรือไม่ เมื่อข้อมูลมีค่าผิดปกติ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "paired_mode": "paired", "cols": ["Before", "After"]}`

```csv
Before,After
20.0,15.0
20.1,15.1
20.2,15.2
20.3,15.3
20.4,15.4
20.5,15.5
20.6,15.6
20.7,15.7
45.0,16.0
60.0,16.5
```

- statistic: `0.0`
- df: `null`
- p_value: `0.001953125`
- alpha: `0.05`
- reject_h0: `true`
- group_summaries: `[{"group": "Before", "n": 10, "mean": 26.78, "median": 20.45, "sd": 14.01077363, "min": 20.0, "max": 60.0}, {"group": "After", "n": 10, "mean": 15.53, "median": 15.45, "sd": 0.4522781838, "min": 15.0, "max": 16.5}]`

## 14. Mann-Whitney U Test

ความหนาจากเครื่อง A กับ B (ข้อมูลเบ้/มีค่าผิดปกติ)

โจทย์: ความหนาจากเครื่อง A กับ B ต่างกันหรือไม่ เมื่อข้อมูลเบ้ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "mode": "stacked", "y_col": "Thickness", "group_col": "Machine"}`

```csv
Machine,Thickness
A,10.1
A,10.2
A,10.3
A,10.4
A,10.5
A,10.6
A,10.7
A,10.8
A,35.0
A,50.0
B,20.1
B,20.2
B,20.3
B,20.4
B,20.5
B,20.6
B,20.7
B,20.8
B,65.0
B,80.0
```

- statistic: `16.0`
- df: `null`
- p_value: `0.01132969668`
- alpha: `0.05`
- reject_h0: `true`
- group_summaries: `[{"group": "A", "n": 10, "mean": 16.86, "median": 10.55, "sd": 13.9699837, "min": 10.1, "max": 50.0}, {"group": "B", "n": 10, "mean": 30.86, "median": 20.55, "sd": 22.23021967, "min": 20.1, "max": 80.0}]`

## 15. Kruskal-Wallis Test

ผลผลิตของ 3 กะ (ข้อมูลเบ้/มีค่าผิดปกติ)

โจทย์: ผลผลิตของ 3 กะต่างกันหรือไม่ เมื่อข้อมูลมีค่าผิดปกติ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "mode": "stacked", "y_col": "Output", "group_col": "Shift"}`

```csv
Shift,Output
Morning,10
Morning,11
Morning,12
Morning,11
Morning,10
Morning,12
Morning,50
Morning,70
Afternoon,30
Afternoon,31
Afternoon,32
Afternoon,31
Afternoon,30
Afternoon,32
Afternoon,90
Afternoon,110
Night,50
Night,51
Night,52
Night,51
Night,50
Night,52
Night,130
Night,150
```

- statistic: `10.17810315`
- df: `2`
- p_value: `0.006163863087`
- alpha: `0.05`
- reject_h0: `true`
- group_summaries: `[{"group": "Morning", "n": 8, "mean": 23.25, "median": 11.5, "sd": 23.31615014, "min": 10.0, "max": 70.0}, {"group": "Afternoon", "n": 8, "mean": 48.25, "median": 31.5, "sd": 32.39378247, "min": 30.0, "max": 110.0}, {"group": "Night", "n": 8, "mean": 73.25, "median": 51.5, "sd": 41.55117327, "min": 50.0, "max": 150.0}]`

## 16. Friedman Test

ชิ้นงานเดิมวัด 3 ช่วงเวลา (ข้อมูลเบ้/มีค่าผิดปกติ)

โจทย์: ชิ้นงานเดิมวัด 3 ช่วงเวลา ค่าเปลี่ยนหรือไม่ เมื่อข้อมูลไม่ปกติ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "cols": ["T1", "T2", "T3"]}`

```csv
T1,T2,T3
10,20,30
11,21,31
10,20,30
12,22,32
11,21,31
10,20,30
11,21,31
50,80,120
```

- statistic: `16.0`
- df: `2`
- p_value: `0.0003354626279`
- alpha: `0.05`
- reject_h0: `true`
- group_summaries: `[{"group": "T1", "n": 8, "mean": 15.625, "median": 11.0, "sd": 13.90721806, "min": 10.0, "max": 50.0}, {"group": "T2", "n": 8, "mean": 28.125, "median": 21.0, "sd": 20.97234574, "min": 20.0, "max": 80.0}, {"group": "T3", "n": 8, "mean": 41.875, "median": 31.0, "sd": 31.57502404, "min": 30.0, "max": 120.0}]`

## 17. 1 Proportion (Binomial)

อัตราของเสียเทียบเป้าหมาย 2%

โจทย์: อัตราของเสียเกิน 2% หรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "y_col": "Result", "event_value": "Fail", "target": 0.02}`

```csv
Result
Fail
Fail
Fail
Fail
Fail
Fail
Fail
Fail
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
Pass
```

- statistic: `0.2`
- df: `null`
- p_value: `1.111252918e-06`
- alpha: `0.05`
- reject_h0: `true`
- group_summaries: `[{"group": "Sample", "n": 40, "events": 8, "proportion": 0.2}]`
- extra: `{"successes": 8, "n": 40}`

## 18. 2 Proportions

อัตราของเสียของ 2 สายการผลิต

โจทย์: อัตราของเสียของ 2 สายการผลิตต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "y_col": "Status", "group_col": "Line", "event_value": "Fail"}`

```csv
Line,Status
Line1,Fail
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Pass
Line2,Pass
Line2,Pass
Line2,Pass
Line2,Pass
Line2,Pass
Line2,Pass
Line2,Pass
```

- statistic: `-3.713377679`
- df: `null`
- p_value: `0.000204511334`
- alpha: `0.05`
- reject_h0: `true`
- Phi: `0.587136564`
- group_summaries: `[{"group": "Line1", "n": 20, "events": 1, "proportion": 0.05}, {"group": "Line2", "n": 20, "events": 12, "proportion": 0.6}]`

## 19. Chi-Square Test

ประเภทของเสียสัมพันธ์กับกะหรือไม่

โจทย์: ประเภทของเสียสัมพันธ์กับกะหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "row_col": "Shift", "col_col": "Defect"}`

```csv
Shift,Defect
Day,Scratch
Day,Scratch
Day,Scratch
Day,Scratch
Day,Scratch
Day,Scratch
Day,Scratch
Day,Scratch
Day,Scratch
Day,Scratch
Day,Scratch
Day,Scratch
Day,Dent
Day,Dent
Day,Dent
Night,Scratch
Night,Scratch
Night,Dent
Night,Dent
Night,Dent
Night,Dent
Night,Dent
Night,Dent
Night,Dent
Night,Dent
Night,Dent
Night,Dent
Night,Dent
Night,Dent
Night,Dent
```

- statistic: `13.39285714`
- df: `1`
- p_value: `0.0002525843403`
- alpha: `0.05`
- reject_h0: `true`
- Phi: `0.6681531048`
- extra: `{"expected": [[8.0, 7.0], [8.0, 7.0]], "observed": [[3.0, 12.0], [13.0, 2.0]]}`

## 20. Fisher's Exact Test

อัตราของเสียของ 2 สายการผลิต (ตัวอย่างขนาดเล็ก)

โจทย์: อัตราของเสียของ 2 สายการผลิตต่างกันหรือไม่ เมื่อขนาดตัวอย่างน้อย (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "row_col": "Line", "col_col": "Status"}`

```csv
Line,Status
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line1,Pass
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Fail
Line2,Pass
Line2,Pass
```

- statistic: `0.0`
- df: `null`
- p_value: `0.006993006993`
- alpha: `0.05`
- reject_h0: `true`
- Phi: `0.7745966692`
- extra: `{"observed": [[0, 8], [6, 2]]}`

## 21. McNemar's Test

ผลผ่าน/ไม่ผ่านก่อนและหลังอบรม

โจทย์: ผลผ่าน/ไม่ผ่านก่อนและหลังอบรมต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "cols": ["Before", "After"], "event_value": "Pass"}`

```csv
Before,After
Fail,Pass
Fail,Pass
Fail,Pass
Fail,Pass
Fail,Pass
Fail,Pass
Fail,Pass
Fail,Pass
Fail,Pass
Fail,Pass
Fail,Pass
Fail,Pass
Fail,Fail
Fail,Fail
Pass,Pass
Pass,Pass
Pass,Pass
Pass,Pass
```

- statistic: `0.0`
- df: `null`
- p_value: `0.00048828125`
- alpha: `0.05`
- reject_h0: `true`
- extra: `{"b": 12, "c": 0, "n_discordant": 12}`

## 22. Cochran's Q Test

ผู้ตรวจ 3 คนตัดสินชิ้นงานเดียวกัน

โจทย์: ผู้ตรวจ 3 คนตัดสินชิ้นงานเดียวกันต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "cols": ["Inspector1", "Inspector2", "Inspector3"], "event_value": "Pass"}`

```csv
Inspector1,Inspector2,Inspector3
Pass,Pass,Fail
Pass,Pass,Fail
Pass,Pass,Fail
Pass,Pass,Fail
Pass,Pass,Fail
Pass,Pass,Fail
Pass,Pass,Fail
Pass,Pass,Fail
Pass,Pass,Fail
Pass,Pass,Fail
Pass,Fail,Fail
Pass,Fail,Fail
Fail,Fail,Fail
Fail,Fail,Pass
Fail,Fail,Pass
```

- statistic: `12.0`
- df: `2`
- p_value: `0.002478752177`
- alpha: `0.05`
- reject_h0: `true`

## 23. 1-Sample Poisson Rate

จำนวนตำหนิต่อแผ่นเทียบเป้าหมาย

โจทย์: อัตราตำหนิต่อแผ่นแตกต่างจากเป้าหมาย 1.0 ตำหนิ/แผ่นหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "count_col": "Defects", "exposure_col": "Sheets", "target": 1.0}`

```csv
Defects,Sheets
3,1
4,1
2,1
5,1
3,1
4,1
3,1
4,1
2,1
5,1
```

- statistic: `null`
- df: `null`
- p_value: `1.212064742e-09`
- alpha: `0.05`
- reject_h0: `true`
- group_summaries: `[{"group": "Sample", "events": 35, "exposure": 10.0, "rate": 3.5}]`

## 24. 2-Sample Poisson Rate

จำนวนตำหนิต่อแผ่นของ 2 ผู้ส่งมอบ

โจทย์: จำนวนตำหนิต่อแผ่นของ 2 ผู้ส่งมอบต่างกันหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "count_col": "Defects", "exposure_col": "Sheets", "group_col": "Supplier"}`

```csv
Supplier,Defects,Sheets
S1,1,1
S1,0,1
S1,1,1
S1,2,1
S1,1,1
S1,0,1
S1,1,1
S1,1,1
S2,6,1
S2,7,1
S2,5,1
S2,8,1
S2,6,1
S2,7,1
S2,5,1
S2,6,1
```

- statistic: `-5.695489135`
- df: `null`
- p_value: `1.230187197e-08`
- alpha: `0.05`
- reject_h0: `true`
- group_summaries: `[{"group": "S1", "events": 7, "exposure": 8.0, "rate": 0.875}, {"group": "S2", "events": 50, "exposure": 8.0, "rate": 6.25}]`

## 25. Frequency Table

ตารางความถี่ประเภทของเสีย

โจทย์: สรุปจำนวนความถี่ของประเภทของเสียแต่ละชนิด (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "y_col": "DefectType"}`

```csv
DefectType
Scratch
Dent
Scratch
Crack
Scratch
Dent
Crack
Scratch
Dent
Scratch
```

- statistic: `10.0`
- df: `null`
- p_value: `null`
- alpha: `0.05`
- reject_h0: `null`
- group_summaries: `[{"value": "Scratch", "count": 5, "proportion": 0.5, "percent": 50.0}, {"value": "Dent", "count": 3, "proportion": 0.3, "percent": 30.0}, {"value": "Crack", "count": 2, "proportion": 0.2, "percent": 20.0}]`
- extra: `{"variable": "DefectType", "total_n": 10, "rows": [{"value": "Scratch", "count": 5, "proportion": 0.5, "percent": 50.0}, {"value": "Dent", "count": 3, "proportion": 0.3, "percent": 30.0}, {"value": "Crack", "count": 2, "proportion": 0.2, "percent": 20.0}]}`

## 26. Frequency Table (Percent, Proportion)

ตารางความถี่ ร้อยละ และสัดส่วนของเสีย

โจทย์: สรุปความถี่ ร้อยละ และสัดส่วนของประเภทของเสียแต่ละชนิด (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "y_col": "DefectType"}`

```csv
DefectType
Scratch
Dent
Scratch
Crack
Scratch
Dent
Crack
Scratch
Dent
Scratch
```

- statistic: `10.0`
- df: `null`
- p_value: `null`
- alpha: `0.05`
- reject_h0: `null`
- group_summaries: `[{"value": "Scratch", "count": 5, "proportion": 0.5, "percent": 50.0}, {"value": "Dent", "count": 3, "proportion": 0.3, "percent": 30.0}, {"value": "Crack", "count": 2, "proportion": 0.2, "percent": 20.0}]`
- extra: `{"variable": "DefectType", "total_n": 10, "rows": [{"value": "Scratch", "count": 5, "proportion": 0.5, "percent": 50.0}, {"value": "Dent", "count": 3, "proportion": 0.3, "percent": 30.0}, {"value": "Crack", "count": 2, "proportion": 0.2, "percent": 20.0}]}`

## 27. Pearson Correlation

ความสัมพันธ์ระหว่างอุณหภูมิกับความแข็ง

โจทย์: อุณหภูมิสัมพันธ์กับความแข็งหรือไม่ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "cols": ["Temp_C", "Hardness"]}`

```csv
Temp_C,Hardness
150,41
155,44
160,46
165,50
170,52
175,55
180,58
185,60
190,63
195,66
```

- statistic: `0.999083498`
- df: `8`
- p_value: `3.083430054e-12`
- alpha: `0.05`
- reject_h0: `true`
- r: `0.999083498`
- group_summaries: `[{"group": "Temp_C", "n": 10, "mean": 172.5, "median": 172.5, "sd": 15.13825177, "min": 150.0, "max": 195.0}, {"group": "Hardness", "n": 10, "mean": 53.5, "median": 53.5, "sd": 8.356634091, "min": 41.0, "max": 66.0}]`
- normality: all_normal=`true` recommended=`Pearson Correlation`
- normality per_group: `[{"group": "Temp_C", "n": 10, "ad_stat": 0.1411092479, "ad_p": 0.9566579385, "sw_stat": 0.9701646111, "sw_p": 0.8923673062}, {"group": "Hardness", "n": 10, "ad_stat": 0.1456380181, "ad_p": 0.9495053827, "sw_stat": 0.9704546404, "sw_p": 0.895028296}]`
- extra: `{"n": 10, "ci_low": 0.9959737086, "ci_high": 0.999791628, "x_name": "Temp_C", "y_name": "Hardness"}`

## 28. Spearman Correlation

ความสัมพันธ์ระหว่างอุณหภูมิกับความแข็ง (ข้อมูลไม่ปกติ)

โจทย์: อุณหภูมิสัมพันธ์กับความแข็งหรือไม่ เมื่อข้อมูลไม่ปกติ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "cols": ["Temp_C", "Hardness"]}`

```csv
Temp_C,Hardness
150,40
152,42
154,43
156,45
158,47
160,48
162,50
164,52
220,85
260,95
```

- statistic: `1.0`
- df: `null`
- p_value: `6.646897422e-64`
- alpha: `0.05`
- reject_h0: `true`
- rho: `1.0`
- group_summaries: `[{"group": "Temp_C", "n": 10, "mean": 173.6, "median": 159.0, "sd": 36.50022831, "min": 150.0, "max": 260.0}, {"group": "Hardness", "n": 10, "mean": 54.7, "median": 47.5, "sd": 19.10235588, "min": 40.0, "max": 95.0}]`
- normality: all_normal=`false` recommended=`Spearman Correlation`
- normality per_group: `[{"group": "Temp_C", "n": 10, "ad_stat": 1.645005094, "ad_p": 0.0001293920658, "sw_stat": 0.6523097936, "sw_p": 0.0002339613644}, {"group": "Hardness", "n": 10, "ad_stat": 1.363951678, "ad_p": 0.0007386887648, "sw_stat": 0.7098650391, "sw_p": 0.001160227625}]`
- extra: `{"n": 10, "x_name": "Temp_C", "y_name": "Hardness"}`

## 29. Linear Regression

ทำนายความแข็งจากอุณหภูมิ

โจทย์: ทำนายความแข็งจากอุณหภูมิ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "y_col": "Hardness", "x_cols": ["Temp_C"]}`

```csv
Temp_C,Hardness
150,40.5
155,43.2
160,46.1
165,49.0
170,51.8
175,54.9
180,57.7
185,60.5
190,63.4
195,66.2
```

- statistic: `104944.4907`
- df: `[1, 8]`
- p_value: `9.231244782e-18`
- alpha: `0.05`
- reject_h0: `true`
- R²: `0.999923775`
- normality: all_normal=`true` recommended=`Linear Regression`
- normality per_group: `[{"group": "Residuals", "n": 10, "ad_stat": 0.2689471186, "ad_p": 0.5966806609, "sw_stat": 0.9416545704, "sw_p": 0.571567106}]`
- extra: `{"equation": "Hardness = -45.7582 + 0.5744*Temp_C", "coefficients": [{"term": "Intercept", "coefficient": -45.75818182, "se": 0.3069318532, "p_value": 4.58396168e-15}, {"term": "Temp_C", "coefficient": 0.5744242424, "se": 0.001773180465, "p_value": 9.231244782e-18}], "model_stats": {"n": 10, "r_squared": 0.999923775, "adj_r_squared": 0.9999142469}, "y_col": "Hardness", "x_cols": ["Temp_C"]}`

## 30. Multiple Regression

ทำนายความแข็งจากอุณหภูมิและเวลา

โจทย์: ทำนายความแข็งจากอุณหภูมิและเวลา (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "y_col": "Hardness", "x_cols": ["Temp_C", "Time_min"]}`

```csv
Temp_C,Time_min,Hardness
150,10,45
160,12,51
170,14,57
180,16,63
190,18,69
155,15,52
165,11,50
175,17,62
185,13,60
195,19,71
152,18,54
178,12,59
```

- statistic: `426.0926209`
- df: `[2, 9]`
- p_value: `1.219429475e-09`
- alpha: `0.05`
- reject_h0: `true`
- R²: `0.9895492868`
- normality: all_normal=`true` recommended=`Multiple Regression`
- normality per_group: `[{"group": "Residuals", "n": 12, "ad_stat": 0.4966678551, "ad_p": 0.1704588915, "sw_stat": 0.9287586144, "sw_p": 0.3671399216}]`
- extra: `{"equation": "Hardness = -22.6714 + 0.3760*Temp_C + 1.0992*Time_min", "coefficients": [{"term": "Intercept", "coefficient": -22.67136464, "se": 3.037633207, "p_value": 3.837185326e-05, "vif": null}, {"term": "Temp_C", "coefficient": 0.3760094516, "se": 0.0198361232, "p_value": 1.456241529e-08, "vif": 1.260994903}, {"term": "Time_min", "coefficient": 1.099182586, "se": 0.09861553586, "p_value": 1.440229339e-06, "vif": 1.260994903}], "model_stats": {"n": 12, "r_squared": 0.9895492868, "adj_r_squared": 0.9872269061}, "y_col": "Hardness", "x_cols": ["Temp_C", "Time_min"]}`

## 31. Binary Logistic Regression

ทำนายผ่าน/ไม่ผ่านจากอุณหภูมิ

โจทย์: ทำนายผ่าน/ไม่ผ่านจากอุณหภูมิ (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "y_col": "Status", "x_cols": ["Temp_C"], "event_value": "Pass"}`

```csv
Temp_C,Status
140,Fail
145,Fail
150,Fail
155,Fail
160,Pass
162,Fail
165,Fail
168,Pass
170,Fail
175,Pass
180,Pass
185,Pass
190,Pass
195,Pass
200,Pass
205,Pass
```

- statistic: `12.90165085`
- df: `1`
- p_value: `0.0003282924454`
- alpha: `0.05`
- reject_h0: `true`
- McFadden R²: `0.5883091066`
- extra: `{"coefficients": [{"term": "Intercept", "coefficient": -33.63612749, "se": 18.49604469, "p_value": 0.06897891155, "odds_ratio": null}, {"term": "Temp_C", "coefficient": 0.2017678143, "se": 0.1110917647, "p_value": 0.06933562461, "odds_ratio": 1.223563881}], "confusion": [{"Actual \\ Predicted": "0 (Non-Event)", "Predicted 0": 6, "Predicted 1": 1}, {"Actual \\ Predicted": "1 (Event)", "Predicted 0": 1, "Predicted 1": 8}], "confusion_counts": {"tn": 6, "fp": 1, "fn": 1, "tp": 8}, "model_stats": {"n": 16, "mcfadden_r2": 0.5883091066, "accuracy": 0.875}, "y_col": "Status", "x_cols": ["Temp_C"], "event_value": "Pass"}`

## 32. Multinomial Logistic Regression

ทำนายประเภทของเสียจากค่าการผลิต

โจทย์: ทำนายประเภทของเสียจากค่าการผลิต (ข้อมูลสมมติขึ้นเพื่อการเรียนรู้)

Config: `{"alpha": 0.05, "y_col": "Defect", "x_cols": ["Pressure"], "reference": "A"}`

```csv
Pressure,Defect
10,A
12,A
14,A
15,A
16,A
17,A
18,A
20,A
22,A
24,A
16,B
18,B
20,B
21,B
22,B
23,B
24,B
26,B
28,B
30,B
22,C
24,C
26,C
27,C
28,C
29,C
30,C
32,C
34,C
36,C
```

- statistic: `25.42626816`
- df: `2`
- p_value: `3.011313848e-06`
- alpha: `0.05`
- reject_h0: `true`
- McFadden R²: `0.3857331111`
- extra: `{"coefficients": [{"category": "B (vs A)", "term": "Intercept", "coefficient": -6.815978372, "se": 3.106273822, "p_value": 0.02821658512, "odds_ratio": null}, {"category": "B (vs A)", "term": "Pressure", "coefficient": 0.3444842619, "se": 0.1544303475, "p_value": 0.0257025161, "odds_ratio": 1.41126189}, {"category": "C (vs A)", "term": "Intercept", "coefficient": -15.59991815, "se": 5.041978797, "p_value": 0.001974727667, "odds_ratio": null}, {"category": "C (vs A)", "term": "Pressure", "coefficient": 0.6852274709, "se": 0.2177486193, "p_value": 0.001650260532, "odds_ratio": 1.984223137}], "model_stats": {"n": 30, "mcfadden_r2": 0.3857331111, "accuracy": 0.6666666667, "reference": "A"}, "y_col": "Defect", "x_cols": ["Pressure"], "reference": "A"}`
