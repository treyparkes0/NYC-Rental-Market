# Tier 3 collection report

**Date:** December 9, 2026
**Status:** Waiting for collection approval before cleaning.

The graded collection notebook is `notebooks/03_additional_html_collection.ipynb`. The original NYBits scrape stays in `notebooks/02_web_scraping.ipynb`. The NYBits raw file was not overwritten.

## Square feet

Square feet were collected from floorplans and available-units HTML pages when the same page printed rent and size together.

| Source | Rows saved | With square feet | `market_and_size` |
|---|---:|---:|---:|
| Hoboken Point floorplans | 8 | 8 | 8 |
| Harbor 1500 floorplans | 9 | 9 | 9 |
| The Roxy available units | 1 | 1 | 1 |
| Glenwood search | 66 | 0 | 0 |
| **New HTML total** | **84** | **18** | **18** |
| NYBits (existing) | 401 | 0 | 0 |

Size-sample total on disk after this run: **18 rows**. That is enough for a small New Jersey building-level rent-per-square-foot chart. It is not enough for a five-borough square-foot comparison. Studios are included when the page prints them; The Roxy row is a studio with 500 sq ft.

Several Hoboken Point and Harbor 1500 floorplan cards had size and beds but no rent in HTML ("Contact Us"). Those cards were skipped so the size sample is not filled with blank rents.

## Files written

| File | Notes |
|---|---|
| `data/raw/scraped/hoboken_point_floorplans_raw.csv` | Weehawken size sample |
| `data/raw/scraped/harbor_1500_floorplans_raw.csv` | Weehawken size sample |
| `data/raw/scraped/the_roxy_available_units_raw.csv` | Jersey City unit-level size sample |
| `data/raw/scraped/glenwood_search_raw.csv` | Manhattan/Bronx market sample, no square feet |
| `data/raw/scraped/nybits_listings_raw.csv` | Unchanged |
| `outputs/tables/tier3_request_log.csv` | Request log |
| `outputs/tables/tier3_collection_summary.csv` | Counts |

## Method

Class notes sequence only: `urllib.request`, student User-Agent, 4 second pause, BeautifulSoup `html.parser`, card parse, `csv`. All four approved pages returned HTTP 200. No 403 retry.

## Approval gate

Approve these collected rows to start Tier 4 cleaning. Additional square-feet pages were collected after the pass-list approval; see [sqft_passlist_collection_report.md](sqft_passlist_collection_report.md). Cleaning waits until Trey approves the Tier 3 rows and the pass-list rows.
