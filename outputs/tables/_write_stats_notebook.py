"""Build notebooks/06_statistical_analysis.ipynb."""

from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "notebooks" / "06_statistical_analysis.ipynb"


def md(text):
    return nbf.v4.new_markdown_cell(text.strip() + "\n")


def code(text):
    return nbf.v4.new_code_cell(text.strip() + "\n")


cells = []

cells.append(md("""
# 06. Statistical analysis

The exploratory notebook describes the sample. This notebook asks whether a few of those patterns are large enough to treat as a difference in this sample, using tests that fit the shape of the data.

These rows are advertised listings and floor plans collected for this project. They are not a census of every apartment. A test result is an association in this sample. It does not prove that a place causes a lower rent.

Rules for every test:

- Scraped rows and FirstMover import rows are never combined in one test.
- The scraped test uses listing rows only: NYBits borough lists and the Glenwood search page. Floor plans from a named building stay out of the p-values. Notebook 05 already describes those buildings.
- A market enters a test when it has at least 30 rows of the kind being tested. Smaller groups stay descriptive.
- Rent is skewed, so the rent comparisons use rank tests rather than a t-test.
- Flagged outliers stay in the main test. A later cell repeats one test without the two rents above $25,000 and says whether the median order changes.
- The significance level is 0.05.
"""))

cells.append(md("""
## Load the cleaned table and define the test groups

Listing pages are `borough_list` and `search_result`. Those are NYBits and Glenwood. Other scraped pages are floor plans or available units from one building.

The scraped test markets are Manhattan, Brooklyn, and Queens. Each has at least 30 listing rows. The Bronx has scraped listings too, and the count is below 30, so the Bronx stays out of the scraped test.
"""))

cells.append(code("""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import chi2_contingency, kruskal, mannwhitneyu, spearmanr

try:
    from IPython.display import display
except ImportError:
    def display(obj):
        if hasattr(obj, "to_string"):
            print(obj.to_string())
        else:
            print(obj)

NOTEBOOK_DIR = Path.cwd()
if (NOTEBOOK_DIR / "06_statistical_analysis.ipynb").exists():
    ROOT = NOTEBOOK_DIR.parent
else:
    ROOT = NOTEBOOK_DIR

CLEAN = ROOT / "data" / "processed" / "listings_cleaned.csv"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

ALPHA = 0.05
MIN_N = 30
LISTING_PAGES = {"borough_list", "search_result"}
TEST_MARKETS = ["Manhattan", "Brooklyn", "Queens"]

df = pd.read_csv(CLEAN)
scraped = df[df["source_type"] == "scrape"].copy()
listings = scraped[scraped["page_kind"].isin(LISTING_PAGES)].copy()
tested = listings[listings["market_group"].isin(TEST_MARKETS)].copy()

print("scraped rows", len(scraped))
print("scraped listing rows", len(listings))
print("listing rows by place")
display(listings.groupby("market_group").size().rename("n"))
print("listing rows in the Kruskal-Wallis test", len(tested))
print("scraped rows that are floor plans or available units", int((~scraped["page_kind"].isin(LISTING_PAGES)).sum()))
print("mean is above the median in each test market")
display(
    tested.groupby("market_group")["monthly_rent"]
    .agg(n="count", mean="mean", median="median")
    .reindex(TEST_MARKETS)
    .round(0)
)
"""))

cells.append(md("""
## Why a rank test

A t-test compares means and assumes each group has a roughly symmetric bell shape. In these listing markets the mean sits above the median, and two Manhattan rents are $28,000 and $29,500. Those high rents pull the mean. The Kruskal-Wallis test ranks the rents and asks whether the ranks differ by place. It does not need the bell shape.

The box plot below is only the three markets in the test. The high Manhattan points stay on the plot.
"""))

