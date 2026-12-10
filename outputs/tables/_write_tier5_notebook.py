"""Build notebooks/05_exploratory_analysis.ipynb for Tier 5 sections 5.1-5.3."""

from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "notebooks" / "05_exploratory_analysis.ipynb"


def md(text):
    return nbf.v4.new_markdown_cell(text.strip() + "\n")


def code(text):
    return nbf.v4.new_code_cell(text.strip() + "\n")


cells = []

cells.append(md("""
# 05. Exploratory analysis

Tier 5 starts with a description of the cleaned sample. The question is where a young professional who works in Manhattan finds the strongest mix of rental affordability and apartment value across the five NYC boroughs and nearby New Jersey.

This notebook covers these steps:

1. **5.1** Check the cleaned file, the coverage, and what kind of row each record is.
2. **5.2** Describe monthly rent with the median as the main number.
3. **5.3** Compare median rent and rent distributions by place and by bedroom count.
4. **Budget tiers** Show the mix of monthly-rent tiers by place.
5. **Rent per bedroom** Compare monthly rent divided by bedroom count for units with at least one bedroom.
6. **Size sample** Compare square feet and rent per square foot where both were printed for that row.

Statistical tests are a later step. A test waits until this description shows which groups have enough rows, and which rows are floor plans from a single building.

Rules for every table and chart in this notebook:

- Scraped HTML rows (`source_type = scrape`) and the FirstMover import (`source_type = import`) stay in separate columns, panels, and sentences.
- The market sample is every row with a monthly rent. The size sample is every row that also has square feet. Section 5.3 describes rent for the market sample.
- Studios stay in the overall rent, the bedroom mix, and the studio median. Rent per bedroom stays blank for studios.
- Flagged outliers and flagged duplicates stay in the file. This notebook does not delete rows.
"""))

cells.append(md("""
## 5.1 Data validation and sample coverage

### Load the cleaned table

The cleaned table was written in Tier 4. This notebook only reads it. Raw scrape files and `notebooks/02_web_scraping.ipynb` stay unchanged.
"""))

cells.append(code("""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

try:
    from IPython.display import display
except ImportError:
    def display(obj):
        if hasattr(obj, "to_string"):
            print(obj.to_string())
        else:
            print(obj)

NOTEBOOK_DIR = Path.cwd()
if (NOTEBOOK_DIR / "05_exploratory_analysis.ipynb").exists():
    ROOT = NOTEBOOK_DIR.parent
else:
    ROOT = NOTEBOOK_DIR

CLEAN = ROOT / "data" / "processed" / "listings_cleaned.csv"
QUALITY = ROOT / "outputs" / "tables" / "tier4_data_quality.csv"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(CLEAN)
print("rows", len(df))
print("columns", len(df.columns))
display(df.head(3))
"""))

cells.append(md("""
### Confirm the row counts

The check file is `outputs/tables/tier4_data_quality.csv`. It was written after the FirstMover import and the Biltmore and Arabella scrapes.

`documentation/tier4_cleaning_report.md` still says 565 rows. That sentence is from before the expansion. This notebook checks the quality table.
"""))

cells.append(code("""
quality = pd.read_csv(QUALITY)
quality_counts = dict(zip(quality["metric"], quality["value"].astype(int)))

notebook_counts = {
    "rows_total": len(df),
    "rows_with_rent": int(df["monthly_rent"].notna().sum()),
    "rows_kept": int((df["keep_row"] == "yes").sum()),
    "market_sample_rows": int(df["in_market_sample"].sum()),
    "size_sample_rows": int(df["in_size_sample"].sum()),
    "studios": int((df["bedrooms_label"] == "Studio").sum()),
    "outlier_rent_flags": int((df["outlier_rent_flag"] == "yes").sum()),
    "outlier_sqft_flags": int((df["outlier_sqft_flag"] == "yes").sum()),
    "duplicate_flags": int((df["duplicate_flag"] == "yes").sum()),
    "missing_market_group": int(df["market_group"].fillna("").eq("").sum()),
    "source_type_scrape": int((df["source_type"] == "scrape").sum()),
    "source_type_import": int((df["source_type"] == "import").sum()),
    "size_sample_scrape": int(((df["source_type"] == "scrape") & df["in_size_sample"]).sum()),
    "size_sample_import": int(((df["source_type"] == "import") & df["in_size_sample"]).sum()),
}

check_rows = []
for metric, found in notebook_counts.items():
    expected = int(quality_counts[metric])
    check_rows.append(
        {
            "metric": metric,
            "notebook": found,
            "quality_table": expected,
            "match": found == expected,
        }
    )
count_check = pd.DataFrame(check_rows)
print("all counts match", bool(count_check["match"].all()))
display(count_check)
"""))

cells.append(md("""
### Source type, sample role, and observation level

`source_type` separates the graded HTML scrape from the published CSV import.

`sample_role` separates the market sample from the size sample:

- `market` means monthly rent is present and square feet are blank.
- `market_and_size` means the same row has both monthly rent and square feet. Those rows also stay in the market sample.

`observation_level` says whether the source saved a listing, a floor plan, or one available unit. On 84 early HTML rows that field was left blank. The page kind fills a display label, `observation_kind`, for those rows. The cleaned file on disk is not rewritten.

| Page kind on the blank rows | Display label | Why |
|---|---|---|
| `search_result` (Glenwood) | listing | A search-result card |
| `floorplans` (Hoboken Point, Harbor 1500) | floor plan | A floor-plan card for a building |
| `available_units` (The Roxy) | individual unit | One available unit |
"""))

cells.append(code("""
def observation_kind(row):
    level = row["observation_level"]
    if isinstance(level, str) and level.strip():
        labels = {
            "listing": "listing",
            "floorplan": "floor plan",
            "individual_unit": "individual unit",
        }
        return labels.get(level, level)
    page = row["page_kind"]
    if page in {"floorplans", "floor_plans"}:
        return "floor plan"
    if page in {"available_units", "availability"}:
        return "individual unit"
    if page in {"borough_list", "search_result", "published_csv_import"}:
        return "listing"
    return "unspecified"


df["observation_kind"] = df.apply(observation_kind, axis=1)

print("source_type")
display(df["source_type"].value_counts())
print("sample_role")
display(df["sample_role"].value_counts())
print("observation_kind by source_type")
display(pd.crosstab(df["source_type"], df["observation_kind"], margins=True))
print("scraped rows by source and observation kind")
scrape = df[df["source_type"] == "scrape"]
display(
    pd.crosstab(
        scrape["source_name"],
        scrape["observation_kind"],
        margins=True,
    ).sort_values("All", ascending=False)
)
"""))

