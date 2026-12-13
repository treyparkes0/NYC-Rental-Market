# Data dictionary

Raw rows from new approved sources use these column names. The existing NYBits file keeps its December 8 headers until Tier 4 maps them.

| Field | Type | Required | Rule |
|---|---|---|---|
| `listing_id` | text | yes | Unique inside the raw file. Built from source, unit or floor plan, and rent when needed |
| `source_name` | text | yes | `NYBits`, Tier 3 HTML sources, and approved pass-list buildings |
| `listing_url` | text | yes | The HTML page that was requested |
| `page_kind` | text | yes | `borough_list`, `floorplans`, `available_units`, or `search_result` |
| `property_name` | text | when printed | Building or community name |
| `unit_identifier` | text | when printed | Unit number or floor-plan code |
| `borough` | text | when known | NYC borough, else blank |
| `neighborhood` | text | when printed | Keep source text |
| `city` | text | when printed | Example: Weehawken, Jersey City |
| `state` | text | when known | `NY` or `NJ` |
| `zip_code` | text | when printed | Blank if missing. Never invent |
| `latitude` | number | when printed | Blank if missing |
| `longitude` | number | when printed | Blank if missing |
| `monthly_rent` | text then number | when printed | Store raw text in the raw file. Tier 4 converts to a number |
| `bedrooms` | text then number | when printed | Studio stays studio or 0 after cleaning |
| `bathrooms` | text then number | when printed | Blank if missing |
| `square_feet` | text then number | when printed | Blank if missing. Never invent |
| `property_type` | text | when printed | Apartment, studio, and so on |
| `availability_date` | text | when printed | Blank if missing |
| `amenities` | text | when printed | Unknown stays blank, not "no" |
| `listing_description` | text | when printed | Optional |
| `collected_at` | timestamp | yes | When the page was requested |
| `market_group` | text | later | Filled in cleaning from geography rules |
| `sample_role` | text | yes | `market` or `market_and_size` |
| `in_market_sample` | boolean | yes | True when monthly rent parsed |
| `in_size_sample` | boolean | yes | True when rent and square feet both parsed from the same page |
| `affordability_tier` | text | when rent present | Budget-conscious / Moderate / Mid-range / Higher-end / Premium |
| `rent_per_bedroom` | number | when beds ≥ 1 | Blank for studios |
| `rent_per_square_foot` | number | size sample only | Blank when square feet missing |
| `outlier_rent_flag` / `outlier_sqft_flag` | text | yes | `yes` or `no`. Flags do not delete rows |
| `duplicate_flag` | text | yes | Exact-key repeats. Kept |
| `keep_row` | text | yes | `yes` when rent parsed |

## Sample roles

| `sample_role` | When |
|---|---|
| `market` | Rent is present. Square feet are missing |
| `market_and_size` | Rent and square feet are both printed on the same HTML page for that unit or floor plan. Also counts in market charts |

A floorplans page or an available-units page is a valid square-feet source. It does not have to be a classifieds listing card. The rent and the square feet still have to appear together on that HTML page for the same unit or floor plan.

## NYBits map in Tier 4

| NYBits column | Target |
|---|---|
| `rent` | `monthly_rent` |
| `beds` | `bedrooms` |
| `baths` | `bathrooms` |
| `address` | kept as address text; also feeds location cleaning |
| `neighborhood` | `neighborhood` |
| `borough_code` | `borough` through `borough_from_nybits_code` |
| `amenity_text` | `amenities` |
| `collected_at` | `collected_at` |
| `source_url` | `listing_url` |
| square feet | blank |
| `sample_role` | `market` |

The December 10 New Jersey raw file, `data/raw/scraped/nybits_nj_raw.csv`, uses those same twelve columns. `borough_code` on that page is `NJ`. `neighborhood` is the place name printed on the card. `Downtown Jersey City` is mapped to Jersey City in cleaning, using the city's 2021 Master Plan Vision (Downtown is ward E). Names that are not in the Phase 2 New Jersey map stay out of the combined file.

The NYBits Jump-to-page session marker is removed from `listing_url` in `listings_combined.csv` and `listings_cleaned.csv`, and from the URL column in `outputs/tables/append_request_log.csv` and `outputs/tables/phase3_request_log.csv`. The token is a temporary server session copied from the Jump-to-page form action. It is not part of the listing. The raw NYBits files are not rewritten.

`bedrooms_missing_flag` is `yes` when `bedrooms` is blank, and `no` otherwise. Blank bedrooms are not filled with zero.

