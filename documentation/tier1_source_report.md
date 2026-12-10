# Tier 1 source discovery report

**Date:** December 9, 2026
**Student:** Trey Parkes
**Status:** Approved on December 9, 2026. Trey approved NYBits, Hoboken Point, Harbor 1500, The Roxy, and Glenwood. No full collection scraper for the new sites has been built yet. The original notebook `notebooks/02_web_scraping.ipynb` stays.

The graded notebook is [notebooks/01_source_discovery.ipynb](../notebooks/01_source_discovery.ipynb). The check tables are in `outputs/tables/`.

## What Tier 1 did

1. Left the December 8 prohibited listing platforms closed. They were not requested again.
2. Kept NYBits as the approved market sample.
3. Checked new New Jersey building pages and several NYC landlord pages with the class method: `urllib.request`, student User-Agent, 4 second pause, BeautifulSoup `html.parser`.
4. Scored rent, beds, and square feet from `get_text()` only.
5. Read robots.txt and, where linked, terms or legal pages.
6. Stopped on HTTP 403. No second header was tried.

## Ranked recommendation

| Rank | Source | Ask | Why |
|---|---|---|---|
| 1 | NYBits | Keep | Already collected. Rent and beds. No square feet |
| 2 | Hoboken Point floorplans | Approve for size sample | Weehawken. Rent, beds, baths, and square feet in HTML. Greystar terms allow personal non-commercial copying. No scrape/robot ban wording found in the fetched terms HTML. robots.txt allows `/floorplans/` |
| 3 | Harbor 1500 floorplans | Approve for size sample | Weehawken. Same field pattern and same Greystar terms family |
| 4 | The Roxy available units | Approve only after a terms decision | Jersey City. Unit number, rent, beds, and square feet in HTML. Squarespace robots allow the page |
| 5 | Glenwood search | Optional market-sample only | Rent and beds in HTML. No square feet on the tested pages |
| — | Rudin Residential | Do not collect | Building page has rent and SF, but terms ban harvesting information from the site |
| — | Related Rentals | Do not collect | Terms ban scrape attempts |
| — | TF Cornerstone | Do not collect under class method | HTTP 200, no rent in static HTML |
| — | The Lively | Do not collect | HTTP 403 |
| — | Staten Island Urby | Do not collect via urllib | Prospect portal HTTP 403. urby.com returned a short blocked shell. Staten Island stays at zero for now |

## Evidence files

| File | Contents |
|---|---|
| `outputs/tables/tier1_source_checks.csv` | robots and page checks, field presence, samples |
| `outputs/tables/tier1_terms_checks.csv` | terms and policy wording |
| `outputs/tables/tier1_source_matrix.csv` | approval matrix |
| `config/source_registry.csv` | updated statuses |

## Notes that matter for approval

- Hoboken Point and Harbor 1500 HTML sources include the word `captcha` in a form script. The pages still returned HTTP 200, and rent plus square feet were present in BeautifulSoup `get_text()`. That is not the same as an HTTP 403 block.
- Greystar terms do not grant a blank check for automated collection. They authorize personal, non-commercial copying of site materials and do not use scrape/robot/crawl/harvest wording in the fetched HTML. Collection still waits for Trey's yes.
- A building page is that building, not the whole city. If only a few New Jersey buildings are approved, the report will say so.
- Closed platforms stay closed.

## Estimated collection potential if the top New Jersey pages are approved

- NYBits market sample: 401 rows already on disk.
- Hoboken Point and Harbor 1500: floorplan-level size-sample rows, likely dozens rather than hundreds.
- The Roxy: unit-level size-sample rows, smaller than NYBits.
- Together that still may sit under the 1,000-row goal. The goal is not a reason to invent rows or to open a prohibited site.

## Approval decision

Trey approved all recommended candidates on December 9, 2026:

1. Keep NYBits.
2. Collect Hoboken Point and Harbor 1500 for the size sample.
3. Collect The Roxy for the size sample.
4. Collect Glenwood as a market-sample add-on without square feet.

Square feet stay blank on NYBits and Glenwood. Hoboken Point, Harbor 1500, and The Roxy supply rows that already include rent, bedrooms, and square feet on the same HTML page. Those rows are stacked with the NYBits listings. They are not used to invent sizes on NYBits addresses.

`notebooks/02_web_scraping.ipynb` remains required in the project and in the ZIP.

Tier 2 can design the notebook layout next.
