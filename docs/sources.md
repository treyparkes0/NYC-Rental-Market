# Sources

Approval and evidence come from `config/source_registry.csv`. `evidence_status` is copied as stored. A value of `missing` is left missing. Row counts are from `data/processed/listings_combined.csv`. A source with 0 rows was not added to that file.

## Request settings for HTML collection

User-Agent, from `web_scraping.ipynb` and `data_collection.ipynb`:

`HofstraStudentRentalResearch/1.0 (Trey Parkes; educational project; contact via Hofstra course)`

Pause: `PAUSE_SECONDS = 4` (4 seconds between requests). Stop on HTTP 403, HTTP 429, a CAPTCHA, or a login wall. Do not send a second header. `RUN_SCRAPE` stays `False`.

## FirstMover, StreetEasy, and HUD

**FirstMover NYC Open Data.** Import, not a scrape. 13,836 rows, `source_type` `import`, `source_name` `FirstMover NYC Open Data`. Open-data page recorded in the registry: `https://www.firstmovernyc.com/open-data`. The November 2026 file URL recorded in `outputs/tables/expansion_request_log.csv` and in `outputs/tables/_collect_approved_expansion.py` is `https://raw.githubusercontent.com/benfwalla/firstmover-open-data-project/main/public/data/2026-11.csv`. Listings originate from StreetEasy. StreetEasy listing URLs in the raw file were not copied into the analysis file and were not opened. The phase brief for this project identifies that GitHub dataset as MIT-licensed. This repository does not contain a separate license file, so that license line is not copied from a local license text.

**StreetEasy median asking rent, November 2026.** Benchmark only, not listing rows. Local file: `data/external/streeteasy_median_asking_rent_2026_11.csv`. Registry URLs are the four published zip files on Amazon S3 for All, Studio, OneBd, and TwoBd. Borough medians only. Because FirstMover originates from StreetEasy, agreement with this file is expected and is not an independent check. StreetEasy listing pages stay `prohibited`, and `evidence_status` for the listing-page row is `missing`.

**HUD FY2026 Fair Market Rents.** Benchmark only. Registry URL: `https://www.huduser.gov/portal/datasets/fmr/fmr2026/FY26_FMRs.xlsx`. Local workbook: `data/external/FY26_FMRs.xlsx`. The four-metro extract used in the charts is `data/external/hud_fy2026_fmr_four_metros.csv` (New York, Jersey City, Newark, Bergen-Passaic). These are 40th-percentile gross rents, and gross rent includes utilities. `evidence_status` is `recorded`.

NYBits New Jersey is a separate registry row. Its 16 kept rows are stored under `source_name` NYBits, all Jersey City. They are inside the NYBits count of 418, not a second source name.

## Registry