cells.append(md("""
### Counts by source, place, and bedroom

`market_group` is the place used in the comparisons. For New York City it is the borough. For New Jersey it is the municipality. New Jersey rows have a blank `borough` on purpose, because a New Jersey city is not an NYC borough.

Bedroom labels come from the cleaned field `bedrooms_label`. A blank bedroom stays blank. Those rows remain in the overall rent tables.
"""))

cells.append(code("""
print("rows by source_name and source_type")
by_source = (
    df.groupby(["source_type", "source_name"], dropna=False)
    .size()
    .reset_index(name="rows")
    .sort_values(["source_type", "rows"], ascending=[True, False])
)
display(by_source)

print("rows by market_group and source_type")
by_market = pd.crosstab(df["market_group"], df["source_type"], margins=True)
by_market = by_market.reindex(
    [m for m in [
        "Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island",
        "Jersey City", "Hoboken", "Weehawken", "Union City", "West New York",
        "North Bergen", "Bayonne", "Fort Lee", "All",
    ] if m in by_market.index]
)
display(by_market)

print("rows by bedroom label and source_type")
bed_order = ["Studio", "1", "2", "3", "4", "5", "6", "7"]
bed_counts = pd.crosstab(
    df["bedrooms_label"].fillna("(missing bedroom)"),
    df["source_type"],
    margins=True,
)
bed_index = [b for b in bed_order + ["(missing bedroom)", "All"] if b in bed_counts.index]
display(bed_counts.reindex(bed_index))
"""))

cells.append(md("""
### Missing values

A blank cell stays blank. Blank square feet are not filled from another listing. Blank amenities mean the amenity list was not printed, so they are unknown.

`borough` is blank for New Jersey because the municipality is stored in `market_group`. `city` is often blank for NYC rows because the borough already names the place. `zip_code` is blank when the page did not print a ZIP. NYBits list pages do not print one.
"""))

cells.append(code("""
def blank_mask(series):
    if series.dtype == object:
        text = series.fillna("").astype(str).str.strip()
        return series.isna() | text.eq("") | text.str.lower().eq("nan")
    return series.isna()


missing_fields = [
    "monthly_rent",
    "bedrooms",
    "bathrooms",
    "square_feet",
    "borough",
    "neighborhood",
    "city",
    "state",
    "zip_code",
    "market_group",
    "amenities",
]
missing_notes = {
    "monthly_rent": "Required for the market sample. Every cleaned row has a rent.",
    "bedrooms": "Glenwood rows with no bedroom text stay missing. They remain in overall rent.",
    "bathrooms": "A printed 0 stays 0. It is not recoded as missing.",
    "square_feet": "Missing square feet stay missing. The size sample is the rows that have a size.",
    "borough": "Blank on New Jersey rows. The municipality is in market_group.",
    "neighborhood": "Blank when the page did not print a neighborhood.",
    "city": "Often blank on NYC rows. The borough is the place name there.",
    "state": "NY or NJ.",
    "zip_code": "Blank when the page did not print a ZIP. NYBits list pages have none.",
    "market_group": "Place used for the comparisons. Borough or New Jersey municipality.",
    "amenities": "Blank means unknown. It does not mean the building has no amenities.",
}

missing_rows = []
for field in missing_fields:
    mask = blank_mask(df[field])
    for source, part in df.groupby("source_type"):
        part_mask = mask.loc[part.index]
        missing_n = int(part_mask.sum())
        missing_rows.append(
            {
                "field": field,
                "source_type": source,
                "rows": len(part),
                "missing": missing_n,
                "missing_pct": round(100 * missing_n / len(part), 1),
                "note": missing_notes[field],
            }
        )
missing_table = pd.DataFrame(missing_rows)
missing_table.to_csv(TABLES / "tier5_missing_values.csv", index=False)
display(missing_table)

print("bathrooms printed as 0", int((df["bathrooms"] == 0).sum()))
print("sources with a missing bedroom")
display(df.loc[df["bedrooms"].isna(), "source_name"].value_counts())
"""))

cells.append(md("""
### Duplicates, repeated buildings, and floor plans

Tier 4 flagged an exact repeat when the source, unit, address, rent, bedrooms, and square feet matched an earlier row. The second copy is marked `duplicate_flag = yes`. Both copies stay in the analysis.

A floor-plan page is a different kind of repeat. Several cards from Hamilton Cove, for example, are several plans in one Weehawken building. They are not 19 independent apartments sampled across Weehawken. The table below counts rows per scraped source so that building structure stays visible.

The Arabella floor plans include a pricing note that the site's rates may be lease installments. Those 12 Bronx rows stay in the tables. The note is printed here so the Bronx scrape median is read with that warning.
"""))

cells.append(code("""
print("duplicate flags by source_type")
display(pd.crosstab(df["source_type"], df["duplicate_flag"]))

dup_cols = [
    "listing_id",
    "source_name",
    "source_type",
    "market_group",
    "address",
    "unit_identifier",
    "monthly_rent",
    "bedrooms_label",
    "square_feet",
]
print("flagged duplicate rows (kept)")
display(df.loc[df["duplicate_flag"] == "yes", dup_cols])

print("scraped rows by building or source")
building_counts = (
    scrape.groupby(["source_name", "market_group", "observation_kind"], dropna=False)
    .size()
    .reset_index(name="rows")
    .sort_values("rows", ascending=False)
)
display(building_counts)

import_address = df["address"].fillna("").astype(str).str.strip()
import_rows = df[(df["source_type"] == "import") & import_address.ne("")].copy()
import_rows["address_key"] = import_address.loc[import_rows.index]
repeated_buildings = (
    import_rows.groupby(["market_group", "address_key"])
    .size()
    .reset_index(name="rows")
)
repeated_buildings = repeated_buildings[repeated_buildings["rows"] >= 2]
print("import addresses with 2 or more rows", len(repeated_buildings))
print("import rows that sit on one of those addresses", int(repeated_buildings["rows"].sum()))
display(repeated_buildings.sort_values("rows", ascending=False).head(15))

print("pricing notes")
display(df["pricing_note"].fillna("(none)").value_counts())
print("Arabella rows")
display(
    df.loc[
        df["source_name"] == "The Arabella",
        ["market_group", "bedrooms_label", "monthly_rent", "square_feet", "pricing_note"],
    ]
)
"""))

