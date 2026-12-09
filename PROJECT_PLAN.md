# NYC Rental Market Intelligence
## Build plan and phase plan

**Author:** Trey Parkes
**Files:** `FinalProject_Parkes.zip`, `Report_Parkes.pdf`, `Presentation_Parkes.pdf`
**Working due date:** Tuesday, December 15, 2026. The hour is still needed.
**Citation:** author-date.
**Grading standard:** [RUBRIC.md](RUBRIC.md)
**Status:** Phase 2 recorded on December 8, 2026. NYBits is `approved_with_conditions`. The scrape waits for Trey's approval.

This file is the build plan. The only scrape is NYBits, and only inside the rules in [AGENTS.md](AGENTS.md).

## Locked decisions

| Decision | Choice |
|---|---|
| Topic | NYC and Long Island rental value |
| Last name on files | Parkes |
| Notebook layout | One scraping notebook that shows the NYBits list pages with `urllib.request`, the delay, the HTML parse, and the page loop |
| Statistical tests | Chosen after the real sample size and fields are known |
| Citation | Author-date |
| Scraping style | NYBits uses `urllib.request` in the Module 6-2 layout: BeautifulSoup, a `None` check, regex, and `csv` |
| Current phase | Phase 2 recorded. Do not scrape until Trey approves Phase 3 |

## Research question

A young professional who works in Long Island City is choosing where to rent: Long Island City, elsewhere in Queens, or Nassau/Suffolk. Which market gives the better value on rent per bedroom and advertised amenities?

The decision-maker is that renter. The primary scraped comparison is Long Island City versus the rest of Queens, on rent per bedroom, amenity count, and log monthly rent. Manhattan, Brooklyn, and the Bronx are nearby alternatives from the same NYBits scrape. Staten Island is out of scope because NYBits has no Staten Island page. Nassau and Suffolk stay on the Zillow ZORI import. If a permitted Long Island listing source is approved later, this section will be revised.

### Sub-questions

These use the fields NYBits actually publishes. They are estimated only after the sample exists.

1. In the NYBits sample, which market group has the lower median rent per bedroom: Long Island City or the rest of Queens?
2. Does Long Island City differ from the rest of Queens on amenity count?
3. Does Long Island City differ from the rest of Queens on log monthly rent?
4. For the same month, how does the Nassau and Suffolk ZORI index compare with ZORI Queens? This is a directional benchmark. It is not a test against scraped asking rents. StreetEasy neighborhood medians are a second benchmark for Long Island City and Queens.

### Hypotheses to test only if the sample can carry them

- **H1.** Long Island City's median rent per bedroom is higher than the rest of Queens.
- **H2.** Long Island City's amenity count differs from the rest of Queens.
- **H3.** Long Island City's log monthly rent differs from the rest of Queens after bedroom count is accounted for.
- **H4.** Within Queens, listings that advertise more amenities have higher asking rents after bedroom count is accounted for.

A thin sample still supports a clear descriptive story. A test the sample cannot carry is left out and explained. Long Island City may be a small slice of the Queens ads, so H1 through H3 can stay descriptive.

## What the grade rewards

The full assignment text is in [RUBRIC.md](RUBRIC.md). It does not split the 75% into smaller point rows.

| Weight | What earns it |
|---|---|
| 75% Project content and analysis | A Jupyter notebook that scrapes a real site in Python, cleans the rows, and answers the rental-value question with charts and statistics a renter can use |
| 25% Presentation | At most 8 slides, saved as PDF, 7 minutes plus 3 minutes of questions. Slide 1 is the title and Trey Parkes |
| Bonus framing | A Long Island City worker choosing among Long Island City, other Queens, and Nassau/Suffolk |
| Late work | 4% per hour past the due date |

The notebook, the report, and the slides have to tell the same story. Every number has to be explainable in the question period.

## Class scraping method

The notebook should look like the course. The pattern comes from the class notes in `OneDrive/Python Notes`:

- `Class notes/Introduction to BeautifulSoup.ipynb`
- Module 4 tag, attribute, and parse-tree notebooks
- Module 5 regular expressions
- Module 6-1 CSV storage and Module 6-2, the full page-to-CSV example
- `python_web_scraping_cheat_sheet.pdf`
- Assignment 2, which uses `Request` plus a User-Agent

The collection sequence is:

