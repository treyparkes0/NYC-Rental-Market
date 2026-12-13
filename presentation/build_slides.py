"""
Build Presentation_Parkes.pptx (16:9, 8 slides) about the analysis.

Every number comes from outputs/tables/*.csv or docs/report_inputs.md.
Charts are drawn here from those tables at 200 dpi and saved in presentation/charts/.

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

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402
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
CHARTS = HERE / "charts"
OUT_PPTX = HERE / "Presentation_Parkes.pptx"
OUT_PDF = HERE / "Presentation_Parkes.pdf"
PREVIEW = Path(tempfile.gettempdir()) / "parkes_deck_preview"

# --- palette (navy / orange) --------------------------------------------------
NAVY_HEX, ORANGE_HEX, TINT_HEX, GRAY_HEX = "#1F3A5F", "#E07A1F", "#8FA3BF", "#555555"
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
    return f


# --- charts (200 dpi, drawn at the exact size they are placed) ----------------


def _setup_fonts() -> None:
    names = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams["font.family"] = "Calibri" if "Calibri" in names else "DejaVu Sans"
    plt.rcParams["axes.unicode_minus"] = False


def _wrap(area: str) -> str:
    if area == "West New York":
        return "West New\nYork"
    return area.replace(" ", "\n", 1)


def _clean_axes(ax, keep_y: bool = False, keep_x: bool = False) -> None:
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    if not keep_y:
        ax.spines["left"].set_visible(False)
    if not keep_x:
        ax.spines["bottom"].set_color("#999999")


def _hatch_note(ax, x, y, ha="right", va="top") -> None:
    ax.text(x, y, "Hatched bars: n under 30 (Low confidence)", transform=ax.transAxes,
            ha=ha, va=va, fontsize=12, color=GRAY_HEX)


def chart_rent_by_area(f: dict, w: float, h: float) -> Path:
    rows = sorted(f["one_br"].values(), key=lambda r: -float(r["median_rent"]))
    fig, ax = plt.subplots(figsize=(w, h))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.2)
    for i, r in enumerate(rows):
        v = float(r["median_rent"])
        low = r["confidence"] == "Low"
        color = ORANGE_HEX if r["area"] == "Manhattan" else NAVY_HEX
        ax.bar(i, v, width=0.72, color=color, hatch="///" if low else None, edgecolor="white", linewidth=0)
        ax.text(i, v + 80, money(v), ha="center", va="bottom", fontsize=13, fontweight="bold",
                color=ORANGE_HEX if r["area"] == "Manhattan" else NAVY_HEX)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels([f"{_wrap(r['area'])}\nn={int(r['n']):,}" for r in rows], fontsize=12)
    ax.set_yticks([])
    ax.set_ylim(0, max(float(r["median_rent"]) for r in rows) * 1.12)
    ax.set_xlim(-0.6, len(rows) - 0.4)
    ax.tick_params(axis="x", length=0)
    _clean_axes(ax)
    _hatch_note(ax, 0.995, 0.97)
    path = CHARTS / "slide4_1br_median_rent.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def chart_forest(f: dict, w: float, h: float) -> Path:
    n_by_area = {r["area"]: int(r["combined_n"]) for r in f["robust"]}
    pooled_n = int(f["pool_si"]) + int(f["pool_fl"])
    rows = [r for r in f["area_effects"] if not r["label"].startswith("Small sample")]
    rows.sort(key=lambda r: -float(r["percent"]))  # smallest discount on top
    pooled = next(r for r in f["area_effects"] if r["label"].startswith("Small sample"))
    fig, ax = plt.subplots(figsize=(w, h))
    fig.subplots_adjust(left=0.2, right=0.985, top=0.99, bottom=0.17)
    labels = []
    for i, r in enumerate(rows + [pooled]):
        is_pool = r is pooled
        color = "#8C8C8C" if is_pool else NAVY_HEX
        p, lo, hi = float(r["percent"]), float(r["percent_ci_low"]), float(r["percent_ci_high"])
        ax.errorbar(p, i, xerr=[[p - lo], [hi - p]], fmt="o", color=color, ecolor=color,
                    capsize=4, markersize=9, elinewidth=2.2)
        ax.text(lo - 1.0, i, f"{p:.1f}%", ha="right", va="center", fontsize=14, fontweight="bold", color=color)
        if is_pool:
            labels.append(f"Staten Island + Fort Lee  n={pooled_n}")
        else:
            labels.append(f"{r['label']}  n={n_by_area[r['label']]:,}")
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=14)
    ax.invert_yaxis()
    ax.axvline(0, color="#333333", linewidth=1)
    ax.set_xlim(min(float(r["percent_ci_low"]) for r in rows + [pooled]) - 12, 3)
    ax.set_xlabel("Percent difference versus Manhattan (95% CI)", fontsize=14)
    ax.tick_params(axis="x", labelsize=12)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.grid(axis="x", color="#E3E3E3")
    ax.set_axisbelow(True)
    _clean_axes(ax, keep_y=True)
    path = CHARTS / "slide5_adjusted_gap_forest.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def chart_savings(f: dict, w: float, h: float) -> Path:
    # Areas with fewer than 30 one-bedroom listings are omitted (footnote on the slide).
    rows = [r for a, r in f["one_br"].items() if a != "Manhattan" and int(r["n"]) >= 30]
    rows.sort(key=lambda r: -float(r["annual_savings_vs_manhattan"]))
    highlight = {r["area"] for r in rows if r["confidence"] == "High"}
    fig, ax = plt.subplots(figsize=(w, h))
    fig.subplots_adjust(left=0.27, right=0.99, top=0.99, bottom=0.04)
    top = max(float(r["annual_savings_vs_manhattan"]) for r in rows)
    for i, r in enumerate(rows):
        v = float(r["annual_savings_vs_manhattan"])
        color = NAVY_HEX if r["area"] in highlight else TINT_HEX
        ax.barh(i, v, height=0.7, color=color, hatch="///" if r["confidence"] == "Low" else None,
                edgecolor="white", linewidth=0)
        ax.text(v + top * 0.015, i, f"${v:,.0f}", va="center", ha="left", fontsize=14,
                fontweight="bold" if r["area"] in highlight else "normal", color=NAVY_HEX)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r['area']}  n={int(r['n']):,}" for r in rows], fontsize=13)
    for lab, r in zip(ax.get_yticklabels(), rows):
        if r["area"] in highlight:
            lab.set_fontweight("bold")
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.set_xlim(0, top * 1.16)
    ax.tick_params(axis="y", length=0)
    _clean_axes(ax, keep_y=True)
    ax.spines["left"].set_color("#999999")
    path = CHARTS / "slide6_annual_savings.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def chart_space(f: dict, w: float, h: float) -> Path:
    rows = sorted(f["value"].values(), key=lambda r: -float(r["median_sqft_per_1000"]))
    fig, ax = plt.subplots(figsize=(w, h))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.21)
    for i, r in enumerate(rows):
        v = float(r["median_sqft_per_1000"])
        if r["area"] == "Manhattan":
            color = ORANGE_HEX
        elif r["area"] == "Queens":
            color = NAVY_HEX
        else:
            color = TINT_HEX
        ax.bar(i, v, width=0.72, color=color, hatch="///" if r["confidence"] == "Low" else None,
               edgecolor="white", linewidth=0)
        ax.text(i, v + 6, f"{v:.1f}", ha="center", va="bottom", fontsize=14,
                fontweight="bold" if r["area"] in {"Queens", "Manhattan"} else "normal",
                color=ORANGE_HEX if r["area"] == "Manhattan" else NAVY_HEX)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels([f"{_wrap(r['area'])}\nn={int(r['n']):,}" for r in rows], fontsize=12)
    for lab, r in zip(ax.get_xticklabels(), rows):
        if r["area"] in {"Queens", "Manhattan"}:
            lab.set_fontweight("bold")
    ax.set_yticks([])
    ax.set_ylim(0, max(float(r["median_sqft_per_1000"]) for r in rows) * 1.12)
    ax.set_xlim(-0.6, len(rows) - 0.4)
    ax.tick_params(axis="x", length=0)
    _clean_axes(ax)
    _hatch_note(ax, 0.995, 0.97)
    ax.text(0.995, 0.88, "Square feet per $1,000 of monthly rent, sized 1BR listings", transform=ax.transAxes,
            ha="right", va="top", fontsize=12, color=GRAY_HEX)
    path = CHARTS / "slide7_sqft_per_1000.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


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


def _picture(slide, path: Path, x, y, w, h) -> None:
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))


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
    CHARTS.mkdir(exist_ok=True)
    _setup_fonts()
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
        I'll give the answer first, show where the data came from, and then walk through four results: price,
        the gap after controls, yearly savings, and space per dollar. About seven minutes.""")

    # 2. Answer first --------------------------------------------------------
    s = _new_slide(prs, 2, "Where should a Manhattan worker rent?")
    _text(s, MARGIN, 1.3, CONTENT_W, 0.7, "Start with Jersey City or Brooklyn. Choose Queens for budget or space.", 28, True, ORANGE,
          PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    gap, cw = 0.3, (CONTENT_W - 0.6) / 3
    top, ch = 2.35, 3.55
    cards = [
        (f["man_rent"], 54, "Manhattan 1BR median rent per month", f"n={f['man_n']} listings"),
        (f["jc_save"], 54, "saved per year in Jersey City", "versus the Manhattan 1BR median"),
        (f"{f['qn_sqft1k']} vs {f['man_sqft1k']}", 38, "sq ft per $1,000 of rent", "Queens vs Manhattan, sized 1BRs"),
    ]
    for i, (big, size, label, sub) in enumerate(cards):
        _card(s, MARGIN + i * (cw + gap), top, cw, ch, [
            (big, size, True, ORANGE, 0), (label, 20, True, WHITE, 10), (sub, 16, False, WHITE, 6)])
    _text(s, MARGIN, 6.15, CONTENT_W, 0.6,
          f"Median asking rents, one snapshot ({f['snapshot']}), {f['main_model']} listings in the model.",
          18, color=GRAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _notes(s, f"""
        Here is the answer first. Start with Jersey City or Brooklyn. Choose Queens for budget or space.
        Three numbers carry it. A Manhattan one-bedroom has a median asking rent of {f['man_rent']} a month, on
        {f['man_n']} listings. Moving to Jersey City saves {f['jc_save']} a year at the median. And on the listings
        where the page printed both rent and square feet, Queens gives {f['qn_sqft1k']} square feet per thousand
        dollars of rent, against {f['man_sqft1k']} in Manhattan. The rest of the talk supports these three cards.""")

    # 3. Data ----------------------------------------------------------------
    s = _new_slide(prs, 3, "The data behind the analysis")
    ytop, hh = 1.45, 4.1
    colA, colB, colC, arr = 4.2, 2.9, 2.9, 0.5
    gapx = (CONTENT_W - colA - colB - colC - 2 * arr) / 4
    xA = MARGIN
    stack_h = (hh - 0.2) / 2
    _card(s, xA, ytop, colA, stack_h, [
        (f"{f['scrape']} scraped listings", 26, True, ORANGE, 0),
        (f"NYBits + {f['building_sites']} building sites", 18, False, WHITE, 6),
        ("Python, urllib + BeautifulSoup", 16, False, WHITE, 2)])
    _card(s, xA, ytop + stack_h + 0.2, colA, stack_h, [
        (f"{f['firstmover']} imported rows", 26, True, ORANGE, 0),
        ("FirstMover open data", 18, False, WHITE, 6),
        ("a published CSV, not a scrape", 16, False, WHITE, 2)])
    xArrow1 = xA + colA + gapx
    _arrow(s, xArrow1, ytop + hh / 2 - 0.25, arr, 0.5)
    xB = xArrow1 + arr + gapx
    _card(s, xB, ytop, colB, hh, [
        (f["rows_total"], 44, True, ORANGE, 0), ("combined listings", 20, True, WHITE, 4),
        (f"{f['dup_total']} duplicates removed", 18, False, WHITE, 18)])
    xArrow2 = xB + colB + gapx
    _arrow(s, xArrow2, ytop + hh / 2 - 0.25, arr, 0.5)
    xC = xArrow2 + arr + gapx
    _card(s, xC, ytop, colC, hh, [
        (f["main_model"], 44, True, WHITE, 0), ("listings in the model", 20, True, WHITE, 4),
        (f"{f['left_out']} flagged and left out", 18, False, WHITE, 18)], fill=ORANGE)
    _text(s, MARGIN, 5.9, CONTENT_W, 0.6, f"Snapshot: {f['snapshot']}", 24, True, NAVY, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    _notes(s, f"""
        Two sources feed the analysis. First, I scraped {f['scrape']} listings: {f['nybits']} from the NYBits borough
        list pages and {f['building_rows']} from {f['building_sites']} building websites. In Jupyter, every request
        goes out through urllib.request with a student User-Agent and a four-second pause, and BeautifulSoup loops over
        the repeated listing cards. I checked each site's terms and robots.txt first, I never opened an individual
        listing page, and I never took a price that only appears after JavaScript runs. The loop stops on an HTTP 403
        or 429, a CAPTCHA, or a login wall. Second, I imported {f['firstmover']} rows from the FirstMover open
        dataset, a published CSV. I did not open any StreetEasy listing. Together that is {f['rows_total']} listings,
        after removing {f['dup_total']} duplicates. {f['left_out']} scraped rows were flagged, {f['basis_out']}
        without an asking rent and {f['beds_out']} with no bedroom count, so the model uses {f['main_model']}.
        Bathroom rule: {f['bath_zero']} zero-bath units stay in, and {f['bath_high']} implausible bathroom counts
        are dropped only in a sensitivity refit. Model checks: the highest VIF is {f['max_vif']}, so no collinearity
        problem, and Breusch-Pagan shows unequal variance, so I use standard errors clustered by building.""")

    # 4. Manhattan price -----------------------------------------------------
    s = _new_slide(prs, 4, f"A Manhattan 1BR costs {f['man_rent']} a month")
    ch_h = 4.65
    _picture(s, chart_rent_by_area(f, CONTENT_W, ch_h), MARGIN, 1.3, CONTENT_W, ch_h)
    _takeaway(s, 6.1, f"Manhattan is the most expensive area: Brooklyn is {f['bk_rent']}, Queens {f['qn_rent']}.")
    _notes(s, f"""
        Start with the sticker price. The Manhattan one-bedroom median is {f['man_rent']} a month on {f['man_n']}
        listings, the highest of any area. Brooklyn is {f['bk_rent']}, Jersey City {f['jc_rent']}, and Queens
        {f['qn_rent']}. Hatched bars have fewer than 30 listings, so treat those as descriptive only. A median mixes
        different buildings and sizes, so next I ask the fairer question.""")

    # 5. Adjusted gap --------------------------------------------------------
    s = _new_slide(prs, 5, f"Similar apartments cost {f['gap_lo']}\u2013{f['gap_hi']}% less outside Manhattan")
    ch_h = 4.4
    _picture(s, chart_forest(f, CONTENT_W, ch_h), MARGIN, 1.3, CONTENT_W, ch_h)
    _takeaway(s, 5.8, f"Adjusted gap versus Manhattan: Brooklyn {f['bk_adj']}%, Queens {f['qn_adj']}%, Jersey City {f['jc_adj']}% lower.")
    _text(s, MARGIN, 6.45, CONTENT_W, 0.4,
          f"OLS on log rent, clustered SEs; R\u00b2 {f['r2']}; holds in {f['fm_holds']} of {f['fm_areas']} areas with FirstMover only.",
          14, color=GRAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _notes(s, f"""
        Here is the fairer comparison. A regression on log rent holds bedroom group, bathrooms, and source constant,
        with errors clustered by building. Similar apartments cost {f['gap_lo']} to {f['gap_hi']} percent less outside
        Manhattan. Brooklyn is {f['bk_adj']} percent lower, Queens {f['qn_adj']}, and Jersey City {f['jc_adj']}, with
        an interval from {f['jc_ci_hi']} to {f['jc_ci_lo']}. R-squared is {f['r2']}. If I drop the scraped rows and
        use FirstMover only, the gap holds in {f['fm_holds']} of {f['fm_areas']} key areas. The gray row pools
        Staten Island and Fort Lee, because each has under 30 listings.""")

    # 6. Yearly savings ------------------------------------------------------
    s = _new_slide(prs, 6, "Yearly savings versus a Manhattan 1BR")
    chart_w, chart_h = 7.75, 4.75
    _picture(s, chart_savings(f, chart_w, chart_h), MARGIN, 1.3, chart_w, chart_h)
    cx = MARGIN + chart_w + 0.3
    cwid = 13.333 - MARGIN - cx
    small_h, big_h, g = 0.95, 1.6, 0.1
    y = 1.3
    for key, area in [("jc", "Jersey City"), ("bk", "Brooklyn"), ("qn", "Queens")]:
        _card(s, cx, y, cwid, small_h, [(f[f"{key}_save"], 28, True, ORANGE, 0), (f"saved per year in {area}", 16, False, WHITE, 0)], inset=0.1)
        y += small_h + g
    _card(s, cx, y, cwid, big_h, [
        (f["man_40x"], 28, True, ORANGE, 0),
        ("income per year needed for a Manhattan 1BR at 40x rent", 16, False, WHITE, 0),
        ("40x is a landlord convention, not law", 14, False, WHITE, 4)], inset=0.1)
    high = [float(r["annual_savings_vs_manhattan"]) for r in f["one_br"].values()
            if r["confidence"] == "High" and r["area"] != "Manhattan"]
    hi_lo, hi_hi = money(min(high)), money(max(high))
    _takeaway(s, 6.12, f"Median to median, High-confidence areas save {hi_lo} to {hi_hi} a year.", h=0.45)
    _text(s, MARGIN, 6.6, CONTENT_W, 0.33, "Areas with fewer than 30 one-bedroom listings omitted.",
          14, color=GRAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _notes(s, f"""
        Versus the Manhattan one-bedroom median, Jersey City saves {f['jc_save']} a year, Brooklyn {f['bk_save']},
        and Queens {f['qn_save']}, and the Bronx saves {money(f['one_br']['Bronx']['annual_savings_vs_manhattan'])}.
        The darker bars are the High-confidence areas. These are median-to-median differences, not a promise for any
        one lease. I left out areas with fewer than 30 one-bedroom listings. For scale, the common
        40-times-rent screen implies about {f['man_40x']} in yearly income for a Manhattan one-bedroom. That 40x rule
        is a landlord convention, not a law.""")

    # 7. Space per dollar ----------------------------------------------------
    s = _new_slide(prs, 7, "More space per dollar outside Manhattan")
    ch_h = 4.3
    _picture(s, chart_space(f, CONTENT_W, ch_h), MARGIN, 1.3, CONTENT_W, ch_h)
    _takeaway(s, 5.75, f"Queens: {f['qn_sqft1k']} sq ft per $1,000 of rent vs {f['man_sqft1k']} in Manhattan.")
    _text(s, MARGIN, 6.35, CONTENT_W, 0.5,
          f"Sized listings only (size sample {f['size_n']} rows). Queens n={f['qn_sqft_n']}, Manhattan n={f['man_sqft_n']}; hatched areas are small samples.",
          14, color=GRAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _notes(s, f"""
        Space per dollar uses only the size sample, listings whose own page printed both rent and square feet. Queens
        gives {f['qn_sqft1k']} square feet per thousand dollars of rent against {f['man_sqft1k']} in Manhattan. Median
        sizes are close, {f['qn_sqft']} versus {f['man_sqft']} square feet, so the Queens advantage comes from lower
        rent, not bigger units. Be careful with the hatched bars on the left: Staten Island, Bayonne, and the other
        small samples look strong but rest on a handful of listings. Among the well-sampled areas, Queens is highest,
        then Jersey City at {f['jc_sqft1k']} and Brooklyn at {f['bk_sqft1k']}.""")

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
        ("Mostly one source", f"FirstMover is {f['firstmover_pct']}% of the model data."),
    ]
    for i, (head, body) in enumerate(limits):
        _card(s, xr, top + 0.5 + i * (lim_h + col_gap), rw, lim_h,
              [(head, 18, True, NAVY, 0), (body, 18, False, BLACK, 2)], fill=PALE, align=PP_ALIGN.LEFT, inset=0.25, inset_y=0.08)
    _card(s, MARGIN, 6.05, CONTENT_W, 0.7, [("Questions?", 32, True, WHITE, 0)], fill=ORANGE, inset_y=0.03)
    _notes(s, f"""
        So what should a Manhattan worker do? Start with Jersey City or Brooklyn: High-confidence markets in the
        $3,000 to $4,000 one-bedroom band, saving {f['jc_save']} and {f['bk_save']} a year at the median. For budget
        or space, choose Queens: {f['qn_rent']} for a one-bedroom, {f['qn_save']} a year saved, and
        {f['qn_sqft1k']} versus {f['man_sqft1k']} square feet per thousand dollars. If your ceiling is $3,000, the two
        High-confidence one-bedroom markets are Queens at {f['qn_rent']} and the Bronx at {f['bx_rent']}.
        Queens and the Bronx save more, but I start with Jersey City and Brooklyn because they are High-confidence
        mid-band markets; commute was not measured, so check travel time before signing. Two limits
        matter. This is one snapshot of asking rents, so it shows levels, not trends. And FirstMover is {f['firstmover_pct']} percent of the model data, so the scraped buildings are a
        small slice. Thank you. Questions?""")
    return prs


# --- checks -------------------------------------------------------------------


def _notes_words(prs) -> list[int]:
    return [len(re.findall(r"\b[\w']+\b", s.notes_slide.notes_text_frame.text)) for s in prs.slides]


def _verify(prs: Presentation) -> None:
    print(f"Slides: {len(prs.slides)} (max 8)")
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