cells.append(md("""
### Coverage for each analysis

The next table counts the rows each comparison can use. Scraped and imported rows are counted separately. A zero would mean that comparison has no rows in that source. Small counts stay in the table.

The market-sample rent comparisons use every row with a rent. The size-sample count is listed because later square-foot work can use only those rows. Section 5.3 does not switch the rent medians over to the size sample.
"""))

cells.append(code("""
def analysis_count(frame):
    studio = frame["bedrooms_label"].eq("Studio")
    one_bed = frame["bedrooms_label"].eq("1")
    two_bed = frame["bedrooms_label"].eq("2")
    one_plus = frame["bedrooms"].notna() & (frame["bedrooms"] >= 1)
    return {
        "All cleaned rows": len(frame),
        "Market sample: monthly rent": int(frame["monthly_rent"].notna().sum()),
        "Size sample: rent and square feet": int(frame["in_size_sample"].sum()),
        "Studio rent": int(studio.sum()),
        "One-bedroom rent": int(one_bed.sum()),
        "Two-bedroom rent": int(two_bed.sum()),
        "Rent per bedroom (1 or more bedrooms)": int(
            (one_plus & frame["rent_per_bedroom"].notna()).sum()
        ),
        "Duplicate flag kept": int((frame["duplicate_flag"] == "yes").sum()),
        "Rent outlier flag kept": int((frame["outlier_rent_flag"] == "yes").sum()),
    }


coverage_rows = []
for source, part in df.groupby("source_type"):
    for analysis, n in analysis_count(part).items():
        coverage_rows.append({"analysis": analysis, "source_type": source, "rows": n})
coverage = (
    pd.DataFrame(coverage_rows)
    .pivot(index="analysis", columns="source_type", values="rows")
    .reset_index()
)
coverage_order = [
    "All cleaned rows",
    "Market sample: monthly rent",
    "Size sample: rent and square feet",
    "Studio rent",
    "One-bedroom rent",
    "Two-bedroom rent",
    "Rent per bedroom (1 or more bedrooms)",
    "Duplicate flag kept",
    "Rent outlier flag kept",
]
coverage["analysis"] = pd.Categorical(coverage["analysis"], coverage_order, ordered=True)
coverage = coverage.sort_values("analysis")
coverage.to_csv(TABLES / "tier5_coverage_by_analysis.csv", index=False)
display(coverage)

studios = df[df["bedrooms_label"].eq("Studio")]
one_plus = df[df["bedrooms"].notna() & (df["bedrooms"] >= 1)]
print("studios with rent per bedroom filled", int(studios["rent_per_bedroom"].notna().sum()))
print("rows with 1 or more bedrooms", len(one_plus))
print("those rows with rent per bedroom filled", int(one_plus["rent_per_bedroom"].notna().sum()))

MARKET_ORDER = [
    "Manhattan",
    "Brooklyn",
    "Queens",
    "Bronx",
    "Staten Island",
    "Jersey City",
    "Hoboken",
    "Weehawken",
    "Union City",
    "West New York",
    "North Bergen",
    "Bayonne",
    "Fort Lee",
]

place_rows = []
for source, part in df.groupby("source_type"):
    for market in MARKET_ORDER:
        place = part[part["market_group"] == market]
        if len(place) == 0:
            continue
        place_rows.append(
            {
                "source_type": source,
                "market_group": market,
                "market_sample": len(place),
                "studio": int(place["bedrooms_label"].eq("Studio").sum()),
                "one_bedroom": int(place["bedrooms_label"].eq("1").sum()),
                "two_bedroom": int(place["bedrooms_label"].eq("2").sum()),
                "size_sample": int(place["in_size_sample"].sum()),
                "floor_plan_rows": int(place["observation_kind"].eq("floor plan").sum()),
                "individual_unit_rows": int(place["observation_kind"].eq("individual unit").sum()),
                "listing_rows": int(place["observation_kind"].eq("listing").sum()),
            }
        )
coverage_by_market = pd.DataFrame(place_rows)
coverage_by_market.to_csv(TABLES / "tier5_coverage_by_market.csv", index=False)
print("rows available by place")
display(coverage_by_market)
"""))

cells.append(md("""
## 5.2 Descriptive statistics for monthly rent

The median is the primary affordability measure. A few very high rents pull the mean up, so the mean is supporting information. The standard deviation uses the sample formula, dividing by `n - 1`. When a group has one row, the standard deviation is blank because that formula needs at least two rows.

For each group the table reports:

- observation count
- mean
- median
- standard deviation
- minimum
- 25th percentile
- 75th percentile
- maximum
- interquartile range (75th percentile minus 25th percentile)

The same summary is calculated for source type, for place (`market_group`, which is the borough or the New Jersey municipality), for the NYC borough field, and for bedroom count. Studios stay in the bedroom tables. This section reports monthly rent. It does not divide studio rent by bedrooms.
"""))

cells.append(code("""
MONEY_COLS = ["mean", "median", "std", "min", "p25", "p75", "max", "iqr"]


def rent_summary(rents):
    values = rents.dropna()
    p25 = values.quantile(0.25)
    p75 = values.quantile(0.75)
    return pd.Series(
        {
            "n": int(values.shape[0]),
            "mean": values.mean(),
            "median": values.median(),
            "std": values.std(ddof=1),
            "min": values.min(),
            "p25": p25,
            "p75": p75,
            "max": values.max(),
            "iqr": p75 - p25,
        }
    )


def round_money(frame):
    rounded = frame.copy()
    for column in MONEY_COLS:
        if column in rounded.columns:
            rounded[column] = rounded[column].round(0)
    if "n" in rounded.columns:
        rounded["n"] = rounded["n"].astype(int)
    return rounded


by_source = (
    df.groupby("source_type", dropna=False)["monthly_rent"]
    .apply(rent_summary)
    .unstack()
    .reset_index()
)
by_source.to_csv(TABLES / "tier5_rent_summary_by_source.csv", index=False)
print("monthly rent by source_type")
display(round_money(by_source))
print(
    "In both sources the mean is above the median, which is the pattern these high rents produce."
)
"""))

