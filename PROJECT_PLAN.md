# NYC and New Jersey Rental Market Intelligence
## Build plan

**Author:** Trey Parkes
**Folder:** `NYC-Rental-Market-Intelligence` (the folder name stays)
**Files:** `FinalProject_Parkes.zip`, `Report_Parkes.pdf`, `Presentation_Parkes.pdf`
**Working due date:** Tuesday, December 15, 2026. The hour is still needed.
**Citation:** author-date.
**Grading standard:** [RUBRIC.md](RUBRIC.md)
**Class notes:** `OneDrive/Python Notes`
**Status:** Tier 5 analysis is in the notebooks. Exploratory results: [notebooks/exploratory_analysis.ipynb](notebooks/exploratory_analysis.ipynb). Statistical tests: [notebooks/statistical_analysis.ipynb](notebooks/statistical_analysis.ipynb). Scrape and import stay separate. Waiting for review before the Tier 6 recommendation. Cleaned table: **583 scrape** / **13,074 import** rows; size sample **116 scrape** / **3,351 import**. Original notebook `notebooks/web_scraping.ipynb` stays. NYBits raw file untouched.

This file replaces the Long Island City, Queens, Nassau, and Suffolk plan. Agent instructions are in [AGENTS.md](AGENTS.md).

## Locked decisions

| Decision | Choice |
|---|---|
| Decision-maker | A young professional who works in Manhattan |
| Question | Where that renter gets the best mix of affordability and apartment value across the five NYC boroughs and nearby New Jersey |
| Geography | Manhattan, Brooklyn, Queens, the Bronx, Staten Island, and New Jersey places inside the distance screen below. Nassau County and Suffolk County are out |
| Staten Island | Stays in the question. A collected count of zero is reported as zero |
| Record target | 1,000 to 2,500 unique apartment rows is a goal. The real count is what gets reported. Rows are not invented to hit the target |
| Existing NYBits file | `data/raw/scraped/nybits_listings_raw.csv` stays. It is the market sample for Manhattan, Brooklyn, Queens, and the Bronx |
| Studios | Included in the market sample for median rent, budget tiers, and bedroom-mix charts. Studios are not left out of the project |
| Square feet | Required for the value story when a page prints it. Missing stays missing. Never invent a size. Rent per square foot is calculated only when the same HTML page prints the rent and the square feet for that unit |
| Value measures | Rent and budget tier for every priced row, including studios. Rent per bedroom for one-bedroom and larger units only. Rent per square foot for the size sample, including studios that publish a size |
| Scraping style | Class notes only: `urllib.request`, `BeautifulSoup` with `html.parser`, `find_all`, a `None` check, regex, `try/except`, and `csv` |
| Where the work lives | Jupyter notebooks. Scraping, cleaning, charts, and statistics are written and run in `notebooks/`. A grader can follow the project from the notebooks alone |
| Original scrape notebook | `notebooks/web_scraping.ipynb` stays in the project and in the ZIP. It is the graded NYBits scrape. Do not delete it. Later tiers may disable The Lisle and The Langdon cells so a re-run cannot request those pages |
| JavaScript and JSON | Prices and sizes that appear only in JavaScript, or only inside a `<script>` tag, stay uncollected |
| Closed sites | StreetEasy, Zillow listings, Trulia, HotPads, Apartments.com, Craigslist, Apartment List, RentHop, Nooklyn, Rockrose, Eagle Rock, and Equity stay prohibited. Do not request them again |
| Approved sources after Tier 1 | NYBits kept. Hoboken Point, Harbor 1500, The Roxy, and Glenwood approved on December 9, 2026. Pass-list size sources also approved December 9, 2026: Hamilton Cove, Oliver on the Hudson, Cast Iron Lofts, Willoughby, 461 Dean, Hearthstone, Silver Lake Apartments, The Juliana |
| Current tier | Tier 5 analysis is in `exploratory_analysis.ipynb` and `statistical_analysis.ipynb`. Waiting for review before the Tier 6 recommendation. Keep scrape vs import separate |

## Research question

**Where can a young professional working in Manhattan find the best combination of rental affordability and apartment value across the five NYC boroughs and nearby New Jersey cities?**

The answer has to be a search recommendation. A table of medians is not the finish line.

### Supporting questions

Answer each one from the sample that actually has the field. Say when a market has too few rows.