## External benchmarks

These files are not rows in `listings_combined.csv`.

| File | What it is |
|---|---|
| `data/external/streeteasy_median_asking_rent_2026_11.csv` | StreetEasy median asking rent for November 2026 only, five boroughs, bedroom bands All, Studio, OneBd, and TwoBd. Accessed December 10, 2026. FirstMover listings originate from StreetEasy, so this is not an independent check of FirstMover. |
| `data/external/FY26_FMRs.xlsx` | HUD FY2026 Fair Market Rent workbook. Accessed December 10, 2026. |
| `data/external/hud_fy2026_fmr_four_metros.csv` | Studio, 1-bedroom, and 2-bedroom FMRs for the New York, Jersey City, Newark, and Bergen-Passaic metros. These are 40th-percentile gross rents, and gross rent includes utilities. |

## Snapshot window

Every row in `listings_combined.csv` belongs to the November–December 2026 snapshot. Scraped `collected_at` values are in December 2026. FirstMover `collected_at` values are the November 2026 file's listing times.

## Columns in listings_combined.csv

These 54 columns are the saved analysis file, in file order. `monthly_rent`, `bedrooms`, `square_feet`, and `log_monthly_rent` are numbers. `source_type`, `state`, and the other place and flag fields are text labels. A few other measurements are numbers because the page printed a number. Blank means the source did not print that fact. Do not fill a blank with zero or with a value from another listing.

| Column | Type | Meaning |
|---|---|---|
| `listing_id` | text | Id for the row in the combined file |
| `source_name` | text | Website or published file that supplied the row |
| `source_type` | text | `scrape` for HTML collected in this project, or `import` for the FirstMover CSV |
| `source_segment` | text | Which approved collection the row came from |
| `listing_url` | text | Page that was requested. Many rows share one list page or one floor-plan page. Session tokens are removed |
| `page_kind` | text | `borough_list`, `floorplans`, `available_units`, `search_result`, or the open-data page |
| `property_name` | text | Building or community name when the page printed one |
| `unit_identifier` | text | Unit number or floor-plan code when the page printed one |
| `address` | text | Address text kept from the source |
| `building_id` | text | Normalized address used to group units in the same building. Blank when the address was blank |
| `borough` | text | NYC borough. Blank on New Jersey rows |
| `neighborhood` | text | Neighborhood text from the source. Blank when the page did not print one |
| `city` | text | City name. New Jersey rows use the city. Some NYC rows say New York |
| `state` | text | `NY` or `NJ` |
| `zip_code` | number | ZIP when the source printed one. Blank if missing. Never invented. The file stores it as a number when it is present |
| `monthly_rent_raw` | text | Rent text before it was parsed |
| `monthly_rent` | number | Parsed monthly rent in dollars |
| `rent_is_range` | text | `yes` when the page printed a rent range and the row stores the midpoint |
| `rent_basis` | text | `listed`, `total_monthly`, `base`, `starting_rent`, or `range_midpoint` |
| `in_main_model` | text | `yes` for asking-rent rows that keep bedrooms and a known place. `no` rows stay in the file |
| `main_model_reason` | text | Blank when `in_main_model` is `yes`. Short reason when `no`, such as `rent_basis_not_asking`, `bedrooms_missing`, or `nj_city_unknown` |
| `bedrooms_raw` | text | Bedroom text from the source |
| `bedrooms` | number | Parsed bedroom count. A studio is 0. A blank stays blank and is not filled with zero |
| `bedrooms_label` | text | `Studio` or the bedroom count as text. Blank when bedrooms are blank |
| `bathrooms` | number | Parsed bathroom count. Blank when the page did not print one |
| `square_feet_raw` | text | Size text from the page. Blank when the page did not print a size |
| `square_feet` | number | Parsed square feet. Blank when the page did not print a size for that unit or floor plan |
| `sqft_is_range` | text | `yes` when the page printed a size range |
| `square_feet_is_approximate` | text | `yes` when the page marked the size as approximate |
| `sqft_impossible_flag` | text | `yes` for a size that cannot be a real apartment. The row is kept |
| `outlier_sqft_flag` | text | `yes` or `no`. The flag does not delete the row |
| `outlier_rent_flag` | text | `yes` when rent is at or below 500 or above 25000. The 28000 and 29500 rows are `yes`. The flag does not delete the row |
| `property_type` | text | Apartment, studio, or another type printed by the source |
| `availability_date` | text | Availability text when the page printed it |
| `amenities` | text | Amenity text. Unknown amenities stay blank, not no |
| `amenity_count` | number | How many amenity phrases were printed. Blank when amenities are blank |
| `listing_description` | text | Description text when the page printed one |
| `collected_at` | text | When the row was collected |
| `source_downloaded_at` | text | When an imported file was downloaded. Blank on scraped rows |
| `market_group` | text | Borough or New Jersey city used to group the row |
| `observation_level` | text | `listing`, floor plan, or one available unit |
| `sample_role` | text | `market` when size is missing. `market_and_size` when the same page printed rent and square feet |
| `rent_type_raw` | text | Rent wording from the source, such as net effective |
| `pricing_note` | text | Note when the page warned about how to read the price |
| `in_market_sample` | boolean | True when monthly rent parsed |
| `in_size_sample` | boolean | True when the same HTML page printed rent and square feet for that unit or floor plan |
| `affordability_tier` | text | Budget-conscious, Moderate, Mid-range, Higher-end, or Premium |
| `rent_per_bedroom` | number | Monthly rent divided by bedrooms. Blank for studios and for blank bedrooms |
| `rent_per_square_foot` | number | Monthly rent divided by square feet. Filled only on the size sample |
| `log_monthly_rent` | number | Natural log of monthly rent |
| `duplicate_flag` | text | `yes` or `no` for an exact-key repeat. Flagged rows stay in the file |
| `keep_row` | text | `yes` when the rent parsed |
| `notes` | text | Cleaning note. Blank when there is nothing to add |
| `bedrooms_missing_flag` | text | `yes` when bedrooms are blank, otherwise `no` |


