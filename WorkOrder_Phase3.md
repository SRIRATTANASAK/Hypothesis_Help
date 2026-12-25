# WorkOrder Phase 3: Correlation และ Regression

อ้างอิง `Design_Hypothesis_Help.md` ใช้เฉพาะเครื่องมืออ่านและเขียนไฟล์ **ห้ามรันคำสั่ง terminal** ห้ามติดตั้งไลบรารีใหม่ (มี scipy, statsmodels, matplotlib แล้ว) ห้ามแก้ `rules.py` และห้ามเปลี่ยนพฤติกรรมการทดสอบของเฟส 2 ข้อความบนหน้าจอใช้ภาษาไทย ศัพท์เทคนิคใช้ภาษาอังกฤษ

## A. การคำนวณ (ห้าม import PySide6)

ไฟล์ใหม่ `hypothesis_help/stats/correlation.py` และ `hypothesis_help/stats/regression.py` คืนค่าเป็น `StatResult` พร้อม H0/H1

| การทดสอบ | config | ผลที่ต้องมี |
|---|---|---|
| `Pearson Correlation` | `cols` (2 คอลัมน์) | statistic = r, p_value, df = n-2, effect_size = r, `extra["ci_low"]`, `extra["ci_high"]` (95%) |
| `Spearman Correlation` | `cols` (2) | statistic = rho, p_value, effect_size = rho |
| `Linear Regression` | `y_col`, `x_cols` (ต้อง 1) | statistic = F, p_value = F p-value, effect_size = R² |
| `Multiple Regression` | `y_col`, `x_cols` (>= 2) | เหมือนบน และมี VIF ต่อ predictor |
| `Binary Logistic Regression` | `y_col`, `x_cols` (>= 1), `event_value` | statistic = LR chi-square (`llr`), p_value = `llr_pvalue`, effect_size = McFadden R² (`prsquared`), Odds Ratio, confusion table ที่ cutoff 0.5 |
| `Multinomial Logistic Regression` | `y_col`, `x_cols` (>= 1), `reference` (ไม่ระบุ = ค่าแรกเมื่อเรียงลำดับ) | LR chi-square, p, McFadden R², สัมประสิทธิ์แยกตามหมวดเทียบ reference, accuracy |

- Regression ทุกแบบใส่ intercept และรับเฉพาะ predictor ตัวเลข
- `extra["coefficients"]` = list ของ dict เช่น term, coefficient, SE, p-value (+ VIF หรือ Odds Ratio; multinomial เพิ่มคอลัมน์ category)
- `extra["model_stats"]` = dict ของ n, R², Adj R² หรือ McFadden R², accuracy
- `extra["equation"]` สำหรับ linear/multiple เช่น `y = 1.0179 + 1.9988*x1`
- `extra["fitted"]`, `extra["residuals"]` สำหรับ linear/multiple; `extra["confusion"]` สำหรับ binary
- การเทียบค่า event ใช้กติกาเดิม (`_match_event`, `_ensure_event_exists`: '1' เท่ากับ '1.0')
- แถวที่มีค่าว่างให้ตัดทั้งแถวและเตือนจำนวนแถว (ห้ามตัดเงียบ)

### ข้อผิดพลาดที่ต้อง raise `ValueError` เป็นข้อความภาษาไทย
เลือกจำนวนคอลัมน์ผิด, เลือก Y ซ้ำกับ X, คอลัมน์ค่าคงที่, ข้อมูลน้อยเกินไป (correlation n < 3; regression n <= จำนวน predictor + 1), predictor ซ้ำซ้อนสมบูรณ์ (design matrix ไม่เต็ม rank), logistic: Y มีไม่ครบ 2 ค่า, multinomial: Y น้อยกว่า 3 ค่า, เกิด perfect separation หรือโมเดลไม่ converge (ห้ามแสดงผลที่เชื่อไม่ได้เป็นผลปกติ)

### คำเตือน
VIF > 10 (multicollinearity), จำนวนเหตุการณ์ต่อ predictor < 10 (logistic)

