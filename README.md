# NYC and New Jersey Rental Market Intelligence

Individual Hofstra project for Trey Parkes. Due Tuesday, December 15, 2026.

A young professional who works in Manhattan is choosing where to rent. The choices are the five New York City boroughs and nearby New Jersey: Jersey City, Hoboken, Weehawken, and the other Hudson County cities in the file, plus Fort Lee. Nassau County and Suffolk County are out of scope.

The question is where that renter gets the most apartment for the money, and what the trade-off is by area and by size. The file is a cross-section collected from November 1 to December 10, 2026. It is not a trend, and it is not the whole market.

The grading standard is [RUBRIC.md](RUBRIC.md). The build plan is [PROJECT_PLAN.md](PROJECT_PLAN.md).

## Snapshot

Final table: `data/processed/listings_combined.csv` (14,436 rows, 54 columns).

| source_type | what it is | rows |
|---|---|---:|
| import | FirstMover NYC Open Data (StreetEasy-derived CSV) | 13,836 |
| scrape | HTML collected in this project | 600 |
| **total** | | **14,436** |

`in_main_model` is yes for 14,356 rows and no for 80. The 80 excluded rows are all scraped: `rent_basis_not_asking` 47 and `bedrooms_missing` 33. Those rows stay in the file.

Scraped rows by website, full file:

| source_name | rows | in the main model |
|---|---:|---|
| NYBits | 418 | yes |
| Glenwood | 66 | 33 yes, 33 no (`bedrooms_missing`) |
| Hamilton Cove | 19 | yes |
| Oliver on the Hudson | 18 | no (`rent_basis_not_asking`) |
| The Arabella | 12 | no (`rent_basis_not_asking`) |
| Cast Iron Lofts | 11 | no (`rent_basis_not_asking`) |
| Hearthstone | 10 | yes |
| Harbor 1500 | 9 | yes |
| Hoboken Point | 8 | yes |
| Willoughby | 8 | yes |
| Silver Lake Apartments | 6 | no (`rent_basis_not_asking`) |
| The Juliana | 6 | yes |
| The Biltmore | 6 | yes |
| 461 Dean | 2 | yes |
| The Roxy | 1 | yes |

FirstMover is 13,836 of 14,356 main-model rows (96.4 percent). NYBits New Jersey returned 20 cards on December 10, 2026, all Downtown Jersey City. After the within-file duplicate check, 16 of those rows were appended.

## How to run the notebooks

From this folder, in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
```

Open Jupyter from the project folder and run the notebooks in this order. `RUN_SCRAPE` stays `False`. Do not turn it on for a graded re-run unless you intend to request pages again.

| Order | Notebook | Needs `data/raw` |
|---|---|---|
| 1 | `notebooks/01_data_source_research.ipynb` | yes, for a full re-run |
| 2 | `notebooks/01_source_discovery.ipynb` | yes, for a full re-run |
| 3 | `notebooks/02_web_scraping.ipynb` | the saved NYBits file, if you re-open it; with `RUN_SCRAPE` False it does not request pages |
| 4 | `notebooks/03_nybits_nj_collection.ipynb` | yes |
| 5 | `notebooks/03_additional_html_collection.ipynb` | yes |
| 6 | `notebooks/03_square_footage_source_testing.ipynb` | yes |
| 7 | `notebooks/03_square_footage_collection.ipynb` | yes |
| 8 | `notebooks/03_append_new_listings.ipynb` | yes |
| 9 | `notebooks/04_data_cleaning.ipynb` | yes |
| 10 | `notebooks/04b_new_data_cleaning.ipynb` | yes |
| 11 | `notebooks/05_exploratory_analysis.ipynb` | no; reads `data/processed/listings_combined.csv` |
| 12 | `notebooks/06_statistical_analysis.ipynb` | no |
| 13 | `notebooks/07_business_findings.ipynb` | no |

Notebooks 01 through 04b read the gitignored files under `data/raw/`. Those files are on Trey's laptop and in the submission ZIP. They are not in git. Notebooks 05, 06, and 07 run from the processed file and the saved external benchmarks.

`urllib` is part of Python, so it is not listed in `requirements.txt`.

## Folder structure

| Path | What it holds |
|---|---|
| `notebooks/` | The graded work, in run order |
| `src/` | Shared lookups used by the tests. The scrape, cleaning, and analysis stay in the notebooks |
| `tests/` | Pytest checks |
| `config/` | Settings, geography, and `source_registry.csv` |
| `data/raw/scraped/` | Raw HTML scrapes (gitignored; in the ZIP) |
| `data/raw/supplemental/` | The FirstMover import (gitignored; in the ZIP) |
| `data/processed/` | `listings_combined.csv` |
| `data/external/` | StreetEasy November 2026 medians and HUD FY2026 fair market rents |
| `outputs/figures/` | Saved charts |
| `outputs/tables/` | Saved tables |
| `docs/` | Walkthroughs, sources, the ZIP checklist, and the report fact sheet |
| `documentation/` | Collection notes and the data dictionary |
| `requirements.txt` | Python packages |

Submission names, produced locally, not in this repository:

- `FinalProject_Parkes.zip`
- `Report_Parkes.pdf`
- `Presentation_Parkes.pdf`

## Headline findings

From `outputs/tables/headline_findings.csv`.

1. A comparable 1-bedroom in Jersey City rents about 38.8 percent ($1,882 a month) less than Manhattan, 95% CI -41.4 to -36.1 percent.
2. Brooklyn's 1-bedroom median is $3,300 versus Manhattan's $4,845, which is $18,540 a year at the medians (n=1,676).
3. Among High-confidence sized 1-bedrooms, Queens provides 250.3 square feet per $1,000 of rent, against 129.4 in Manhattan, at median sizes of 700 and 706 square feet.
4. Scraped listings rent about 22.8 percent more than FirstMover listings after area, bedrooms, and bathrooms are held constant, 95% CI 18.4 to 27.3 percent.
5. The High-confidence 1-bedroom markets under $3,000 are Queens, median $2,750 (n=866), and the Bronx, median $2,572.50 (n=174).

## Limitations

- The dates are one snapshot, November 1 to December 10, 2026. There is no trend in this file.
- FirstMover is 96.4 percent of the main model. Scraped New Jersey is thin. NYBits contributed 20 New Jersey cards, all Downtown Jersey City.
- FirstMover listings originate from StreetEasy, so agreement with the StreetEasy November 2026 medians is expected and is not an independent check.
- Square feet exist only on the size sample. The sized Manhattan 1-bedroom median is $5,595, above the $4,845 median for all Manhattan 1-bedrooms.
- Commute time is not measured.
- Twelve rows print 0 bathrooms and stay in the model. Eight rows have an implausible high bathroom count. Dropping those eight does not move a key area percent by 1 point.
- Rows are asking rents and floor plans, not signed leases.

StreetEasy listing pages, Zillow listing pages, and the other prohibited listing sites were not scraped. Nassau and Suffolk, including the old Zillow ZORI files, are not inputs to this question.
