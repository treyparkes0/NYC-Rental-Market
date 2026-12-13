# Expansion collection report (FirstMover + Biltmore + Arabella)

**Date:** December 9, 2026  
**Status:** Earlier interim report. It was written on December 9, 2026, before the New Jersey additions and the final cleaning, so the cleaning counts below are from that stage. The final counts are 14,436 combined rows and 600 scrape rows, shown in `notebooks/data_cleaning.ipynb`.

## What was collected

| Source | Type | Method | Rows saved | With rent+sqft |
|---|---|---|---:|---:|
| FirstMover Nov 2026 CSV | **import** | Published CSV download (`urllib` + save file) | 14,243 raw | 4,052 in raw file |
| The Biltmore floorplans | **scrape** | `urllib` + BeautifulSoup Greystar cards | 6 | 6 |
| The Arabella floor-plans | **scrape** | `urllib` + BeautifulSoup | 12 | 12 |

NYBits raw file untouched. Apartments.com / RentCafe / StreetEasy listing pages were not requested.

## Cleaning after expansion

`data/processed/listings_cleaned.csv` now includes scrape + import rows with `source_type`.

| Metric | Value |
|---|---:|
| Total cleaned rows | 13,657 |
| Scrape rows | 583 at this stage (600 in the final file) |
| Import rows (in-scope FirstMover) | rest |
| Size sample (all) | 3,467 |
| Size sample from scrapes only | ~116 |
| Size sample from import | rest of size sample |

FirstMover rows use `listing_url = https://www.firstmovernyc.com/open-data`. StreetEasy provenance URLs are **not requested**. Notes flag `import_do_not_request_streeteasy_url`.

Arabella rows carry `pricing_note = site_warns_rates_may_be_lease_installments`.

## Files

| File | Role |
|---|---|
| `data/raw/supplemental/firstmover_nyc_2026_11_raw.csv` | Import raw |
| `data/raw/scraped/the_biltmore_floorplans_raw.csv` | Scrape raw |
| `data/raw/scraped/the_arabella_floor_plans_raw.csv` | Scrape raw |
| `outputs/tables/expansion_request_log.csv` | Request log |
| `outputs/tables/expansion_collection_summary.csv` | Counts |
| `data/processed/listings_cleaned.csv` | Updated cleaned table |

## Analysis rule for Tier 5

Keep scrape and import separable in charts (`source_type`). The graded scrape story stays the HTML sample. FirstMover is supplemental market context and size coverage, especially Manhattan and the Bronx.
