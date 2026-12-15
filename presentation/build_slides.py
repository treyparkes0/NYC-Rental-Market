"""
Build Presentation_Parkes.pptx (16:9, 8 slides) about the analysis.

Every number comes from outputs/tables/*.csv or docs/report_inputs.md.
Charts on slides 4-7 are the notebook figures in outputs/figures/, inserted as they are (not redrawn).

Run:   .venv\\Scripts\\python.exe presentation\\build_slides.py
Export (PDF + one PNG per slide + overflow check, needs PowerPoint on Windows):
       .venv\\Scripts\\python.exe presentation\\build_slides.py --export
"""

from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402
from pptx.oxml.xmlchemy import OxmlElement  # noqa: E402
from pptx.util import Emu, Inches, Pt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TABLES = ROOT / "outputs" / "tables"
REPORT_INPUTS = ROOT / "docs" / "report_inputs.md"
FIGURES = ROOT / "outputs" / "figures"
OUT_PPTX = HERE / "Presentation_Parkes.pptx"
OUT_PDF = HERE / "Presentation_Parkes.pdf"
PREVIEW = Path(tempfile.gettempdir()) / "parkes_deck_preview"

# --- palette (navy / orange) --------------------------------------------------
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
ORANGE = RGBColor(0xE0, 0x7A, 0x1F)
GRAY = RGBColor(0x55, 0x55, 0x55)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x22, 0x22, 0x22)
PALE = RGBColor(0xEE, 0xF2, 0xF7)

# --- layout grid (inches) -----------------------------------------------------
SLIDE_W, SLIDE_H = Inches(13.333), Inches(7.5)
MARGIN = 0.6
CONTENT_W = 13.333 - 2 * MARGIN  # 12.133
TITLE_TOP, TITLE_H, TITLE_PT = 0.3, 0.85, 32
CONTENT_TOP = 1.3
FOOTER_TOP = 7.02
FOOTER = "Trey Parkes | NYC Rental Market Intelligence"
MIN_PT = 14

NUMBER_AUDIT: list[tuple[str, str, str]] = []


def _record(label: str, value, source: str) -> str:
    NUMBER_AUDIT.append((label, str(value), source))
    return str(value)


# --- facts --------------------------------------------------------------------


