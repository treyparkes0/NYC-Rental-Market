# Tier 0 discovery report

**Date:** December 9, 2026
**Student:** Trey Parkes
**Status:** Approved and completed on December 9, 2026. The cleanup in section 6 is done. No website was requested.

This inventory checks the repo against the plan in [PROJECT_PLAN.md](../PROJECT_PLAN.md). Tier 1, the search for new websites, starts only after this report is approved and the cleanup below is done.

## 1. What is already in the repo

The folder stays `NYC-Rental-Market-Intelligence`. A second project folder is not needed.

| Path | What it is now |
|---|---|
| `notebooks/01_data_source_research.ipynb` | December 8 source checks. It records access results. It does not collect listings |
| `notebooks/02_web_scraping.ipynb` | The completed December 8 scrape. It requests NYBits and also The Lisle and The Langdon. Do not re-run it |
| `notebooks/03_data_cleaning.ipynb` | Placeholder. Prints a Phase 4 message |
| `notebooks/04_exploratory_analysis.ipynb` | Placeholder. Prints a Phase 5 message |
| `notebooks/05_statistical_analysis.ipynb` | Placeholder. Prints a Phase 5 message |
| `src/collectors/` | Guards that raise until a later tier. `html_scraper.py` does not perform the scrape. The notebook does |
| `src/cleaning/normalize_locations.py` | Working geography code for the old question, including Long Island City, Nassau, and Suffolk |
| `src/cleaning/clean_listings.py`, `validate_data.py` | Stubs that raise `RuntimeError` |
| `src/features/rental_metrics.py` | Stub. Rent per square foot is described as out of scope for NYBits |
| `src/analysis/`, `src/visualization/` | Stubs that raise until analysis |
| `config/settings.yaml` | `current_phase: 3`. Still lists the three Long Island URLs |
| `config/geographic_scope.csv` | Five boroughs plus Nassau and Suffolk. Long Island City is its own market group |
| `config/source_registry.csv` | 29 sources from December 8. Statuses are listed in section 4 |
| `data/raw/scraped/nybits_listings_raw.csv` | Keep. 401 data rows. Collected December 8, 2026 |
| `data/raw/scraped/long_island_buildings_raw.csv` | Out of scope. 156 data rows. Still on disk |
| `data/raw/supplemental/` | Empty except `.gitkeep`. No ZORI file is stored here |
| `data/processed/` | Empty except `.gitkeep` |
| `outputs/tables/phase2_access_check.csv` | December 8 access log |
| `outputs/tables/phase3_request_log.csv` | 26 request rows from the December 8 scrape, including three Long Island requests |
| `reports/`, `submission/` | Empty except `.gitkeep` |
| `tests/` | 12 tests. All passed on December 9, 2026 (`python -m pytest -q`) |
| `requirements.txt` | beautifulsoup4, pandas, numpy, matplotlib, seaborn, scipy, statsmodels, scikit-learn, jupyter, ipykernel, pytest, pyyaml, python-dotenv |
| `.venv/` | Local environment. Stays out of the ZIP |

`urllib` is in the Python standard library, so it is not in `requirements.txt`. That matches Module 6-2.

## 2. Class notes

Found at `C:\Users\treyp\OneDrive\Python Notes`.

| Notes | Role in this project |
|---|---|
| `Class notes/Introduction to BeautifulSoup.ipynb` | Parse HTML. `lxml` is a second HTML parser for messy tags. It does not run JavaScript |
| `Class notes/Module 4-1` through `Module 4-3`, plus `Module 4 Exercises.ipynb` | `find`, `find_all`, attributes, `get_text`, parse trees |
| `Class notes/Module 5-1` and `Module 5-2` | Regex for rent, beds, baths, and square feet buried in text |
| `Class notes/Module 6-1 Storing Data in CSV Files.ipynb` | Write the raw CSV |
| `Class notes/Module 6-2 Putting it all together.ipynb` | The scrape pattern: `Request`, `urlopen`, BeautifulSoup, loop, CSV. The example is Craigslist cars. That is a pattern only |
| `Class notes/Handling Exceptions.ipynb` | `try/except` inside the page loop |
| `Class notes/Scraping Practice Questions.ipynb` and `Scraping Practice Solutions.ipynb` | Extra HTML practice |
| `python_web_scraping_cheat_sheet.pdf` | Short reminder of the same rules |
| `Class assignments/Assignment2_LastName-1.ipynb` | `Request` plus a User-Agent |
| `Class notes/Module 7 Session 1 Demos (1).ipynb` | Text mining on a customer-support file. Use it only if a later tier analyzes listing text. It is not a scraping method |

