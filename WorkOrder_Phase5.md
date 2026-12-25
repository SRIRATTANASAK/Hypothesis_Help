# WorkOrder Phase 5: ส่งออกรายงาน 4 รูปแบบ และแพ็กเป็น .exe

อ้างอิง `Design_Hypothesis_Help.md` ข้อ 6 ใช้เฉพาะเครื่องมืออ่านและเขียนไฟล์ **ห้ามรันคำสั่ง terminal** ไลบรารีที่ใช้ได้: python-docx, python-pptx, PySide6, matplotlib, PyInstaller ห้ามเพิ่มไลบรารีอื่น ห้ามแก้การคำนวณ, `rules.py` และ assertion ของชุดทดสอบเดิม

## A. `hypothesis_help/charts.py` (ห้าม import PySide6)
ย้ายการสร้างกราฟจาก `ui_result.py` มาเป็น `build_figures(result, df, config) -> list[tuple[str, matplotlib.figure.Figure]]` หน้าจอและการส่งออกใช้ฟังก์ชันเดียวกัน กราฟบนหน้าจอต้องเหมือนเดิม

## B. `hypothesis_help/report.py` (ห้าม import PySide6)
`build_report(result, df, config) -> Report` เก็บหัวข้อ: โจทย์/การทดสอบ, สมมติฐาน, ค่าสถิติและผลตัดสิน, คำเตือน, ผล Normality, คำอธิบาย 6 หัวข้อ (จาก `explain_result`), ตารางทั้งหมดที่หน้าจอแสดง, กราฟ ตัวเลขจัดรูปแบบเหมือนหน้าจอ (ฟังก์ชันจัดรูปแบบใช้ร่วมกัน) ผู้ใช้เลือกหัวข้อที่จะส่งออกได้

## C. `hypothesis_help/export/`
- `docx_export.py`: รายงานเต็ม (.docx) ตาราง กราฟ คำอธิบาย ตั้งฟอนต์ที่รองรับไทย (เช่น Leelawadee UI) รวมถึง complex script (`w:cs`)
- `pptx_export.py`: สไลด์สรุป โจทย์ / สมมติฐาน / กราฟ / ข้อสรุป ตารางยาวหรือข้อความยาวต้องแบ่งสไลด์ ไม่ล้นขอบ
- `pdf_export.py`: รายงานเต็มด้วย Qt (QTextDocument + QPdfWriter) ภาษาไทยถูกต้อง A4 กราฟและตารางไม่ล้นหน้า
- `png_export.py`: เลือกได้ว่าจะส่งออกกราฟ (หลายกราฟ = หลายไฟล์) หรือหน้าสรุปผล

## D. UI
ปุ่ม "ส่งออก" ในหน้าผล เปิดหน้าต่างเลือกรูปแบบ (Word / PowerPoint / PDF / รูปภาพ) และหัวข้อ แล้วเลือกที่บันทึก แจ้งผลสำเร็จหรือข้อผิดพลาดเป็นภาษาไทย (เช่น ไฟล์เปิดค้างอยู่) การส่งออกต้องไม่ทำให้โปรแกรมปิดตัว

## E. การแพ็ก .exe
- `run_app.py` เป็นจุดเริ่มโปรแกรม
- `hypothesis_help.spec` สำหรับ PyInstaller แบบ onedir, ไม่มีหน้าต่าง console, ชื่อ `HypothesisHelp` รวมไฟล์/ข้อมูลที่ statsmodels, scipy, matplotlib, python-docx, python-pptx ต้องใช้ และไม่รวมโมดูล Qt ที่ไม่ใช้ (เช่น WebEngine)
- `run_app.py --selftest <โฟลเดอร์>`: รันทุกตัวอย่างใน EXAMPLES และส่งออกทั้ง 4 รูปแบบ 1 ตัวอย่างลงโฟลเดอร์นั้น เขียน `selftest.txt` (ผ่าน/ไม่ผ่านพร้อมสาเหตุ) แล้วปิด exit code 0 เมื่อผ่านทั้งหมด (ใช้ตรวจ .exe)
- เพิ่ม python-docx, python-pptx ใน `requirements.txt` และวิธีสร้าง .exe ใน `README.md`

## F. `tests/test_phase5.py`
ส่งออกทั้ง 4 รูปแบบจากทุกตัวอย่างลง tmp_path ได้โดยไม่ error; เปิด .docx และ .pptx กลับมาอ่านแล้วพบชื่อการทดสอบและข้อสรุปภาษาไทย; PDF ขึ้นต้น `%PDF`; PNG ขนาดมากกว่า 0; การไม่เลือกบางหัวข้อทำให้หัวข้อนั้นไม่อยู่ในไฟล์ (ใช้ QApplication แบบ offscreen เมื่อจำเป็น)
