# Report and slide fact sheet

Use these numbers in `Report_Parkes.pdf` and `Presentation_Parkes.pdf`. Each number is in a saved table. The file is a snapshot collected November 1 to December 10, 2026. Do not describe a trend.

## Problem

A young professional who works in Manhattan is choosing where to rent across the five boroughs and nearby New Jersey. The question is where they get the most apartment for the money, and what the trade-off is by area and size.

## Data sources and scraping

| Fact | Number | Source |
|---|---|---|
| Combined file | 14,436 rows, 54 columns | `outputs/tables/phase3_sample_counts.csv` |
| FirstMover import | 13,836 | same |
| HTML scrape | 600 | same |
| Main-model rows | 14,356 | same |
| Scraped share of the main model | 520 rows; FirstMover is 96.4 percent (13,836 of 14,356) | `business_findings.ipynb` limitation print |
| NYBits | 418 rows, including 16 Jersey City rows from the New Jersey list page | `listings_combined.csv` |
| NYBits New Jersey cards | 20 cards on December 10, 2026, all Downtown Jersey City; 16 kept after the within-file duplicate check | project collection record in `README.md` |
| Cross-source duplicates listed as removed | 133 rows | `outputs/tables/cross_source_duplicates_removed.csv` |

The scrape uses `urllib.request`, the student User-Agent, a 4-second pause, and BeautifulSoup on list cards or floor-plan cards. `RUN_SCRAPE` stays False. See `docs/how_the_scraping_works.md` and `docs/sources.md`.

FirstMover is an import of `https://raw.githubusercontent.com/benfwalla/firstmover-open-data-project/main/public/data/2026-11.csv`. Listings originate from StreetEasy. Those listing URLs were not opened.

## Cleaning

| Fact | Number | Source |
|---|---|---|
| Final analysis file | 14,436 rows | `outputs/tables/phase4_sample_counts.csv` |
| Left out of the model | 80 rows, all scraped | same, and `README.md` |
| Reason `rent_basis_not_asking` | 47 | `README.md`, from the cleaning notebook |
| Reason `bedrooms_missing` | 33 (Glenwood blank bedrooms, not filled with zero) | `README.md` |
| Cross-source duplicate rows in the removal table | 133 | `outputs/tables/cross_source_duplicates_removed.csv` |
| Zero bathrooms, kept | 12 | `business_findings.ipynb` print; not excluded |
| Implausible high bathroom counts | 8, dropped only in a sensitivity refit | `outputs/tables/phase4_bathroom_sensitivity.csv` |
| Flagged high rents, kept | $28,000 and $29,500, both Manhattan 3-bedroom scrapes | `outputs/tables/phase4_sensitivity_outliers.csv` |

## Methods

- Describe medians and IQRs within studio, 1-bedroom, and 2-bedroom. Cells with n under 30 are descriptive only.
- Kruskal-Wallis on rent by area, within each bedroom group, areas with n of at least 30. Epsilon-squared is H times (n + 1) divided by (n squared minus 1). 1-bedroom epsilon-squared is 0.3237 (10 areas, n=5,422). Source: `outputs/tables/phase4_kruskal_wallis.csv`.
- Mann-Whitney of each eligible area against Manhattan, Bonferroni within the bedroom group, rank-biserial correlation. All 20 tests are lower than Manhattan. Source: `outputs/tables/phase4_mannwhitney_vs_manhattan.csv`.
- Spearman: rent and square feet rho 0.427 (n=3,993); rent and bedrooms rho 0.326 (n=14,356); sized 1-bedrooms rho 0.212 (n=1,595). Source: `outputs/tables/phase4_spearman.csv`.
- Main OLS: log monthly rent on area (Manhattan baseline), bedroom group (Studio, 1, 2, 3, 4+; 1-bedroom baseline), bathrooms, and source (FirstMover baseline). Staten Island (20) and Fort Lee (14) are pooled as `Small sample (n under 30)`. Standard errors are clustered by `building_id`. HC3 is saved beside them and agrees at p < 0.05. R-squared 0.483. Source: `outputs/tables/phase4_ols_coefficients.csv` and `outputs/tables/phase4_percent_effects.csv`.
- Diagnostics: highest VIF 1.47. Breusch-Pagan p < 0.001, so ordinary standard errors are not used. Source: `outputs/tables/phase4_vif.csv`, `outputs/tables/phase4_breusch_pagan.csv`.
- Size-sample model adds log square feet. 3,993 rows. R-squared 0.646. A doubling of square feet is about 47.5 percent higher rent. Source: `outputs/tables/phase4_size_model_effects.csv`.
- Robustness: FirstMover-only holds for all 10 key areas. Scraped-only holds for Queens, Brooklyn, and Weehawken. Bronx, Jersey City, and Hoboken scraped cells are thin. Bayonne, Union City, West New York, and North Bergen have no scraped rows. Source: `outputs/tables/phase4_robustness.csv`.
- The two flagged high rents do not move a key percent by 1 point. The 8 implausible bathroom rows do not either. Sources: `outputs/tables/phase4_sensitivity_outliers.csv`, `outputs/tables/phase4_bathroom_sensitivity.csv`.

## Findings