def _read_csv(name: str) -> list[dict[str, str]]:
    with (TABLES / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _metric_map(name: str) -> dict[str, str]:
    return {r["metric"]: r["value"] for r in _read_csv(name)}


def _report() -> str:
    return REPORT_INPUTS.read_text(encoding="utf-8")


def _from_report(pattern: str, label: str) -> str:
    m = re.search(pattern, _report(), re.S)
    if not m:
        raise SystemExit(f"Report pattern not found for {label}: {pattern}")
    return _record(label, m.group(1), "docs/report_inputs.md")


def money(x: float) -> str:
    """$4,845 for whole dollars, $2,572.50 when the table has cents."""
    x = float(x)
    return f"${x:,.0f}" if abs(x - round(x)) < 1e-9 else f"${x:,.2f}"


def load_facts() -> dict:
    f: dict = {}
    sample = _metric_map("phase3_sample_counts.csv")
    src = "outputs/tables/phase3_sample_counts.csv"
    f["rows_total"] = _record("combined rows", f"{int(float(sample['rows_total'])):,}", src)
    f["firstmover"] = _record("FirstMover rows", f"{int(float(sample['full_file_import'])):,}", src)
    f["scrape"] = _record("scraped rows", f"{int(float(sample['full_file_scrape'])):,}", src)
    f["analysis_scrape"] = _record("scraped rows in the model", f"{int(float(sample['analysis_scrape'])):,}", src)
    f["main_model"] = _record("main-model rows", f"{int(float(sample['in_main_model_yes'])):,}", src)
    f["left_out"] = _record("flagged / left out", f"{int(float(sample['in_main_model_no'])):,}", src)
    share = 100.0 * float(sample["analysis_import"]) / float(sample["in_main_model_yes"])
    f["firstmover_pct"] = _record("FirstMover share of model", f"{share:.1f}", src + " (13,836 / 14,356)")

    f["nybits"] = _from_report(r"\|\s*NYBits\s*\|\s*(\d+)\s+rows", "NYBits rows")
    by_source = {
        r["source_name"]: int(r["rows"])
        for r in _read_csv("phase25_missing_by_source.csv")
        if r["column"] == "listing_id"
    }
    sites = {k: v for k, v in by_source.items() if k not in {"NYBits"} and "FirstMover" not in k}
    f["building_sites"] = _record("building sites scraped", len(sites), "outputs/tables/phase25_missing_by_source.csv")
    f["building_rows"] = _record("building-site rows", sum(sites.values()), "outputs/tables/phase25_missing_by_source.csv")
    if int(f["nybits"]) + sum(sites.values()) != int(f["scrape"].replace(",", "")):
        raise SystemExit("NYBits + building rows do not add up to the scraped total")

    f["dup_total"] = _record(
        "duplicate rows removed", f"{len(_read_csv('cross_source_duplicates_removed.csv')):,}",
        "outputs/tables/cross_source_duplicates_removed.csv",
    )
    f["basis_out"] = _from_report(r"Reason `rent_basis_not_asking`\s*\|\s*(\d+)", "rent_basis_not_asking")
    f["beds_out"] = _from_report(r"Reason `bedrooms_missing`\s*\|\s*(\d+)", "bedrooms_missing")
    p4 = _metric_map("phase4_sample_counts.csv")
    f["bath_zero"] = _record("zero-bath rows kept", int(float(p4["bathrooms_zero"])), "outputs/tables/phase4_sample_counts.csv")
    f["bath_high"] = _record("implausible bath rows", int(float(p4["bathrooms_5_or_more"])), "outputs/tables/phase4_sample_counts.csv")
    f["max_vif"] = _record(
        "highest VIF", f"{max(float(r['vif']) for r in _read_csv('phase4_vif.csv')):.2f}", "outputs/tables/phase4_vif.csv"
    )
    f["r2"] = _from_report(r"agrees at p < 0\.05\.\s*R-squared\s+(0\.\d+)", "OLS R-squared")
    f["size_n"] = _from_report(r"log square feet\.\s*([\d,]+) rows", "size-sample rows")
    f["pool_si"] = _from_report(r"Staten Island \((\d+)\) and Fort Lee", "Staten Island n")
    f["pool_fl"] = _from_report(r"Staten Island \(\d+\) and Fort Lee \((\d+)\)", "Fort Lee n")
    m = re.search(r"collected\s+([A-Za-z]+)\s+(\d+)\s+to\s+([A-Za-z]+)\s+(\d+),\s+(\d{4})", _report())
    if not m:
        raise SystemExit("snapshot dates not found in report_inputs.md")
    f["snapshot"] = _record(
        "snapshot", f"Nov {m.group(2)}\u2013Dec {m.group(4)}, {m.group(5)}", "docs/report_inputs.md"
    )

    # 1BR rows from the decision table
    one_br = {r["area"]: r for r in _read_csv("decision_table.csv") if r["bedroom_name"] == "1BR"}
    f["one_br"] = one_br
    for key, area in [("man", "Manhattan"), ("bk", "Brooklyn"), ("jc", "Jersey City"), ("qn", "Queens"), ("bx", "Bronx")]:
        r = one_br[area]
        f[f"{key}_rent"] = _record(f"{area} 1BR median", money(r["median_rent"]), "outputs/tables/decision_table.csv")
        f[f"{key}_n"] = _record(f"{area} 1BR n", f"{int(r['n']):,}", "outputs/tables/decision_table.csv")
        f[f"{key}_save"] = _record(
            f"{area} annual savings", money(r["annual_savings_vs_manhattan"]), "outputs/tables/decision_table.csv"
        )
        f[f"{key}_adj"] = _record(f"{area} adjusted %", f"{abs(float(r['adjusted_percent'])):.1f}", "outputs/tables/decision_table.csv")
    f["jc_ci_lo"] = _record("JC CI low", f"{abs(float(one_br['Jersey City']['adjusted_percent_ci_low'])):.1f}", "outputs/tables/decision_table.csv")
    f["jc_ci_hi"] = _record("JC CI high", f"{abs(float(one_br['Jersey City']['adjusted_percent_ci_high'])):.1f}", "outputs/tables/decision_table.csv")
    f["hob_rent"] = money(one_br["Hoboken"]["median_rent"])

    income = next(
        r for r in _read_csv("phase5_income_40x.csv") if r["area"] == "Manhattan" and r["bedroom_name"] == "1BR"
    )
    f["man_40x"] = _record("Manhattan 40x income", money(income["income_40x_median_rent"]), "outputs/tables/phase5_income_40x.csv")

    value = {r["area"]: r for r in _read_csv("phase5_value_ranking_1br.csv")}
    f["value"] = value
    for key, area in [("qn", "Queens"), ("man", "Manhattan"), ("jc", "Jersey City"), ("bk", "Brooklyn")]:
        f[f"{key}_sqft1k"] = _record(
            f"{area} sq ft per $1,000", f"{float(value[area]['median_sqft_per_1000']):.1f}", "outputs/tables/phase5_value_ranking_1br.csv"
        )
        f[f"{key}_sqft"] = _record(
            f"{area} median sq ft", f"{int(float(value[area]['median_sqft']))}", "outputs/tables/phase5_value_ranking_1br.csv"
        )
        f[f"{key}_sqft_n"] = _record(f"{area} sized n", value[area]["n"], "outputs/tables/phase5_value_ranking_1br.csv")

    # Percent effects (area rows) and robustness
    pe = [r for r in _read_csv("phase4_percent_effects.csv") if r["term_group"] == "area"]
    f["area_effects"] = pe
    named = [abs(float(r["percent"])) for r in pe]
    f["gap_lo"] = _record("smallest area gap (rounded)", f"{round(min(named))}", "outputs/tables/phase4_percent_effects.csv")
    f["gap_hi"] = _record("largest area gap (rounded)", f"{round(max(named))}", "outputs/tables/phase4_percent_effects.csv")
    rob = _read_csv("phase4_robustness.csv")
    f["robust"] = rob
    f["fm_holds"] = _record("FirstMover-only holds", sum(r["firstmover_verdict"] == "holds" for r in rob), "outputs/tables/phase4_robustness.csv")
    f["fm_areas"] = _record("key areas", len(rob), "outputs/tables/phase4_robustness.csv")
    rob_by_area = {r["area"]: r for r in rob}
    for key, area in [("bk", "Brooklyn"), ("qn", "Queens"), ("jc", "Jersey City")]:
        f[f"{key}_scrape_pct"] = _record(
            f"{area} scraped-only gap", f"{abs(float(rob_by_area[area]['scrape_percent'])):.1f}",
            "outputs/tables/phase4_robustness.csv",
        )
    f["jc_scrape_n"] = _record("Jersey City scraped rows", int(rob_by_area["Jersey City"]["scrape_n"]), "outputs/tables/phase4_robustness.csv")
    return f


# --- pptx helpers -------------------------------------------------------------


def _set_run(run, text: str, size_pt: float, bold: bool = False, color=BLACK, font_name: str = "Calibri"):
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("latin", "ea", "cs"):
        el = rPr.find(qn(f"a:{tag}"))
        if el is None:
            el = OxmlElement(f"a:{tag}")
            rPr.append(el)
        el.set("typeface", font_name)


def _frame(tf, inset: float = 0.0, anchor=MSO_ANCHOR.TOP) -> None:
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = Inches(inset)
    tf.margin_top = tf.margin_bottom = Inches(inset)
    tf.vertical_anchor = anchor


def _para(tf, text: str, size: float, bold=False, color=BLACK, align=PP_ALIGN.LEFT, before=0, after=0):
    p = tf.paragraphs[0] if (len(tf.paragraphs) == 1 and not tf.paragraphs[0].runs) else tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(before)
    p.space_after = Pt(after)
    _set_run(p.add_run(), text, size, bold=bold, color=color)
    return p


def _text(slide, x, y, w, h, text, size, bold=False, color=BLACK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    _frame(box.text_frame, 0.0, anchor)
    _para(box.text_frame, text, size, bold, color, align)
    return box


def _card(slide, x, y, w, h, lines, fill=NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, align=PP_ALIGN.CENTER, inset=0.15, inset_y=None):
    """lines = [(text, size, bold, color, space_before_pt), ...] inside one filled shape."""
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.08
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    s.shadow.inherit = False
    _frame(s.text_frame, inset, MSO_ANCHOR.MIDDLE)
    if inset_y is not None:
        s.text_frame.margin_top = s.text_frame.margin_bottom = Inches(inset_y)
    for text, size, bold, color, before in lines:
        _para(s.text_frame, text, size, bold, color, align, before=before)
    return s


def _arrow(slide, x, y, w, h):
    s = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = ORANGE
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def _accent_bar(slide) -> None:
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, Inches(0.08))
    s.fill.solid()
    s.fill.fore_color.rgb = NAVY
    s.line.fill.background()
    s.shadow.inherit = False


def _title(slide, text: str) -> None:
    _text(slide, MARGIN, TITLE_TOP, CONTENT_W, TITLE_H, text, TITLE_PT, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)


def _footer(slide, number: int) -> None:
    _text(slide, MARGIN, FOOTER_TOP, 9.0, 0.32, FOOTER, MIN_PT, color=GRAY)
    _text(slide, 13.333 - MARGIN - 1.0, FOOTER_TOP, 1.0, 0.32, str(number), MIN_PT, color=GRAY, align=PP_ALIGN.RIGHT)


def _takeaway(slide, y: float, text: str, h: float = 0.5) -> None:
    _text(slide, MARGIN, y, CONTENT_W, h, text, 20, bold=True, color=NAVY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def _picture(slide, name: str, x, y, w, h, align: str = "center") -> tuple[float, float, float, float]:
    """Insert outputs/figures/<name> as large as fits the box without distortion.

    Returns the (x, y, w, h) the picture actually occupies, in inches.
    """
    path = FIGURES / name
    if not path.exists():
        raise SystemExit(f"Notebook figure not found: {path}")
    with Image.open(path) as im:
        px_w, px_h = im.size
    scale = min(w / px_w, h / px_h)
    pw, ph = px_w * scale, px_h * scale
    px = x if align == "left" else x + (w - pw) / 2
    py = y + (h - ph) / 2
    slide.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(pw), Inches(ph))
    return px, py, pw, ph


def _notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = re.sub(r"\s+", " ", text).strip()


def _new_slide(prs, number: int | None, title: str | None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _accent_bar(s)
    if title:
        _title(s, title)
    if number:
        _footer(s, number)
    return s


# --- slides -------------------------------------------------------------------


def build(f: dict) -> Presentation:
    prs = Presentation()
    prs.slide_width, prs.slide_height = SLIDE_W, SLIDE_H

    # 1. Title ---------------------------------------------------------------
    s = _new_slide(prs, None, None)
    band = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4.2), Inches(1.55), Inches(4.9), Inches(0.06))
    band.fill.solid()
    band.fill.fore_color.rgb = NAVY
    band.line.fill.background()
    band.shadow.inherit = False
    _text(s, 0.7, 1.85, 11.93, 1.2, "NYC Rental Market Intelligence", 42, True, NAVY, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    _text(s, 0.7, 3.35, 11.93, 0.9,
          f"Where should a Manhattan worker rent? Evidence from {f['rows_total']} listings",
          20, False, BLACK, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    box = s.shapes.add_textbox(Inches(0.7), Inches(4.5), Inches(11.93), Inches(1.2))
    _frame(box.text_frame)
    _para(box.text_frame, "Trey Parkes", 18, color=GRAY, align=PP_ALIGN.CENTER, after=4)
    _para(box.text_frame, "Python Web Scraping Final Project | Hofstra University | December 2026", 18,
          color=GRAY, align=PP_ALIGN.CENTER)
    _notes(s, f"""
        Hi, I'm Trey Parkes. If you work in Manhattan, where should you rent: one of the five boroughs, or nearby
        New Jersey? I answer that with {f['rows_total']} listings from one snapshot, {f['snapshot']}.
        I'll start with the problem, show where the data came from, walk through four results: price,
        the gap after controls, yearly savings, and space per dollar, and end with a recommendation.
        About seven minutes.""")

    # 2. The problem ---------------------------------------------------------
    s = _new_slide(prs, 2, "The problem: Manhattan rent is out of reach")
    _text(s, MARGIN, 1.3, CONTENT_W, 0.7,
          "If you work in Manhattan, where should you rent: the other boroughs or Jersey City?", 24, True, ORANGE,
          PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    gap, cw = 0.3, (CONTENT_W - 0.6) / 3
    top, ch = 2.35, 3.55
    cards = [
        (f["man_rent"], 54, "Manhattan 1BR median rent", [("per month", 16), (f"n={f['man_n']} listings", 16)]),
        (f["man_40x"], 54, "yearly income needed at 40x rent", [("40x is a landlord convention, not law", 16)]),
        ("4 questions", 44, "price, similar-apartment gap, yearly savings, space per dollar", []),
    ]
    for i, (big, size, label, subs) in enumerate(cards):
        lines = [(big, size, True, ORANGE, 0), (label, 20, True, WHITE, 10)]
        lines += [(txt, sz, False, WHITE, 6) for txt, sz in subs]
        _card(s, MARGIN + i * (cw + gap), top, cw, ch, lines)
    _text(s, MARGIN, 6.15, CONTENT_W, 0.6,
          f"Median asking rents, one snapshot ({f['snapshot']}), {f['main_model']} listings in the model.",
          18, color=GRAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _notes(s, f"""
        Here is the problem. If you work in Manhattan, where should you rent: the other boroughs or Jersey City?
        A Manhattan one-bedroom has a median asking rent of {f['man_rent']} a month, on {f['man_n']} listings.
        Landlords commonly ask for an income of 40 times the monthly rent, which is {f['man_40x']} a year for that
        median. That is a landlord convention, not a law, but it shows why the price is a barrier. I ask four
        questions of the data: what each area costs, how big the gap is for similar apartments, how much a year
        you would save, and how much space each dollar buys. The answer comes at the end.""")

    # 3. Data ----------------------------------------------------------------
    s = _new_slide(prs, 3, "Scraped data first, checked against a public benchmark")
    ytop, hh = 1.45, 4.1
    colA, colB, colC, arr = 4.2, 2.9, 2.9, 0.5
    gapx = (CONTENT_W - colA - colB - colC - 2 * arr) / 4
    xA = MARGIN
    stack_h = (hh - 0.2) / 2
    _card(s, xA, ytop, colA, stack_h, [
        ("Primary source", 14, False, WHITE, 0),
        (f"{f['scrape']} scraped listings", 26, True, ORANGE, 2),
        (f"NYBits + {f['building_sites']} building sites", 18, False, WHITE, 4),
        ("Python, urllib + BeautifulSoup", 16, False, WHITE, 2)])
    _card(s, xA, ytop + stack_h + 0.2, colA, stack_h, [
        ("Benchmark and coverage", 14, False, WHITE, 0),
        (f"{f['firstmover']} FirstMover rows", 26, True, ORANGE, 2),
        ("public CSV, not a scrape", 18, False, WHITE, 4),
        ("checks the scrape at scale", 16, False, WHITE, 2)])
    xArrow1 = xA + colA + gapx
    _arrow(s, xArrow1, ytop + hh / 2 - 0.25, arr, 0.5)
    xB = xArrow1 + arr + gapx
    _card(s, xB, ytop, colB, hh, [
        (f["rows_total"], 44, True, ORANGE, 0), ("combined listings", 20, True, WHITE, 4),
        (f"{f['dup_total']} duplicates removed", 18, False, WHITE, 18),
        ("Final model combines both", 16, False, WHITE, 18)])
    xArrow2 = xB + colB + gapx
    _arrow(s, xArrow2, ytop + hh / 2 - 0.25, arr, 0.5)
    xC = xArrow2 + arr + gapx
    _card(s, xC, ytop, colC, hh, [
        (f["main_model"], 44, True, WHITE, 0), ("listings in the model", 20, True, WHITE, 4),
        (f"{f['left_out']} flagged and left out", 18, False, WHITE, 18)], fill=ORANGE)
    _text(s, MARGIN, 5.75, CONTENT_W, 0.5,
          f"Limits: my scrape is only {f['scrape']} listings ({f['analysis_scrape']} in the model), "
          "so the final model combines both sources.",
          18, True, NAVY, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    _text(s, MARGIN, 6.3, CONTENT_W, 0.5, f"One snapshot of asking rents, {f['snapshot']}.",
          20, True, NAVY, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    _notes(s, f"""
        My scraped data is the primary source. I scraped {f['scrape']} listings: {f['nybits']} from the NYBits borough
        list pages and {f['building_rows']} from {f['building_sites']} building websites. In Jupyter, every request
        uses urllib.request with a student User-Agent and a four-second pause, and BeautifulSoup loops over the
        listing cards. I checked each site's terms and robots.txt, never opened an individual listing page, and stop
        on a 403, 429, CAPTCHA, or login wall. FirstMover is the benchmark: {f['firstmover']} rows from a public CSV,
        not a scrape, which checks my scrape at scale. I combine the two because the scrape alone is thin in some
        areas. After removing {f['dup_total']} duplicates that is {f['rows_total']} listings. {f['left_out']} scraped
        rows were flagged, so the model uses {f['main_model']}. The main limit is size: my scrape is only
        {f['scrape']} listings, {f['analysis_scrape']} in the model, so I use FirstMover as a benchmark and to fill
        coverage. Standard errors are clustered by building.""")

    # 4. Manhattan price -----------------------------------------------------
    s = _new_slide(prs, 4, f"A Manhattan 1BR costs {f['man_rent']} a month")
    _picture(s, "phase3_median_rent_by_area_bedroom.png", MARGIN, 1.3, CONTENT_W, 4.7)
    _takeaway(s, 6.1, f"Manhattan is the most expensive area: Brooklyn is {f['bk_rent']}, Queens {f['qn_rent']}.")
    _notes(s, f"""
        Start with the sticker price. The Manhattan one-bedroom median is {f['man_rent']} a month on {f['man_n']}
        listings, the highest of any area. Brooklyn is {f['bk_rent']}, Jersey City {f['jc_rent']}, and Queens
        {f['qn_rent']}. The chart is the notebook figure: for each area, the bars are the studio, one-bedroom, and
        two-bedroom medians, and the faded hatched bars have fewer than 30 listings, so treat those as descriptive
        only. A median mixes different buildings and sizes, so next I ask the fairer question.""")

    # 5. Adjusted gap --------------------------------------------------------
    s = _new_slide(prs, 5, f"Similar apartments cost {f['gap_lo']}\u2013{f['gap_hi']}% less outside Manhattan")
    _picture(s, "phase4_area_percent_vs_manhattan.png", MARGIN, 1.25, CONTENT_W, 4.65)
    _takeaway(s, 5.95, f"Adjusted gap versus Manhattan: Brooklyn {f['bk_adj']}%, Queens {f['qn_adj']}%, Jersey City {f['jc_adj']}% lower.")
    _text(s, MARGIN, 6.45, CONTENT_W, 0.55,
          f"Scraped rows alone: Brooklyn {f['bk_scrape_pct']}%, Queens {f['qn_scrape_pct']}%, Jersey City "
          f"{f['jc_scrape_pct']}% lower. FirstMover alone: same direction in {f['fm_holds']} of {f['fm_areas']} areas.",
          14, color=GRAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP)
    _notes(s, f"""
        Here is the fairer comparison. A regression on log rent holds bedroom group, bathrooms, and source constant,
        with errors clustered by building. Similar apartments cost {f['gap_lo']} to {f['gap_hi']} percent less outside
        Manhattan. Brooklyn is {f['bk_adj']} percent lower, Queens {f['qn_adj']}, and Jersey City {f['jc_adj']}, with
        an interval from {f['jc_ci_hi']} to {f['jc_ci_lo']}. R-squared is {f['r2']}. If I drop the scraped rows and
        use FirstMover only, the gap holds in {f['fm_holds']} of {f['fm_areas']} key areas. The gray row pools
        Staten Island and Fort Lee, because each has under 30 listings. My scraped rows alone show every area
        I could estimate cheaper than Manhattan; Jersey City is thin at {f['jc_scrape_n']} scraped rows, so the combined model gives
        the precise figures.""")

    # 6. Yearly savings ------------------------------------------------------
    high = [float(r["annual_savings_vs_manhattan"]) for r in f["one_br"].values()
            if r["confidence"] == "High" and r["area"] != "Manhattan"]
    hi_lo, hi_hi = money(min(high)), money(max(high))
    # title rounds the High-confidence range: low to the nearest $500, high to the nearest $1,000
    title_lo, title_hi = money(round(min(high) / 500) * 500), money(round(max(high) / 1000) * 1000)
    s = _new_slide(prs, 6, f"Leaving Manhattan saves {title_lo}\u2013{title_hi} a year")
    chart_h = 4.75
    px, py, pw, ph = _picture(s, "phase5_summary_1br.png", MARGIN, 1.3, CONTENT_W - 4.4, chart_h, align="left")
    cx = px + pw + 0.3
    cwid = 13.333 - MARGIN - cx
    g = 0.1
    card_h = (ph - 3 * g) / 4
    y = py
    for key, label in [("jc", "Jersey City"), ("bk", "Brooklyn"), ("qn", "Queens"), ("bx", "the Bronx")]:
        _card(s, cx, y, cwid, card_h, [(f[f"{key}_save"], 28, True, ORANGE, 0), (f"saved per year in {label}", 16, False, WHITE, 0)], inset=0.1)
        y += card_h + g
    _takeaway(s, 6.2, f"High-confidence areas save {hi_lo} to {hi_hi} a year versus a Manhattan 1BR.", h=0.5)
    _notes(s, f"""
        This is the notebook's one-bedroom summary. Each bar is an area's median one-bedroom rent, colored by
        confidence. Manhattan is the top bar at {f['man_rent']}. Against that median, Jersey City saves
        {f['jc_save']} a year, Brooklyn {f['bk_save']}, Queens {f['qn_save']}, and the Bronx {f['bx_save']}.
        Across the High-confidence areas the savings run from {hi_lo} to {hi_hi}, so leaving Manhattan saves
        roughly {title_lo} to {title_hi} a year. These are median-to-median differences, not a promise for any one
        lease.""")

    # 7. Space per dollar ----------------------------------------------------
    s = _new_slide(prs, 7, "Manhattan costs the most per square foot")
    px, py, pw, ph = _picture(s, "phase3_rent_per_sqft_by_area.png", MARGIN, 1.25, 8.4, 4.45, align="left")
    cx = px + pw + 0.3
    _card(s, cx, py, 13.333 - MARGIN - cx, ph, [
        (f"{f['qn_sqft1k']} vs {f['man_sqft1k']}", 30, True, ORANGE, 0),
        ("Queens vs Manhattan: sq ft per $1,000 of rent", 20, True, WHITE, 6),
        ("sized 1BR listings", 16, False, WHITE, 6)], inset=0.2)
    _takeaway(s, 5.75, "Manhattan has the highest median rent per square foot at every bedroom size.")
    _text(s, MARGIN, 6.35, CONTENT_W, 0.5,
          f"Size sample only: listings whose own page printed rent and square feet. Queens n={f['qn_sqft_n']}, Manhattan n={f['man_sqft_n']} (1BR); hatched bars have n under 30.",
          14, color=GRAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _notes(s, f"""
        This chart uses only the size sample, listings whose own page printed both rent and square feet. Each group of
        bars is studio, one-bedroom, and two-bedroom for one area. Manhattan is tallest at every bedroom size, so it
        costs the most per square foot. Faded hatched bars have fewer than 30 listings, so I do not lean on them. The
        callout turns it into space: Queens gives {f['qn_sqft1k']} square feet per thousand dollars of rent against
        {f['man_sqft1k']} in Manhattan, on sized one-bedrooms. Median sizes are close, so the Queens advantage comes
        from lower rent, not bigger units.""")

    # 8. Recommendation and limits ------------------------------------------
    s = _new_slide(prs, 8, "Recommendation and limits")
    top, hh = 1.3, 4.55
    lw, rw, gx = 7.3, 12.133 - 7.3 - 0.3, 0.3
    col_gap = 0.15
    rec_h = (hh - 0.5 - 2 * col_gap) / 3
    _text(s, MARGIN, top, lw, 0.4, "Recommendation", 20, True, ORANGE, anchor=MSO_ANCHOR.MIDDLE)
    recs = [
        ("Start here", f"Jersey City or Brooklyn: High-confidence, $3,000\u2013$4,000 1BR band, save {f['jc_save']} and {f['bk_save']}/yr."),
        ("Budget or space", f"Queens: {f['qn_rent']} 1BR, saves {f['qn_save']}/yr, {f['qn_sqft1k']} vs {f['man_sqft1k']} sq ft per $1,000."),
        ("Tight budget", f"Under $3,000: Queens ({f['qn_rent']}) or the Bronx ({f['bx_rent']})."),
    ]
    for i, (head, body) in enumerate(recs):
        _card(s, MARGIN, top + 0.5 + i * (rec_h + col_gap), lw, rec_h,
              [(head, 18, True, ORANGE, 0), (body, 18, False, WHITE, 2)], align=PP_ALIGN.LEFT, inset=0.25, inset_y=0.08)
    xr = MARGIN + lw + gx
    _text(s, xr, top, rw, 0.4, "Limits", 20, True, ORANGE, anchor=MSO_ANCHOR.MIDDLE)
    lim_h = (hh - 0.5 - col_gap) / 2
    limits = [
        ("One snapshot", f"{f['snapshot']}. Asking rents, no trend."),
        ("No commute data", "Check door-to-door travel time."),
    ]
    for i, (head, body) in enumerate(limits):
        _card(s, xr, top + 0.5 + i * (lim_h + col_gap), rw, lim_h,
              [(head, 18, True, NAVY, 0), (body, 18, False, BLACK, 2)], fill=PALE, align=PP_ALIGN.LEFT, inset=0.25, inset_y=0.08)
    _card(s, MARGIN, 6.05, CONTENT_W, 0.7, [("Questions?", 32, True, WHITE, 0)], fill=ORANGE, inset_y=0.03)
    _notes(s, f"""
        So what should a Manhattan worker do? Here is the answer to the question from the start. Start with Jersey City or Brooklyn: High-confidence markets in the
        $3,000 to $4,000 one-bedroom band, saving {f['jc_save']} and {f['bk_save']} a year at the median. For budget
        or space, choose Queens: {f['qn_rent']} for a one-bedroom, {f['qn_save']} a year saved, and
        {f['qn_sqft1k']} versus {f['man_sqft1k']} square feet per thousand dollars. If your ceiling is $3,000, the two
        High-confidence one-bedroom markets are Queens at {f['qn_rent']} and the Bronx at {f['bx_rent']}.
        Queens and the Bronx save more, but I start with Jersey City and Brooklyn because they are High-confidence
        mid-band markets. Two limits matter. This is one snapshot of asking rents, so it shows levels, not
        trends. And commute was not measured, so check door-to-door travel time before signing.
        Thank you. Questions?""")
    return prs


# --- checks -------------------------------------------------------------------


def _notes_words(prs) -> list[int]:
    return [len(re.findall(r"\b[\w']+\b", s.notes_slide.notes_text_frame.text)) for s in prs.slides]


def _verify(prs: Presentation) -> None:
    print(f"Slides: {len(prs.slides)} (max 8)")
    if len(prs.slides) != 8:
        raise SystemExit("Deck must have exactly 8 slides")

    def slide_text(n: int) -> str:
        return " ".join(sh.text_frame.text for sh in prs.slides[n - 1].shapes if sh.has_text_frame)

    facts = load_facts()
    s2, s3, s5, s6, s7, s8 = (slide_text(n) for n in (2, 3, 5, 6, 7, 8))
    problems = []
    if "Scraped data first, checked against a public benchmark" not in s3:
        problems.append("slide 3 title")
    for need in ("Primary source", f"{facts['scrape']} scraped listings", f"NYBits + {facts['building_sites']} building sites",
                 "Python, urllib + BeautifulSoup", "Benchmark and coverage", f"{facts['firstmover']} FirstMover rows",
                 "public CSV, not a scrape", "checks the scrape at scale", f"{facts['rows_total']}",
                 f"{facts['dup_total']} duplicates removed", "Final model combines both", f"{facts['main_model']}",
                 f"{facts['left_out']} flagged and left out",
                 f"Limits: my scrape is only {facts['scrape']} listings ({facts['analysis_scrape']} in the model), "
                 "so the final model combines both sources.",
                 f"One snapshot of asking rents, {facts['snapshot']}."):
        if need not in s3:
            problems.append(f"slide 3 missing {need!r}")
    if "Snapshot:" in s3:
        problems.append("slide 3 still has the old snapshot line")
    notes3 = " ".join(prs.slides[2].notes_slide.notes_text_frame.text.split())
    if (f"The main limit is size: my scrape is only {facts['scrape']} listings, {facts['analysis_scrape']} in the model, "
            "so I use FirstMover as a benchmark and to fill coverage.") not in notes3:
        problems.append("slide 3 notes")
    if "The data behind the analysis" in s3 or "imported rows" in s3:
        problems.append("slide 3 still has the old framing")
    s5_line = (f"Scraped rows alone: Brooklyn {facts['bk_scrape_pct']}%, Queens {facts['qn_scrape_pct']}%, Jersey City "
               f"{facts['jc_scrape_pct']}% lower. FirstMover alone: same direction in {facts['fm_holds']} of {facts['fm_areas']} areas.")
    if s5_line not in s5:
        problems.append("slide 5 scraped-vs-FirstMover line")
    if facts["fm_holds"] != str(len(facts["robust"])) or "OLS on log rent" in s5:
        problems.append("slide 5 second line should be replaced")
    if "scraped rows alone show every area I could estimate cheaper than Manhattan" not in " ".join(
            prs.slides[4].notes_slide.notes_text_frame.text.split()):
        problems.append("slide 5 notes")
    if "The problem: Manhattan rent is out of reach" not in s2:
        problems.append("slide 2 title")
    for need in (facts["man_rent"], facts["man_40x"], "4 questions", "Jersey City?"):
        if need not in s2:
            problems.append(f"slide 2 missing {need!r}")
    for banned in (facts["jc_save"], f"{facts['qn_sqft1k']} vs {facts['man_sqft1k']}", "Start with"):
        if banned in s2:
            problems.append(f"slide 2 should not show the answer: {banned!r}")
    if "Leaving Manhattan saves $18,500\u2013$27,000 a year" not in s6:
        problems.append("slide 6 title")
    if facts["bx_save"] != "$27,270" or facts["bx_save"] not in s6:
        problems.append("slide 6 Bronx savings card")
    if facts["man_40x"] in s6 or "40x" in s6:
        problems.append("slide 6 still mentions the 40x income")
    if "Manhattan costs the most per square foot" not in s7 or "Manhattan costs the most per square foot." in s7:
        problems.append("slide 7 title has a trailing period")
    for need in ("One snapshot", "No commute data", "Check door-to-door travel time.", "Questions?",
                 "Recommendation", "Start here", "Budget or space", "Tight budget"):
        if need not in s8:
            problems.append(f"slide 8 missing {need!r}")
    if "Mostly one source" in s8 or "%" in s8 or "FirstMover" in s8:
        problems.append("slide 8 still shows the deleted FirstMover-share card")
    notes8 = prs.slides[7].notes_slide.notes_text_frame.text
    if "percent of the model data" in notes8 or "small slice" in notes8:
        problems.append("slide 8 notes still have the FirstMover share sentence")
    if "40x" in " ".join(s.notes_slide.notes_text_frame.text for s in [prs.slides[5]]):
        problems.append("slide 6 notes mention 40x")
    print("Content checks:", problems or "pass")
    if problems:
        raise SystemExit("Content checks failed")
    words = _notes_words(prs)
    print(f"Notes words per slide: {words}  total {sum(words)} (~6.5 min at ~125 wpm = {sum(words) / 125:.1f} min)")
    bad = []
    for i, slide in enumerate(prs.slides, 1):
        boxes = []
        for sh in slide.shapes:
            if sh.has_text_frame:
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.text.strip() and r.font.size is not None and r.font.size.pt < MIN_PT:
                            bad.append((i, r.font.size.pt, r.text[:40]))
            if sh.shape_type is not None and sh.top > Inches(0.2):
                boxes.append(sh)
        for a in range(len(boxes)):
            for b in range(a + 1, len(boxes)):
                A, B = boxes[a], boxes[b]
                if A.left < B.left + B.width and B.left < A.left + A.width and A.top < B.top + B.height and B.top < A.top + A.height:
                    print(f"  OVERLAP slide {i}: {A.name} / {B.name}")
                if (A.left + A.width > SLIDE_W) or (A.top + A.height > SLIDE_H):
                    print(f"  OFF-SLIDE slide {i}: {A.name}")
    print("Text under 14 pt:", bad or "none")
    seen = set()
    print("\n=== Number -> source ===")
    for label, value, source in NUMBER_AUDIT:
        if (label, value) not in seen:
            seen.add((label, value))
            print(f"{label:<34} {value:<14} {source}")


EXPORT_PS = r"""
param($pptx, $pdf, $outdir)
$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open($pptx, -1, 0, 0)
$pres.SaveCopyAs($pdf, 32)
New-Item -ItemType Directory -Force -Path $outdir | Out-Null
$report = @()
$i = 0
foreach ($s in $pres.Slides) {
  $i++
  $s.Export((Join-Path $outdir ("slide{0}.png" -f $i)), "PNG", 1920, 1080)
  foreach ($sh in $s.Shapes) {
    if ($sh.HasTextFrame -and $sh.TextFrame.HasText) {
      $tf = $sh.TextFrame
      $availH = $sh.Height - $tf.MarginTop - $tf.MarginBottom
      $availW = $sh.Width - $tf.MarginLeft - $tf.MarginRight
      $report += [pscustomobject]@{slide=$i; shape=$sh.Name; textH=[math]::Round($tf.TextRange.BoundHeight,1); availH=[math]::Round($availH,1); textW=[math]::Round($tf.TextRange.BoundWidth,1); availW=[math]::Round($availW,1)}
    }
  }
}
$pres.Close()
$ppt.Quit()
$report | ConvertTo-Json -Compress
"""


def export() -> None:
    ps = Path(tempfile.gettempdir()) / "parkes_export.ps1"
    ps.write_text(EXPORT_PS, encoding="utf-8")
    PREVIEW.mkdir(parents=True, exist_ok=True)
    out = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps),
         str(OUT_PPTX), str(OUT_PDF), str(PREVIEW)],
        capture_output=True, text=True,
    )
    if out.returncode != 0:
        print(out.stdout, out.stderr)
        raise SystemExit("PowerPoint export failed")
    report = json.loads(out.stdout.strip().splitlines()[-1])
    over = [r for r in report if r["textH"] > r["availH"] + 1 or r["textW"] > r["availW"] + 1]
    print(f"Wrote {OUT_PDF}\nPNG previews: {PREVIEW}")
    print("Shapes where text is larger than its box:", over or "none")


def main() -> None:
    facts = load_facts()
    prs = build(facts)
    prs.save(OUT_PPTX)
    print(f"Wrote {OUT_PPTX}")
    _verify(prs)
    if "--export" in sys.argv:
        export()


if __name__ == "__main__":
    main()

