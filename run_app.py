"""จุดเริ่มต้นโปรแกรม Hypothesis Help และโหมด --selftest สำหรับตรวจสอบ .exe"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


def _run_selftest(out_dir_str: str) -> int:
    from PySide6.QtWidgets import QApplication

    from hypothesis_help.examples import EXAMPLES
    from hypothesis_help.export import export_docx, export_pdf, export_png, export_pptx
    from hypothesis_help.report import build_report
    from hypothesis_help.runner import run_test

    out_dir = Path(out_dir_str)
    out_dir.mkdir(parents=True, exist_ok=True)
    log_lines: list[str] = []
    all_ok = True

    app = QApplication.instance() or QApplication([])

    # 1. รันทุกตัวอย่างใน EXAMPLES
    chart_report = None
    fallback_report = None
    for idx, ex in enumerate(EXAMPLES.values(), start=1):
        try:
            df = ex.dataframe()
            res = run_test(ex.test_name, df, ex.config)
            rep = build_report(res, df, ex.config)
            if fallback_report is None:
                fallback_report = rep
            if ex.test_name == "Linear Regression" or (chart_report is None and rep.figures):
                chart_report = rep
            log_lines.append(f"[PASS] ตัวอย่าง {idx}: {ex.title} ({ex.test_name})")
        except Exception as exc:
            all_ok = False
            log_lines.append(f"[FAIL] ตัวอย่าง {idx}: {ex.title} ({ex.test_name}) -> {exc}")

    # 2. ส่งออกทั้ง 4 รูปแบบจาก 1 ตัวอย่างที่มีกราฟลงโฟลเดอร์ที่กำหนด
    target_report = chart_report or fallback_report
    if target_report is not None:
        try:
            docx_path = export_docx(target_report, out_dir / "selftest_report.docx")
            pptx_path = export_pptx(target_report, out_dir / "selftest_report.pptx")
            pdf_path = export_pdf(target_report, out_dir / "selftest_report.pdf")
            png_paths = export_png(target_report, out_dir / "selftest_report.png", mode="summary")
            chart_pngs = export_png(target_report, out_dir / "selftest_chart.png", mode="charts") if target_report.figures else []

            for p in [docx_path, pptx_path, pdf_path, *png_paths, *chart_pngs]:
                if not p.exists() or p.stat().st_size == 0:
                    raise RuntimeError(f"ไฟล์ส่งออกว่างเปล่าหรือไม่พบ: {p}")
            log_lines.append("[PASS] ส่งออกรายงานทั้ง 4 รูปแบบ (.docx, .pptx, .pdf, .png) และกราฟ PNG")
        except Exception as exc:
            all_ok = False
            log_lines.append(f"[FAIL] ส่งออกรายงาน 4 รูปแบบ -> {exc}")
    else:
        all_ok = False
        log_lines.append("[FAIL] ไม่มีตัวอย่างที่รันสำเร็จสำหรับทดสอบส่งออก")

    summary = "PASS: ผ่านทั้งหมด" if all_ok else "FAIL: พบข้อผิดพลาด"
    log_lines.append(summary)
    (out_dir / "selftest.txt").write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    app.quit()
    return 0 if all_ok else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Hypothesis Help")
    parser.add_argument(
        "--selftest",
        metavar="FOLDER",
        help="รันทดสอบตัวอย่างทั้งหมดและส่งออก 4 รูปแบบลงโฟลเดอร์ที่ระบุ",
    )
    args, unknown = parser.parse_known_args()

    if args.selftest:
        return _run_selftest(args.selftest)

    from hypothesis_help.ui import main as run_app

    sys.argv = [sys.argv[0], *unknown]
    return run_app()


if __name__ == "__main__":
    raise SystemExit(main())
