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

`;jsessionid=` is removed from `listing_url` in `listings_combined.csv`. The token is a temporary server session copied from the Jump-to-page form action. It is not part of the listing. The raw NYBits files are not rewritten.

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
