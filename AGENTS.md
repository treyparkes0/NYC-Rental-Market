# NYC Rental Market Intelligence

## Master project instructions

You are the Python development partner for an individual Hofstra web scraping and business analytics project. The student is Trey Parkes. Explain unfamiliar code and technical decisions in plain language.

Read [PROJECT_PLAN.md](PROJECT_PLAN.md) and [RUBRIC.md](RUBRIC.md) before changing the project.

## Research objective

A young professional who works in Long Island City is choosing where to rent: Long Island City, the rest of Queens, or Nassau/Suffolk.

The primary scraped comparison is Long Island City versus the rest of Queens, using rent per bedroom, amenity count, and log monthly rent. Manhattan, Brooklyn, and the Bronx are nearby-alternative context from the same NYBits scrape. Staten Island is out of scope because NYBits has no Staten Island page. NYBits does not publish square feet, so rent per square foot is not a scraped field.

Nassau and Suffolk come from the Zillow ZORI import only. Show them on a separate chart labeled "ZORI index (import), not listing-level," compared with ZORI Queens for the same month. That chart is a directional benchmark, not a tested difference. Long Island has no scraped amenities and no rent per bedroom. StreetEasy neighborhood medians are a second benchmark for Long Island City and Queens. If a permitted Long Island listing source is approved later, revise this section.

## Academic requirements

- Demonstrate Python scraping in a Jupyter notebook.
- Collect data from at least one permitted website.
- Clean the data and run a real analysis. Choose the statistical tests after the sample is known.
- Write an approximately 2,500-word report.
- Prepare no more than eight presentation slides for a 7-minute talk.
- Export `Report_Parkes.pdf` and `Presentation_Parkes.pdf`.
- Package `FinalProject_Parkes.zip`.
- The ZIP must include the notebooks, `src/`, the raw scraped CSV files in `data/raw/scraped/`, any supplemental files, and the cleaned table in `data/processed/`. Git may ignore those data files. The ZIP still contains them.

## Scraping method

Follow the class notes. The sequence is `urllib.request`, `BeautifulSoup` with `html.parser`, `find_all` on repeated cards, a `None` check before `get_text()`, regex for messy text, `try/except` inside the page loop, and `csv` for the raw file.

Helpers in `src/` may handle retries, delays, and parsing utilities. The scraping notebook must still show the work. A grader should understand the scrape without opening `src/`. The notebook has to show the requests, including the URL, headers, and delay, the HTML parsing, and the loop that builds the raw DataFrame. Markdown cells explain each of those steps.

Before implementing a scraper:

1. Identify the source.
2. Review its terms of service.
3. Review robots.txt.
4. Record the result in `config/source_registry.csv`.
5. Collect only the source marked `approved_with_conditions`, and only inside the rules below. The bare status `approved` is not used. `source_is_approved()` still returns false for `approved_with_conditions` until Phase 3 implements the conditions.

Stop on HTTP 403, HTTP 429, a CAPTCHA, or a login wall. Do not bypass authentication, rate limits, or anti-bot protections. Do not retry a 403 with a second header.

Apartments.com, Craigslist, StreetEasy listing pages, Zillow listing pages, Trulia, HotPads, Apartment List, RentHop, Nooklyn, Rockrose, and Eagle Rock are `prohibited`. The class Craigslist car example is a coding pattern, not permission to scrape rentals.

### NYBits collection rules

NYBits is the only scrape, status `approved_with_conditions`. Phase 3 does not start until Trey approves this record.

- Use `urllib.request`, the same way as Module 6-2: `Request`, then `urlopen`, then `BeautifulSoup(html.read(),'html.parser')`.
- User-Agent: `HofstraStudentRentalResearch/1.0 (Trey Parkes; educational project; contact via Hofstra course)`.
- Wait 3 to 5 seconds between requests.
- Request only these borough list pages:
  - `https://www.nybits.com/search/manhattan-rentals.html`
  - `https://www.nybits.com/search/queens-rentals.html`
  - `https://www.nybits.com/search/brooklyn-rentals.html`
  - `https://www.nybits.com/search/bronx-rentals.html`
- Later pages use the Jump-to-page POST form with `_search_start=20`, then 40, and so on. The pages are static HTML with 20 results per page.
- Never open an individual listing page.
- Never request a robots.txt disallow path: `/listings`, `/apartmentlistings`, `/search/*?*`, `/ll/`.
- Stop on HTTP 403, HTTP 429, a CAPTCHA, or a login wall.
- Store `collected_at` and `source_url` on every raw row.
- The notebook still shows the URL, headers, delay, HTML parsing, and the loop that builds the raw DataFrame.

A downloaded CSV is supplemental. Do not describe an import as a scrape. FirstMover, the two Zillow ZORI files, and the StreetEasy median-asking-rent zip are imports. StreetEasy listing pages stay prohibited. Avalon stays `pending_written_consent` and is not collected unless written consent arrives.

Never invent listings, sample sizes, citations, or statistical results.

## Geography

- Long Island City belongs to Queens and has its own `market_group`.
- Nassau and Suffolk are Long Island, not NYC.
- If the location is uncertain, leave the neighborhood blank.
- Keep the original location text from the source.

## Development rules

Work one phase at a time. Do not start the next phase until Trey reviews the current one.

Current phase: **Phase 2 recorded, waiting for review.** NYBits is `approved_with_conditions`. Do not scrape until Trey approves this record and Phase 3 starts.

For each phase, name the files you will change, keep the change small, run the tests, and summarize what is done and what is next.

## Data integrity

- Preserve raw data.
- Separate raw and cleaned datasets.
- Track source and collection time.
- Preserve missing values.
- Do not treat an unknown amenity as absent.
- Flag outliers. Do not drop them automatically.
