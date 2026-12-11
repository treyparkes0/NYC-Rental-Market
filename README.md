# NYC and New Jersey Rental Market Intelligence

Individual Hofstra project for Trey Parkes. A young professional who works in Manhattan is choosing where to rent: one of the five NYC boroughs, or a nearby New Jersey place. The market sample uses rent and rent per bedroom. Rent per square foot is calculated only when the same HTML page prints the rent and the square feet. Nassau and Suffolk are out of scope.

The plan was reset on December 9, 2026. **Tier 3 is waiting for collection approval.** See [documentation/tier3_collection_report.md](documentation/tier3_collection_report.md). The original scrape notebook `notebooks/02_web_scraping.ipynb` stays in the project. The grading standard is [RUBRIC.md](RUBRIC.md). The build order is [PROJECT_PLAN.md](PROJECT_PLAN.md).

Working due date: Tuesday, December 15, 2026. The deadline hour is still needed. Late work in the rubric is 4% per hour.

Submission names:

- `FinalProject_Parkes.zip`
- `Report_Parkes.pdf`
- `Presentation_Parkes.pdf`

`FinalProject_Parkes.zip` must include the notebooks, `src/`, the raw scraped CSV files in `data/raw/scraped/`, any supplemental files, and the cleaned table in `data/processed/`. `.gitignore` keeps those data files out of git because they can get large. The ZIP still includes them. The archive leaves out the virtual environment, caches, and credentials.

## Setup

From this folder, in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
```

Open the notebooks in Jupyter after the install. The five notebooks are placeholders. They print a phase message and do not contact a website.

`urllib` is part of Python, so it is not listed in `requirements.txt`. The scraping notebook will use it the same way as the class notes.

## What each major file is for

| File | Purpose |
|---|---|
| `AGENTS.md` | Rules for future work in this project: phase gates, scraping limits, geography |
| `PROJECT_PLAN.md` | Research question, phases, calendar, and deliverables |
| `RUBRIC.md` | The class assignment text and how this project maps to the 75/25 grade |
| `README.md` | How to set up the project and what the folders mean |
| `requirements.txt` | Python packages for notebooks, tables, charts, tests, and models |
| `.gitignore` | Keeps the virtual environment, caches, secrets, and raw data files out of git. The submission ZIP still includes the raw and cleaned data |
| `.env.example` | Example User-Agent and delay. Copy to `.env` only if you want those settings locally |
| `.cursor/rules/project.mdc` | Short always-on reminder of the same project rules |
| `config/settings.yaml` | Paths, request delay, and rent/size bounds used later as flags, not as automatic deletions |
| `config/geographic_scope.csv` | Five boroughs and nine New Jersey candidate cities. ZIP codes are blank on purpose |
| `config/source_registry.csv` | NYBits stays `approved_with_conditions`. Closed listing sites stay prohibited. Nassau and Suffolk sources are `out_of_scope` |
| `src/` | Shared lookups used by the tests. The scrape, cleaning, and analysis stay in the notebooks |
| `notebooks/` | The graded work. Keep `02_web_scraping.ipynb`. Additional HTML collection is `03_additional_html_collection.ipynb` |
| `data/raw/scraped/` | Future raw scrape files |
| `data/raw/supplemental/` | Future published files, such as FirstMover, labeled as imports |
| `data/processed/` | Future cleaned table |
| `outputs/` | Future figures, tables, and written findings |
| `reports/` | Future Word report and PowerPoint |
| `submission/` | Future ZIP and PDFs |
| `tests/` | Checks geography, NYBits borough codes, and that NYBits is the only `approved_with_conditions` row |

## Geography in the reference file

- The five boroughs are in scope. Staten Island may have zero collected rows. Long Island City is a Queens neighborhood.
- Nine New Jersey candidate cities are in the file. They use the Times Square straight-line screen in the project plan. They are not collected yet.
- ZIP codes stay blank until a page or a reviewed file provides them.
- NYBits codes `MN`, `QN`, `BK`, and `BX` map to Manhattan, Queens, Brooklyn, and the Bronx.

`src/cleaning/normalize_locations.py` maps Long Island City to Queens. Nassau and Suffolk return no market group.

## Sources

Recorded December 8, 2026, then narrowed on December 9, 2026.

`evidence_status` in `config/source_registry.csv` is `recorded` when the terms and robots check was written down, and `missing` when that evidence was not recorded. Oliver on the Hudson, Cast Iron Lofts, Willoughby, 461 Dean, Hearthstone, Silver Lake Apartments, and The Juliana are also marked `missing`.

1. NYBits list pages for Manhattan, Queens, Brooklyn, and the Bronx stay. The raw file is `data/raw/scraped/nybits_listings_raw.csv`. Do not overwrite it.
2. The NYBits New Jersey list page, `https://www.nybits.com/search/new_jersey-rentals.html`, was approved on December 10, 2026. The raw file is `data/raw/scraped/nybits_nj_raw.csv`. Robots.txt for that day is `documentation/nybits_robots_2026-12-10.txt`. The page has no query string, so `/search/*?*` does not apply. Later pages that only exist as a query string or a Jump-to-page POST were not requested.
3. StreetEasy, Zillow listings, Trulia, HotPads, Apartments.com, Craigslist, Apartment List, RentHop, Nooklyn, Rockrose, Eagle Rock, and Equity stay `prohibited`.
4. StreetEasy median asking rent for All, Studio, OneBd, and TwoBd is a November 2026 benchmark in `data/external/streeteasy_median_asking_rent_2026_11.csv`. It is not added to the listing file. FirstMover listings originate from StreetEasy, so this file is not an independent check of FirstMover.
5. HUD FY2026 Fair Market Rents for the New York, Jersey City, Newark, and Bergen-Passaic metros are in `data/external/hud_fy2026_fmr_four_metros.csv`. They are 40th-percentile gross rents, and gross rent includes utilities. They are not added to the listing file.
6. Avalon is `pending_written_consent`.
7. The Lisle, The Langdon, The Core, New Village, and the Nassau or Suffolk placeholder are `out_of_scope`. The Long Island raw file was removed on December 9, 2026.
8. A new source waits for terms, robots.txt, and Trey's approval. Sites still marked `pending_review` are not collected.

## What this tier does not do

- The December 10 New Jersey list page is the added scrape. Other new pages still wait for approval.
- No listings are invented.
- Cleaning, charts, the report, and the slides wait until their own tiers.
- The statistical tests stay undecided until the sample is known.

## Next step

Review [documentation/tier3_collection_report.md](documentation/tier3_collection_report.md). Tier 4 cleaning starts only after that collection is approved.