cells.append(code("""
by_market = (
    df.groupby(["source_type", "market_group"], dropna=False)["monthly_rent"]
    .apply(rent_summary)
    .unstack()
    .reset_index()
)
by_market["market_group"] = pd.Categorical(
    by_market["market_group"], MARKET_ORDER, ordered=True
)
by_market = by_market.sort_values(["source_type", "market_group"])
by_market.to_csv(TABLES / "tier5_rent_summary_by_market.csv", index=False)
print("monthly rent by market group and source_type")
display(round_money(by_market))

borough_label = df["borough"].fillna("").astype(str).str.strip()
df["borough_label"] = borough_label.where(
    borough_label.ne(""),
    "New Jersey (no borough field)",
)
by_borough = (
    df.groupby(["source_type", "borough_label"], dropna=False)["monthly_rent"]
    .apply(rent_summary)
    .unstack()
    .reset_index()
)
by_borough.to_csv(TABLES / "tier5_rent_summary_by_borough.csv", index=False)
print("monthly rent by borough field and source_type")
print("New Jersey rows are the last label. Their municipalities are in the market-group table.")
display(round_money(by_borough))
"""))

cells.append(code("""
bedroom_key = df["bedrooms_label"].fillna("(missing bedroom)")
by_bedroom = (
    df.assign(bedroom_group=bedroom_key)
    .groupby(["source_type", "bedroom_group"], dropna=False)["monthly_rent"]
    .apply(rent_summary)
    .unstack()
    .reset_index()
)
bedroom_sort = bed_order + ["(missing bedroom)"]
by_bedroom["bedroom_group"] = pd.Categorical(
    by_bedroom["bedroom_group"], bedroom_sort, ordered=True
)
by_bedroom = by_bedroom.sort_values(["source_type", "bedroom_group"])
by_bedroom.to_csv(TABLES / "tier5_rent_summary_by_bedroom.csv", index=False)
print("monthly rent by bedroom count and source_type")
display(round_money(by_bedroom))
print("The 33 rows with a missing bedroom are Glenwood listings. They stay in the overall medians.")
"""))

cells.append(md("""
## 5.3 Market affordability comparisons

### Overall median monthly rent

Each bar is the median monthly rent for that place. The count on the bar is the number of rows behind the median. The scraped panel and the imported panel use the same dollar scale so the levels can be compared by eye. The rows are still not pooled into one median.

Read a small scraped count as a description of those collected rows. Staten Island's scraped rows are Silver Lake Apartments. Several New Jersey scraped places are floor plans from one or a few buildings. The import panel is a large published listing file, and it is labeled as an import.
"""))

cells.append(code("""
def median_bars(summary, title, path):
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.5))
    colors = {"scrape": "#1f4e79", "import": "#c47b2b"}
    span = float(summary["median"].max())
    for ax, source in zip(axes, ["scrape", "import"]):
        part = summary[summary["source_type"] == source].sort_values("market_group")
        medians = part["median"].astype(float)
        names = part["market_group"].astype(str)
        counts = part["n"].astype(int)
        ax.barh(names, medians, color=colors[source])
        ax.set_xlim(0, span * 1.45)
        ax.invert_yaxis()
        for y_pos, (median_rent, n_rows) in enumerate(zip(medians, counts)):
            ax.text(
                median_rent,
                y_pos,
                f"  ${median_rent:,.0f}   n={n_rows}",
                va="center",
                fontsize=8,
            )
        ax.set_xlabel("Median monthly rent ($)")
        ax.set_title(source)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.show()
    plt.close(fig)


median_bars(
    by_market,
    "Median monthly rent by place",
    FIGURES / "tier5_median_rent_by_market.png",
)
"""))

cells.append(md("""
### Median rent for studios, one-bedrooms, and two-bedrooms

Studios, one-bedrooms, and two-bedrooms each get their own median. A place with no rows of that bedroom size is left blank in the table and has no bar in the chart. The 33 Glenwood rows with no bedroom count stay out of these three columns and stay in the overall median above. In a few places the one-bedroom median is higher than the two-bedroom median. That is the median of the rows in that cell.

The grouped bars use the same three bedroom groups. The table next to the chart is the count behind each bar.
"""))