1. Which boroughs and New Jersey places have the lowest median monthly rent?
2. Where are one-bedroom and two-bedroom apartments more affordable?
3. On the size sample only, where does the rent buy more square feet?
4. On the size sample only, how does rent per square foot differ?
5. Which places have more of the scraped apartments in each monthly budget tier?
6. How do bedrooms, bathrooms, square feet, and published amenities relate to monthly rent, where those fields exist?
7. Which places show the strongest combination of rent and apartment value in this sample?
8. Where should this renter look first?

### What the tests wait for

Tests are chosen after the sample size and the missing fields are known. A thin group can stay descriptive. The dataset is a scraped observational sample, not a census of every apartment. Results describe this sample. They do not prove that one place causes lower rent.

## Geography

### New York City

Manhattan, Brooklyn, Queens, the Bronx, and Staten Island.

On December 9, 2026, `https://www.nybits.com/search/staten_island-rentals.html` returned HTTP 404. The hyphen form redirected to the homepage. NYBits contributed no Staten Island rows. Staten Island stays in the question. Another permitted HTML source can add rows later. Until then the count is zero.

Long Island City is a Queens neighborhood. It does not have its own market in this question.

### New Jersey

Candidate places, not a mandatory list: Jersey City, Hoboken, Weehawken, Union City, West New York, North Bergen, Fort Lee, Bayonne, and Newark. Tier 0 can add another place when it falls inside the screen and a permitted page might cover it.

**Working distance rule.** The reference point is Times Square in Midtown Manhattan (40.7580, -73.9855), a stand-in for a Manhattan workplace. A New Jersey place is eligible when its straight-line distance from that point is about 20 miles or less. Straight-line distance is the screen. Travel distance and commute time are not measured. PATH and other transit can be mentioned as context. They are not a project result unless a cited source supplies the number.

Nassau County and Suffolk County are out. The Lisle, The Langdon, The Core, and New Village at Patchogue are out. The ZORI import was the old Nassau and Suffolk benchmark, so it leaves this question.

### Fields on each row, when the page prints them

Borough or municipality, neighborhood, city, state, ZIP, latitude, longitude, and a market group. NYBits list pages have no ZIP and no coordinates. Those cells stay blank. A neighborhood that cannot be read from the page stays blank. Keep the original location text.

## Two samples

| Sample | Rows | What it answers |
|---|---|---|
| Market sample | Every listing with a monthly rent, including studios, NYBits, and Glenwood | Median rent, studios, one-bedrooms, two-bedrooms, budget tiers, rent per bedroom for 1+ beds |
| Size sample | Rows whose own HTML page prints both monthly rent and square feet for that unit, including studios on Hoboken Point, Harbor 1500, and The Roxy | Apartment size and rent per square foot |

### Studios and square feet

Studios stay in the project. NYBits already has about 94 studios. They count in median rent, budget tiers, and the bedroom-mix charts.

Rent per bedroom does not work for a studio, because there is no bedroom count to divide by. For studios, value comes from:

1. Monthly rent and budget tier.
2. Square feet and rent per square foot, when the page prints a size.

That is why the New Jersey HTML pages matter. Hoboken Point, Harbor 1500, and The Roxy print rent and square feet on the same page, including studio floor plans. Those rows give the size comparison the NYBits file cannot give.

### What we do about square feet

Most NYBits rows will never have a size. That is expected. The fix is not to invent square feet. The fix is to scrape the approved HTML pages that already print rent, bedroom count or studio status, and square feet on the same page, then stack those rows with the NYBits listings.

- NYBits and Glenwood stay in the market sample. Their square feet stay blank.
- Hoboken Point, Harbor 1500, and The Roxy become size-sample rows. Their square feet come from floorplans or available-units HTML pages, not from classifieds listing cards. Studios on those pages stay in the size sample when square feet are printed.
- Rent per bedroom uses rows with a rent and at least one bedroom.
- Rent per square foot uses the size sample, including studios with a printed size.
- Do not paste a size from a New Jersey building onto a NYBits Queens or Manhattan address.
- Do not estimate a size from the bedroom count.
- A market with no sized units stays in the rent charts and is left off the rent-per-square-foot chart. If the size sample is a few buildings, the report says so. Square feet remain a required part of the story, with that limitation stated clearly.

A size may be copied from a second permitted page only when both pages show the same street address, the same unit number, and the same bedroom count. NYBits list pages do not publish a unit number, so they fail that test.

### Budget tiers

