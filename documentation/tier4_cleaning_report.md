# Tier 4 cleaning report

**Date:** December 9, 2026  
**Student:** Trey Parkes  
**Status:** Cleaning finished. Waiting for review before Tier 5 analysis.

Graded notebook: [notebooks/04_data_cleaning.ipynb](../notebooks/04_data_cleaning.ipynb)  
Cleaned table: `data/processed/listings_cleaned.csv`  
Quality table: `outputs/tables/tier4_data_quality.csv`  
Outlier review: `outputs/tables/tier4_outlier_review.csv`

`notebooks/02_web_scraping.ipynb` and `data/raw/scraped/nybits_listings_raw.csv` were not modified.

## Inputs

- NYBits market sample (401 rows)
- Tier 3 HTML: Hoboken Point, Harbor 1500, The Roxy, Glenwood
- Pass-list HTML: Hamilton Cove, Oliver on the Hudson, Cast Iron Lofts, Willoughby, 461 Dean, Hearthstone, Silver Lake Apartments, The Juliana

## Results

| Metric | Value |
|---|---:|
| Rows total | 565 |
| Market sample (rent present) | 565 |
| Size sample (rent + sqft) | 98 |
| Studios | 113 |
| Rent ranges → midpoint | 31 |
| Sqft ranges → midpoint | 17 |
| Outlier rent flags (kept) | 2 |
| Outlier sqft flags | 0 |
| Duplicate flags (kept) | 9 |
| Missing market group | 0 |

### Market-sample counts

| Market | Rows |
|---|---:|
| Manhattan | 318 |
| Queens | 113 |
| Brooklyn | 43 |
| Weehawken | 36 |
| Jersey City | 30 |
| Bronx | 13 |
| Hoboken | 6 |
| Staten Island | 6 |

### Size-sample counts

| Market | Rows |
|---|---:|
| Weehawken | 36 |
| Jersey City | 30 |
| Queens | 10 |
| Brooklyn | 10 |
| Hoboken | 6 |
| Staten Island | 6 |
| Manhattan | 0 |
| Bronx | 0 |

Manhattan and the Bronx have market rows but no same-page square-feet rows in this sample. Rent per square foot charts must say so.

## Cleaning decisions

1. NYBits square feet stay blank.
2. Rent and sqft ranges use midpoints and are flagged.
3. Studios kept; `bedrooms = 0`; no rent-per-bedroom.
4. Two NYBits Manhattan rents above $25,000 flagged and kept (`$28,000`, `$29,500`).
5. Nine exact-key duplicate ads flagged and kept.
6. Unknown amenities stay blank.

## Approval gate

Approve these cleaned counts to start Tier 5 exploratory and statistical analysis.