cells.append(code("""
focus_beds = ["Studio", "1", "2"]
bed_place = (
    df[df["bedrooms_label"].isin(focus_beds)]
    .groupby(["source_type", "market_group", "bedrooms_label"], dropna=False)["monthly_rent"]
    .apply(rent_summary)
    .unstack()
    .reset_index()
)
bed_place["market_group"] = pd.Categorical(
    bed_place["market_group"], MARKET_ORDER, ordered=True
)
bed_place["bedrooms_label"] = pd.Categorical(
    bed_place["bedrooms_label"], focus_beds, ordered=True
)
bed_place = bed_place.sort_values(["source_type", "market_group", "bedrooms_label"])
bed_place.to_csv(TABLES / "tier5_median_rent_by_market_bedroom.csv", index=False)

wide_n = bed_place.pivot_table(
    index=["source_type", "market_group"],
    columns="bedrooms_label",
    values="n",
    fill_value=0,
    observed=False,
)
wide_median = bed_place.pivot_table(
    index=["source_type", "market_group"],
    columns="bedrooms_label",
    values="median",
    observed=False,
)
print("row counts for studio, 1-bedroom, and 2-bedroom")
display(wide_n.astype(int))
print("median monthly rent for studio, 1-bedroom, and 2-bedroom")
display(wide_median.round(0))


def bedroom_median_chart(summary, path):
    fig, axes = plt.subplots(2, 1, figsize=(12.5, 10))
    width = 0.25
    colors = {"Studio": "#4c78a8", "1": "#f58518", "2": "#54a24b"}
    for ax, source in zip(axes, ["scrape", "import"]):
        part = summary[summary["source_type"] == source]
        markets = [m for m in MARKET_ORDER if (part["market_group"] == m).any()]
        x_pos = range(len(markets))
        for offset, bed in enumerate(focus_beds):
            heights = []
            for market in markets:
                rows = part[
                    (part["market_group"] == market) & (part["bedrooms_label"] == bed)
                ]
                heights.append(float(rows["median"].iloc[0]) if len(rows) else float("nan"))
            positions = [x + (offset - 1) * width for x in x_pos]
            ax.bar(positions, heights, width=width, label=bed, color=colors[bed])
        ax.set_xticks(list(x_pos))
        ax.set_xticklabels(markets, rotation=35, ha="right")
        ax.set_ylabel("Median monthly rent ($)")
        ax.set_title(source)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        title="Bedrooms",
        loc="upper center",
        ncol=3,
        bbox_to_anchor=(0.5, 1.01),
    )
    fig.suptitle(
        "Median monthly rent for studios, one-bedrooms, and two-bedrooms",
        y=1.08,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.show()
    plt.close(fig)


bedroom_median_chart(
    bed_place,
    FIGURES / "tier5_median_rent_by_bedroom.png",
)
"""))

cells.append(md("""
### Rent distributions

A box plot shows the 25th percentile, the median, and the 75th percentile. The whiskers extend to 1.5 times the interquartile range. Points beyond the whiskers are drawn. They are still in the median. The two scraped rents above $25,000 are in the Manhattan scrape panel, and they are why that panel's scale is tall. The median line is the comparison. The mean from section 5.2 sits higher than that line when the high rents pull it.

The bedroom distribution chart groups 3 or more bedrooms into one box so the picture stays readable. The section 5.2 table still lists 3, 4, 5, 6, and 7 bedrooms separately. Rows are not combined in the saved data.
"""))

cells.append(code("""
def box_by_market(frame, path):
    fig, axes = plt.subplots(2, 1, figsize=(12.5, 10))
    for ax, source in zip(axes, ["scrape", "import"]):
        part = frame[frame["source_type"] == source]
        markets = [m for m in MARKET_ORDER if (part["market_group"] == m).any()]
        groups = [part.loc[part["market_group"] == m, "monthly_rent"].dropna() for m in markets]
        ax.boxplot(groups, showfliers=True)
        ax.set_xticks(range(1, len(markets) + 1))
        ax.set_xticklabels(markets, rotation=35, ha="right")
        ax.set_ylabel("Monthly rent ($)")
        ax.set_title(source)
    fig.suptitle("Monthly rent distribution by place")
    fig.tight_layout()
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.show()
    plt.close(fig)


box_by_market(df, FIGURES / "tier5_rent_distribution_by_market.png")


def bedroom_chart_group(label):
    if label in {"Studio", "1", "2"}:
        return label
    if isinstance(label, str):
        return "3+"
    return "(missing bedroom)"


df["bedroom_chart"] = df["bedrooms_label"].map(bedroom_chart_group)
chart_bed_order = ["Studio", "1", "2", "3+", "(missing bedroom)"]


def box_by_bedroom(frame, path):
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.5))
    for ax, source in zip(axes, ["scrape", "import"]):
        part = frame[frame["source_type"] == source]
        labels = [b for b in chart_bed_order if (part["bedroom_chart"] == b).any()]
        groups = [part.loc[part["bedroom_chart"] == b, "monthly_rent"].dropna() for b in labels]
        ax.boxplot(groups, showfliers=True)
        ax.set_xticks(range(1, len(labels) + 1))
        ax.set_xticklabels(labels)
        ax.set_ylabel("Monthly rent ($)")
        ax.set_title(source)
    fig.suptitle("Monthly rent distribution by bedroom group")
    fig.tight_layout()
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.show()
    plt.close(fig)


box_by_bedroom(df, FIGURES / "tier5_rent_distribution_by_bedroom.png")
"""))

cells.append(md("""
### How to read the two samples together

The next cell prints the lowest medians in each source, with the row count. Use it with the coverage table. A low median with a handful of floor plans describes those buildings. The import list is a separate description of the published file. The two lists are kept apart, and this notebook does not turn them into a search recommendation.
"""))

cells.append(code("""
def lowest_medians(summary, source, k=5):
    part = summary[summary["source_type"] == source].sort_values("median")
    print(f"{source}: lowest median monthly rents")
    for row in part.head(k).itertuples(index=False):
        print(f"  {row.market_group}: ${row.median:,.0f} median, n={int(row.n)}")


lowest_medians(by_market, "scrape")
print()
lowest_medians(by_market, "import")
print()
print("Scraped Staten Island rows:")
display(
    scrape.loc[
        scrape["market_group"] == "Staten Island",
        ["source_name", "observation_kind", "bedrooms_label", "monthly_rent"],
    ]
)
print("Scraped Bronx rows by source:")
display(scrape.loc[scrape["market_group"] == "Bronx", "source_name"].value_counts())
print("Rows kept with a rent outlier flag:", int((df["outlier_rent_flag"] == "yes").sum()))
print("Rows kept with a duplicate flag:", int((df["duplicate_flag"] == "yes").sum()))
print("Cleaned file was only read. No rows were removed.")
"""))

cells.append(md("""
## Budget tiers

These tiers are the segments written in the project plan. They describe this sample. They are not an official affordability standard, and the counts are not the total inventory of a city. Studios stay in the tier counts.

| Tier | Monthly rent |
|---|---|
| Budget-conscious | Below $2,000 |
| Moderate | $2,000 to $2,749.99 |
| Mid-range | $2,750 to $3,499.99 |
| Higher-end | $3,500 to $4,499.99 |
| Premium | $4,500 and above |

The cleaned file already stores `affordability_tier`. The next cell checks that label against the rent cutpoints. Scraped rows and imported rows stay separate. A share is the percent of that place's own rows. The count table sits beside the chart so a place with more collected rows is not read as a more affordable mix.
"""))