| Source | Permission | Evidence | Rows in combined file | URL pattern |
|---|---|---|---:|---|
| NYBits | approved_with_conditions | recorded | 418 | https://www.nybits.com/search/manhattan-rentals.html  ;  https://www.nybits.com/search/queens-rentals.html  ;  https://www.nybits.com/search/brooklyn-rentals.html  ;  https://www.nybits.com/search/bronx-rentals.html |
| StreetEasy | prohibited | missing | 0 | https://streeteasy.com/ |
| StreetEasy median asking rent | supplemental | recorded | 0 | https://streeteasy-market-data-download.s3.amazonaws.com/rentals/All/medianAskingRent_All.zip  ;  https://streeteasy-market-data-download.s3.amazonaws.com/rentals/Studio/medianAskingRent_Studio.zip  ;  https://streeteasy-market-data-download.s3.amazonaws.com/rentals/OneBd/medianAskingRent_OneBd.zip  ;  https://streeteasy-market-data-download.s3.amazonaws.com/rentals/TwoBd/medianAskingRent_TwoBd.zip |
| Apartments.com | prohibited | missing | 0 | https://www.apartments.com |
| Craigslist | prohibited | missing | 0 | https://newyork.craigslist.org/search/apa |
| Zillow | prohibited | missing | 0 |  |
| Zillow ZORI ZIP | supplemental | recorded | 0 | https://files.zillowstatic.com/research/public_csvs/zori/Zip_zori_uc_sfrcondomfr_sm_month.csv |
| Zillow ZORI county | supplemental | recorded | 0 | https://files.zillowstatic.com/research/public_csvs/zori/County_zori_uc_sfrcondomfr_sm_month.csv |
| Trulia | prohibited | missing | 0 |  |
| HotPads | prohibited | missing | 0 |  |
| Apartment List | prohibited | missing | 0 |  |
| RentHop | prohibited | missing | 0 |  |
| Nooklyn | prohibited | missing | 0 |  |
| Rockrose | prohibited | missing | 0 |  |
| Eagle Rock | prohibited | missing | 0 |  |
| Avalon | pending_written_consent | missing | 0 | https://www.avaloncommunities.com/new-york/ |
| FirstMover NYC Open Data | supplemental | recorded | 13836 | https://www.firstmovernyc.com/open-data |
| TF Cornerstone | pending_review | missing | 0 | https://tfc.com/availabilities |
| Glenwood | approved_with_conditions | recorded | 66 | https://www.glenwoodnyc.com/search-result/ |
| Related Rentals | prohibited | recorded | 0 | https://www.relatedrentals.com |
| Two Trees | pending_review | missing | 0 | https://www.twotreesny.com/ |
| Equity Apartments | prohibited | missing | 0 | https://www.equityapartments.com |
| StuyTown | pending_review | missing | 0 | https://www.stuytown.com/ |
| Queens apartment community | pending_review | missing | 0 | to be identified |
| Nassau or Suffolk property manager | out_of_scope | missing | 0 | to be identified |
| The Lisle | out_of_scope | recorded | 0 | https://thelisle.com/floorplans/  ;  https://thelisle.com/amenities/ |
| The Langdon | out_of_scope | recorded | 0 | https://www.thelangdonli.com/availability |
| The Core | out_of_scope | missing | 0 |  |
| New Village at Patchogue | out_of_scope | missing | 0 |  |
| Hoboken Point | approved_with_conditions | recorded | 8 | https://hobokenpoint.com/floorplans/ |
| Harbor 1500 | approved_with_conditions | recorded | 9 | https://harbor1500.com/floorplans/ |
| The Roxy | approved_with_conditions | missing | 1 | https://www.the-roxy.com/available-units |
| Rudin Residential | prohibited | recorded | 0 | https://www.rudinresidential.com/properties/availability |
| The Lively | blocked | missing | 0 | https://www.thelivelyapartments.com/floorplans |
| Staten Island Urby | blocked | missing | 0 | https://statenislandurby.prospectportal.com/staten-island/staten-island-urby/conventional/ |
| Hamilton Cove | approved_with_conditions | recorded | 19 | https://hamiltoncoveapts.com/floorplans/ |
| Oliver on the Hudson | approved_with_conditions | missing | 18 | https://oliveronthehudson.com/floorplans/ |
| 295J | blocked | missing | 0 | https://www.liveat295j.com/floorplans |
| Modera Lofts | blocked | missing | 0 | https://www.moderalofts.com/jersey-city-nj-apartments/modera-lofts/conventional/ |
| Cast Iron Lofts | approved_with_conditions | missing | 11 | https://castironlofts.com/floorplans/ |
| Willoughby | approved_with_conditions | missing | 8 | https://www.willoughbybk.com/floor-plans/ |
| 461 Dean | approved_with_conditions | missing | 2 | https://461dean.com/availability/ |
| Hearthstone | approved_with_conditions | missing | 10 | https://hearthstoneastoria.com/floorplans/ |
| Silver Lake Apartments | approved_with_conditions | missing | 6 | https://silverlakeapts.com/floorplans/ |
| 685 First Avenue | pending_review | missing | 0 | https://685first.com/availability |
| The Juliana | approved_with_conditions | missing | 6 | https://www.thejulianaapartments.com/floor-plans/ |
| The Biltmore | approved_with_conditions | missing | 6 | https://thebiltmoreny.com/floorplans/ |
| The Arabella | approved_with_conditions | missing | 12 | https://www.arabellabx.com/floor-plans/ |
| NYBits New Jersey | approved_with_conditions | recorded | 0 | https://www.nybits.com/search/new_jersey-rentals.html |
| HUD FY2026 Fair Market Rents | supplemental | recorded | 0 | https://www.huduser.gov/portal/datasets/fmr/fmr2026/FY26_FMRs.xlsx |

Zillow ZORI files are in the registry as old supplemental imports for Nassau and Suffolk. They contributed 0 rows to `listings_combined.csv` and are not inputs to this question.

