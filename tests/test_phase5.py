"""ชุดทดสอบ Phase 5: การส่งออกรายงาน 4 รูปแบบ และตัวเลือกหัวข้อ"""

from __future__ import annotations

import os
import re
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest
from docx import Document
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Pt
from PySide6.QtWidgets import QApplication

from hypothesis_help import CREDIT_TEXT
from hypothesis_help.examples import EXAMPLES
from hypothesis_help.explain import explain_result
from hypothesis_help.export import export_docx, export_pdf, export_png, export_pptx
from hypothesis_help.report import (
    ALL_SECTIONS,
    SECTION_EXPLAIN,
    SECTION_HYPOTHESIS,
    SECTION_STATS,
    SECTION_TITLE,
    build_report,
)
from hypothesis_help.runner import run_test
from hypothesis_help.stats.normality import assess_normality_and_recommend


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def _read_docx_text(path: Path) -> str:
    doc = Document(str(path))
    chunks = [p.text for p in doc.paragraphs]
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                chunks.append(cell.text)
    return "\n".join(chunks)


def _read_pptx_text(path: Path) -> str:
    prs = Presentation(str(path))
    chunks: list[str] = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                chunks.append(shape.text_frame.text)
            if shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        chunks.append(cell.text)
    return "\n".join(chunks)


@pytest.mark.parametrize("idx,example", list(enumerate(EXAMPLES.values())))
def test_export_all_formats_for_all_examples(qapp, tmp_path: Path, idx: int, example) -> None:
    df = example.dataframe()
    res = run_test(example.test_name, df, example.config)
    report = build_report(res, df, example.config)

    docx_path = export_docx(report, tmp_path / f"ex_{idx}.docx")
    pptx_path = export_pptx(report, tmp_path / f"ex_{idx}.pptx")
    pdf_path = export_pdf(report, tmp_path / f"ex_{idx}.pdf")
    png_paths = export_png(report, tmp_path / f"ex_{idx}_summary.png", mode="summary")

    # ตรวจสอบ .docx
    assert docx_path.exists() and docx_path.stat().st_size > 0
    docx_txt = _read_docx_text(docx_path)
    assert res.test_name in docx_txt
    assert "คำอธิบายผล" in docx_txt

    # ตรวจสอบ .pptx
    assert pptx_path.exists() and pptx_path.stat().st_size > 0
    pptx_txt = _read_pptx_text(pptx_path)
    assert res.test_name in pptx_txt
    assert "คำอธิบายผล" in pptx_txt

    # ตรวจสอบ .pdf
    assert pdf_path.exists() and pdf_path.stat().st_size > 0
    assert pdf_path.read_bytes().startswith(b"%PDF")

    # ตรวจสอบ .png
    assert len(png_paths) == 1
    assert png_paths[0].exists() and png_paths[0].stat().st_size > 0


def test_export_png_charts_mode(qapp, tmp_path: Path) -> None:
    # หาตัวอย่างที่มีกราฟ (เช่น Normality หรือ Regression/Correlation)
    target = next(
        (ex for ex in EXAMPLES.values() if "Normality" in ex.test_name or "Regression" in ex.test_name or "Correlation" in ex.test_name),
        None,
    )
    assert target is not None
    df = target.dataframe()
    res = run_test(target.test_name, df, target.config)
    report = build_report(res, df, target.config)
    assert len(report.figures) >= 1

    created = export_png(report, tmp_path / "chart.png", mode="charts")
    assert len(created) == len(report.figures)
    for p in created:
        assert p.exists() and p.stat().st_size > 0


def test_export_excludes_unselected_sections(tmp_path: Path) -> None:
    ex = next(iter(EXAMPLES.values()))
    df = ex.dataframe()
    res = run_test(ex.test_name, df, ex.config)

    # เลือกเฉพาะชื่อการทดสอบและค่าสถิติ ไม่เลือกคำอธิบายผลและสมมติฐาน
    selected = [s for s in ALL_SECTIONS if s not in (SECTION_EXPLAIN, SECTION_HYPOTHESIS)]
    assert SECTION_TITLE in selected and SECTION_STATS in selected
    report = build_report(res, df, ex.config, selected_sections=selected)

    docx_path = export_docx(report, tmp_path / "filtered.docx")
    pptx_path = export_pptx(report, tmp_path / "filtered.pptx")

    docx_txt = _read_docx_text(docx_path)
    pptx_txt = _read_pptx_text(pptx_path)

    assert "คำอธิบายผล" not in docx_txt
    assert not any(line.lstrip().startswith(("H0:", "H1:")) for line in docx_txt.splitlines())
    assert "คำอธิบายผล" not in pptx_txt
    assert not any(line.lstrip().startswith(("H0:", "H1:")) for line in pptx_txt.splitlines())