cells.append(code("""
TIER_ORDER = [
    "Budget-conscious",
    "Moderate",
    "Mid-range",
    "Higher-end",
    "Premium",
]
TIER_COLORS = {
    "Budget-conscious": "#1a9850",
    "Moderate": "#91cf60",
    "Mid-range": "#fee08b",
    "Higher-end": "#fc8d59",
    "Premium": "#d73027",
}


def tier_from_rent(rent):
    if rent < 2000:
        return "Budget-conscious"
    if rent < 2750:
        return "Moderate"
    if rent < 3500:
        return "Mid-range"
    if rent < 4500:
        return "Higher-end"
    return "Premium"


checked_tier = df["monthly_rent"].map(tier_from_rent)
print("rows whose stored tier differs from the rent cutpoint", int((checked_tier != df["affordability_tier"]).sum()))

tier_by_source = pd.crosstab(df["source_type"], df["affordability_tier"])
tier_by_source = tier_by_source.reindex(columns=TIER_ORDER)
tier_by_source["n"] = tier_by_source.sum(axis=1)
tier_share_by_source = tier_by_source[TIER_ORDER].div(tier_by_source["n"], axis=0).mul(100).round(1)
print("tier counts by source_type")
display(tier_by_source)
print("tier share of each source (%)")
display(tier_share_by_source)

tier_counts = (
    df.groupby(["source_type", "market_group", "affordability_tier"], dropna=False)
    .size()
    .reset_index(name="n")
)
tier_counts["market_group"] = pd.Categorical(
    tier_counts["market_group"], MARKET_ORDER, ordered=True
)
tier_counts["affordability_tier"] = pd.Categorical(
    tier_counts["affordability_tier"], TIER_ORDER, ordered=True
)
tier_counts = tier_counts.sort_values(["source_type", "market_group", "affordability_tier"])
tier_counts.to_csv(TABLES / "tier5_budget_tier_by_market.csv", index=False)
tier_by_source.to_csv(TABLES / "tier5_budget_tier_by_source.csv", index=True)

place_n = tier_counts.groupby(["source_type", "market_group"], observed=True)["n"].sum()
share_rows = tier_counts.copy()
share_rows["share_pct"] = share_rows.apply(
    lambda row: round(100 * row["n"] / place_n.loc[(row["source_type"], row["market_group"])], 1),
    axis=1,
)
wide_counts = share_rows.pivot_table(
    index=["source_type", "market_group"],
    columns="affordability_tier",
    values="n",
    fill_value=0,
    observed=False,
).reindex(columns=TIER_ORDER)
wide_share = share_rows.pivot_table(
    index=["source_type", "market_group"],
    columns="affordability_tier",
    values="share_pct",
    fill_value=0,
    observed=False,
).reindex(columns=TIER_ORDER)
print("tier counts by place")
display(wide_counts.astype(int))
print("tier share within each place (%)")
display(wide_share.round(1))
"""))

cells.append(code("""
def stacked_tier_share(counts, path):
    fig, axes = plt.subplots(1, 2, figsize=(13, 7))
    for ax, source in zip(axes, ["scrape", "import"]):
        part = counts[counts["source_type"] == source]
        markets = [m for m in MARKET_ORDER if (part["market_group"] == m).any()]
        y_pos = list(range(len(markets)))
        bottoms = [0.0] * len(markets)
        for tier in TIER_ORDER:
            heights = []
            for market in markets:
                market_rows = part[part["market_group"] == market]
                total = int(market_rows["n"].sum())
                tier_rows = market_rows[market_rows["affordability_tier"] == tier]
                tier_n = int(tier_rows["n"].iloc[0]) if len(tier_rows) else 0
                heights.append(100 * tier_n / total if total else 0)
            ax.barh(y_pos, heights, left=bottoms, color=TIER_COLORS[tier], label=tier)
            bottoms = [bottom + height for bottom, height in zip(bottoms, heights)]
        ax.set_yticks(y_pos)
        ax.set_yticklabels(
            [
                f"{market}  n={int(part.loc[part['market_group'] == market, 'n'].sum())}"
                for market in markets
            ]
        )
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.set_xlabel("Share of this place's rows (%)")
        ax.set_title(source)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, title="Tier", loc="upper center", ncol=5, bbox_to_anchor=(0.5, 1.02))
    fig.suptitle("Budget-tier mix by place", y=1.08)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.show()
    plt.close(fig)


stacked_tier_share(tier_counts, FIGURES / "tier5_budget_tier_by_market.png")

print("Largest share within each tier, and the place with the most rows in that tier")
for source in ["scrape", "import"]:
    print(source)
    part = share_rows[share_rows["source_type"] == source]
    for tier in TIER_ORDER:
        tier_part = part[part["affordability_tier"] == tier]
        if len(tier_part) == 0:
            print(f"  {tier}: no rows")
            continue
        top_share = tier_part.sort_values(["share_pct", "n"], ascending=False).iloc[0]
        top_count = tier_part.sort_values(["n", "share_pct"], ascending=False).iloc[0]
        print(
            f"  {tier}: highest share {top_share['market_group']} "
            f"({top_share['share_pct']}% of its rows, n={int(top_share['n'])}); "
            f"most rows {top_count['market_group']} (n={int(top_count['n'])})"
        )
"""))

cells.append(md("""
## Rent per bedroom

Rent per bedroom is monthly rent divided by the number of bedrooms. The cleaned column `rent_per_bedroom` is already limited to units with at least one bedroom. Studios stay in the monthly-rent tables and the budget tiers. Their rent per bedroom stays blank, because a studio has no bedroom count to divide by.

For a one-bedroom, the ratio equals the monthly rent. For two bedrooms and larger, it is the rent spread across the bedrooms. The median is still the main comparison. Scraped rows and imported rows stay separate. Rows with a missing bedroom, including the 33 Glenwood listings, stay in the file and stay out of this ratio.
"""))