These are analytical segments for this project, not an official affordability standard. They can be revised after the rents are known, and the revision has to be written down.

| Tier | Monthly rent |
|---|---:|
| Budget-conscious | Below $2,000 |
| Moderate | $2,000 to $2,749.99 |
| Mid-range | $2,750 to $3,499.99 |
| Higher-end | $3,500 to $4,499.99 |
| Premium | $4,500 and above |

Scraped listing counts are not the total inventory of a city.

## What the grade rewards

The assignment text is in [RUBRIC.md](RUBRIC.md). It does not split the 75% into smaller point rows.

| Weight | What earns it |
|---|---|
| 75% Project content and analysis | A Jupyter notebook that scrapes a real site in Python, cleans the rows, and answers the rental question with charts and statistics |
| 25% Presentation | At most 8 slides, saved as PDF, 7 minutes plus 3 minutes of questions. Slide 1 is the title and Trey Parkes |
| Bonus framing | A Manhattan worker choosing among the five boroughs and nearby New Jersey |
| Late work | 4% per hour past the due date |

The notebook, the report, and the slides tell the same story. Every number has to be explainable in the question period.

## Class scraping method

The notebook should look like the course. The pattern is in `OneDrive/Python Notes`:

- `Class notes/Introduction to BeautifulSoup.ipynb`
- Module 4 tag, attribute, and parse-tree notebooks
- Module 5 regular expressions
- Module 6-1 CSV storage and Module 6-2, the full page-to-CSV example
- `python_web_scraping_cheat_sheet.pdf`
- Assignment 2, which uses `Request` plus a User-Agent

`lxml` appears in the BeautifulSoup introduction as a more forgiving HTML parser. It does not run JavaScript.

The collection sequence is:

1. Open the page with `urllib.request.Request` and `urlopen`, using the student User-Agent in `config/settings.yaml`. On HTTP 403, HTTP 429, a CAPTCHA, or a login wall, stop and log the response. Do not retry. Do not change the header.
2. Read the HTML and parse it with `BeautifulSoup(html, "html.parser")`.
3. `find_all` the repeated card. Inside each card, `find` the rent, beds, baths, square feet, and location when those tags exist.
4. If a tag is `None`, store a missing value. Call `get_text()` only after that check. `strip()` the text.
5. Use regex when a number is buried in a sentence. Clean `$` and commas, then convert with `try/except ValueError`. Invalid text becomes missing, not zero.
6. Keep `try/except` for `HTTPError` and `URLError` inside the page loop so one bad page can be logged. HTTP 403 and HTTP 429 stop that source.
7. Save raw rows with the `csv` module, header first, then data. Pandas starts after that file exists.
8. Pause 3 to 5 seconds between NYBits pages. A newly approved source gets its own written delay before any request.

Module 6-2 demonstrates this sequence on Craigslist cars. That notebook is the pattern. It is not permission to collect rental listings from Craigslist.

Collect a field when it is visible in a regular HTML tag. Leave it missing when the page only reveals it through JavaScript or through JSON inside a `<script>` tag.

The rubric requires the scrape in a Jupyter notebook. Trey's rule is broader: cleaning, charts, and statistics also run in the notebooks, with a markdown cell before each step. The notebook shows the URL, headers, delay, HTML parsing, and the loop that builds the raw DataFrame. `src/` can hold a shared lookup used by the tests. It does not replace those notebook cells. A grader should be able to follow the scrape, the cleaning, and the analysis without opening `src/`.

## Sources

The December 8, 2026 registry in `config/source_registry.csv` still describes the old project. Tier 0 records the new status. Until that edit, these rules win.

**Already collected.** NYBits borough list pages for Manhattan, Queens, Brooklyn, and the Bronx. The raw file is `data/raw/scraped/nybits_listings_raw.csv` (about 400 rows, collected December 8, 2026). The December 8 review counted about 349 Manhattan, 104 Queens, 32 Brooklyn, and 5 Bronx results on the site. Those counts are a review note, not a claim that the CSV matches them one for one. Fields are the ones listed in the market-sample section. Allowed NYBits requests remain the four borough list pages and the Jump-to-page POST (`_search_start=20`, then 40, and so on). Never open an individual NYBits listing. Never request `/listings`, `/apartmentlistings`, `/search/*?*`, or `/ll/`.

**Closed. Do not request again.** StreetEasy, Zillow listing pages, Trulia, HotPads, Apartments.com, Craigslist, Apartment List, RentHop, Nooklyn, Rockrose, Eagle Rock, and Equity.

