# Square-footage pass-list collection report

**Date:** December 9, 2026  
**Student:** Trey Parkes  
**Status:** Collection finished for the approved eight-site pass list. Waiting for row approval before cleaning.

The graded notebook is [notebooks/03_square_footage_collection.ipynb](../notebooks/03_square_footage_collection.ipynb).  
Feasibility evidence stays in [notebooks/03_square_footage_source_testing.ipynb](../notebooks/03_square_footage_source_testing.ipynb) and [documentation/sqft_feasibility_report.md](sqft_feasibility_report.md).  
`notebooks/02_web_scraping.ipynb` and `data/raw/scraped/nybits_listings_raw.csv` were not modified.

## Approval that unlocked this run

Trey approved the next phase after the feasibility pass. The eight same-page rent+sqft sites were collected. 295J, Modera Lofts, Staten Island Urby, and 685 First Avenue were not requested.

## Method

Class notes sequence only: `urllib.request`, student User-Agent, 4 second pause, BeautifulSoup `html.parser`, card parse, `csv`.

- Greystar-style: `a.jd-fp-floorplan-card`
- Willoughby: `div.unit-template`
- The Juliana: `div.mt_list_row`

A card is saved only when rent and square feet both appear in that card's `get_text()`. Stop on HTTP 403 / 429. No second header.

Live script: `outputs/tables/_sqft_passlist_collect.py`

## Rows saved

| Source | Market | Rows with rent+sqft | Output file |
|---|---|---:|---|
| Hamilton Cove | Weehawken | 19 | `hamilton_cove_floorplans_raw.csv` |
| Oliver on the Hudson | Jersey City | 18 | `oliver_on_the_hudson_floorplans_raw.csv` |
| Cast Iron Lofts | Jersey City | 11 | `cast_iron_lofts_floorplans_raw.csv` |
| Willoughby | Brooklyn | 8 | `willoughby_floor_plans_raw.csv` |
| 461 Dean | Brooklyn | 2 | `461_dean_availability_raw.csv` |
| Hearthstone | Queens | 10 | `hearthstone_floorplans_raw.csv` |
| Silver Lake Apartments | Staten Island | 6 | `silver_lake_floorplans_raw.csv` |
| The Juliana | Hoboken | 6 | `the_juliana_floor_plans_raw.csv` |
| **Pass-list total** |  | **80** |  |

Earlier Tier 3 size sample (Hoboken Point, Harbor 1500, The Roxy): **18** rows.  
Combined size sample on disk after this run: **about 98** rows. NYBits still has no square feet.

## Evidence files

| File | Contents |
|---|---|
| `outputs/tables/sqft_passlist_request_log.csv` | Request log |
| `outputs/tables/sqft_passlist_collection_summary.csv` | Counts |
| `data/raw/scraped/*_raw.csv` for the eight sources | Raw size-sample rows |

## Notes

- Floorplan cards with size but no rent were skipped.
- Several Greystar-family pages flag approximate / rendering language. Those rows keep `square_feet_is_approximate=yes`.
- Willoughby and The Juliana are unit-level. The others are floorplan-level.
- Silver Lake now gives Staten Island size-sample rows. NYBits still contributed zero Staten Island market rows.

## Approval gate

Approve these collected rows (together with the Tier 3 files) to start cleaning. Or name any source to drop before Tier 4.