cells.append(code("""
one_plus = df[df["bedrooms"].notna() & (df["bedrooms"] >= 1)].copy()
expected_ratio = one_plus["monthly_rent"] / one_plus["bedrooms"]
ratio_gap = (one_plus["rent_per_bedroom"] - expected_ratio).abs()
print("units with at least one bedroom", len(one_plus))
print("studios with rent per bedroom filled", int(df.loc[df["bedrooms_label"].eq("Studio"), "rent_per_bedroom"].notna().sum()))
print("rows where the stored ratio differs from rent divided by bedrooms", int((ratio_gap > 0.01).sum()))

by_source_rpb = (
    one_plus.groupby("source_type", dropna=False)["rent_per_bedroom"]
    .apply(rent_summary)
    .unstack()
    .reset_index()
)
by_source_rpb.to_csv(TABLES / "tier5_rent_per_bedroom_by_source.csv", index=False)
print("rent per bedroom by source_type")
display(round_money(by_source_rpb))

by_market_rpb = (
    one_plus.groupby(["source_type", "market_group"], dropna=False)["rent_per_bedroom"]
    .apply(rent_summary)
    .unstack()
    .reset_index()
)
by_market_rpb["market_group"] = pd.Categorical(
    by_market_rpb["market_group"], MARKET_ORDER, ordered=True
)
by_market_rpb = by_market_rpb.sort_values(["source_type", "market_group"])
by_market_rpb.to_csv(TABLES / "tier5_rent_per_bedroom_by_market.csv", index=False)
print("rent per bedroom by place")
display(round_money(by_market_rpb))
"""))

cells.append(code("""
def bedroom_ratio_group(label):
    if label in {"1", "2"}:
        return label
    return "3+"


one_plus["bedroom_ratio_group"] = one_plus["bedrooms_label"].map(bedroom_ratio_group)
by_bed_rpb = (
    one_plus.groupby(["source_type", "bedroom_ratio_group"], dropna=False)["rent_per_bedroom"]
    .apply(rent_summary)
    .unstack()
    .reset_index()
)
by_bed_rpb["bedroom_ratio_group"] = pd.Categorical(
    by_bed_rpb["bedroom_ratio_group"], ["1", "2", "3+"], ordered=True
)
by_bed_rpb = by_bed_rpb.sort_values(["source_type", "bedroom_ratio_group"])
by_bed_rpb.to_csv(TABLES / "tier5_rent_per_bedroom_by_bedroom.csv", index=False)
print("rent per bedroom by bedroom group")
print("The 1-bedroom row matches monthly rent. The 2-bedroom and 3+ rows divide rent by the bedroom count.")
display(round_money(by_bed_rpb))


def median_ratio_bars(summary, title, path):
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.5))
    colors = {"scrape": "#1f4e79", "import": "#c47b2b"}
    span = float(summary["median"].max())
    for ax, source in zip(axes, ["scrape", "import"]):
        part = summary[summary["source_type"] == source].sort_values("market_group")
        medians = part["median"].astype(float)
        names = part["market_group"].astype(str)
        counts = part["n"].astype(int)
        ax.barh(names, medians, color=colors[source])
        ax.set_xlim(0, span * 1.45)
        ax.invert_yaxis()
        for y_pos, (median_rent, n_rows) in enumerate(zip(medians, counts)):
            ax.text(
                median_rent,
                y_pos,
                f"  ${median_rent:,.0f}   n={n_rows}",
                va="center",
                fontsize=8,
            )
        ax.set_xlabel("Median rent per bedroom ($)")
        ax.set_title(source)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.show()
    plt.close(fig)


median_ratio_bars(
    by_market_rpb,
    "Median rent per bedroom by place, units with at least one bedroom",
    FIGURES / "tier5_rent_per_bedroom_by_market.png",
)
for source in ["scrape", "import"]:
    part = by_market_rpb[by_market_rpb["source_type"] == source].sort_values("median")
    print(f"{source}: lowest median rent per bedroom")
    for row in part.head(5).itertuples(index=False):
        print(f"  {row.market_group}: ${row.median:,.0f} per bedroom, n={int(row.n)}")
    print()
"""))

cells.append(md("""
## Size sample

The rent charts above use every row with a monthly rent. This section uses the size sample only: rows whose own page printed both the rent and the square feet for that unit or floor plan. Missing square feet stay missing. Studios stay in this section when the page printed a size.

Scraped size rows are floor plans or available units from named buildings. Each bar is one building. A building is not drawn as if it were the whole borough. Imported size rows are a separate panel, summarized by place.

The Arabella floor plans stay in the square-foot chart. They stay out of the rent-per-square-foot chart. The site warns that those rates may be lease installments, so dividing that rent by square feet would not be a monthly rent per square foot.

A star on a building name means at least one of its rows has `square_feet_is_approximate = yes`. Those rows stay in the medians. Four import sizes were flagged as outliers in cleaning, including two sizes above one million square feet. They stay in the file. The median is the summary, so one impossible size does not set the place's result.
"""))