| Headline | Number | Source |
|---|---|---|
| Jersey City 1BR adjusted gap versus Manhattan | -38.8 percent, about -$1,882 a month, 95% CI -41.4 to -36.1 percent | `outputs/tables/headline_findings.csv` and `outputs/tables/phase4_percent_effects.csv` |
| Brooklyn 1BR median versus Manhattan | $3,300 versus $4,845, $18,540 a year (n=1,676) | `outputs/tables/decision_table.csv` |
| Queens space per dollar, sized 1BR | 250.3 sq ft per $1,000, versus 129.4 in Manhattan (700 vs 706 sq ft) | `outputs/tables/phase5_value_ranking_1br.csv` |
| Scraped segment premium | +22.8 percent, 95% CI 18.4 to 27.3 | `outputs/tables/phase4_percent_effects.csv` row `scrape` |
| High-confidence 1BR markets under $3,000 | Queens $2,750 (n=866); Bronx $2,572.50 (n=174) | `outputs/tables/phase5_budget_tiers_1br.csv` |

Other 1-bedroom adjusted gaps on the $4,845 base, from `outputs/tables/phase4_percent_effects.csv`: Queens -36.3 percent (-$1,760), Brooklyn -27.5 percent (-$1,333), Hoboken -25.7 percent (-$1,246), Weehawken -27.5 percent (-$1,334), Bronx -44.0 percent (-$2,134).

1-bedroom budget bands from `outputs/tables/phase5_budget_tiers_1br.csv`:

- Under $3,000: Queens and the Bronx (High); West New York, Bayonne, Union City (Medium). Staten Island, Fort Lee, and North Bergen are Low.
- $3,000 to $4,000: Brooklyn and Jersey City (High); Hoboken (Medium, n=49).
- Over $4,000: Manhattan (High). Weehawken's listing median is $4,094.50 (n=39, Medium) across 14 buildings; the median building is $3,058.50 (`outputs/tables/phase4_building_1br_by_area.csv`).

40-times income at the 1-bedroom median (`outputs/tables/phase5_income_40x.csv`): Manhattan $193,800, Brooklyn and Hoboken $132,000, Jersey City $128,640, Queens $110,000. This is a landlord screening convention, not a law.

## Figures

| File | One-line takeaway |
|---|---|
| `outputs/figures/phase5_summary_1br.png` | 1-bedroom median rent by area, colored by confidence, with the 40-times yearly income on each bar. |
| `outputs/figures/phase3_median_rent_by_area_bedroom.png` | Studio, 1-bedroom, and 2-bedroom medians. Hatched bars have n under 30. |
| `outputs/figures/phase3_1br_rent_boxplot_by_area.png` | The Manhattan 1-bedroom box sits highest and has the widest spread. |
| `outputs/figures/phase4_area_percent_vs_manhattan.png` | Adjusted percent gap versus Manhattan, with clustered 95% intervals. Gray is Staten Island and Fort Lee pooled. |
| `outputs/figures/phase4_size_model_percent.png` | The same gaps after holding square feet. Discounts get larger, not smaller. |
| `outputs/figures/phase3_rent_per_sqft_by_area.png` | Manhattan costs the most per square foot where the size cell is large enough. |
| `outputs/figures/phase3_rent_vs_sqft_by_source.png` | Rent rises with size, and the cloud is wide at the same size. |
| `outputs/figures/phase3_segment_gap_1br_by_area.png` | Scraped 1-bedroom medians are higher where both sides have rows. Solid bars have n of at least 30 on both sides. |
| `outputs/figures/phase3_benchmark_streeteasy_hud.png` | Sample medians sit near StreetEasy. HUD fair market rents are a lower, different statistic. Newark is not drawn. |
| `outputs/figures/phase4_residuals_vs_fitted.png` | Residuals are not a constant band. Two Queens bathroom counts sit far below the line. |
| `outputs/figures/phase4_qq_residuals.png` | The middle of the residuals is close to normal. The tails are heavy. |

Earlier `tier5_*.png` charts keep scrape and import in separate panels. They have titles and dollar axis labels. The Phase 3 to 5 figures are the ones for the slides.

## Limitations

Snapshot only. Thin scraped New Jersey (20 NYBits cards). 96.4 percent FirstMover. Size-sample skew ($5,595 versus $4,845 for a Manhattan 1-bedroom). No commute times. StreetEasy agreement is not independent validation. Eight implausible bathroom rows do not drive the area gaps; twelve zero-bath rows are kept. Rows are asking rents, not signed leases.

## Suggested 8 slides

Slide 1 is the title and the name Trey Parkes. No chart.

| Slide | Title | Figure |
|---|---|---|
| 1 | NYC and New Jersey rental choice. Trey Parkes | none |
| 2 | One snapshot, two sources | none. Say 14,436 rows, 600 scraped, 13,836 FirstMover, Nov 1 to Dec 10, 2026 |
| 3 | Where a 1-bedroom median sits | `outputs/figures/phase5_summary_1br.png` |
| 4 | The same comparison for studios and 2-bedrooms | `outputs/figures/phase3_median_rent_by_area_bedroom.png` |
| 5 | After holding size, baths, and source | `outputs/figures/phase4_area_percent_vs_manhattan.png` |
| 6 | More space per dollar on the size sample | `outputs/figures/phase3_rent_per_sqft_by_area.png` |
| 7 | The scraped buildings cost more | `outputs/figures/phase3_segment_gap_1br_by_area.png` |
| 8 | Where to start, and what this file cannot say | none. Under $3,000: Queens and the Bronx. $3,000 to $4,000: Brooklyn and Jersey City. Over $4,000: Manhattan. Then the limitations in one sentence |