The notes do not teach a browser, and they do not teach reading JSON inside a `<script>` tag. Prices and sizes that appear only that way stay uncollected.

## 3. Professor requirements

From [RUBRIC.md](../RUBRIC.md). Nothing here is submitted yet.

| Requirement | Where it will be met |
|---|---|
| Python scrape in a Jupyter notebook | Tier 3. The December 8 NYBits notebook already shows one permitted scrape |
| One or more websites | NYBits is collected. New sites wait for Tier 1 approval |
| Clean the data and document quality decisions | Tier 4 |
| Analysis with charts or statistics | Tiers 5 and 6, after the sample is known |
| Report, about 2,500 words, double-spaced, 12-point Times New Roman | Tier 7, `Report_Parkes.pdf` |
| At most 8 slides, 7 minutes plus 3 minutes of questions, title and Trey Parkes on slide 1 | Tier 8, `Presentation_Parkes.pdf` |
| `FinalProject_Parkes.zip` with notebooks, code, raw data, and cleaned data | Tier 9. The ZIP includes raw CSVs even though git ignores them |
| No virtual environment, cache, or credentials in the ZIP | `.venv/`, `__pycache__/`, and `.env` stay out |

## 4. NYBits inventory

File: `data/raw/scraped/nybits_listings_raw.csv`

401 data rows. Collected December 8, 2026. Every row has rent, beds, baths, address, neighborhood, borough code, and a collection time. There is no square-feet column, no ZIP column, and no unit number.

| Borough code | Rows in the file |
|---|---:|
| MN Manhattan | 260 |
| QN Queens | 103 |
| BK Brooklyn | 33 |
| BX Bronx | 5 |
| Staten Island | 0 |

Bedroom text, unparsed: 94 studios, 193 one-bedrooms, 84 two-bedrooms, 26 three-bedrooms, 4 four-bedrooms.

The December 8 review note in the registry said about 349 Manhattan, 104 Queens, 32 Brooklyn, and 5 Bronx listings on the site. The file matches the Bronx count and is close on Queens and Brooklyn. Manhattan in the file is 260 rows. The request log shows Manhattan pages from `search_start` 0 through 240, 20 cards each. That is a partial Manhattan pull relative to the review note. This report does not request the missing pages.

Nine rows share an address, a bedroom count, and a rent with another row. Tier 4 has to check whether those are duplicate ads or different units. They are not dropped in this tier.

Paginated rows store a NYBits session POST URL in `source_url`. The first page of each borough stores the public search URL. Both are kept as collected.

`outputs/tables/phase3_request_log.csv` records 23 NYBits requests, all HTTP 200, plus The Lisle floor plans (146 cards), The Lisle amenities (1 card), and The Langdon (10 cards).

### Long Island file, not part of the new question

`data/raw/scraped/long_island_buildings_raw.csv` has 146 Lisle rows and 10 Langdon rows. Lisle rows contain square-feet text. All 10 Langdon rows have blank square feet. Nassau is out of scope, so this file is not an analysis input. It stays on disk until the cleanup below is approved.

## 5. Source registry as it stands

Closed, and still closed: StreetEasy, Apartments.com, Craigslist, Zillow, Trulia, HotPads, Apartment List, RentHop, Nooklyn, Rockrose, Eagle Rock, Equity Apartments.

Imports, not scrapes: StreetEasy median asking rent, Zillow ZORI ZIP, Zillow ZORI county, FirstMover NYC Open Data. ZORI was the old Nassau and Suffolk benchmark. It is not an input to this question. No ZORI CSV is in `data/raw/supplemental/`.

Waiting: Avalon (`pending_written_consent`). TF Cornerstone, Glenwood, Related Rentals, Two Trees, StuyTown, and the unnamed Queens apartment community (`pending_review`). Tier 1 may review the `pending_review` rows. It does not collect them in Tier 0.

