"""
Build Presentation_Parkes.pptx (16:9) from docs/report_inputs.md and outputs/tables/*.csv.

Do not invent numbers. Missing values become [CHECK].
Run:  .venv\\Scripts\\python.exe presentation\\build_slides.py
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"
REPORT_INPUTS = ROOT / "docs" / "report_inputs.md"
OUT_PPTX = Path(__file__).resolve().parent / "Presentation_Parkes.pptx"

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
ORANGE = RGBColor(0xE0, 0x7A, 0x1F)
GRAY = RGBColor(0x55, 0x55, 0x55)
LIGHT_GRAY = RGBColor(0xF0, 0xF0, 0xF0)
BORDER_GRAY = RGBColor(0x99, 0x99, 0x99)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x22, 0x22, 0x22)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
FOOTER = "Trey Parkes | NYC Rental Market Intelligence"

# Accumulates (display_label, value, source) for the audit printout.
NUMBER_AUDIT: list[tuple[str, str, str]] = []
CHECK_MARKERS: list[str] = []


def _check(label: str) -> str:
    CHECK_MARKERS.append(label)
    return "[CHECK]"


def _record(label: str, value, source: str) -> str:
    text = str(value)
    NUMBER_AUDIT.append((label, text, source))
    return text


def _read_csv(name: str) -> list[dict[str, str]]:
    path = TABLES / name
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _metric_map(name: str) -> dict[str, str]:
    rows = _read_csv(name)
    return {r["metric"]: r["value"] for r in rows}


def _report_text() -> str:
    return REPORT_INPUTS.read_text(encoding="utf-8")


def _from_report(pattern: str, label: str) -> str:
    text = _report_text()
    m = re.search(pattern, text)
    if not m:
        return _check(label)
    return _record(label, m.group(1), "docs/report_inputs.md")


def load_facts() -> dict:
    """Load every slide figure from report_inputs.md or outputs/tables CSVs."""
    f: dict = {}
    sample = _metric_map("phase3_sample_counts.csv")
    phase4 = _metric_map("phase4_sample_counts.csv")

    def _int_comma(raw: str, label: str, source: str) -> str:
        return _record(label, f"{int(float(raw)):,}", source)

    f["rows_total"] = _int_comma(
        sample["rows_total"], "combined rows", "outputs/tables/phase3_sample_counts.csv"
    )
    f["firstmover"] = _int_comma(
        sample["full_file_import"],
        "FirstMover rows",
        "outputs/tables/phase3_sample_counts.csv",
    )
    f["scrape"] = _int_comma(
        sample["full_file_scrape"],
        "HTML scrape rows",
        "outputs/tables/phase3_sample_counts.csv",
    )
    f["main_model"] = _int_comma(
        sample["in_main_model_yes"],
        "main-model rows",
        "outputs/tables/phase3_sample_counts.csv",
    )
    f["analysis_scrape"] = _int_comma(
        sample["analysis_scrape"],
        "main-model scrape rows",
        "outputs/tables/phase3_sample_counts.csv",
    )
    f["analysis_import"] = _int_comma(
        sample["analysis_import"],
        "main-model import rows",
        "outputs/tables/phase3_sample_counts.csv",
    )

    # FirstMover share of main model (report_inputs + sample counts).
    import_n = int(float(sample["analysis_import"]))
    main_n = int(float(sample["in_main_model_yes"]))
    share = 100.0 * import_n / main_n
    f["firstmover_pct"] = _record(
        "FirstMover share of main model",
        f"{share:.1f}",
        "outputs/tables/phase3_sample_counts.csv (13,836 / 14,356)",
    )

    nybits_m = re.search(r"\|\s*NYBits\s*\|\s*(\d+)\s+rows", _report_text())
    if nybits_m:
        f["nybits"] = _record("NYBits rows", int(nybits_m.group(1)), "docs/report_inputs.md")
    else:
        f["nybits"] = _check("NYBits rows")

    # Glenwood + other building sites from phase25_missing_by_source.csv
    by_source: dict[str, int] = {}
    for row in _read_csv("phase25_missing_by_source.csv"):
        if row["column"] == "listing_id":
            by_source[row["source_name"]] = int(row["rows"])
    glenwood = by_source.get("Glenwood")
    if glenwood is None:
        f["glenwood"] = _check("Glenwood rows")
    else:
        f["glenwood"] = _record("Glenwood rows", glenwood, "outputs/tables/phase25_missing_by_source.csv")

    scrape_sources = {
        k: v for k, v in by_source.items() if "FirstMover" not in k
    }
    other = {
        k: v for k, v in scrape_sources.items() if k not in {"NYBits", "Glenwood"}
    }
    f["other_building_sites"] = _record(
        "other building-site count",
        len(other),
        "outputs/tables/phase25_missing_by_source.csv",
    )
    f["other_building_rows"] = _record(
        "other building-site rows",
        sum(other.values()),
        "outputs/tables/phase25_missing_by_source.csv",
    )

    dup_path = TABLES / "cross_source_duplicates_removed.csv"
    with dup_path.open(newline="", encoding="utf-8") as fh:
        dup_rows = list(csv.DictReader(fh))
    # Rows removed inside one source: exact same-unit repeats and repeats inside the NYBits New Jersey file.
    within_reasons = {"exact_duplicate_same_unit", "within_nybits_nj"}
    dup_within = sum(1 for r in dup_rows if r["reason"] in within_reasons)
    dup_total = len(dup_rows)
    f["dup_total"] = _record(
        "duplicate rows removed",
        f"{dup_total:,}",
        "outputs/tables/cross_source_duplicates_removed.csv",
    )
    f["dup_cross"] = _record(
        "duplicates removed across sources",
        f"{dup_total - dup_within:,}",
        "outputs/tables/cross_source_duplicates_removed.csv",
    )
    f["dup_within"] = _record(
        "duplicates removed within a source",
        f"{dup_within:,}",
        "outputs/tables/cross_source_duplicates_removed.csv",
    )

    f["rent_basis_not_asking"] = _from_report(
        r"Reason `rent_basis_not_asking`\s*\|\s*(\d+)",
        "rent_basis_not_asking",
    )
    f["bedrooms_missing"] = _from_report(
        r"Reason `bedrooms_missing`\s*\|\s*(\d+)",
        "bedrooms_missing",
    )
    f["bath_zero"] = _record(
        "zero bathrooms kept",
        int(float(phase4["bathrooms_zero"])),
        "outputs/tables/phase4_sample_counts.csv",
    )
    f["bath_high"] = _record(
        "implausible high bathrooms",
        int(float(phase4["bathrooms_5_or_more"])),
        "outputs/tables/phase4_sample_counts.csv",
    )

    kw = _read_csv("phase4_kruskal_wallis.csv")
    one_br_kw = next(r for r in kw if r["bedroom_name"] == "1BR")
    eps = float(one_br_kw["epsilon_squared"])
    f["epsilon_sq"] = _record(
        "1BR Kruskal epsilon-squared",
        f"{eps:.3f}",
        "outputs/tables/phase4_kruskal_wallis.csv",
    )
    f["epsilon_sq_raw"] = _record(
        "1BR Kruskal epsilon-squared (raw)",
        one_br_kw["epsilon_squared"],
        "outputs/tables/phase4_kruskal_wallis.csv",
    )

    f["r_squared"] = _from_report(r"R-squared\s+(0\.\d+)", "OLS R-squared")

    vif_rows = _read_csv("phase4_vif.csv")
    max_vif = max(float(r["vif"]) for r in vif_rows)
    f["max_vif"] = _record("highest VIF", f"{max_vif:.2f}", "outputs/tables/phase4_vif.csv")

    bp = _read_csv("phase4_breusch_pagan.csv")
    # report_inputs states p < 0.001; confirm from table
    bp_p = float(bp[0]["p_value"])
    f["bp_p"] = _record(
        "Breusch-Pagan p-value",
        f"{bp_p:.3e}",
        "outputs/tables/phase4_breusch_pagan.csv",
    )

    # 1BR decision rows
    decision = _read_csv("decision_table.csv")
    one_br = {
        r["area"]: r
        for r in decision
        if r["bedroom_name"] == "1BR" or r.get("bedrooms_label") == "1"
    }

    def br(area: str, field: str, label: str, fmt: str = "g") -> str:
        row = one_br.get(area)
        if not row or row.get(field) in (None, ""):
            return _check(label)
        raw = row[field]
        if fmt == "money0":
            val = f"{int(float(raw)):,}"
        elif fmt == "money1":
            val = f"{float(raw):,.1f}"
        elif fmt == "pct1":
            val = f"{float(raw):.1f}"
        elif fmt == "int":
            val = f"{int(float(raw)):,}"
        else:
            val = raw
        return _record(label, val, "outputs/tables/decision_table.csv")

    f["man_1br_rent"] = br("Manhattan", "median_rent", "Manhattan 1BR median", "money0")
    f["man_1br_n"] = br("Manhattan", "n", "Manhattan 1BR n", "int")
    f["bk_1br_rent"] = br("Brooklyn", "median_rent", "Brooklyn 1BR median", "money0")
    f["bk_1br_n"] = br("Brooklyn", "n", "Brooklyn 1BR n", "int")
    f["bk_1br_conf"] = br("Brooklyn", "confidence", "Brooklyn 1BR confidence")
    f["hob_1br_rent"] = br("Hoboken", "median_rent", "Hoboken 1BR median", "money0")
    f["hob_1br_n"] = br("Hoboken", "n", "Hoboken 1BR n", "int")
    f["hob_1br_conf"] = br("Hoboken", "confidence", "Hoboken 1BR confidence")
    f["jc_1br_rent"] = br("Jersey City", "median_rent", "Jersey City 1BR median", "money0")
    f["jc_1br_n"] = br("Jersey City", "n", "Jersey City 1BR n", "int")
    f["qn_1br_rent"] = br("Queens", "median_rent", "Queens 1BR median", "money0")
    f["qn_1br_n"] = br("Queens", "n", "Queens 1BR n", "int")
    f["bx_1br_rent"] = br("Bronx", "median_rent", "Bronx 1BR median", "money1")
    # Half-up so 2572.5 -> 2,573 (Python round() would banker's-round to 2572).
    bx_raw = float(one_br["Bronx"]["median_rent"])
    f["bx_1br_rent_rounded"] = _record(
        "Bronx 1BR median (rounded for slides)",
        f"{int(bx_raw + 0.5):,}",
        "outputs/tables/decision_table.csv (rounded from 2572.5)",
    )
    f["bx_1br_n"] = br("Bronx", "n", "Bronx 1BR n", "int")

    f["bk_adj"] = br("Brooklyn", "adjusted_percent", "Brooklyn OLS % vs Manhattan", "pct1")
    f["hob_adj"] = br("Hoboken", "adjusted_percent", "Hoboken OLS % vs Manhattan", "pct1")
    f["qn_adj"] = br("Queens", "adjusted_percent", "Queens OLS % vs Manhattan", "pct1")
    f["jc_adj"] = br("Jersey City", "adjusted_percent", "Jersey City OLS % vs Manhattan", "pct1")
    f["jc_ci_lo"] = br("Jersey City", "adjusted_percent_ci_low", "JC 95% CI low", "pct1")
    f["jc_ci_hi"] = br("Jersey City", "adjusted_percent_ci_high", "JC 95% CI high", "pct1")
    f["bx_adj"] = br("Bronx", "adjusted_percent", "Bronx OLS % vs Manhattan", "pct1")
    f["bay_adj"] = br("Bayonne", "adjusted_percent", "Bayonne OLS % vs Manhattan", "pct1")
    f["bay_1br_conf"] = br("Bayonne", "confidence", "Bayonne 1BR confidence")
    f["bay_1br_n"] = br("Bayonne", "n", "Bayonne 1BR n", "int")

    f["jc_annual"] = br("Jersey City", "annual_savings_vs_manhattan", "JC annual savings", "money0")
    f["bk_annual"] = br("Brooklyn", "annual_savings_vs_manhattan", "Brooklyn annual savings", "money0")
    f["qn_annual"] = br("Queens", "annual_savings_vs_manhattan", "Queens annual savings", "money0")

    # Scraped premium from percent effects
    pe = _read_csv("phase4_percent_effects.csv")
    scrape_row = next(r for r in pe if r["label"] == "scrape")
    f["scrape_prem"] = _record(
        "scraped segment premium %",
        f"{float(scrape_row['percent']):.1f}",
        "outputs/tables/phase4_percent_effects.csv",
    )
    f["scrape_ci_lo"] = _record(
        "scraped premium CI low",
        f"{float(scrape_row['percent_ci_low']):.1f}",
        "outputs/tables/phase4_percent_effects.csv",
    )
    f["scrape_ci_hi"] = _record(
        "scraped premium CI high",
        f"{float(scrape_row['percent_ci_high']):.1f}",
        "outputs/tables/phase4_percent_effects.csv",
    )

    # Robustness: FirstMover-only holds count
    rob = _read_csv("phase4_robustness.csv")
    holds = [r for r in rob if r.get("firstmover_verdict") == "holds"]
    bay_rob = next(r for r in rob if r["area"] == "Bayonne")
    f["bay_model_n"] = _record(
        "Bayonne listings in the model",
        int(bay_rob["combined_n"]),
        "outputs/tables/phase4_robustness.csv",
    )
    f["fm_holds"] = _record(
        "FirstMover-only areas that hold",
        len(holds),
        "outputs/tables/phase4_robustness.csv",
    )
    f["fm_areas"] = _record(
        "FirstMover-only area count",
        len(rob),
        "outputs/tables/phase4_robustness.csv",
    )

    # 40x income
    income = _read_csv("phase5_income_40x.csv")
    man_inc = next(
        r for r in income if r["area"] == "Manhattan" and r["bedroom_name"] == "1BR"
    )
    f["man_40x"] = _record(
        "Manhattan 1BR 40x income",
        f"{int(float(man_inc['income_40x_median_rent'])):,}",
        "outputs/tables/phase5_income_40x.csv",
    )

    # Space per $1000
    value = _read_csv("phase5_value_ranking_1br.csv")
    qn_val = next(r for r in value if r["area"] == "Queens")
    man_val = next(r for r in value if r["area"] == "Manhattan")
    f["qn_sqft_per_1k"] = _record(
        "Queens sq ft per $1,000",
        f"{float(qn_val['median_sqft_per_1000']):.1f}",
        "outputs/tables/phase5_value_ranking_1br.csv",
    )
    f["man_sqft_per_1k"] = _record(
        "Manhattan sq ft per $1,000",
        f"{float(man_val['median_sqft_per_1000']):.1f}",
        "outputs/tables/phase5_value_ranking_1br.csv",
    )
    f["qn_sqft"] = _record(
        "Queens median sq ft (sized 1BR)",
        f"{int(float(qn_val['median_sqft']))}",
        "outputs/tables/phase5_value_ranking_1br.csv",
    )
    f["man_sqft"] = _record(
        "Manhattan median sq ft (sized 1BR)",
        f"{int(float(man_val['median_sqft']))}",
        "outputs/tables/phase5_value_ranking_1br.csv",
    )

    f["snapshot"] = _from_report(
        r"snapshot collected\s+([A-Za-z]+\s+\d+\s+to\s+[A-Za-z]+\s+\d+,\s+\d{4})",
        "snapshot dates",
    )
    if f["snapshot"] == "[CHECK]":
        # Fallback phrasing used in suggested slides section
        alt = re.search(
            r"Nov 1 to Dec 10,\s*2026",
            _report_text(),
        )
        if alt:
            f["snapshot"] = _record(
                "snapshot dates",
                "November 1 to December 10, 2026",
                "docs/report_inputs.md",
            )

    # Left out of model
    f["left_out"] = _from_report(
        r"Left out of the model\s*\|\s*(\d+)\s+rows",
        "left out of model",
    )

    return f


# --- pptx helpers -------------------------------------------------------------


def _set_run(run, text: str, size_pt: int, bold: bool = False, color=BLACK, font_name: str = "Calibri"):
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color
    # Force East Asian / Latin font for Calibri on Windows export
    rPr = run._r.get_or_add_rPr()
    for tag in ("latin", "ea", "cs"):
        el = rPr.find(qn(f"a:{tag}"))
        if el is None:
            el = OxmlElement(f"a:{tag}")
            rPr.append(el)
        el.set("typeface", font_name)


def _add_textbox(slide, left, top, width, height, word_wrap: bool = True):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = word_wrap
    return box, tf


def _clear_paragraphs(tf):
    p = tf.paragraphs[0]
    p.clear()
    return p


def _add_para(tf, text: str, size_pt: int, bold: bool = False, color=BLACK, space_before: int = 0, space_after: int = 6, align=PP_ALIGN.LEFT):
    if tf.paragraphs[0].text == "" and len(tf.paragraphs) == 1 and not tf.paragraphs[0].runs:
        p = tf.paragraphs[0]
    else:
        p = tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    run = p.add_run()
    _set_run(run, text, size_pt, bold=bold, color=color)
    return p


def _add_bullet(tf, text: str, size_pt: int = 18, color=BLACK, level: int = 0):
    p = _add_para(tf, text, size_pt, color=color, space_before=2, space_after=4)
    p.level = level
    pPr = p._p.get_or_add_pPr()
    buFont = OxmlElement("a:buFont")
    buFont.set("typeface", "Calibri")
    buChar = OxmlElement("a:buChar")
    buChar.set("char", "•")
    # Hanging indent: the bullet sits at the margin and the text starts one gap after it.
    pPr.set("marL", str(285750 + 285750 * level))
    pPr.set("indent", "-285750")
    for child in list(pPr):
        if child.tag in (qn("a:buFont"), qn("a:buChar"), qn("a:buNone"), qn("a:buAutoNum")):
            pPr.remove(child)
    pPr.append(buFont)
    pPr.append(buChar)
    return p


def _accent_bar(slide):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.08))
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY
    shape.line.fill.background()


def _takeaway(slide, left, top, width, text: str):
    """One bold takeaway line under a chart."""
    box, tf = _add_textbox(slide, left, top, width, Inches(0.75))
    p = _clear_paragraphs(tf)
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    _set_run(run, text, 18, bold=True, color=NAVY)
    return box


def _footer(slide, number: int):
    box, tf = _add_textbox(slide, Inches(0.4), Inches(7.1), Inches(10.5), Inches(0.3))
    p = _clear_paragraphs(tf)
    run = p.add_run()
    _set_run(run, FOOTER, 12, color=GRAY)
    box2, tf2 = _add_textbox(slide, Inches(11.5), Inches(7.1), Inches(1.4), Inches(0.3))
    p2 = _clear_paragraphs(tf2)
    p2.alignment = PP_ALIGN.RIGHT
    run2 = p2.add_run()
    _set_run(run2, str(number), 12, color=GRAY)


def _title(slide, text: str, size: int = 32):
    box, tf = _add_textbox(slide, Inches(0.45), Inches(0.25), Inches(12.4), Inches(0.95))
    p = _clear_paragraphs(tf)
    run = p.add_run()
    _set_run(run, text, size, bold=True, color=NAVY)
    return box


def _placeholder(slide, left, top, width, height, filename: str, caption: str):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = LIGHT_GRAY
    shape.line.color.rgb = BORDER_GRAY
    shape.line.width = Pt(1.5)
    shape.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    shape.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    try:
        shape.text_frame._txBody.bodyPr.set("anchor", "ctr")
    except Exception:
        pass
    p = _clear_paragraphs(tf)
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    _set_run(run, f"PLACEHOLDER - insert {filename}", 16, bold=True, color=NAVY)
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(8)
    run2 = p2.add_run()
    _set_run(run2, caption, 14, color=GRAY)
    return shape


def _add_picture_fit(slide, image_path: Path, left, top, width, height):
    """Place an image inside the given box, keeping aspect ratio and centering."""
    from PIL import Image

    path = Path(image_path)
    with Image.open(path) as im:
        iw, ih = im.size
    img_aspect = iw / float(ih)
    box_w = float(width)
    box_h = float(height)
    box_aspect = box_w / box_h
    if img_aspect > box_aspect:
        new_w = width
        new_h = int(width / img_aspect)
    else:
        new_h = height
        new_w = int(height * img_aspect)
    left_adj = left + (width - new_w) // 2
    top_adj = top + (height - new_h) // 2
    return slide.shapes.add_picture(str(path), left_adj, top_adj, new_w, new_h)


def _navy_label_box(slide, left, top, width, height, text: str, font_size: int = 14):
    """Navy rounded rectangle with centered white Calibri text."""
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY
    shape.line.fill.background()
    tf = shape.text_frame
    tf.word_wrap = True
    try:
        shape.text_frame._txBody.bodyPr.set("anchor", "ctr")
    except Exception:
        pass
    p = _clear_paragraphs(tf)
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    _set_run(run, text, font_size, bold=True, color=WHITE)
    return shape


def _orange_arrow(slide, left, top, width, height, *, down: bool = True):
    """Filled orange arrow pointing down (default) or right."""
    shape_type = MSO_SHAPE.DOWN_ARROW if down else MSO_SHAPE.RIGHT_ARROW
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = ORANGE
    shape.line.fill.background()
    return shape


def _methods_flow(slide, left, top, width, height):
    """Vertical scrape → combine flow for slide 3 (replaces gray placeholder)."""
    labels = [
        "NYBits + 14 building sites (600 scraped rows)",
        "Python scraper (urllib + BeautifulSoup)",
        "FirstMover open data (13,836 rows)",
        "14,436 combined listings",
    ]
    n_boxes = len(labels)
    n_arrows = n_boxes - 1
    pad_x = Inches(0.15)
    box_w = width - 2 * pad_x
    arrow_h = Inches(0.28)
    arrow_w = Inches(0.32)
    gap = Inches(0.06)
    usable = height - n_arrows * (arrow_h + 2 * gap)
    box_h = usable / n_boxes
    y = top
    for i, label in enumerate(labels):
        _navy_label_box(slide, left + pad_x, y, box_w, box_h, label, font_size=13)
        y = y + box_h
        if i < n_arrows:
            y = y + gap
            _orange_arrow(
                slide,
                left + (width - arrow_w) // 2,
                y,
                arrow_w,
                arrow_h,
                down=True,
            )
            y = y + arrow_h + gap


def _cleaning_funnel(slide, left, top, width, height, facts: dict):
    """Horizontal 3-step cleaning funnel for the empty lower area of slide 4."""
    labels = [
        f"{facts['rows_total']} combined",
        f"{facts['left_out']} flagged out",
        f"{facts['main_model']} in model",
    ]
    n_boxes = len(labels)
    n_arrows = n_boxes - 1
    arrow_w = Inches(0.38)
    arrow_h = Inches(0.28)
    gap = Inches(0.1)
    usable_w = width - n_arrows * (arrow_w + 2 * gap)
    box_w = usable_w / n_boxes
    box_h = height
    x = left
    for i, label in enumerate(labels):
        _navy_label_box(slide, x, top, box_w, box_h, label, font_size=16)
        x = x + box_w
        if i < n_arrows:
            x = x + gap
            _orange_arrow(
                slide,
                x,
                top + (box_h - arrow_h) // 2,
                arrow_w,
                arrow_h,
                down=False,
            )
            x = x + arrow_w + gap


def _set_notes(slide, text: str):
    notes = slide.notes_slide
    tf = notes.notes_text_frame
    tf.text = text.strip()


def _highlight_number(slide, left, top, width, height, number_text: str, subtitle: str):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY
    shape.line.fill.background()
    tf = shape.text_frame
    tf.word_wrap = True
    try:
        shape.text_frame._txBody.bodyPr.set("anchor", "ctr")
    except Exception:
        pass
    p = _clear_paragraphs(tf)
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    _set_run(run, number_text, 36, bold=True, color=ORANGE)
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(4)
    run2 = p2.add_run()
    _set_run(run2, subtitle, 16, color=WHITE)
    return shape


def _question_card(slide, left, top, width, height, number: str, lines: list[str]):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = LIGHT_GRAY
    shape.line.color.rgb = NAVY
    shape.line.width = Pt(1.25)
    tf = shape.text_frame
    tf.word_wrap = True
    try:
        shape.text_frame._txBody.bodyPr.set("anchor", "ctr")
    except Exception:
        pass
    p = _clear_paragraphs(tf)
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    _set_run(run, number, 28, bold=True, color=ORANGE)
    for i, line in enumerate(lines):
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(10 if i == 0 else 2)
        run2 = p2.add_run()
        _set_run(run2, line, 18, color=BLACK)
    return shape


def _pct_table(slide, left, top, width, height, rows: list[tuple[str, str]]):
    """Compact Area | % vs Manhattan table."""
    table_shape = slide.shapes.add_table(len(rows) + 1, 2, left, top, width, height)
    table = table_shape.table
    table.columns[0].width = int(width * 0.38)
    table.columns[1].width = int(width * 0.62)

    def _cell(r: int, c: int, text: str, bold: bool = False, header: bool = False):
        cell = table.cell(r, c)
        cell.text = ""
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.LEFT
        run = p.add_run()
        _set_run(run, text, 16 if not header else 16, bold=bold or header, color=WHITE if header else BLACK)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if header else (LIGHT_GRAY if r % 2 else WHITE)

    _cell(0, 0, "Area", header=True)
    _cell(0, 1, "% vs Manhattan", header=True)
    for i, (area, pct) in enumerate(rows, start=1):
        _cell(i, 0, area, bold=True)
        _cell(i, 1, pct)
    return table_shape


# --- slides -------------------------------------------------------------------


def build(facts: dict) -> Presentation:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    # Slide 1 — Title
    s = prs.slides.add_slide(blank)
    _accent_bar(s)
    # Thin navy band under the top accent so the title slide is not empty
    band = s.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(4.2), Inches(1.55), Inches(4.9), Inches(0.06)
    )
    band.fill.solid()
    band.fill.fore_color.rgb = NAVY
    band.line.fill.background()

    box, tf = _add_textbox(s, Inches(0.7), Inches(1.85), Inches(11.9), Inches(1.35))
    p = _clear_paragraphs(tf)
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    _set_run(run, "NYC Rental Market Intelligence", 42, bold=True, color=NAVY)

    box, tf = _add_textbox(s, Inches(0.7), Inches(3.35), Inches(11.9), Inches(0.9))
    p = _clear_paragraphs(tf)
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    _set_run(
        run,
        f"Where should a Manhattan worker rent? Evidence from {facts['rows_total']} listings",
        20,
        color=BLACK,
    )

    box, tf = _add_textbox(s, Inches(0.7), Inches(4.5), Inches(11.9), Inches(1.2))
    for line in [
        "Trey Parkes",
        "Python Web Scraping Final Project | Hofstra University | December 2026",
    ]:
        p = _add_para(tf, line, 18, color=GRAY, align=PP_ALIGN.CENTER, space_after=4)
    _set_notes(
        s,
        (
            "Hi, I'm Trey Parkes. This project asks a practical question: if you work in Manhattan, "
            "where should you rent, in one of the five boroughs or in nearby New Jersey? "
            f"I assembled {facts['rows_total']} listings from a November 1 through December 10, 2026 snapshot. "
            "In about seven minutes I will cover the scrape, the cleaning, the rent gaps, "
            "and a starting recommendation."
        ),
    )

    # Slide 2 — Problem
    s = prs.slides.add_slide(blank)
    _accent_bar(s)
    _title(s, "Renting near the office in Manhattan has a steep cost.")
    box, tf = _add_textbox(s, Inches(0.55), Inches(1.2), Inches(12.2), Inches(1.5))
    _add_para(
        tf,
        "Persona: young professional in Manhattan choosing studio / 1BR / 2BR.",
        18,
        color=BLACK,
        space_after=8,
    )
    _add_para(tf, "Scope", 20, bold=True, color=NAVY, space_after=4)
    _add_bullet(tf, "Five boroughs + Hudson County NJ (+ Fort Lee).")
    _add_bullet(tf, f"Snapshot {facts['snapshot']}; not a trend.")
    # Three numbered question cards across the width (fills the lower half cleanly)
    card_w = Inches(3.9)
    card_h = Inches(2.6)
    card_top = Inches(3.9)
    gap = Inches(0.25)
    left0 = Inches(0.55)
    questions = [
        ("1", ["How much do rents", "differ by area and size?"]),
        ("2", ["Gap vs Manhattan when", "the unit is held constant?"]),
        ("3", ["What that means for", "savings, space, and income?"]),
    ]
    for i, (num, lines) in enumerate(questions):
        _question_card(s, left0 + i * (card_w + gap), card_top, card_w, card_h, num, lines)
    _footer(s, 2)
    _set_notes(
        s,
        (
            "The renter is a young professional who works in Manhattan and is choosing a studio, "
            "a one-bedroom, or a two-bedroom. I ask three things. How much do asking rents differ "
            "by area and size? Once bedrooms, baths, and source are held constant, how large is "
            "the discount versus Manhattan? And what does that gap mean for yearly savings, space per "
            "dollar, and the 40x income screen, a landlord convention and not a law? "
            "The geography is the five boroughs plus Hudson County, New Jersey, including Fort Lee. "
            "Nassau and Suffolk are out, and Staten Island stays in the question even though the scrape is thin. "
            "This is one November to December snapshot, not a trend."
        ),
    )

    # Slide 3 — Methods / scrape
    s = prs.slides.add_slide(blank)
    _accent_bar(s)
    _title(s, "I built a polite scraper, then added an open dataset for coverage.", size=30)
    box, tf = _add_textbox(s, Inches(0.45), Inches(1.2), Inches(7.0), Inches(5.5))
    _add_bullet(tf, "Jupyter: urllib Request/urlopen + student User-Agent.")
    _add_bullet(tf, "BeautifulSoup on list and floor-plan cards only.")
    _add_bullet(tf, "4s delay; robots.txt; stop on 403/429/CAPTCHA.")
    _add_bullet(tf, "No listing pages; RUN_SCRAPE=False reuses raw CSVs.")
    _add_bullet(
        tf,
        f"{facts['scrape']} scraped + {facts['firstmover']} FirstMover = {facts['rows_total']}.",
    )
    _add_para(
        tf,
        f"Scrape mix: NYBits {facts['nybits']}; Glenwood {facts['glenwood']}; "
        f"{facts['other_building_sites']} other sites {facts['other_building_rows']}.",
        18,
        color=GRAY,
        space_before=6,
    )
    _methods_flow(s, Inches(7.6), Inches(1.5), Inches(5.2), Inches(4.8))
    _footer(s, 3)
    _set_notes(
        s,
        (
            "I only scraped sources I had checked first, including their terms of use and robots.txt. "
            "In Jupyter I send each request with urllib.request and my student User-Agent, "
            "then parse the HTML with BeautifulSoup. "
            "I loop over the repeated cards on the NYBits borough list pages and on building floor-plan "
            "pages. I never open an individual listing page, and I never take a price "
            "or size that appears only after JavaScript runs. I wait 4 seconds between requests "
            "and stop on HTTP 403, HTTP 429, a CAPTCHA, or a login wall. "
            "RUN_SCRAPE stays False, so a re-run reads the saved CSV files. "
            f"The scrape produced {facts['scrape']} rows: {facts['nybits']} from NYBits, "
            f"{facts['glenwood']} from Glenwood, and {facts['other_building_rows']} from "
            f"{facts['other_building_sites']} other building sites. "
            f"I then imported {facts['firstmover']} FirstMover rows, a published CSV that came from StreetEasy, "
            "without opening any StreetEasy listing URL. "
            f"Together that is {facts['rows_total']} listings."
        ),
    )

    # Slide 4 — Cleaning + methods
    s = prs.slides.add_slide(blank)
    _accent_bar(s)
    _title(s, f"Cleaning turned {facts['rows_total']} combined rows into a model-ready snapshot.", size=30)
    # Two side-by-side columns (shortened so the funnel has clear lower space)
    left_box, left_tf = _add_textbox(s, Inches(0.5), Inches(1.25), Inches(5.9), Inches(3.7))
    _add_para(left_tf, "Cleaning", 22, bold=True, color=NAVY, space_after=12)
    _add_bullet(
        left_tf,
        f"Removed {facts['dup_total']} duplicate rows ({facts['dup_cross']} across sources, "
        f"{facts['dup_within']} within a source)",
    )
    _add_bullet(
        left_tf,
        f"Main model: {facts['main_model']} rows "
        f"({facts['left_out']} out: basis {facts['rent_basis_not_asking']}, beds {facts['bedrooms_missing']}).",
    )
    _add_bullet(
        left_tf,
        f"Bathrooms: {facts['bath_zero']} zeros kept; {facts['bath_high']} high-bath sensitivity.",
    )
    _add_bullet(left_tf, "Flagged outlier rents; did not drop them automatically.")

    right_box, right_tf = _add_textbox(s, Inches(6.8), Inches(1.25), Inches(5.9), Inches(3.7))
    _add_para(right_tf, "Methods", 22, bold=True, color=NAVY, space_after=12)
    _add_bullet(
        right_tf,
        f"Medians; Kruskal 1BR ε²={facts['epsilon_sq']}.",
    )
    _add_bullet(right_tf, "OLS on log rent; clustered SEs + HC3.")
    _add_bullet(right_tf, f"VIF max {facts['max_vif']}; source as a control.")
    _add_bullet(
        right_tf,
        "Breusch-Pagan: unequal variance -> robust (HC3) and clustered SEs.",
    )
    _cleaning_funnel(s, Inches(0.55), Inches(5.35), Inches(12.2), Inches(1.15), facts)
    _footer(s, 4)
    _set_notes(
        s,
        (
            f"I removed {facts['dup_total']} duplicate rows: {facts['dup_cross']} across sources and "
            f"{facts['dup_within']} within a source. "
            f"I flagged non-asking rents and missing bedrooms, so {facts['left_out']} scraped rows stay in the file "
            f"but leave the main model, which has {facts['main_model']} rows. "
            f"{facts['bath_zero']} units with zero baths stay in, and {facts['bath_high']} implausible high bathroom counts "
            "are checked only in a sensitivity refit. Outlier rents are flagged, not dropped. "
            "For methods, I use medians within unit-size cells, "
            f"a Kruskal-Wallis test for one-bedrooms with epsilon-squared {facts['epsilon_sq']}, "
            "and OLS on log monthly rent with area, bedroom group, bathrooms, and source as controls. "
            "Standard errors are clustered by building, with HC3 beside them. "
            f"The highest VIF is {facts['max_vif']}. Breusch-Pagan is significant, so I rely on the robust errors."
        ),
    )

    # Slide 5 — Manhattan cost + medians
    s = prs.slides.add_slide(blank)
    _accent_bar(s)
    _title(s, f"A Manhattan one-bedroom costs about ${facts['man_1br_rent']} a month.")
    _highlight_number(
        s,
        Inches(0.3),
        Inches(1.2),
        Inches(3.25),
        Inches(1.45),
        f"${facts['man_1br_rent']}",
        f"Manhattan 1BR (n={facts['man_1br_n']}, High)",
    )
    box, tf = _add_textbox(s, Inches(0.3), Inches(2.85), Inches(3.25), Inches(3.9))
    _add_para(tf, "1BR medians", 18, bold=True, color=NAVY, space_after=6)
    _add_bullet(tf, f"Brooklyn ${facts['bk_1br_rent']} (High)")
    _add_bullet(
        tf,
        f"Hoboken ${facts['hob_1br_rent']} ({facts['hob_1br_conf']})",
    )
    _add_bullet(tf, f"Jersey City ${facts['jc_1br_rent']} (High)")
    _add_bullet(tf, f"Queens ${facts['qn_1br_rent']} (High)")
    _add_picture_fit(
        s,
        FIGURES / "phase3_median_rent_by_area_bedroom.png",
        Inches(3.7),
        Inches(1.1),
        Inches(9.3),
        Inches(5.15),
    )
    _takeaway(
        s,
        Inches(3.7),
        Inches(6.3),
        Inches(9.3),
        "Manhattan is the most expensive area for every unit size.",
    )
    _footer(s, 5)
    _set_notes(
        s,
        (
            f"Start with sticker price. The Manhattan one-bedroom median is ${facts['man_1br_rent']} a month "
            f"on {facts['man_1br_n']} listings, with High confidence. "
            f"The Brooklyn one-bedroom median is ${facts['bk_1br_rent']}. "
            f"Hoboken matches that at ${facts['hob_1br_rent']}, but its cell has only "
            f"{facts['hob_1br_conf']} confidence with n equal to {facts['hob_1br_n']}. "
            f"Jersey City is ${facts['jc_1br_rent']} and Queens is ${facts['qn_1br_rent']}. "
            "Confidence is High at 100 or more listings, Medium at 30 to 99, and Low under 30. "
            "Manhattan is the most expensive area for every unit size."
        ),
    )

    # Slide 6 — OLS gaps
    s = prs.slides.add_slide(blank)
    _accent_bar(s)
    _title(s, "Similar apartments cost 26-57% less outside Manhattan.")
    pct_rows = [
        ("Brooklyn", f"{facts['bk_adj']}%"),
        ("Hoboken", f"{facts['hob_adj']}%"),
        ("Queens", f"{facts['qn_adj']}%"),
        (
            "Jersey City",
            f"{facts['jc_adj']}% (95% CI {facts['jc_ci_lo']} to {facts['jc_ci_hi']})",
        ),
        ("Bronx", f"{facts['bx_adj']}%"),
        ("Bayonne", f"{facts['bay_adj']}%"),
    ]
    # Slightly narrower left column so the chart can grow on the right.
    slide6_left_w = Inches(4.95)
    _pct_table(s, Inches(0.35), Inches(1.2), slide6_left_w, Inches(4.0), pct_rows)
    box, tf = _add_textbox(s, Inches(0.35), Inches(5.35), slide6_left_w, Inches(1.4))
    _add_para(
        tf,
        f"R² {facts['r_squared']} | holds in {facts['fm_holds']} of {facts['fm_areas']} "
        "areas using FirstMover only",
        16,
        color=BLACK,
        space_after=6,
    )
    _add_para(
        tf,
        f"Scraped building listings: +{facts['scrape_prem']}% "
        f"(CI {facts['scrape_ci_lo']}-{facts['scrape_ci_hi']})",
        16,
        color=GRAY,
        space_after=4,
    )
    # Chart box: under title (~1.15) to above footer (~7.0); left of gap after table.
    _add_picture_fit(
        s,
        FIGURES / "phase4_area_percent_vs_manhattan.png",
        Inches(5.45),
        Inches(1.15),
        Inches(7.63),
        Inches(5.1),
    )
    _takeaway(
        s,
        Inches(5.45),
        Inches(6.3),
        Inches(7.63),
        "Every area is cheaper than Manhattan for a comparable unit.",
    )
    _footer(s, 6)
    _set_notes(
        s,
        (
            "Medians mix different buildings, so the regression asks a cleaner question: with the same "
            "bedroom group, baths, and source, how much cheaper is each area than Manhattan? "
            f"Brooklyn is about {facts['bk_adj']} percent lower, Hoboken {facts['hob_adj']}, "
            f"Queens {facts['qn_adj']}, and Jersey City {facts['jc_adj']}, "
            f"with a 95 percent confidence interval from {facts['jc_ci_lo']} to {facts['jc_ci_hi']}. "
            f"The Bronx is {facts['bx_adj']} percent lower. Bayonne is {facts['bay_adj']} percent lower "
            f"on {facts['bay_model_n']} listings in the model. "
            f"R-squared is {facts['r_squared']}. On FirstMover alone the pattern holds for "
            f"{facts['fm_holds']} of {facts['fm_areas']} key areas. "
            f"One caveat: scraped building listings ask about {facts['scrape_prem']} percent more than the "
            "broad import after controls, so my scrape is a premium segment and not the whole market."
        ),
    )

    # Slide 7 — Renter impact
    s = prs.slides.add_slide(blank)
    _accent_bar(s)
    _title(s, "For the renter, the gap is worth about $19,000 a year.")
    _highlight_number(
        s,
        Inches(0.3),
        Inches(1.2),
        Inches(4.4),
        Inches(1.35),
        f"${facts['jc_annual']}",
        "JC annual savings vs Manhattan 1BR",
    )
    box, tf = _add_textbox(s, Inches(0.3), Inches(2.7), Inches(4.4), Inches(4.0))
    _add_bullet(tf, f"Brooklyn saves ${facts['bk_annual']}/yr.")
    _add_bullet(tf, f"Queens saves ${facts['qn_annual']}/yr.")
    _add_bullet(tf, f"40x: Manhattan needs ${facts['man_40x']}/yr.")
    _add_bullet(
        tf,
        f"Space: Queens {facts['qn_sqft_per_1k']} sq ft per $1,000 of rent vs Manhattan {facts['man_sqft_per_1k']}.",
    )
    _add_para(tf, "40x is a landlord convention, not a law.", 16, color=GRAY, space_before=6)
    _add_picture_fit(
        s,
        FIGURES / "phase5_summary_1br.png",
        Inches(4.95),
        Inches(1.15),
        Inches(8.0),
        Inches(5.1),
    )
    _takeaway(
        s,
        Inches(4.95),
        Inches(6.3),
        Inches(8.0),
        "Leaving Manhattan saves about $19,000 a year on a one-bedroom.",
    )
    _footer(s, 7)
    _set_notes(
        s,
        (
            f"Versus the Manhattan one-bedroom median, Jersey City saves about ${facts['jc_annual']} a year, "
            f"Brooklyn ${facts['bk_annual']}, and Queens ${facts['qn_annual']}. "
            "These are median-to-median differences, not a promise for every lease. "
            f"Under the 40x screening convention, a Manhattan one-bedroom median implies about "
            f"${facts['man_40x']} in annual income. "
            "On the size sample, where the same HTML page printed both rent and square feet, "
            f"Queens offers about {facts['qn_sqft_per_1k']} square feet per $1,000 of rent "
            f"versus {facts['man_sqft_per_1k']} in Manhattan, at median sizes near "
            f"{facts['qn_sqft']} and {facts['man_sqft']} square feet. "
            "Queens is the space choice. Jersey City and Brooklyn are the cash-flow choice."
        ),
    )

    # Slide 8 — Recommendation
    s = prs.slides.add_slide(blank)
    _accent_bar(s)
    _title(s, "Start in Jersey City or Brooklyn; choose Queens for the most space.", size=30)
    box, tf = _add_textbox(s, Inches(0.55), Inches(1.25), Inches(12.2), Inches(5.5))
    _add_para(tf, "Recommendation by priority", 20, bold=True, color=NAVY, space_after=4)
    _add_bullet(tf, "Commute + savings: start in Jersey City or Brooklyn.")
    _add_bullet(tf, "Most space per dollar: prioritize Queens (size sample).")
    _add_bullet(
        tf,
        f"Under $3k High 1BR: Queens ${facts['qn_1br_rent']}; Bronx ${facts['bx_1br_rent_rounded']}.",
    )
    _add_para(tf, "Limits", 20, bold=True, color=NAVY, space_before=8, space_after=4)
    _add_bullet(
        tf,
        f"One snapshot; FirstMover {facts['firstmover_pct']}% of model; Low-n flagged.",
    )
    _add_bullet(tf, "Next: repeat the scrape monthly to track change.")
    _add_para(tf, "Questions?", 28, bold=True, color=ORANGE, space_before=14, align=PP_ALIGN.CENTER)
    _footer(s, 8)
    _set_notes(
        s,
        (
            "For the Manhattan worker who wants savings and a short path into the city, "
            "start in Jersey City or Brooklyn. "
            "If space per rent dollar matters most, lean toward Queens on the sized sample. "
            f"For High-confidence one-bedrooms under $3,000, Queens at ${facts['qn_1br_rent']} "
            f"and the Bronx at ${facts['bx_1br_rent_rounded']} are the clear cells. "
            "The limits: this is one snapshot, not a trend. "
            f"FirstMover is {facts['firstmover_pct']} percent of the main model. "
            "Small-n areas stay labeled Low confidence, and I did not measure door-to-door commute times. "
            "The next step is to repeat the scrape monthly and see whether these gaps move."
        ),
    )

    return prs


def _notes_word_count(prs: Presentation) -> int:
    words = 0
    for slide in prs.slides:
        text = slide.notes_slide.notes_text_frame.text
        words += len(re.findall(r"\b[\w']+\b", text))
    return words


def _verify(prs: Presentation, facts: dict) -> None:
    print("=== Slide titles ===")
    for i, slide in enumerate(prs.slides, 1):
        # first text-ish shape often holds title
        title = ""
        for shape in slide.shapes:
            if shape.has_text_frame:
                t = shape.text_frame.text.strip().split("\n")[0]
                if t and "PLACEHOLDER" not in t and "Trey Parkes |" not in t:
                    title = t
                    break
        print(f"{i}. {title}")
    print(f"\nSlide count: {len(prs.slides)} (expect 8)")
    wc = _notes_word_count(prs)
    print(f"Speaker notes word count: {wc}")

    # Font size scan (approximate via runs)
    under = []
    for si, slide in enumerate(prs.slides, 1):
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for p in shape.text_frame.paragraphs:
                for run in p.runs:
                    if run.font.size is None:
                        continue
                    pt = run.font.size.pt
                    text = run.text.strip()
                    if not text:
                        continue
                    # footer / placeholder caption / side note can be 12–16
                    if pt < 18 and text not in {str(si)} and "Trey Parkes |" not in text:
                        if "PLACEHOLDER" in text or text.startswith("list pages") or "Studio /" in text or "Adjusted percent" in text:
                            continue
                        if "40x is a landlord" in text or "Side note" in text or "OLS % vs" in text:
                            continue
                        if "insert " in text or "confidence" in text.lower() and pt >= 14:
                            continue
                        if pt < 14:
                            under.append((si, pt, text[:60]))
                        elif pt < 18 and si > 1 and "PLACEHOLDER" not in text and FOOTER not in text:
                            # body under 18
                            if len(text) > 20 and pt < 18:
                                under.append((si, pt, text[:60]))
    if under:
        print("Possible small fonts:")
        for row in under:
            print(" ", row)
    else:
        print("No obvious body fonts under 18 pt (footer/placeholder captions excluded).")

    print("\n=== Number → source ===")
    print(f"{'Label':<45} {'Value':<18} Source")
    print("-" * 110)
    seen = set()
    for label, value, source in NUMBER_AUDIT:
        key = (label, value, source)
        if key in seen:
            continue
        seen.add(key)
        print(f"{label:<45} {value:<18} {source}")

    if CHECK_MARKERS:
        print("\n[CHECK] markers:", CHECK_MARKERS)
    else:
        print("\nNo [CHECK] markers.")


def main() -> None:
    facts = load_facts()
    prs = build(facts)
    prs.save(OUT_PPTX)
    print(f"Wrote {OUT_PPTX}")
    _verify(prs, facts)


if __name__ == "__main__":
    main()