1. Open the page with `urllib.request.Request` and `urlopen`, using the student User-Agent in `config/settings.yaml`. On HTTP 403, HTTP 429, a CAPTCHA, or a login wall, stop and log the response. Do not retry. Do not change the header. Assignment 2 and cheat-sheet item 7 show a one-time User-Agent retry after a 403. That pattern is a course example only. NYBits does not use it.
2. Read the HTML and parse it with `BeautifulSoup(html, "html.parser")`.
3. `find_all` the repeated listing card. Inside each card, `find` the rent, address, beds, and other fields.
4. If a tag is `None`, store a missing value. Call `get_text()` only after that check. `strip()` the text.
5. Use regex when rent, beds, or baths are buried in a sentence. Clean `$` and commas, then convert with `try/except ValueError`. Invalid text becomes missing, not zero.
6. Keep `try/except` for `HTTPError` and `URLError` inside the page loop. A parse error on one page can be logged so the loop can continue. HTTP 403 and HTTP 429 stop the run.
7. Save raw rows with the `csv` module, header first, then data. Pandas starts after that file exists.
8. Pause 3 to 5 seconds between pages. On HTTP 403, HTTP 429, a CAPTCHA, or a login wall, stop and log the response. The User-Agent is the student string in `config/settings.yaml`. It is not a way around a block.

Module 6-2 demonstrates this sequence on Craigslist cars. That notebook is the pattern. It is not permission to collect rental listings from Craigslist for this project.

The NYBits scrape uses `urllib.request` in the Module 6-2 layout, waits 3 to 5 seconds, and stops on HTTP 403, HTTP 429, a CAPTCHA, or a login wall. The notebook still shows the URL, headers, delay, parse, and page loop. The full rules are in [AGENTS.md](AGENTS.md) and `config/settings.yaml`.

## Sources

Recorded December 8, 2026 in `config/source_registry.csv`. The scrape has not started.

The scraped dataset is NYBits borough list pages for Manhattan, Queens, Brooklyn, and the Bronx. The review counted about 349 Manhattan, 104 Queens, 32 Brooklyn, and 5 Bronx results. There is no Staten Island page and no Nassau or Suffolk page. Fields are rent, beds, baths, address, neighborhood plus a borough code (MN, QN, BK, BX), manager, a no-fee flag, posting age, and amenity text. There is no square footage and no ZIP. Terms say automated access follows robots.txt. The allowed pages are the four borough lists and the Jump-to-page POST. Disallowed paths stay closed.

Nassau and Suffolk come from two published Zillow files, labeled as imports: the ZORI ZIP CSV and the ZORI county CSV. The Long Island chart is labeled "ZORI index (import), not listing-level." It compares Nassau and Suffolk with ZORI Queens for the same month. That is a directional benchmark. It is not a tested difference, and it has no amenities and no rent per bedroom. The StreetEasy file `medianAskingRent_All.zip` is a second benchmark for Long Island City and Queens. FirstMover remains an optional NYC import. None of those files is the required scrape. StreetEasy, Zillow, Trulia, HotPads, Apartments.com, Craigslist, Apartment List, RentHop, Nooklyn, Rockrose, and Eagle Rock listing pages are prohibited.

Avalon has unit-level rent, beds, baths, square feet, and ZIP for Manhattan, Brooklyn, Long Island City, Nassau, and Suffolk. Terms section 7 require written consent. It stays `pending_written_consent` and is collected only if that consent arrives.

### Limitations to state in the report

- One listing source.
- Long Island City may be a small slice of about 104 Queens listings. That count is a December 8, 2026 review note, not a scrape result.
- The Bronx sample is about 5 listings. That count is the same review note. It is context, not a primary test.
- Staten Island is out of scope. NYBits has no Staten Island page.
- Long Island enters only through the ZORI index. There are no listing-level amenities and no rent per bedroom for Nassau or Suffolk.
- If a permitted Long Island listing source is approved later, this section will be revised.

## Deliverables

| File | Contents |
|---|---|
| `FinalProject_Parkes.zip` | Notebooks, `src/`, raw scraped CSVs from `data/raw/scraped/`, supplemental files, the cleaned table from `data/processed/`, `requirements.txt`, and documentation. No virtual environment, cache, or credentials |
| `Report_Parkes.pdf` | About 2,500 words, double-spaced, 12-point Times New Roman |
| `Presentation_Parkes.pdf` | Up to 8 slides. Slide 1 is the title and Trey Parkes |

### Report word budget

| Section | Words |
|---|---|
| Introduction and business problem | 300 |
| Research questions and hypotheses | 200 |
| Data sources and scraping | 400 |
| Data preparation | 350 |
| Analytical methodology | 300 |
| Findings | 650 |
| Business implications | 200 |
| Limitations and conclusion | 100 |

Outside sources, including FirstMover if it is used, are cited author-date with the access date.

### Slides

1. Title and Trey Parkes.
2. Business problem: a Long Island City worker choosing Long Island City, the rest of Queens, or Nassau/Suffolk.
3. Data source and the class scraping method.
4. Cleaning and the analysis actually run.
5. Scraped comparison: Long Island City versus the rest of Queens on rent per bedroom, amenity count, and log monthly rent.
6. Nearby context from the same scrape: Manhattan, Brooklyn, and the Bronx. The Bronx sample is small.
7. A separate chart labeled "ZORI index (import), not listing-level," comparing Nassau and Suffolk with ZORI Queens for the same month. StreetEasy neighborhood medians are the second benchmark for Long Island City and Queens.
8. Limitations, including a possibly small Long Island City slice and no Staten Island listings.

