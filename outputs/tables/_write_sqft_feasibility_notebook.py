"""Build notebooks/03_square_footage_source_testing.ipynb from saved feasibility CSVs."""

import json
from pathlib import Path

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
    "cells": [],
}


def md(text):
    nb["cells"].append(
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [line + "\n" for line in text.strip("\n").split("\n")],
        }
    )


def code(text):
    nb["cells"].append(
        {
            "cell_type": "code",
            "metadata": {},
            "execution_count": None,
            "outputs": [],
            "source": [line + "\n" for line in text.strip("\n").split("\n")],
        }
    )


md(
    """
# 03. Square-footage source testing

This notebook records a **feasibility-only** pass for twelve Priority 1–2 apartment pages.

It does **not** collect a full listing file. For each shortlisted site it:

1. Checks `robots.txt`
2. Requests **one** HTML page with `urllib.request` and BeautifulSoup `html.parser`
3. Confirms whether **rent and square feet print on the same page**
4. Records `observation_level`, `rent_type`, and whether size language looks approximate

`notebooks/02_web_scraping.ipynb` and `data/raw/scraped/nybits_listings_raw.csv` stay untouched.

Staten Island Urby had already returned HTTP 403 once. This pass did **one re-check only**, then stopped. No alternate URL and no second header.

Full collection waits until Trey approves the pass list.
"""
)

md(
    """
## Settings and imports

The student User-Agent and a 4 second pause match `config/settings.yaml`. The live feasibility run used the same sequence and wrote the CSV tables this notebook loads.
"""
)

code(
    """
from pathlib import Path
from IPython.display import display
import pandas as pd

ROOT = Path('..').resolve()
OUT = ROOT / 'outputs' / 'tables'
INV = OUT / 'sqft_candidate_inventory.csv'
CHECKS = OUT / 'sqft_feasibility_checks.csv'
PASS = OUT / 'sqft_feasibility_pass_list.csv'
NYBITS = ROOT / 'data' / 'raw' / 'scraped' / 'nybits_listings_raw.csv'

USER_AGENT = (
    'HofstraStudentRentalResearch/1.0 '
    '(Trey Parkes; educational project; contact via Hofstra course)'
)
PAUSE_SECONDS = 4

print('inventory', INV.exists())
print('checks', CHECKS.exists())
print('pass list', PASS.exists())
print('nybits raw still present', NYBITS.exists())
"""
)

md(
    """
## Shortlist inventory

These twelve URLs were approved for feasibility testing only on December 9, 2026. Priority 1 sites are Jersey City / Weehawken / Brooklyn first. Priority 2 fills Staten Island, Queens, Manhattan, and Hoboken gaps.
"""
)

code(
    """
inventory = pd.read_csv(INV)
display(inventory)
"""
)

md(
    """
## What the live checks already saved

The live run is `outputs/tables/_sqft_feasibility_check.py`. It used:

- `urllib.request.Request` + `urlopen`
- student User-Agent only
- 4 second pause between requests
- BeautifulSoup `html.parser`
- `get_text()` for rent and square-feet scoring
- stop on HTTP 403 or 429
- one Urby re-check, then stop

Results are in:

- `outputs/tables/sqft_feasibility_checks.csv`
- `outputs/tables/sqft_feasibility_pass_list.csv`

The cells below load those files so the notebook can be graded without sending a new request.
"""
)

code(
    """
checks = pd.read_csv(CHECKS)
pages = checks[checks['check_kind'] == 'html_page'].copy()
robots = checks[checks['check_kind'] == 'robots'].copy()
print('robot rows', len(robots))
print('html page rows', len(pages))
display(
    checks[
        [
            'source_name',
            'check_kind',
            'status',
            'rent_in_html',
            'sqft_in_html',
            'same_page_rent_and_sqft',
            'observation_level_guess',
            'rent_type_hint',
            'approx_size_language',
            'test_status',
            'stop_reason',
        ]
    ]
)
"""
)

md(
    """
## Same-page rent and square feet

A row passes only when the tested HTML page prints both rent and square feet in BeautifulSoup `get_text()`. Missing square feet stay missing later. Sizes are not invented from another listing.

`observation_level_guess` is `individual_unit` when the page shows unit-style labels with rent and size together. Otherwise it is `floorplan`.

`approx_size_language` is yes when the page text includes approximate / approx. / artist's rendering language near the size sample. That flag does not drop the site. It is recorded so cleaning can keep square feet as printed and label them carefully.
"""
)

code(
    """
cols = [
    'source_name',
    'url',
    'status',
    'rent_in_html',
    'sqft_in_html',
    'same_page_rent_and_sqft',
    'unit_hint_in_html',
    'observation_level_guess',
    'rent_type_hint',
    'approx_size_language',
    'rent_sample',
    'sqft_sample',
    'terms_links',
    'test_status',
    'stop_reason',
]
display(pages[cols])
"""
)

md(
    """
## Failures and partials

- **295J** floorplans: HTTP 403. Stopped. No retry with a second header.
- **Modera Lofts** robots and conventional page: HTTP 403. Stopped.
- **Staten Island Urby** prospect portal: HTTP 403 again on the one allowed re-check. Stopped. Do not request again.
- **685 First Avenue** availability: HTTP 200 with rent in HTML, but no square feet in `get_text()`. Partial only. Not on the pass list.
"""
)

code(
    """
failed = pages[pages['test_status'] != 'pass'][
    ['source_name', 'url', 'status', 'rent_in_html', 'sqft_in_html', 'test_status', 'stop_reason']
]
display(failed)
"""
)

md(
    """
## Pass list for Trey approval

These eight pages printed rent and square feet on the same HTML page during the feasibility test. They are **candidates for later collection only**. No full scrape runs until this pass list is approved.
"""
)

code(
    """
pass_list = pd.read_csv(PASS)
print('pass count', len(pass_list))
display(pass_list)
"""
)

md(
    """
## Method snippet used in the live test

The live script followed the class request pattern below. This cell is documentation only. Running it would send new requests. Prefer the saved CSV tables above for grading.
"""
)

code(
    """
# Documentation of the live test pattern. Do not run unless you intend a new request.
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup
import re

example_url = 'https://hamiltoncoveapts.com/floorplans/'
# req = Request(example_url, headers={'User-Agent': USER_AGENT})
# with urlopen(req, timeout=30) as resp:
#     html = resp.read()
# soup = BeautifulSoup(html, 'html.parser')
# text = soup.get_text(' ', strip=True)
# rents = re.findall(r'\\$\\s?\\d{1,3}(?:,\\d{3})+', text)
# sqfts = re.findall(r'\\b\\d{3,4}\\s*(?:sq\\.?\\s*ft\\.?|sqft|SF)\\b', text, flags=re.I)
# same_page = bool(rents) and bool(sqfts)
print('Live results already saved to', CHECKS.name)
print('Re-run script if needed:', OUT / '_sqft_feasibility_check.py')
"""
)

md(
    """
## Recommendation

Approve the eight-site pass list for a later collection notebook. Keep NYBits and `02_web_scraping.ipynb` as the graded market-sample scrape. Do not invent square feet for NYBits. Do not collect 295J, Modera Lofts, Staten Island Urby, or 685 First Avenue from this shortlist.

Next step after approval: a small collection notebook for the pass list only, still using `urllib` + BeautifulSoup, still recording `collected_at` and `source_url`, still stopping on 403/429.
"""
)

path = Path("notebooks/03_square_footage_source_testing.ipynb")
path.write_text(json.dumps(nb, indent=1), encoding="utf-8")
print("wrote", path)
print("cells", len(nb["cells"]))