### Normality อัตโนมัติ (ใช้โครงสร้าง `result.normality` แบบเดียวกับเฟส 2: per_group, all_normal, recommended_test, reason)
- Pearson และ Spearman: ตรวจทั้ง 2 ตัวแปร ถ้า Normal ทั้งคู่เสนอ `Pearson Correlation` ไม่เช่นนั้นเสนอ `Spearman Correlation` (ปุ่ม "รันการทดสอบที่แนะนำ" ใช้ config เดิมได้)
- Linear / Multiple: ตรวจ residual โดย recommended_test = การทดสอบเดิม (ไม่ต้องมีปุ่ม) ถ้าไม่ Normal ให้ reason แนะนำดูกราฟส่วนเหลือ หรือแปลงข้อมูลแล้วรันใหม่
- Logistic: ไม่ตรวจ

## B. runner.py และ UI

- เพิ่ม 6 การทดสอบใน `TEST_SPECS` ให้ `supported_in_phase2=True` และทำให้ `PHASE3_TESTS` เป็น set ว่าง (คง `PHASE3_MESSAGE` ไว้)
- `ui_data.py`: ฟอร์มเลือกคอลัมน์ correlation = combo 2 ช่อง (ค่าเริ่มต้นคอลัมน์ 1 และ 2 ส่งเป็น `cols`); regression = combo Y + รายการเลือก X หลายค่า; logistic เพิ่มช่องค่า Event; multinomial เพิ่มช่อง reference (เว้นว่างได้)
- `ui_result.py`: แสดงสมการ, ตาราง Coefficients, ตาราง Model summary, ตาราง Confusion และ CI ของ r โดยใช้ `_dict_list_to_table` เดิม
- กราฟ (matplotlib แบบเดียวกับกราฟ Normality): correlation = scatter; linear = scatter พร้อมเส้น fit; linear และ multiple = Residuals vs Fitted กับ Q-Q ของ residual; binary logistic ที่มี X ตัวเดียว = เส้นความน่าจะเป็น

## C. ชุดทดสอบ `tests/test_phase3.py`

ใน `tests/test_phase2_stats.py` ให้ลบเฉพาะ `test_phase3_routes_return_message` (และ import ที่ไม่ใช้แล้ว) ห้ามแก้ชุดทดสอบอื่น

ข้อมูล: `x1 = 1..8`, `x2 = [2,1,4,3,6,5,8,9]`, `y = [3.1,4.9,7.2,8.8,11.1,13.0,14.8,17.2]`

| กรณี | ค่าอ้างอิง |
|---|---|
| Pearson (x1, y) | r = 0.999438, p = 4.4304e-10, CI = (0.996762, 0.999903) |
| Spearman (x1, [1,2,4,3,7,6,8,20]) | rho = 0.952381, p = 2.604e-4 |
| Linear y ~ x1 | b0 = 1.017857, b1 = 1.998810, R² = 0.998877, adj = 0.998690, F = 5335.72 |
| Multiple y2 = [5,5.5,11,11.5,17,17,23,26] ~ x1+x2 | b = (0.774510, 1.632353, 1.343137), R² = 0.999653, F = 7199.05, VIF = 7.6176 ทั้งคู่ |
| Binary logit: x = 1..10, y = [0,0,0,1,0,1,0,1,1,1] | b = (-3.721882, 0.676706), OR ของ x = 1.967386, LR = 5.192721, p = 0.022682, McFadden = 0.374576, confusion ถูก 8 จาก 10 (TN 4, FP 1, FN 1, TP 4) |
| Multinomial: x = 1..15, y = [0,0,1,0,0,1,2,1,0,1,2,2,1,2,2] | หมวด 1: (-2.165819, 0.364830), หมวด 2: (-5.837284, 0.729661), LR = 10.001674, p = 0.006732, McFadden = 0.303464, accuracy = 11/15 |

เพิ่มการทดสอบ: ข้อความผิดพลาดของ perfect separation, คอลัมน์ค่าคงที่, ค่าว่างมีคำเตือน, event '1' กับข้อมูล '1.0', normality แนะนำ Spearman เมื่อข้อมูลเบ้มาก, และทุกเส้นทางใน rules.py ได้ spec ที่รองรับ