**Waiting on written consent.** Avalon. Terms require written consent before collection. It is not requested.

**Out of this project.** The Lisle, The Langdon, The Core, New Village at Patchogue, any other Nassau or Suffolk page, the ZORI ZIP file, and the ZORI county file. `data/raw/scraped/long_island_buildings_raw.csv` was removed on December 9, 2026. The NYBits file stays.

**Not a scrape.** A downloaded CSV is an import. FirstMover and the StreetEasy median-rent file stay imports if they are used at all. This question does not use them for Long Island. StreetEasy listing pages stay closed.

**New sources.** Tier 1 looks for permitted HTML pages that show an apartment's rent, beds, and, when possible, baths and square feet. Property and building pages are in scope. A source is collected only after its terms, robots.txt, and a small HTML test are written down and Trey approves it. Unclear permission is marked for review. One failed site does not stop the others.

Before any new scraper:

1. Identify the source.
2. Review its terms of service.
3. Review robots.txt.
4. Record the result in `config/source_registry.csv`.
5. Wait for Trey's approval.

Stop on HTTP 403, HTTP 429, a CAPTCHA, or a login wall. Do not bypass authentication, rate limits, or anti-bot protections. Do not retry a 403 with a second header. Do not use private APIs or stolen credentials.

### Limitations the report has to be able to say

- NYBits has no square feet, so most current rows cannot support rent per square foot.
- The Bronx review count is about 5 listings. Treat a small group as description.
- Staten Island can remain at zero rows.
- New Jersey enters the comparison only where a permitted page supplies rows.
- A building's availability page is that building, not the whole city.
- Listing counts are not market inventory.

## Deliverables

| File | Contents |
|---|---|
| `FinalProject_Parkes.zip` | Notebooks, `src/`, raw scraped CSVs from `data/raw/scraped/` including the NYBits file, supplemental files if any are used, the cleaned table from `data/processed/`, `requirements.txt`, and documentation. No virtual environment, cache, or credentials |
| `Report_Parkes.pdf` | About 2,500 words, double-spaced, 12-point Times New Roman |
| `Presentation_Parkes.pdf` | Up to 8 slides. Slide 1 is the title and Trey Parkes |

### Report outline

About 2,500 words. Sections can be merged so the report stays inside that length.

1. Executive summary
2. Introduction and business problem
3. Geographic scope
4. Data sources and collection
5. Web scraping implementation
6. Data cleaning
7. Exploratory analysis
8. Statistical analysis
9. Findings and recommendation
10. Limitations and conclusion
11. References

Outside sources are cited author-date with the access date. Every number comes from the project data or from a cited source.

### Slides

1. Title, Trey Parkes, and the business question.
2. The Manhattan renter, the five boroughs, and nearby New Jersey.
3. Sources, the class scraping method, the record count, and coverage.
4. Median rent and the budget tiers.
5. Studios, one-bedrooms, two-bedrooms, and rent per bedroom for 1+ beds. Square feet and rent per square foot for the size sample.
6. The statistical result that changes the recommendation.
7. Where to look at each budget, and the trade-off.
8. The answer, and the limitations.

## Tier plan

Each tier stops for Trey's approval. Do not start the next tier in the same turn.

```mermaid
flowchart TD
  T0[Tier 0: Discovery]
  T1[Tier 1: Source permission]
  T2[Tier 2: Structure]
  T3[Tier 3: Scrape]
  T4[Tier 4: Clean]
  T5[Tier 5: Analysis]
  T6[Tier 6: Recommendation]
  T7[Tier 7: Report]
  T8[Tier 8: Slides]
  T9[Tier 9: ZIP]
  T0 --> T1 --> T2 --> T3 --> T4 --> T5 --> T6
  T6 --> T7 --> T9
  T6 --> T8 --> T9
```

