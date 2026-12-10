# Tier 2 structure and scraper design

**Date:** December 9, 2026
**Status:** Waiting for design approval. No new collection request has been sent for Hoboken Point, Harbor 1500, The Roxy, or Glenwood.

## Square feet rule for this design

Square feet are required for the value story whenever an approved HTML page prints them.

They can come from a page that is not a classifieds listing card. Approved examples:

- a **floorplans** page
- an **available-units** page

The rent and the square feet must appear in regular HTML on that same page for the same unit or floor plan. BeautifulSoup `get_text()` has to see both. Do not invent a size. Do not paste a New Jersey size onto a NYBits row.

Studios stay in the project. When a studio floor plan prints a size, that row is a size-sample row.

## Original notebook, required

`notebooks/02_web_scraping.ipynb` stays in the project and in `FinalProject_Parkes.zip`.

It is the graded NYBits scrape. Tier 3 may add a markdown warning and disable The Lisle and The Langdon cells so a re-run cannot request Nassau pages. The NYBits cells stay.

## Notebook layout

| Notebook | Role |
|---|---|
| `01_source_discovery.ipynb` | Tier 1 research already run |
| `01_data_source_research.ipynb` | Earlier December 8 access checks. Keep for history |
| `02_web_scraping.ipynb` | **Required original NYBits scrape** |
| `03_additional_html_collection.ipynb` | Tier 3 collection for Hoboken Point, Harbor 1500, The Roxy, and Glenwood. Design stub only in Tier 2 |
| `04_data_cleaning.ipynb` | Tier 4. Renamed from the old cleaning placeholder |
| `05_exploratory_analysis.ipynb` | Tier 5 charts |
| `06_statistical_analysis.ipynb` | Tier 5 tests |
| `07_business_recommendations.ipynb` | Tier 6 |

All scrape, clean, chart, and statistics work stays visible in these notebooks. `src/` may hold geography lookups for tests. It does not replace the notebook cells.

## Folder layout

No new top-level project folder. Keep:

```text
data/raw/scraped/          # nybits_listings_raw.csv plus new raw CSVs
data/raw/supplemental/     # imports only, if used later
data/processed/            # cleaned table in Tier 4
notebooks/                 # graded work
documentation/             # tier reports and data dictionary
config/                    # geography, registry, settings
outputs/tables/            # request logs and matrices
outputs/figures/           # charts later
src/cleaning/              # geography helpers for tests
```

### Planned raw files after Tier 3

| File | Source | Sample role |
|---|---|---|
| `data/raw/scraped/nybits_listings_raw.csv` | NYBits | market only. Already exists. Do not overwrite |
| `data/raw/scraped/hoboken_point_floorplans_raw.csv` | Hoboken Point | market_and_size |
| `data/raw/scraped/harbor_1500_floorplans_raw.csv` | Harbor 1500 | market_and_size |
| `data/raw/scraped/the_roxy_available_units_raw.csv` | The Roxy | market_and_size |
| `data/raw/scraped/glenwood_search_raw.csv` | Glenwood | market. Square feet blank unless a tested page prints them |
| `outputs/tables/tier3_request_log.csv` | all new requests | one row per request |

## Per-source scrape design

Class method for every source: `urllib.request.Request`, student User-Agent, `urlopen`, `BeautifulSoup(..., "html.parser")`, `find_all` on repeated cards, `None` check before `get_text()`, regex for messy numbers, `try/except` inside the loop, `csv` for the raw file, 3 to 5 second pause. Stop on HTTP 403, HTTP 429, CAPTCHA wall, or login wall. No second header.

| Source | Allowed URL | Page kind | Fields expected in HTML | Square feet |
|---|---|---|---|---|
| NYBits | Four borough lists + Jump-to-page POST | `borough_list` | rent, beds, baths, address, neighborhood | Never on list pages. Leave blank |
| Hoboken Point | `https://hobokenpoint.com/floorplans/` | `floorplans` | rent, beds, baths, floor-plan size | Yes, from this floorplans page |
| Harbor 1500 | `https://harbor1500.com/floorplans/` | `floorplans` | rent, beds, baths, floor-plan size | Yes, from this floorplans page |
| The Roxy | `https://www.the-roxy.com/available-units` | `available_units` | unit, rent, beds, size | Yes, from this available-units page |
| Glenwood | `https://www.glenwoodnyc.com/search-result/` | `search_result` | rent, beds, location | No on the tested page. Leave blank |

One source failing does not discard rows already saved from another source.

## Data dictionary

See [data_dictionary.md](data_dictionary.md).

## What Tier 3 will show in the collection notebook

1. Markdown for each approved source.
2. The exact URL, headers, and pause.
3. The parse loop that builds rows.
4. A raw CSV write.
5. A count of rows with rent, with bedrooms or studio status, and with square feet.
6. A request log.

## Approval gate

Approve this design to authorize:

1. The notebook renames and the new collection notebook stub.
2. Tier 3 collection of the four approved pages above.
3. Keeping `02_web_scraping.ipynb` untouched as the NYBits evidence, aside from later disabling Nassau cells.

No Hoboken Point, Harbor 1500, The Roxy, or Glenwood collection request runs until this design is approved.
