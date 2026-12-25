# Hypothesis Help (เฟส 2)

ออกแบบและวางแผนการสร้างโดย สาคร ศรีรัตนศักดิ์ (Sakorn Srirattanasak)

โปรแกรมช่วยเลือกและรันการทดสอบทางสถิติแบบถามตอบทีละข้อ พัฒนาด้วย Python และ PySide6

## การติดตั้ง

```bash
pip install -r requirements.txt
```

## การรันโปรแกรม

```bash
python -m hypothesis_help
```

## ความสามารถในเฟส 2

- **แบบสอบถามเลือกการทดสอบทางสถิติ:** แนะนำการทดสอบที่เหมาะสม พร้อมปุ่ม **"ใส่ข้อมูลและรันการทดสอบ"**
- **หน้าจอจัดการข้อมูล:** ตารางแก้ไขข้อมูลได้โดยตรง เพิ่ม/ลบแถวและคอลัมน์ ตั้งชื่อคอลัมน์ วางข้อมูลจาก Excel (`Ctrl+V`) นำเข้า CSV/Excel (เลือกแผ่นงานและแถวหัวตารางได้) และบันทึกเป็น CSV/Excel
- **การคำนวณสถิติ:** รองรับการทดสอบเปรียบเทียบ (Compare), Normality Test (Anderson-Darling, Shapiro-Wilk พร้อม Histogram และ Q-Q plot), Descriptive Statistics และ Frequency Table
- **ตรวจสอบ Normality อัตโนมัติ:** แสดงผลการทดสอบ Normality พร้อมเสนอการทดสอบที่เหมาะสม และปุ่ม **"รันการทดสอบที่แนะนำ"**

## การรันชุดทดสอบ

```bash
python -m pytest -q
```

## การสร้างไฟล์ .exe (PyInstaller)

```bash
pip install pyinstaller
pyinstaller hypothesis_help.spec
```

ไฟล์โปรแกรมจะอยู่ที่ `dist/HypothesisHelp/HypothesisHelp.exe` สามารถทดสอบการทำงานอัตโนมัติได้ด้วย:

```bash
dist\HypothesisHelp\HypothesisHelp.exe --selftest selftest_out
```
