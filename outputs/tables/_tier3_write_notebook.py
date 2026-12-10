import json
from pathlib import Path


def md(text):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.split("\n")],
    }


def code(text):
    return {
        "cell_type": "code",
        "metadata": {},
        "execution_count": None,
        "outputs": [],
        "source": [line + "\n" for line in text.split("\n")],
    }


collect = Path("outputs/tables/_tier3_collect.py").read_text(encoding="utf-8")
# Make paths work when the notebook runs from notebooks/.
collect = collect.replace(
    'RAW_DIR = Path("data/raw/scraped")',
    'RAW_DIR = Path("../data/raw/scraped")',
)
collect = collect.replace(
    'LOG_PATH = Path("outputs/tables/tier3_request_log.csv")',
    'LOG_PATH = Path("../outputs/tables/tier3_request_log.csv")',
)
collect = collect.replace(
    'SUMMARY_PATH = Path("outputs/tables/tier3_collection_summary.csv")',
    'SUMMARY_PATH = Path("../outputs/tables/tier3_collection_summary.csv")',
)

cells = [
    md(
        """# 03. Additional HTML collection

Tier 3 collects the approved non-NYBits HTML pages with the class scraping method.

Square feet come from **floorplans** and **available-units** pages when the same HTML page prints rent and size for that unit or floor plan. That is not a classifieds listing card, and it still counts.

The original graded NYBits scrape stays in `02_web_scraping.ipynb`. This notebook does not overwrite `data/raw/scraped/nybits_listings_raw.csv`.

Studios stay in the sample when the page prints them."""
    ),
    md(
        """## Class method

`urllib.request.Request` with the student User-Agent, `urlopen`, `BeautifulSoup` with `html.parser`, find the repeated cards, a `None` check before `get_text()`, regex for rent and size, `try/except`, `csv`, and a 3 to 5 second pause.

Stop on HTTP 403 or 429. Do not send a second header. One failed source does not stop the others."""
    ),
    md(
        """## Live collection cell

The next cell is the Tier 3 collector. It requests only the approved pages:

1. Hoboken Point floorplans
2. Harbor 1500 floorplans
3. The Roxy available units
4. Glenwood search results

It was already run on December 9, 2026. Re-running it will request those pages again."""
    ),
    code(collect),
    md(
        """## Saved counts"""
    ),
    code(
        """from pathlib import Path
from IPython.display import display
import pandas as pd

RAW_DIR = Path('../data/raw/scraped')
summary = pd.read_csv('../outputs/tables/tier3_collection_summary.csv')
log = pd.read_csv('../outputs/tables/tier3_request_log.csv')
display(summary)
display(log[['source_name','status','rows_saved','rows_with_square_feet','stop_reason','requested_at']])
print('Size-sample rows (new HTML):', int(summary['market_and_size_rows'].sum()))
print('NYBits file still present:', (RAW_DIR / 'nybits_listings_raw.csv').exists())"""
    ),
    md(
        """## Preview raw files

Floorplan cards with beds and size but no rent were skipped. The Roxy bedroom price-range blurbs without a unit number were not turned into fake listings."""
    ),
    code(
        """for name in [
    'hoboken_point_floorplans_raw.csv',
    'harbor_1500_floorplans_raw.csv',
    'the_roxy_available_units_raw.csv',
    'glenwood_search_raw.csv',
]:
    path = RAW_DIR / name
    if path.exists():
        df = pd.read_csv(path)
        sq = df['square_feet'].fillna('').astype(str).str.strip().ne('').sum()
        print(name, 'rows', len(df), 'with_sqft', int(sq))
        display(df.head(3))
    else:
        print(name, 'missing')"""
    ),
]

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "pygments_lexer": "ipython3"},
    },
    "cells": cells,
}
Path("notebooks/03_additional_html_collection.ipynb").write_text(
    json.dumps(nb, indent=1), encoding="utf-8"
)
print("notebook updated with embedded collector")