| Tier | Done when | Gate |
|---|---|---|
| 0. Discovery | Inventory of folders, notebooks, the NYBits file, and class notes. Nassau and Suffolk files named for removal. Proposed folder and schema changes written down | Trey approves before any file is deleted or any site is requested |
| 1. Sources | A source matrix: terms, robots.txt, HTML versus JavaScript, rent, beds, baths, square feet, geography, and a small HTML test for the best candidates. Closed sites stay closed | Trey approves the source list before scrapers are built |
| 2. Structure | Folder layout, data dictionary, and scraper design match the approved sources. The notebook still shows the request | Trey approves the design |
| 3. Scrape | Approved sources are collected with the class sequence. Raw CSVs, a request log, and counts by source and market are saved | Trey approves the collected rows before cleaning |
| 4. Clean | Types, places, duplicates, and outliers are handled. Market sample and size sample are separate. A data-quality table is written | Outliers are investigated, not auto-deleted |
| 5. Analysis | Medians, budget tiers, bedroom comparisons, and the size-sample charts. Tests follow the sample | Trey approves the results |
| 6. Recommendation | A budget-by-budget search recommendation with the numbers behind it | Trey approves before the report is drafted |
| 7. Report | `Report_Parkes.pdf` is about 2,500 words, 12-point Times New Roman, and double-spaced | Trey reviews the draft before the final export |
| 8. Slides | `Presentation_Parkes.pdf` has at most 8 slides. Slide 1 has the title and Trey Parkes | Trey reviews the slides |
| 9. Submission | The ZIP includes notebooks, `src/`, raw CSVs, the NYBits file, and the cleaned table. Names are `FinalProject_Parkes.zip`, `Report_Parkes.pdf`, and `Presentation_Parkes.pdf` | Upload before the deadline hour |

### Tier 0 file actions, after approval

- Keep `data/raw/scraped/nybits_listings_raw.csv`.
- Remove `data/raw/scraped/long_island_buildings_raw.csv`.
- Remove Nassau and Suffolk rows from `config/geographic_scope.csv`.
- Mark The Lisle, The Langdon, The Core, New Village, and the Nassau or Suffolk placeholder as out of scope in `config/source_registry.csv`.
- Point `config/settings.yaml` at this tier instead of Phase 3.
- Leave the closed-site rows prohibited.

### Tier 9 checklist

- Include the notebooks and `src/`.
- Include raw scraped CSVs, including the NYBits file.
- Include the cleaned table from `data/processed/`.
- Leave out the virtual environment, caches, and credentials. Git ignores the raw data files. The ZIP still includes them.
- Confirm the three filenames.
- Confirm the report formatting and a slide count of 8 or fewer.

## Calendar

The hour on December 15 is unknown, so Monday night is the writing deadline and Tuesday is the upload. A working, smaller sample beats a late attempt to force 1,000 rows.

| Day | Work |
|---|---|
| Wed Dec 9 | Plan reset. Tier 0 discovery |
| Thu Dec 10 | Tier 1 source matrix. No new scrapes |
| Fri Dec 11 | Trey approves sources. Start collection of approved HTML pages |
| Sat Dec 12 | Finish collection and the raw-count summary |
| Sun Dec 13 | Cleaning and the data-quality table |
| Mon Dec 14 | Analysis, recommendation, report, and slides |
| Tue Dec 15 | ZIP check and Canvas upload |

## Data rules

- Keep raw CSV separate from the cleaned table.
- Store `collected_at` and `source_url` on every scraped row.
- Unknown amenities stay unknown. A missing gym is not recorded as "no gym."
- Missing square feet stay missing. Missing rent stays missing.
- Do not invent listings, sample sizes, citations, or statistical results.
- Flag extreme rents and square footage, then write down the keep-or-drop decision. A high rent is not dropped because it is high.
- Separate duplicate ads from two different units in the same building.
- One source failing does not discard rows already saved from another source.

### Standardized columns

Use these names when a scraper writes a new raw file. Leave a cell blank when the page does not print the value. The existing NYBits file keeps its current headers until Tier 4 maps them.

`listing_id`, `source_name`, `listing_url`, `property_name`, `unit_identifier`, `borough`, `neighborhood`, `city`, `state`, `zip_code`, `latitude`, `longitude`, `monthly_rent`, `bedrooms`, `bathrooms`, `square_feet`, `property_type`, `availability_date`, `amenities`, `listing_description`, `collected_at`, `market_group`, `sample_role`.

`sample_role` is `market` or `size`. A row can be `size` only when square feet were printed for that unit.

Derived fields, built in cleaning rather than during the request: `rent_per_bedroom`, `amenity_count`, `log_monthly_rent`, `affordability_tier`, and `rent_per_square_foot` on size-sample rows.

## Still open

The deadline hour on Tuesday, December 15. If Canvas names a different time, that time replaces this calendar.

The Times Square reference point is the working screen. A different Manhattan workplace replaces it if Trey names one.
