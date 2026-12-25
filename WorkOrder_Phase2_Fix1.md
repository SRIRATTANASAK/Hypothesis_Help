# ใบงานแก้ไขเฟส 2 (รอบที่ 2)

แก้เฉพาะรายการนี้ ห้ามแก้ไฟล์ .md เดิม ห้ามรันคำสั่ง terminal ห้ามแก้ค่าอ้างอิงในชุดทดสอบเดิม

1. **Paired ไม่เสนอ Wilcoxon** (`stats/normality.py`): `paired_t_test` ส่งผลต่างมา 1 กลุ่ม แต่เงื่อนไขต้องการ 2 กลุ่ม จึงได้ "Paired t-Test" และ reason ว่างเสมอ ต้องแก้ให้เสนอตามผล Normality ของผลต่าง
2. **Levene's Test และ MANOVA ไม่มีผล Normality**: Levene ตรวจทีละกลุ่ม (2 กลุ่มและ Normal เสนอ F-Test ไม่เช่นนั้น Levene's Test) MANOVA ตรวจ residual ของ Y แต่ละตัว และเตือนให้แปลผลอย่างระมัดระวังเมื่อไม่ Normal (ไม่เสนอการทดสอบอื่น)
3. **ANOVA ต้องตรวจ Normality ของ residual** ตามแบบร่าง: One-way และ Welch ANOVA ใช้ค่าลบ mean ของกลุ่ม (รวมเป็นชุดเดียว), Repeated Measures ใช้ y - subject mean - time mean + grand mean ส่วน Levene ที่ใช้ตัดสิน Welch ยังใช้ข้อมูลดิบรายกลุ่ม
4. **สถานะ Normality บนหน้าจอเป็น "ไม่สามารถสรุปได้" เสมอ**: `ui_result.py` อ่าน key `is_normal` แต่ข้อมูลใช้ `all_normal` และเมื่อคำนวณไม่ได้จริง (n<3 หรือค่าคงที่) ต้องแสดง "ไม่สามารถสรุปได้"
5. **Normality Test ไม่แสดงผลรายคอลัมน์**: หน้าผลต้องมีตาราง n, AD statistic, AD p-value, Shapiro-Wilk statistic, p-value และผลตัดสิน ของทุกคอลัมน์
6. **Descriptive Statistics**: แสดง Z-score รายค่า (ตาราง) และไม่แสดง H0/H1/ค่าสถิติ/p-value เมื่อการทดสอบไม่มี (Descriptive, Frequency Table)
7. **Event value ไม่ตรงแบบเงียบ ๆ**: คอลัมน์ตัวเลขที่มีช่องว่างเมื่อนำเข้าจะแสดง "1.0" ทำให้ Event "1" นับได้ 0 ให้ `load_dataframe` แสดงจำนวนเต็มโดยไม่มี ".0" และให้ runner เปรียบเทียบ "1" กับ "1.0" ได้ ถ้าไม่พบค่า Event ในคอลัมน์ที่เลือกเลย ให้แจ้งข้อผิดพลาดภาษาไทยพร้อมบอกค่าที่มี (1 Proportion, 2 Proportions, McNemar, Cochran)
8. **ห้ามตัดข้อมูลเงียบ ๆ**: 1 Proportion, 2 Proportions, Chi-Square, Fisher, Frequency Table ต้องเตือนจำนวนแถวที่ตัดเพราะค่าว่าง (รวมค่าว่างแบบ "" ด้วย)

เพิ่มชุดทดสอบสำหรับข้อ 1, 2, 3, 7, 8 ข้อ 1 ใช้ before = 10 จำนวนสิบค่า, after = 11,11,11,12,12,12,13,13,13,70 ต้องเสนอ "Wilcoxon Signed-Rank Test"
