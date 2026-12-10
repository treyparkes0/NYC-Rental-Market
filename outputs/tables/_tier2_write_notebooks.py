import json
from pathlib import Path


def write_nb(path, cells):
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
    Path(path).write_text(json.dumps(nb, indent=1), encoding="utf-8")
    print("wrote", path)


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


write_nb(
    "notebooks/03_additional_html_collection.ipynb",
    [
        md(
            """# 03. Additional HTML collection

Tier 2 design notebook. **Do not run a live collection until Tier 3 is approved.**

This notebook will collect the approved non-NYBits HTML pages:

1. Hoboken Point floorplans
2. Harbor 1500 floorplans
3. The Roxy available units
4. Glenwood search results

Square feet can come from a floorplans page or an available-units page. Those pages are not classifieds listing cards. They still count when the same HTML page prints the rent and the square feet for that unit or floor plan.

The original graded NYBits scrape stays in `02_web_scraping.ipynb`. This notebook does not replace it."""
        ),
        md(
            """## Class method

`urllib.request.Request` with the student User-Agent, `urlopen`, `BeautifulSoup` with `html.parser`, `find_all` on repeated cards, a `None` check before `get_text()`, regex for messy rent and size text, `try/except` inside the loop, `csv` for the raw file, and a 3 to 5 second pause.

Stop on HTTP 403, HTTP 429, a CAPTCHA wall, or a login wall. Do not send a second header."""
        ),
        code(
            """from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from bs4 import BeautifulSoup
import csv
import re
import time
from datetime import datetime
from pathlib import Path

USER_AGENT = 'HofstraStudentRentalResearch/1.0 (Trey Parkes; educational project; contact via Hofstra course)'
PAUSE_SECONDS = 4
RAW_DIR = Path('../data/raw/scraped')
LOG_PATH = Path('../outputs/tables/tier3_request_log.csv')

# Approved pages only. Tier 3 fills the parse loops.
APPROVED_PAGES = [
    ['Hoboken Point', 'floorplans', 'https://hobokenpoint.com/floorplans/', 'hoboken_point_floorplans_raw.csv', 'market_and_size'],
    ['Harbor 1500', 'floorplans', 'https://harbor1500.com/floorplans/', 'harbor_1500_floorplans_raw.csv', 'market_and_size'],
    ['The Roxy', 'available_units', 'https://www.the-roxy.com/available-units', 'the_roxy_available_units_raw.csv', 'market_and_size'],
    ['Glenwood', 'search_result', 'https://www.glenwoodnyc.com/search-result/', 'glenwood_search_raw.csv', 'market'],
]

for row in APPROVED_PAGES:
    print(row[0], row[1], row[2], '->', row[3], row[4])

print('Tier 2 only. Live requests start in Tier 3 after design approval.')"""
        ),
        md(
            """## Square feet check after each source

When Tier 3 runs, each source section will print:

- rows with rent
- rows with studio or bedroom text
- rows with square feet

A floorplans or available-units page that prints rent and square feet together creates `sample_role = market_and_size`. Glenwood stays `market` unless a later approved HTML page prints a size."""
        ),
        code(
            """# Tier 3 will replace this guard with the real request loop.
raise RuntimeError('Tier 2 design only. Live HTML collection starts after Tier 3 approval.')"""
        ),
    ],
)

write_nb(
    "notebooks/07_business_recommendations.ipynb",
    [
        md(
            """# 07. Business recommendations

Tier 6 uses this notebook after the analysis is approved.

It turns the sample into a search recommendation for a young professional working in Manhattan. Studios stay in the story. Square feet and rent per square foot use the size sample only."""
        ),
        code(
            """print('Tier 6 placeholder. Recommendations wait for the approved analysis.')"""
        ),
    ],
)

for path, old, new in [
    ("notebooks/04_data_cleaning.ipynb", "Phase 4", "Tier 4"),
    ("notebooks/05_exploratory_analysis.ipynb", "Phase 5", "Tier 5"),
    ("notebooks/06_statistical_analysis.ipynb", "Phase 5", "Tier 5"),
]:
    text = Path(path).read_text(encoding="utf-8")
    text2 = text.replace(old, new)
    Path(path).write_text(text2, encoding="utf-8")
    print("updated", path, "changed" if text2 != text else "unchanged")