## Phase plan

```mermaid
flowchart TD
  P0[Phase 0: Scope lock]
  P1[Phase 1: Foundation]
  P2[Phase 2: Source permission]
  P3[Phase 3: Scrape in Jupyter]
  P4[Phase 4: Clean and validate]
  P5[Phase 5: Choose tests from the sample]
  P6[Phase 6: Findings]
  P7[Phase 7: Report]
  P8[Phase 8: Slides]
  P9[Phase 9: ZIP and upload]
  P0 --> P1 --> P2 --> P3 --> P4 --> P5 --> P6
  P6 --> P7 --> P9
  P6 --> P8 --> P9
```

| Phase | Done when | Gate |
|---|---|---|
| 0. Scope | Topic, name, citation, scraping style, and the rubric are agreed | Complete |
| 1. Foundation | Folders, `requirements.txt`, geography file, source registry, README, project rules. Pytest passes. No scraper runs | Review before Phase 2 |
| 2. Source permission | Terms, robots.txt, fields, and a permission status for each candidate. One source approved, or a written stop | Notebook layout is chosen here |
| 3. Scrape | The notebook runs the class sequence, saves raw CSV, and records the collection time | Stop on 403, 429, CAPTCHA, or a login wall |
| 4. Clean | Prices, beds, baths, ZIP, place names, and square feet are standardized. Duplicates and odd values are flagged. A data-quality table is written | Outliers are investigated, not auto-deleted |
| 5. Analysis | Sample size and missing fields are reported first. Tests and charts are chosen from that profile | Methods follow the data |
| 6. Findings | Each finding has a statistic, a chart, a business reading, and a limitation | No recommendation without a result |
| 7–8. Report and slides | `Report_Parkes.pdf` is about 2,500 words, 12-point Times New Roman, and double-spaced. `Presentation_Parkes.pdf` has at most 8 slides, with the title and Trey Parkes on slide 1 | Written only from Phase 6 |
| 9. Submission | Notebook runs top to bottom. The ZIP includes notebooks, `src/`, raw scraped CSVs, supplemental files, and the cleaned table. Filenames are `FinalProject_Parkes.zip`, `Report_Parkes.pdf`, and `Presentation_Parkes.pdf` | Upload before the deadline hour |

Each phase waits for approval before the next one starts.

### Phase 7 and 8 checklist

- Export the report to `Report_Parkes.pdf`.
- In that PDF, confirm about 2,500 words, 12-point Times New Roman, and double spacing.
- Export the slides to `Presentation_Parkes.pdf`.
- Confirm at most 8 slides.
- Confirm slide 1 has the project title and the name Trey Parkes.

### Phase 9 checklist

- Include the notebooks.
- Include `src/`.
- Include the raw scraped CSV files from `data/raw/scraped/`.
- Include any supplemental files.
- Include the cleaned table from `data/processed/`.
- Leave out the virtual environment, caches, and credentials. Git already ignores the raw and supplemental data files. The ZIP still includes them.
- Confirm the three filenames: `FinalProject_Parkes.zip`, `Report_Parkes.pdf`, and `Presentation_Parkes.pdf`.
- There is no ZIP-building script in this phase. Phase 9 builds the archive with those folders included on purpose.

## Calendar for a December 15 deadline

The hour is unknown, so Monday night is the finish line and Tuesday is the upload.

| Day | Work |
|---|---|
| Tue Dec 8 | Plan locked. Phase 1 foundation |
| Wed Dec 9 | Finish Phase 1 review, then start the source list |
| Thu Dec 10 | Phase 2 permission decision and notebook layout |
| Fri Dec 11 | Phase 3 scrape and raw CSV |
| Sat Dec 12 | Phase 4 cleaning and data-quality table |
| Sun Dec 13 | Phase 5 sample profile, tests, and charts |
| Mon Dec 14 | Phase 6 findings, report, and slides |
| Tue Dec 15 | Phase 9 ZIP check and Canvas upload |

## Data rules

- Keep raw CSV separate from the cleaned table.
- Store `collected_at` on every scraped row.
- Unknown amenities stay unknown. A missing gym is not recorded as "no gym."
- Do not invent listings, sample sizes, or significance tests.
- Flag extreme rents and square footage, then document the keep-or-drop decision.
- Derived fields from the NYBits scrape: rent per bedroom, amenity count, market group, and log monthly rent. Rent per square foot is dropped because NYBits has no square feet.

## Still open

The deadline hour on Tuesday, December 15. If Canvas names a different Tuesday, that date replaces this calendar.