Leaving the project: The Lisle, The Langdon, The Core, New Village at Patchogue, and the Nassau or Suffolk property-manager placeholder.

NYBits stays `approved_with_conditions` for the four borough list pages and the Jump-to-page POST only.

## 6. What changes after approval

These edits are listed here. They are not done.

1. Delete `data/raw/scraped/long_island_buildings_raw.csv`.
2. Remove Nassau and Suffolk rows from `config/geographic_scope.csv`. Long Island City becomes a Queens neighborhood, not its own market group. Add New Jersey places inside the Times Square straight-line screen only as named candidates, with blank ZIP codes.
3. In `config/source_registry.csv`, mark The Lisle, The Langdon, The Core, New Village, and the Nassau or Suffolk placeholder as out of scope. Leave prohibited rows prohibited.
4. Set `config/settings.yaml` `current_phase` to Tier 0 complete / Tier 1 next, and remove the Long Island URL list from the active collection block.
5. Update `tests/test_validation.py` and `src/cleaning/normalize_locations.py` so they stop requiring Nassau, Suffolk, and a separate Long Island City market. Then re-run pytest.
6. Leave `notebooks/02_web_scraping.ipynb` on disk so the December 8 NYBits scrape can still be read. A later tier removes or isolates the Lisle and Langdon cells so a re-run cannot request those pages. That edit is not part of the file deletion above.

`data/raw/scraped/nybits_listings_raw.csv` is not overwritten.

The folder layout stays. New raw files still go in `data/raw/scraped/`. Cleaned rows go in `data/processed/`. Notebook names can be aligned with Tiers 1 through 6 in Tier 2, after the source list is approved. Renaming them now would split the December 8 scrape from its log.

### Column map for later cleaning

The NYBits file keeps its current headers until Tier 4. The target names are already in [PROJECT_PLAN.md](../PROJECT_PLAN.md): `monthly_rent`, `bedrooms`, `bathrooms`, `neighborhood`, `borough`, `amenities`, `collected_at`, `source_url`. `square_feet` stays blank on these rows. `sample_role` is `market`.

## 7. Risks

- Most rows have no square feet. Rent per square foot waits for a future size sample. Rent per bedroom is available for the 307 NYBits rows that are not studios. Studios stay out of that ratio.
- The Bronx has 5 rows. Staten Island has 0 from NYBits. New Jersey has 0. Small groups stay descriptive.
- Manhattan in the file is 260 rows against a review note of about 349. Filling that gap would be a new NYBits request. It needs its own approval.
- The 1,000 to 2,500 row goal depends on new permitted HTML sources. The goal is not a reason to invent rows.
- The deadline is December 15, 2026. The hour is still unknown.
- Re-running `notebooks/02_web_scraping.ipynb` would request The Lisle and The Langdon again. Do not re-run it.
- Tests currently require the old markets. They will fail on purpose when the geography file changes, and they get rewritten in the same edit.

## 8. Still open

- The Canvas deadline hour on December 15.
- The working New Jersey screen is straight-line distance from Times Square (40.7580, -73.9855), about 20 miles. A different Manhattan workplace replaces that point if you name one.

## Completion

Trey approved this report on December 9, 2026. The six edits in section 6 are done:

1. `data/raw/scraped/long_island_buildings_raw.csv` is deleted. `data/raw/scraped/nybits_listings_raw.csv` is unchanged.
2. Nassau and Suffolk rows are gone from `config/geographic_scope.csv`. Long Island City uses market group Queens. Nine New Jersey candidate cities are listed with blank ZIP codes.
3. The Lisle, The Langdon, The Core, New Village at Patchogue, and the Nassau or Suffolk placeholder are `out_of_scope` in `config/source_registry.csv`. Prohibited rows stay prohibited.
4. `config/settings.yaml` says `current_phase: tier_0_complete`. The Long Island URL list is removed.
5. `tests/test_validation.py` and `src/cleaning/normalize_locations.py` match the new geography. Pytest was re-run after the edit.
6. `notebooks/02_web_scraping.ipynb` is still on disk. Do not re-run it. It still contains The Lisle and The Langdon requests.

Tier 1 can look for new websites when Trey asks. Tier 1 does not request a closed site, and it does not build a scraper before the source list is approved.