cells.append(code("""
def p_text(p_value):
    if p_value < 0.001:
        return "p < 0.001"
    return f"p = {p_value:.3f}"


def format_test_table(frame):
    shown = frame.copy()
    money_columns = [
        column
        for column in shown.columns
        if "median" in column or column == "median_difference"
    ]
    for column in money_columns:
        shown[column] = shown[column].round(0).astype(int)
    for column in ["p_value", "bonferroni_p"]:
        if column in shown.columns:
            shown[column] = shown[column].map(lambda p: "<0.0001" if p < 0.0001 else f"{p:.4f}")
    return shown


fig, ax = plt.subplots(figsize=(8, 5))
groups = [tested.loc[tested["market_group"] == market, "monthly_rent"] for market in TEST_MARKETS]
ax.boxplot(groups, showfliers=True)
ax.set_xticks(range(1, len(TEST_MARKETS) + 1))
ax.set_xticklabels(
    [f"{market}\\nn={int((tested['market_group'] == market).sum())}" for market in TEST_MARKETS]
)
ax.set_ylabel("Monthly rent ($)")
ax.set_title("Scraped listing rents in the Kruskal-Wallis test")
fig.tight_layout()
fig.savefig(FIGURES / "tier5_listing_rent_test_groups.png", dpi=120, bbox_inches="tight")
plt.show()
plt.close(fig)
"""))

cells.append(md("""
## Kruskal-Wallis on scraped listings

The null hypothesis is that Manhattan, Brooklyn, and Queens listing rents have the same distribution in this sample. The alternative is that at least one place differs. The cell prints the test statistic, the p-value, and the median in each place.
"""))

cells.append(code("""
samples = [tested.loc[tested["market_group"] == market, "monthly_rent"] for market in TEST_MARKETS]
kw = kruskal(*samples)
print("Kruskal-Wallis H =", round(float(kw.statistic), 2))
print(p_text(float(kw.pvalue)), "compared with alpha", ALPHA)
if kw.pvalue < ALPHA:
    print("The scraped listing rents differ by place in this sample.")
else:
    print("This test does not show a difference among these three listing markets.")

median_table = (
    tested.groupby("market_group")["monthly_rent"]
    .agg(n="count", median="median")
    .reindex(TEST_MARKETS)
)
median_table.to_csv(TABLES / "tier5_listing_rent_medians.csv")
display(median_table.round(0))
"""))

cells.append(md("""
## Pairwise comparisons, with a Bonferroni correction

Kruskal-Wallis says whether at least one place differs. It does not say which pair differs. Each pair is compared with a Mann-Whitney test on the ranks. Three pairs are tested, so each p-value is multiplied by 3 and capped at 1. That is the Bonferroni correction. A pair is treated as a difference when the adjusted p-value is below 0.05.

The median difference is the first place's median minus the second place's median. A positive difference means the first place has the higher median in this sample.
"""))

cells.append(code("""
pairs = [("Manhattan", "Brooklyn"), ("Manhattan", "Queens"), ("Brooklyn", "Queens")]
pair_rows = []
for first, second in pairs:
    first_rent = tested.loc[tested["market_group"] == first, "monthly_rent"]
    second_rent = tested.loc[tested["market_group"] == second, "monthly_rent"]
    result = mannwhitneyu(first_rent, second_rent, alternative="two-sided")
    adjusted = min(1.0, float(result.pvalue) * len(pairs))
    pair_rows.append(
        {
            "comparison": f"{first} minus {second}",
            "n_first": int(first_rent.shape[0]),
            "n_second": int(second_rent.shape[0]),
            "median_first": float(first_rent.median()),
            "median_second": float(second_rent.median()),
            "median_difference": float(first_rent.median() - second_rent.median()),
            "p_value": float(result.pvalue),
            "bonferroni_p": adjusted,
            "differs": adjusted < ALPHA,
        }
    )
pair_table = pd.DataFrame(pair_rows)
pair_table.to_csv(TABLES / "tier5_listing_pairwise_tests.csv", index=False)
display(format_test_table(pair_table))
for row in pair_table.itertuples(index=False):
    outcome = "a difference" if row.differs else "no difference after the correction"
    print(
        f"{row.comparison}: median difference ${row.median_difference:,.0f}, "
        f"{p_text(row.bonferroni_p)} adjusted, {outcome}."
    )
"""))

cells.append(md("""
## A check without the two highest rents

The main test keeps the two Manhattan rents above $25,000. This cell repeats the Kruskal-Wallis test and the median order without those two rows. If the order of the three medians is the same, the high rents are not what creates the ranking.
"""))