## Saved tables in outputs/tables

The 54 column names in the combined-file section above match `data/processed/listings_combined.csv` in name and order.

Files whose names start with `_` are helper scripts or inspect notes used while collecting. They are not analysis results. The CSV files are the saved results.


| File | What it holds |
|---|---|
| `_broad_source_scan.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_chatgpt_shortlist_scan.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_collect_approved_expansion.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_execute_tier5_notebook.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_hudsonpm_recount.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_sqft_card_inspect.txt` | Inspect note from a collection check. Not an analysis table. |
| `_sqft_feasibility_check.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_sqft_inspect_bozzuto.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_sqft_inspect_cards.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_sqft_passlist_collect.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_tier1_run_checks.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_tier1_terms_checks.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_tier2_write_notebooks.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_tier3_collect.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_tier3_inspect_cards.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_tier3_inspect_pages.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_tier3_write_notebook.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_tier4_clean.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_write_append_notebook.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_write_sqft_collection_notebook.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_write_sqft_feasibility_notebook.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_write_stats_notebook.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_write_tier4_notebook.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `_write_tier5_notebook.py` | Helper script used while collecting or writing a notebook. Not an analysis table. |
| `append_collection_summary.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `append_request_log.csv` | Request log from a collection step: URL, status, and time. Not listing rows. |
| `broad_source_scan.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `chatgpt_shortlist_scan.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `cross_source_duplicates_removed.csv` | 133 cross-source duplicate rows removed in cleaning. |
| `decision_table.csv` | Area by studio/1BR/2BR: median rent, rent per sq ft, adjusted percent and dollars versus Manhattan, confidence, and annual median savings. |
| `expansion_collection_summary.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `expansion_request_log.csv` | Request log from a collection step: URL, status, and time. Not listing rows. |
| `headline_findings.csv` | Five headline sentences, each with the number, source table, and source row or cell. |
| `nybits_nj_request_log.csv` | Request log from a collection step: URL, status, and time. Not listing rows. |
| `phase25_analysis_counts.csv` | Cleaning or coverage count saved before the combined analysis. |
| `phase25_before_market_beds.csv` | Cleaning or coverage count saved before the combined analysis. |
| `phase25_counts_before.csv` | Cleaning or coverage count saved before the combined analysis. |
| `phase25_missing_by_source.csv` | Cleaning or coverage count saved before the combined analysis. |
| `phase25_raw_file_snapshot_before.csv` | Cleaning or coverage count saved before the combined analysis. |
| `phase2_access_check.csv` | Cleaning or coverage count saved before the combined analysis. |
| `phase3_benchmark_comparison.csv` | Sample medians versus StreetEasy November 2026 and HUD FY2026 fair market rents. |
| `phase3_building_share_by_area.csv` | Largest building's share of each area. Dominates means 25 percent or more. |
| `phase3_rent_by_area_bed_source.csv` | Median, IQR, and n of monthly rent by area, bedroom, and source. Cells under 30 are marked. |
| `phase3_rent_per_sqft_by_area_bed_source.csv` | Median rent per square foot on the size sample, by area, bedroom, and source. |
| `phase3_request_log.csv` | Request log from a collection step: URL, status, and time. Not listing rows. |
| `phase3_sample_counts.csv` | Combined-file row counts used at the start of the exploratory notebook. |
| `phase3_segment_gap_by_area_bed.csv` | Scraped median minus FirstMover median for the same area and bedroom. |
| `phase3_top_buildings.csv` | Ten buildings with the most rows. |
| `phase4_bathroom_sensitivity.csv` | Main-model percents with and without the 8 implausible high bathroom counts. Zero-bath rows stay in. |
| `phase4_breusch_pagan.csv` | Breusch-Pagan test of constant residual spread. |
| `phase4_building_1br_by_area.csv` | One row per area: buildings with a 1-bedroom, median of building medians, and listing median. |
| `phase4_building_1br_tests.csv` | Building-level Mann-Whitney tests of 1-bedroom building medians against Manhattan. |
| `phase4_kruskal_area_n.csv` | Which areas entered each Kruskal-Wallis test, with n and median. |
| `phase4_kruskal_wallis.csv` | Kruskal-Wallis tests of rent by area within studio, 1BR, and 2BR, with epsilon-squared. |
| `phase4_mannwhitney_vs_manhattan.csv` | Mann-Whitney tests of each eligible area against Manhattan, with Bonferroni p-values and rank-biserial correlations. |
| `phase4_ols_coefficients.csv` | Main log-rent regression coefficients, clustered standard errors, and HC3 standard errors. |
| `phase4_percent_effects.csv` | Those coefficients as percents and as dollars versus a $4,845 Manhattan 1-bedroom. |
| `phase4_robustness.csv` | Area percents on combined, FirstMover-only, and scraped-only fits, with a holds or thin verdict. |
| `phase4_sample_counts.csv` | Row counts for the statistical notebook, including bathroom missingness (zero missing). |
| `phase4_sensitivity_outliers.csv` | Main-model percents with and without the $28,000 and $29,500 rows. |
| `phase4_size_model_coefficients.csv` | Size-sample regression coefficients, including log square feet. |
| `phase4_size_model_effects.csv` | Size-sample effects as percents. The square-foot row is the percent for a doubling of size. |
| `phase4_spearman.csv` | Spearman correlations of rent with square feet and with bedrooms. |
| `phase4_vif.csv` | Variance inflation factors for the main model. |
| `phase5_budget_tiers_1br.csv` | 1-bedroom areas placed by median into under $3,000, $3,000 to $4,000, and over $4,000. |
| `phase5_income_40x.csv` | Gross income at 40 times the median rent, by area and bedroom. A landlord screen, not a law. |
| `phase5_value_ranking_1br.csv` | Sized 1-bedrooms ranked by median square feet per $1,000 of rent. |
| `sqft_candidate_inventory.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `sqft_feasibility_checks.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `sqft_feasibility_pass_list.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `sqft_passlist_collection_summary.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `sqft_passlist_request_log.csv` | Request log from a collection step: URL, status, and time. Not listing rows. |
| `tier1_source_checks.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `tier1_source_matrix.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `tier1_terms_checks.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `tier3_collection_summary.csv` | Source-check or collection summary from an earlier tier. Not a Phase 3 to 5 result. |
| `tier3_request_log.csv` | Request log from a collection step: URL, status, and time. Not listing rows. |
| `tier4_data_quality.csv` | Cleaning quality checks from the Tier 4 notebook. |
| `tier4_outlier_review.csv` | Rows flagged for extreme rent or size. Flags do not delete rows. |
| `tier5_budget_tier_by_market.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_budget_tier_by_source.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_coverage_by_analysis.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_coverage_by_market.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_import_vs_manhattan.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_listing_pairwise_tests.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_listing_premium_counts.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_listing_rent_medians.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_median_rent_by_market_bedroom.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_missing_values.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_rent_per_bedroom_by_bedroom.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_rent_per_bedroom_by_market.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_rent_per_bedroom_by_source.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_rent_summary_by_bedroom.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_rent_summary_by_borough.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_rent_summary_by_market.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_rent_summary_by_source.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_size_by_building.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
| `tier5_size_by_market_import.csv` | Exploratory summary from `exploratory_analysis.ipynb`, kept beside the later phase3 tables. |
