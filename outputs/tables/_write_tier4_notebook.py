"""Build notebooks/04_data_cleaning.ipynb for Tier 4."""

import json
from pathlib import Path

cells = []


def md(text):
    cells.append(
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [line + "\n" for line in text.strip("\n").split("\n")],
        }
    )


def code(text):
    cells.append(
        {
            "cell_type": "code",
            "metadata": {},
            "execution_count": None,
            "outputs": [],
            "source": [line + "\n" for line in text.rstrip("\n").split("\n")],
        }
    )


md(
    """
# 04. Data cleaning

Tier 4 standardizes the approved raw files into one cleaned table.

Rules used in this notebook:

- Missing square feet stay missing. Sizes are never invented for NYBits.
- Studios stay in the market sample (`bedrooms = 0`, label `Studio`).
- Rent per bedroom is only for units with at least one bedroom.
- Rent per square foot is only on the size sample (same-page rent and sqft).
- Outliers are flagged, not deleted.
- Unknown amenities stay blank.
- `notebooks/02_web_scraping.ipynb` and `nybits_listings_raw.csv` are not modified.

Budget tiers from the project plan:

| Tier | Monthly rent |
|---|---|
| Budget-conscious | Below $2,000 |
| Moderate | $2,000 to $2,749.99 |
| Mid-range | $2,750 to $3,499.99 |
| Higher-end | $3,500 to $4,499.99 |
| Premium | $4,500 and above |
"""
)

md(
    """
## Imports, paths, and shared helpers

Geography helpers come from `src/cleaning/normalize_locations.py`. Parse helpers and the file list come from `outputs/tables/_tier4_clean.py`, which this notebook drives so a grader can see each step.
"""
)

code(
    """
from pathlib import Path
import sys
import math
import importlib.util
from IPython.display import display
import pandas as pd

ROOT = Path('..').resolve()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.cleaning.normalize_locations import borough_from_nybits_code, classify_market

spec = importlib.util.spec_from_file_location(
    'tier4_clean',
    ROOT / 'outputs' / 'tables' / '_tier4_clean.py',
)
tier4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tier4)

RAW_DIR = ROOT / 'data' / 'raw' / 'scraped'
PROCESSED = ROOT / 'data' / 'processed' / 'listings_cleaned.csv'
QUALITY = ROOT / 'outputs' / 'tables' / 'tier4_data_quality.csv'
OUTLIERS = ROOT / 'outputs' / 'tables' / 'tier4_outlier_review.csv'

print('nybits present', (RAW_DIR / 'nybits_listings_raw.csv').exists())
print('html raw files expected', len(tier4.HTML_FILES))
"""
)

md(
    """
## Step 1. Map NYBits columns

NYBits keeps its original headers on disk. Cleaning maps `rent` → `monthly_rent`, `beds` → `bedrooms`, `borough_code` → borough name, and leaves square feet blank.
"""
)

code(
    """
nybits = tier4.load_nybits()
print('NYBits mapped rows', len(nybits))
print('with square feet', int(nybits['square_feet'].notna().sum()))
display(nybits[['listing_id', 'borough', 'neighborhood', 'market_group', 'monthly_rent', 'bedrooms_label', 'square_feet', 'sample_role']].head())
"""
)

md(
    """
## Step 2. Load approved HTML raw files

These already use the project column names. Rent and size ranges are parsed to midpoints.
"""
)

code(
    """
html_parts = []
for name in tier4.HTML_FILES:
    part = tier4.load_html_file(name)
    print(name, 'rows', len(part), 'size', int(part['square_feet'].notna().sum()) if len(part) else 0)
    if len(part):
        html_parts.append(part)
html_df = pd.concat(html_parts, ignore_index=True) if html_parts else pd.DataFrame()
print('html total', len(html_df))
"""
)

md(
    """
## Step 3. Stack, derive fields, flag outliers and duplicates

Derived fields: `affordability_tier`, `rent_per_bedroom` (1+ beds only), `rent_per_square_foot` (size sample only), `log_monthly_rent`, sample flags. Outlier bounds: rent 500–25000, sqft 100–5000. Flags do not delete rows.
"""
)