cells.append(code("""
sensitivity = tested[tested["monthly_rent"] <= 25000]
print("rows removed for this check only", int(len(tested) - len(sensitivity)))
samples_without = [
    sensitivity.loc[sensitivity["market_group"] == market, "monthly_rent"] for market in TEST_MARKETS
]
kw_without = kruskal(*samples_without)
order_main = list(tested.groupby("market_group")["monthly_rent"].median().sort_values().index)
order_without = list(sensitivity.groupby("market_group")["monthly_rent"].median().sort_values().index)
print("median order with the high rents", order_main)
print("median order without them", order_without)
print("order unchanged", order_main == order_without)
print("Kruskal-Wallis without the two rents:", p_text(float(kw_without.pvalue)))
display(
    sensitivity.groupby("market_group")["monthly_rent"]
    .agg(n="count", median="median")
    .reindex(TEST_MARKETS)
    .round(0)
)
"""))

cells.append(md("""
## Budget-tier mix on the same listings

Notebook 05 shows the five budget tiers. A chi-square test asks whether the mix of tiers differs by place. It needs an expected count of about 5 or more in every cell. The five tiers are too sparse here: these three listing markets have no Budget-conscious rows, and several other cells have expected counts below 5.

The test therefore uses two groups the counts can support:

- Premium: $4,500 and above
- Below $4,500: every other tier combined

The five-tier counts are still printed. The rows are not deleted. The test is about the composition of this listing sample, not the inventory of a borough.
"""))

cells.append(code("""
tier_counts = pd.crosstab(tested["market_group"], tested["affordability_tier"])
tier_counts = tier_counts.reindex(TEST_MARKETS)
print("five-tier counts for the listing test markets")
display(tier_counts.fillna(0).astype(int))
present_tiers = [column for column in tier_counts.columns if tier_counts[column].sum() > 0]
chi_full = chi2_contingency(tier_counts[present_tiers])
print("smallest expected count in the five-tier table", round(float(chi_full[3].min()), 2))
print("The five-tier table is not used for the p-value, because that expected count is below 5.")

tested["premium_group"] = tested["monthly_rent"].ge(4500).map(
    {True: "Premium ($4,500 and above)", False: "Below $4,500"}
)
premium_counts = pd.crosstab(tested["market_group"], tested["premium_group"])
premium_counts = premium_counts.reindex(TEST_MARKETS)
chi_premium = chi2_contingency(premium_counts)
expected = pd.DataFrame(
    chi_premium[3],
    index=premium_counts.index,
    columns=premium_counts.columns,
)
print("counts in the two-group test")
display(premium_counts)
print("expected counts")
display(expected.round(1))
print("smallest expected count", round(float(expected.min().min()), 2))
print("chi-square =", round(float(chi_premium[0]), 2), "df =", int(chi_premium[2]))
print(p_text(float(chi_premium[1])))
if expected.min().min() < 5:
    print("Expected counts are still below 5, so this p-value is not used.")
elif chi_premium[1] < ALPHA:
    print("The share of Premium listings differs across Manhattan, Brooklyn, and Queens in this sample.")
else:
    print("This test does not show a difference in the Premium share.")
premium_counts.to_csv(TABLES / "tier5_listing_premium_counts.csv")
"""))

cells.append(md("""
## What moves with monthly rent

Spearman correlation uses ranks. It fits skewed rent better than a correlation that uses the raw values. Rho is the strength: near 0 is a weak rank relationship, and near 1 or -1 is a strong one. With a large number of rows, a small p-value can belong to a weak rho, so both numbers are printed.

Bedrooms and bathrooms are tested on the scraped listings, and only where that field is filled in. Square feet are tested on the size sample, separately for scraped rows and imported rows. Amenities are tested only where the page printed an amenity list. A blank amenity list is unknown, so those rows are skipped. The import file has no amenity text, so it is not part of the amenity correlation.
"""))

cells.append(code("""
def spearman_line(frame, x_column, y_column, label):
    part = frame[[x_column, y_column]].apply(pd.to_numeric, errors="coerce").dropna()
    if len(part) < 3:
        print(f"{label}: n={len(part)}. Not tested.")
        return
    rho, p_value = spearmanr(part[x_column], part[y_column])
    direction = "higher values go with higher rent" if rho > 0 else "higher values go with lower rent"
    print(
        f"{label}: n={len(part)}, rho={rho:.3f}, {p_text(float(p_value))}. "
        f"In these rows, {direction}."
    )


spearman_line(listings, "bedrooms", "monthly_rent", "Scraped listings, bedrooms and rent")
spearman_line(listings, "bathrooms", "monthly_rent", "Scraped listings, bathrooms and rent")

amenity_rows = listings[
    listings["amenities"].fillna("").astype(str).str.strip().ne("")
].copy()
spearman_line(amenity_rows, "amenity_count", "monthly_rent", "Scraped listings with an amenity list")

size_df = df[df["in_size_sample"]].copy()
for source in ["scrape", "import"]:
    spearman_line(
        size_df[size_df["source_type"] == source],
        "square_feet",
        "monthly_rent",
        f"{source} size sample, square feet and rent",
    )

import_size = size_df[size_df["source_type"] == "import"]
import_size_kept_flags = import_size[import_size["outlier_sqft_flag"] != "yes"]
print("Import size-sample check without the flagged square-foot outliers:")
spearman_line(
    import_size_kept_flags,
    "square_feet",
    "monthly_rent",
    "import size sample without flagged sizes",
)
print(
    "Flagged size rows removed for that one line only:",
    int(len(import_size) - len(import_size_kept_flags)),
)
"""))