def test_pptx_no_orphaned_subheadings_and_thai_font_sizes(tmp_path: Path) -> None:
    target_names = (
        "One-way ANOVA",
        "MANOVA",
        "Paired t-Test",
        "Levene's Test",
        "Normality Test (Anderson-Darling, Shapiro-Wilk)",
    )
    for idx, name in enumerate(target_names):
        ex = EXAMPLES[name]
        df = ex.dataframe()
        res = run_test(ex.test_name, df, ex.config)
        report = build_report(res, df, ex.config)
        pptx_path = export_pptx(report, tmp_path / f"check_{idx}.pptx")

        prs = Presentation(str(pptx_path))
        subheadings = {title.strip() for title, _ in report.explanations} | {
            "คำเตือน:",
            "การตรวจสอบ Normality อัตโนมัติ:",
        }

        for slide in prs.slides:
            textboxes = [s for s in slide.shapes if s.has_text_frame and not s.has_table]
            for shape in textboxes:
                for p in shape.text_frame.paragraphs:
                    for run in p.runs:
                        if not run.text.strip():
                            continue
                        assert run.font.name == "Leelawadee UI"
                        assert run.font.size is not None and run.font.size >= Pt(20)
                        rPr = run._r.rPr
                        assert rPr is not None
                        cs = rPr.find(qn("a:cs"))
                        assert cs is not None and cs.get("typeface") == "Leelawadee UI"

            if len(textboxes) >= 2:
                body_lines = [
                    p.text.strip()
                    for p in textboxes[1].text_frame.paragraphs
                    if p.text.strip()
                ]
                if body_lines:
                    assert body_lines[-1] not in subheadings, (
                        f"{name}: หัวข้อย่อย '{body_lines[-1]}' ค้างอยู่ท้ายสไลด์"
                    )

            for shape in slide.shapes:
                if not shape.has_table:
                    continue
                for row in shape.table.rows:
                    for cell in row.cells:
                        for p in cell.text_frame.paragraphs:
                            for run in p.runs:
                                if not run.text.strip():
                                    continue
                                assert run.font.name == "Leelawadee UI"
                                assert run.font.size is not None and run.font.size >= Pt(16)
                                rPr = run._r.rPr
                                assert rPr is not None
                                cs = rPr.find(qn("a:cs"))
                                assert cs is not None and cs.get("typeface") == "Leelawadee UI"


def test_explain_spacing_around_columns_and_groups() -> None:
    for test_name in ("Paired t-Test", "Wilcoxon Signed-Rank Test"):
        ex = EXAMPLES[test_name]
        res = run_test(ex.test_name, ex.dataframe(), ex.config)
        conclusion = dict(explain_result(res, ex.config))["ข้อสรุปและข้อควรระวัง"]
        assert "โดยBefore" not in conclusion
        assert "สูงกว่าAfter" not in conclusion
        assert "โดย Before" in conclusion
        assert "สูงกว่า After" in conclusion

    for test_name in ("One-way ANOVA", "Welch ANOVA", "Levene's Test", "Kruskal-Wallis Test"):
        ex = EXAMPLES[test_name]
        res = run_test(ex.test_name, ex.dataframe(), ex.config)
        sections = explain_result(res, ex.config)
        full_text = "\n".join(body for _, body in sections)
        conclusion = dict(sections)["ข้อสรุปและข้อควรระวัง"]
        assert "ระหว่าง กลุ่ม" not in full_text
        assert "ระหว่างกลุ่ม (" in conclusion

    for test_name, ex in EXAMPLES.items():
        res = run_test(ex.test_name, ex.dataframe(), ex.config)
        full_text = "\n".join(body for _, body in explain_result(res, ex.config))
        assert "ระหว่าง กลุ่ม (" not in full_text, f"{test_name}: พบ 'ระหว่าง กลุ่ม ('"
        assert re.search(r"โดย[A-Za-z0-9]", full_text) is None, f"{test_name}: เว้นวรรคตกหลัง 'โดย'"
        assert re.search(r"สูงกว่า[A-Za-z0-9]", full_text) is None, f"{test_name}: เว้นวรรคตกหลัง 'สูงกว่า'"


