# Square-footage feasibility report

**Date:** December 9, 2026  
**Student:** Trey Parkes  
**Status:** Feasibility complete. Pass list approved December 9, 2026. Collection report: [sqft_passlist_collection_report.md](sqft_passlist_collection_report.md).

The graded notebook is [notebooks/source_research.ipynb](../notebooks/source_research.ipynb).  
`notebooks/web_scraping.ipynb` and `data/raw/scraped/nybits_listings_raw.csv` were not modified.

## Why this pass ran

Tier 3 left only **18** size-sample rows (Hoboken Point, Harbor 1500, The Roxy). That is too thin for a five-borough rent-per-square-foot comparison. Trey approved the Priority 1–2 shortlist of **12** sites for **feasibility testing only**.

## Method

Class notes sequence only:

1. `robots.txt` check
2. One HTML page per site with `urllib.request`, student User-Agent, 4 second pause
3. BeautifulSoup `html.parser` and `get_text()` scoring
4. Pass only when rent and square feet print on the **same** page
5. Record `observation_level`, `rent_type`, and approximate-size language
6. Stop on HTTP 403 / 429
7. Staten Island Urby: **one re-check only**, then stop

The live check ran on December 9, 2026, outside the notebooks. Its saved results are in the files listed below.

## Results

| Result | Count | Sources |
|---|---:|---|
| Pass (same-page rent + sqft) | 8 | Hamilton Cove, Oliver on the Hudson, Cast Iron Lofts, Willoughby, 461 Dean, Hearthstone, Silver Lake Apartments, The Juliana |
| Fail (403) | 3 | 295J, Modera Lofts, Staten Island Urby |
| Partial (rent, no sqft in HTML) | 1 | 685 First Avenue |

### Pass list detail

| Source | Market | Page | Observation level | Rent type | Approx size language |
|---|---|---|---|---|---|
| Hamilton Cove | Weehawken | floorplans | floorplan | total monthly leasing price | yes |
| Oliver on the Hudson | Jersey City | floorplans | floorplan | base rent | yes |
| Cast Iron Lofts | Jersey City | floorplans | floorplan | base rent | yes |
| Willoughby | Brooklyn | floor-plans | individual_unit | total monthly leasing price | no |
| 461 Dean | Brooklyn | availability | floorplan | total monthly leasing price | yes |
| Hearthstone | Queens (Astoria) | floorplans | floorplan | total monthly leasing price | yes |
| Silver Lake Apartments | Staten Island | floorplans | floorplan | listed rent | yes |
| The Juliana | Hoboken | floor-plans | individual_unit | total monthly leasing price | no |

### Failures / partials

| Source | Outcome | Action |
|---|---|---|
| 295J | HTTP 403 on floorplans | Do not collect. No second header |
| Modera Lofts | HTTP 403 on robots and page | Do not collect |
| Staten Island Urby | HTTP 403 on one allowed re-check | Do not request again |
| 685 First Avenue | HTTP 200, rent yes, sqft no in `get_text()` | Not on pass list |

## Evidence files

| File | Contents |
|---|---|
| `outputs/tables/sqft_candidate_inventory.csv` | Twelve shortlisted URLs |
| `outputs/tables/sqft_feasibility_checks.csv` | robots + one-page checks, samples, flags |
| `outputs/tables/sqft_feasibility_pass_list.csv` | Eight pass candidates for approval |

## Guardrails still in force

- No full collection until Trey approves the pass list
- Do not invent square feet for NYBits or any blank-size row
- Do not open prohibited listing platforms
- Avalon stays `pending_written_consent`
- Nassau and Suffolk stay out of scope

## Approval gate

Approve the eight-site pass list to authorize a later collection notebook. Or name which subset to keep. Cleaning still waits on the separate Tier 3 collection approval unless you change that gate.