code(
    """
stacked = pd.concat([nybits, html_df], ignore_index=True)
cleaned = tier4.add_derived(stacked)
for col in tier4.CLEAN_COLS:
    if col not in cleaned.columns:
        cleaned[col] = ''
cleaned = cleaned[tier4.CLEAN_COLS]

print('stacked', len(cleaned))
print('market sample', int(cleaned['in_market_sample'].sum()))
print('size sample', int(cleaned['in_size_sample'].sum()))
print('rent outliers', int((cleaned['outlier_rent_flag'] == 'yes').sum()))
print('duplicates', int((cleaned['duplicate_flag'] == 'yes').sum()))
"""
)

md(
    """
## Step 4. Write the cleaned table and quality summary
"""
)

code(
    """
PROCESSED.parent.mkdir(parents=True, exist_ok=True)
cleaned.to_csv(PROCESSED, index=False, lineterminator='\\n')

quality = tier4.quality_table(cleaned)
quality.to_csv(QUALITY, index=False, lineterminator='\\n')

outliers = cleaned[(cleaned['outlier_rent_flag'] == 'yes') | (cleaned['outlier_sqft_flag'] == 'yes')][
    ['listing_id', 'source_name', 'market_group', 'monthly_rent', 'square_feet',
     'outlier_rent_flag', 'outlier_sqft_flag', 'keep_row', 'notes']
]
outliers.to_csv(OUTLIERS, index=False, lineterminator='\\n')

print('wrote', PROCESSED)
print('wrote', QUALITY)
print('wrote', OUTLIERS)
print('nybits raw untouched', (RAW_DIR / 'nybits_listings_raw.csv').exists())
display(quality.head(15))
display(outliers)
"""
)

md(
    """
## Coverage by market and source
"""
)

code(
    """
market_counts = (
    cleaned[cleaned['in_market_sample']]
    .groupby('market_group')
    .size()
    .sort_values(ascending=False)
    .rename('market_rows')
)
size_counts = (
    cleaned[cleaned['in_size_sample']]
    .groupby('market_group')
    .size()
    .sort_values(ascending=False)
    .rename('size_rows')
)
coverage = pd.concat([market_counts, size_counts], axis=1).fillna(0).astype(int)
display(coverage)

source_counts = (
    cleaned.groupby('source_name')
    .agg(
        rows=('listing_id', 'size'),
        with_sqft=('in_size_sample', 'sum'),
        studios=('bedrooms_label', lambda s: int((s == 'Studio').sum())),
    )
    .sort_values('rows', ascending=False)
)
display(source_counts)
"""
)

md(
    """
## Preview
"""
)

code(
    """
preview_cols = [
    'source_name', 'market_group', 'monthly_rent', 'bedrooms_label',
    'square_feet', 'affordability_tier', 'in_market_sample', 'in_size_sample',
    'rent_per_bedroom', 'rent_per_square_foot', 'outlier_rent_flag', 'duplicate_flag',
]
display(cleaned.loc[cleaned['in_size_sample'], preview_cols].head(8))
display(cleaned.loc[cleaned['source_name'] == 'NYBits', preview_cols].head(5))
"""
)

md(
    """
## Cleaning decisions written down

1. **NYBits square feet:** left blank. No size invented from another source.
2. **Rent ranges:** midpoint, flagged with `rent_is_range`.
3. **Square-feet ranges:** midpoint, flagged with `sqft_is_range`.
4. **Studios:** kept; `bedrooms = 0`; excluded from rent-per-bedroom.
5. **Outliers:** NYBits Manhattan rents above $25,000 flagged and kept.
6. **Duplicates:** exact-key repeats flagged and kept.
7. **Size sample:** rows with same-page rent and square feet only.

Tier 5 can start after Trey reviews these cleaned counts.
"""
)

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "pygments_lexer": "ipython3",
        },
    },
    "cells": cells,
}

path = Path("notebooks/04_data_cleaning.ipynb")
path.write_text(json.dumps(nb, indent=1), encoding="utf-8")
print("wrote", path, "cells", len(cells))