def test_levene_recommendation_reason_distinguishes_normal_multi_group() -> None:
    ex = EXAMPLES["Levene's Test"]
    res = run_test(ex.test_name, ex.dataframe(), ex.config)
    assert res.normality is not None
    assert res.normality["all_normal"] is True
    assert res.normality["recommended_test"] == "Levene's Test"
    assert "ไม่เป็น Normal" not in res.normality["reason"]
    assert "มากกว่า 2 กลุ่ม" in res.normality["reason"]

    g_skew1 = np.array([1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 100.0])
    g_skew2 = np.array([2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 200.0])
    g_skew3 = np.array([3.0, 3.0, 3.0, 3.0, 3.0, 3.0, 3.0, 300.0])

    rec_2_non_normal = assess_normality_and_recommend(
        "Levene's Test", [g_skew1, g_skew2], ["G1", "G2"]
    )
    assert rec_2_non_normal["recommended_test"] == "Levene's Test"
    assert "ไม่เป็น Normal" in rec_2_non_normal["reason"]
    assert "มากกว่า 2 กลุ่ม" not in rec_2_non_normal["reason"]

    rec_3_non_normal = assess_normality_and_recommend(
        "Levene's Test", [g_skew1, g_skew2, g_skew3], ["G1", "G2", "G3"]
    )
    assert rec_3_non_normal["recommended_test"] == "Levene's Test"
    assert "ไม่เป็น Normal" in rec_3_non_normal["reason"]
    assert "มากกว่า 2 กลุ่ม" in rec_3_non_normal["reason"]


def test_manova_example_residuals_pass_anderson_darling() -> None:
    ex = EXAMPLES["MANOVA"]
    res = run_test(ex.test_name, ex.dataframe(), ex.config)
    assert res.reject_h0 == ex.expected_reject
    assert res.normality is not None
    assert res.normality["all_normal"] is True
    assert res.normality["recommended_test"] == "MANOVA"
    per_group = res.normality["per_group"]
    assert len(per_group) == len(ex.config["y_cols"])
    for g in per_group:
        assert g["is_normal"] is True
        assert g["ad_p"] is not None and g["ad_p"] > 0.05


def test_export_credit_and_author_for_docx_and_pptx(tmp_path: Path) -> None:
    ex = next(iter(EXAMPLES.values()))
    df = ex.dataframe()
    res = run_test(ex.test_name, df, ex.config)

    expected_author = "Sakorn Srirattanasak"
    section_cases = [
        ("full", None),
        ("filtered", [SECTION_STATS]),
        ("empty", []),
    ]

    for label, selected in section_cases:
        report = build_report(res, df, ex.config, selected_sections=selected)
        docx_path = export_docx(report, tmp_path / f"credit_{label}.docx")
        pptx_path = export_pptx(report, tmp_path / f"credit_{label}.pptx")

        # ตรวจสอบ Word: author และข้อความเครดิตใน footer
        doc = Document(str(docx_path))
        assert doc.core_properties.author == expected_author
        footer_text = "\n".join(
            p.text for section in doc.sections for p in section.footer.paragraphs
        )
        assert CREDIT_TEXT in footer_text

        # ตรวจสอบ PowerPoint: author และข้อความเครดิตบนสไลด์แรกไม่ซ้อนทับเนื้อหา
        prs = Presentation(str(pptx_path))
        assert prs.core_properties.author == expected_author
        assert len(prs.slides) >= 1
        first_slide = prs.slides[0]
        credit_shapes = [
            s
            for s in first_slide.shapes
            if s.has_text_frame and CREDIT_TEXT in s.text_frame.text
        ]
        assert len(credit_shapes) == 1
        credit_shape = credit_shapes[0]
        for other in first_slide.shapes:
            if other.shape_id == credit_shape.shape_id:
                continue
            assert credit_shape.top >= other.top + other.height