cells.append(md("""
## Import file, tested separately

The FirstMover rows are a second test, not a continuation of the scraped test. A place is included when it has at least 30 import rows. Fort Lee and Staten Island are below that count in the import, so they stay out of this test.

Kruskal-Wallis asks whether at least one included place differs. The pairwise tests then compare each other place with Manhattan, because the renter in this project works in Manhattan. There are 10 of those comparisons, so each p-value is multiplied by 10 and capped at 1. The bar shows the place's median minus Manhattan's median. A negative bar means that place's median is lower than Manhattan's in this import file.
"""))

cells.append(code("""
imported = df[df["source_type"] == "import"].copy()
import_counts = imported.groupby("market_group").size()
import_markets = [
    market
    for market in [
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
    if market in import_counts.index and int(import_counts.loc[market]) >= MIN_N
]
print("import places in the test", import_markets)
print("import places below 30 rows")
display(import_counts[import_counts < MIN_N].rename("n"))

import_samples = [
    imported.loc[imported["market_group"] == market, "monthly_rent"] for market in import_markets
]
kw_import = kruskal(*import_samples)
print("Import Kruskal-Wallis H =", round(float(kw_import.statistic), 2))
print(p_text(float(kw_import.pvalue)))
if kw_import.pvalue < ALPHA:
    print("At least one import place differs from the others in this file.")
else:
    print("This test does not show a difference among the import places.")

manhattan_rent = imported.loc[imported["market_group"] == "Manhattan", "monthly_rent"]
other_markets = [market for market in import_markets if market != "Manhattan"]
import_rows = []
for market in other_markets:
    other_rent = imported.loc[imported["market_group"] == market, "monthly_rent"]
    result = mannwhitneyu(other_rent, manhattan_rent, alternative="two-sided")
    adjusted = min(1.0, float(result.pvalue) * len(other_markets))
    import_rows.append(
        {
            "market_group": market,
            "n": int(other_rent.shape[0]),
            "median": float(other_rent.median()),
            "manhattan_median": float(manhattan_rent.median()),
            "median_minus_manhattan": float(other_rent.median() - manhattan_rent.median()),
            "p_value": float(result.pvalue),
            "bonferroni_p": adjusted,
            "differs": adjusted < ALPHA,
        }
    )
import_pairs = pd.DataFrame(import_rows).sort_values("median_minus_manhattan")
import_pairs.to_csv(TABLES / "tier5_import_vs_manhattan.csv", index=False)
display(format_test_table(import_pairs))

fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(
    import_pairs["market_group"],
    import_pairs["median_minus_manhattan"],
    color="#c47b2b",
)
ax.invert_yaxis()
ax.axvline(0, color="black", linewidth=0.8)
ax.set_xlabel("Median monthly rent minus the Manhattan median ($)")
ax.set_title("Import listings compared with Manhattan")
fig.tight_layout()
fig.savefig(FIGURES / "tier5_import_vs_manhattan.png", dpi=120, bbox_inches="tight")
plt.show()
plt.close(fig)
"""))

cells.append(md("""
## What these tests do not say

The scraped listing test and the import test are two descriptions. They are not averaged into one conclusion. Floor plans from Hoboken, Weehawken, Jersey City, Staten Island, and the other named buildings stay in notebook 05, with the building name next to the median.

A small p-value means the pattern in these rows would be unusual if the groups had the same rent distribution. It does not identify a cause, and it does not measure every apartment in the place. The recommendation for where to look is a later step. It has to use these results together with the budget tiers and the size sample, and it waits until this notebook is reviewed.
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