cells.append(code("""
size_df = df[df["in_size_sample"]].copy()
expected_rpsf = size_df["monthly_rent"] / size_df["square_feet"]
rpsf_gap = (size_df["rent_per_square_foot"] - expected_rpsf).abs()
print("size-sample rows", len(size_df))
print("scraped size rows", int((size_df["source_type"] == "scrape").sum()))
print("imported size rows", int((size_df["source_type"] == "import").sum()))
print("studios in the size sample", int(size_df["bedrooms_label"].eq("Studio").sum()))
print("rows where stored rent per square foot differs from rent divided by square feet", int((rpsf_gap > 0.01).sum()))
print("rows outside the size sample with rent per square foot filled", int(df.loc[~df["in_size_sample"], "rent_per_square_foot"].notna().sum()))

size_df["approx_yes"] = (
    size_df["square_feet_is_approximate"].fillna("").astype(str).str.lower().eq("yes")
)
size_df["arabella_rate_warning"] = size_df["pricing_note"].fillna("").eq(
    "site_warns_rates_may_be_lease_installments"
)


def size_summary(frame, group_cols):
    grouped = frame.groupby(group_cols, dropna=False)
    summary = grouped.agg(
        n=("listing_id", "size"),
        median_sqft=("square_feet", "median"),
        median_rent=("monthly_rent", "median"),
        median_rent_per_sqft=("rent_per_square_foot", "median"),
        approx_rows=("approx_yes", "sum"),
        arabella_rows=("arabella_rate_warning", "sum"),
    ).reset_index()
    summary["approx_rows"] = summary["approx_rows"].astype(int)
    summary["arabella_rows"] = summary["arabella_rows"].astype(int)
    return summary


scrape_buildings = size_summary(
    size_df[size_df["source_type"] == "scrape"],
    ["source_name", "market_group"],
)
scrape_buildings["source_type"] = "scrape"
scrape_buildings["label"] = scrape_buildings.apply(
    lambda row: (
        f"{row['source_name']} ({row['market_group']})"
        + ("*" if row["approx_rows"] else "")
    ),
    axis=1,
)
scrape_buildings.to_csv(TABLES / "tier5_size_by_building.csv", index=False)

import_places = size_summary(
    size_df[size_df["source_type"] == "import"],
    ["market_group"],
)
import_places["source_type"] = "import"
import_places["label"] = import_places["market_group"].astype(str)
import_places.to_csv(TABLES / "tier5_size_by_market_import.csv", index=False)

print("scraped buildings in the size sample")
display(
    scrape_buildings[
        [
            "source_name",
            "market_group",
            "n",
            "median_sqft",
            "median_rent",
            "median_rent_per_sqft",
            "approx_rows",
            "arabella_rows",
        ]
    ].sort_values("median_rent_per_sqft")
    .round({"median_sqft": 0, "median_rent": 0, "median_rent_per_sqft": 2})
)
print("imported places in the size sample")
display(
    import_places[
        ["market_group", "n", "median_sqft", "median_rent", "median_rent_per_sqft"]
    ].sort_values("median_rent_per_sqft")
    .round({"median_sqft": 0, "median_rent": 0, "median_rent_per_sqft": 2})
)
print("flagged square-foot outliers, kept")
display(
    df.loc[
        df["outlier_sqft_flag"].eq("yes"),
        ["source_type", "source_name", "market_group", "monthly_rent", "square_feet", "bedrooms_label"],
    ]
)
"""))

cells.append(code("""
def ranked_size_bars(summary, value_col, xlabel, title, path, value_format):
    fig, axes = plt.subplots(1, 2, figsize=(14, 7))
    colors = {"scrape": "#1f4e79", "import": "#c47b2b"}
    span = float(summary[value_col].max())
    for ax, source in zip(axes, ["scrape", "import"]):
        part = summary[summary["source_type"] == source].sort_values(value_col, ascending=True)
        values = part[value_col].astype(float)
        ax.barh(part["label"].astype(str), values, color=colors[source])
        ax.set_xlim(0, span * 1.55)
        for y_pos, (value, n_rows) in enumerate(zip(values, part["n"].astype(int))):
            ax.text(
                value,
                y_pos,
                "  " + value_format.format(value=value) + f"   n={n_rows}",
                va="center",
                fontsize=8,
            )
        ax.set_xlabel(xlabel)
        ax.set_title(source)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.show()
    plt.close(fig)


sqft_chart = pd.concat(
    [
        scrape_buildings[["source_type", "label", "n", "median_sqft"]],
        import_places[["source_type", "label", "n", "median_sqft"]],
    ],
    ignore_index=True,
)
ranked_size_bars(
    sqft_chart,
    "median_sqft",
    "Median square feet",
    "Median square feet in the size sample",
    FIGURES / "tier5_median_sqft.png",
    "{value:,.0f} sq ft",
)

rpsf_buildings = scrape_buildings[scrape_buildings["arabella_rows"].eq(0)]
rpsf_chart = pd.concat(
    [
        rpsf_buildings[["source_type", "label", "n", "median_rent_per_sqft"]],
        import_places[["source_type", "label", "n", "median_rent_per_sqft"]],
    ],
    ignore_index=True,
)
ranked_size_bars(
    rpsf_chart,
    "median_rent_per_sqft",
    "Median rent per square foot ($)",
    "Median rent per square foot, Arabella excluded from the scraped panel",
    FIGURES / "tier5_rent_per_sqft.png",
    "${value:,.2f}",
)

print("A star means at least one row has approximate square feet.")
print("Arabella scraped rows, kept out of the rent-per-square-foot chart:")
display(
    size_df.loc[
        size_df["arabella_rate_warning"],
        ["source_name", "market_group", "bedrooms_label", "monthly_rent", "square_feet", "rent_per_square_foot", "pricing_note"],
    ]
)
print("Lowest median rent per square foot, scraped buildings other than Arabella")
for row in rpsf_buildings.sort_values("median_rent_per_sqft").head(5).itertuples(index=False):
    print(f"  {row.label}: ${row.median_rent_per_sqft:,.2f} per sq ft, {row.median_sqft:,.0f} sq ft, n={int(row.n)}")
print("Lowest median rent per square foot, import")
for row in import_places.sort_values("median_rent_per_sqft").head(5).itertuples(index=False):
    print(f"  {row.label}: ${row.median_rent_per_sqft:,.2f} per sq ft, {row.median_sqft:,.0f} sq ft, n={int(row.n)}")
"""))

cells.append(md("""
## Where this notebook stops

The exploratory notebook now describes monthly rent, budget tiers, rent per bedroom, and the size sample. It does not choose a place to look first. A statistical test is still ahead, and only for groups whose row counts and observation type can support one. The recommendation waits until those results are reviewed.

What the description already shows:

- In the scraped sample and in the import, Manhattan's median rent is the highest place median.
- The scraped ranking is led at the low end by Staten Island, and those six rows are Silver Lake Apartments floor plans.
- The import ranking is led at the low end by Union City, Jersey City, and Bayonne. Those counts are larger, and they are still an imported listing file rather than the HTML scrape.
- The Bronx scrape mixes NYBits and Glenwood listings with Arabella floor plans. Arabella's page warns that rates may be lease installments, so that Bronx median needs the pricing note beside it.
- Mean rent is above median rent in both sources, so later tests should treat rent as skewed.
"""))

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    },
    "language_info": {
        "name": "python",
        "pygments_lexer": "ipython3",
    },
}
nbf.write(nb, OUT)
print("wrote", OUT, "cells", len(cells))
