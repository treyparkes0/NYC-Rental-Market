# NYC Rental Market Intelligence

Individual Hofstra project for Trey Parkes. A young professional who works in Long Island City is choosing where to rent: Long Island City, elsewhere in Queens, or Nassau/Suffolk. The scraped comparison uses rent per bedroom and advertised amenities. Nassau and Suffolk are compared with the Zillow ZORI index.

This folder is **Phase 2, recorded and waiting for review**. It does not collect listings. The grading standard is [RUBRIC.md](RUBRIC.md). The build order is [PROJECT_PLAN.md](PROJECT_PLAN.md).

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
| `config/geographic_scope.csv` | Starter list of neighborhoods and Long Island places. ZIP codes are blank on purpose |
| `config/source_registry.csv` | NYBits is `approved_with_conditions`. Other listing sites are prohibited or pending. ZORI, StreetEasy medians, and FirstMover are imports |
| `src/` | Python modules so the notebooks do not have to repeat the same functions |
| `notebooks/` | One notebook per stage. Scraping, cleaning, and analysis code come in later phases |
| `data/raw/scraped/` | Future raw scrape files |
| `data/raw/supplemental/` | Future published files, such as FirstMover, labeled as imports |
| `data/processed/` | Future cleaned table |
| `outputs/` | Future figures, tables, and written findings |
| `reports/` | Future Word report and PowerPoint |
| `submission/` | Future ZIP and PDFs |
| `tests/` | Checks geography, NYBits borough codes, and that NYBits is the only `approved_with_conditions` row |

## Geography in the reference file

- Long Island City is one row: borough Queens, county Queens, market group Long Island City.
- Other Queens neighborhoods use market group Queens.
- Nassau and Suffolk have an empty borough, `in_nyc` set to false, and their own market groups.
- ZIP codes are blank. A public ZIP file will be matched later. The file does not guess a ZIP from a neighborhood name.

`src/cleaning/normalize_locations.py` applies the same market-group rule in code. `classify_market("Queens", "Long Island City", "Queens")` returns `Long Island City`. NYBits codes `MN`, `QN`, `BK`, and `BX` map to Manhattan, Queens, Brooklyn, and the Bronx. An unknown place returns `None`.

## Sources

Recorded December 8, 2026. Listing pages have not been collected.

1. NYBits is the scrape, status `approved_with_conditions`. Only the four borough list pages and the page-jump POST are allowed.
2. StreetEasy, Zillow, Trulia, HotPads, Apartments.com, Craigslist, Apartment List, RentHop, Nooklyn, Rockrose, and Eagle Rock listing pages are `prohibited`.
3. Avalon is `pending_written_consent`.
4. ZORI ZIP, ZORI county, the StreetEasy median zip, and FirstMover are supplemental imports.
5. Sites whose terms were never cleared stay `pending_review` and are not collected.

## What is not in this phase

- No pages are requested.
- No listings are invented.
- Cleaning, metrics, charts, the report, and the slides are stubs that raise an error if called early.
- The statistical tests stay undecided until the NYBits sample exists.
- The scrape does not run until Phase 3 is approved.

## Next step

Review the Phase 2 record. Phase 3, the NYBits scrape, starts only after that approval.
