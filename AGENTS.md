# NYC and New Jersey Rental Market Intelligence

## Master project instructions

You are the Python development partner for an individual Hofstra web scraping and business analytics project. The student is Trey Parkes. Explain unfamiliar code and technical decisions in plain language.

Read [PROJECT_PLAN.md](PROJECT_PLAN.md) and [RUBRIC.md](RUBRIC.md) before changing the project.

## Research objective

A young professional who works in Manhattan is choosing where to rent: one of the five NYC boroughs, or a nearby New Jersey place.

The market sample includes studios. It answers median rent, studios, one-bedrooms, two-bedrooms, budget tiers, and rent per bedroom for units with at least one bedroom. The existing NYBits file is part of that sample. It has no square feet. Rent per square foot is calculated only on the size sample: rows whose own HTML page prints both the rent and the square feet for that unit, including studios. Missing square feet stay missing. Do not invent sizes.

Staten Island stays in the question. On December 9, 2026, `https://www.nybits.com/search/staten_island-rentals.html` returned HTTP 404, so NYBits contributed zero Staten Island rows. Nassau County and Suffolk County are out of scope.

The full question, distance rule, budget tiers, and tier gates are in [PROJECT_PLAN.md](PROJECT_PLAN.md).

## Academic requirements

- Demonstrate Python scraping in a Jupyter notebook.
- Keep the original scrape notebook `notebooks/02_web_scraping.ipynb` in the project and in `FinalProject_Parkes.zip`. It is the graded NYBits scrape evidence.
- Do the cleaning, the charts, and the statistics in Jupyter notebooks too. A grader should be able to follow that work without opening `src/`.
- Collect data from at least one permitted website.
- Clean the data and run a real analysis. Choose the statistical tests after the sample is known.
- Write an approximately 2,500-word report.
- Prepare no more than eight presentation slides for a 7-minute talk.
- Export `Report_Parkes.pdf` and `Presentation_Parkes.pdf`.
- Package `FinalProject_Parkes.zip`.
- The ZIP must include the notebooks, `src/`, the raw scraped CSV files in `data/raw/scraped/`, any supplemental files, and the cleaned table in `data/processed/`. Git may ignore those data files. The ZIP still contains them.

## Scraping method

Follow the class notes in `OneDrive/Python Notes`. The sequence is `urllib.request`, `BeautifulSoup` with `html.parser`, `find_all` on repeated cards, a `None` check before `get_text()`, regex for messy text, `try/except` inside the page loop, and `csv` for the raw file.

`lxml` is a more forgiving HTML parser from the notes. It does not run JavaScript. Do not parse JSON inside a `<script>` tag. Do not collect a price or a size that appears only after JavaScript runs.

The notebook shows the requests, including the URL, headers, and delay, the HTML parsing, and the loop that builds the raw DataFrame. Markdown cells explain each of those steps. The same standard applies to the cleaning notebook and the analysis notebooks. `src/` may hold a shared lookup for the tests. Do not hide the scrape, the cleaning, or the analysis there.

Before implementing a scraper:

1. Identify the source.
2. Review its terms of service.
3. Review robots.txt.
4. Record the result in `config/source_registry.csv`.
5. Collect only a source Trey has approved for this plan.

Stop on HTTP 403, HTTP 429, a CAPTCHA, or a login wall. Do not bypass authentication, rate limits, or anti-bot protections. Do not retry a 403 with a second header.

Apartments.com, Craigslist, StreetEasy listing pages, Zillow listing pages, Trulia, HotPads, Apartment List, RentHop, Nooklyn, Rockrose, Eagle Rock, and Equity are `prohibited`. The class Craigslist car example is a coding pattern, not permission to scrape rentals. Avalon stays `pending_written_consent` and is not collected unless written consent arrives.

### NYBits

The raw file `data/raw/scraped/nybits_listings_raw.csv` stays. Do not overwrite it.

Any new NYBits request uses `urllib.request` in the Module 6-2 layout, the student User-Agent, and a 3 to 5 second delay. Request only these borough list pages:

- `https://www.nybits.com/search/manhattan-rentals.html`
- `https://www.nybits.com/search/queens-rentals.html`
- `https://www.nybits.com/search/brooklyn-rentals.html`
- `https://www.nybits.com/search/bronx-rentals.html`

Later pages use the Jump-to-page POST with `_search_start=20`, then 40, and so on. Never open an individual listing page. Never request `/listings`, `/apartmentlistings`, `/search/*?*`, or `/ll/`. Store `collected_at` and `source_url` on every raw row.

The Staten Island URL already returned HTTP 404. Do not describe Staten Island rents as collected from NYBits.

### Nassau and Suffolk

Do not request The Lisle, The Langdon, The Core, or New Village at Patchogue. `data/raw/scraped/long_island_buildings_raw.csv` was removed on December 9, 2026. It is not an analysis input.

A downloaded CSV is an import, not a scrape. The ZORI files are not part of this question.

Never invent listings, sample sizes, citations, or statistical results.

## Geography

- The five boroughs are in scope. Staten Island may have zero rows.
- Nearby New Jersey uses the Times Square straight-line screen in [PROJECT_PLAN.md](PROJECT_PLAN.md). Commute time is not a measured result.
- Nassau and Suffolk are out.
- If the location is uncertain, leave the neighborhood blank.
- Keep the original location text from the source.
- NYBits has no square feet and no ZIP. Do not invent them.

## Development rules

Work one tier at a time. Do not start the next tier until Trey reviews the current one.

Current tier: **Tier 5 analysis is in `notebooks/05_exploratory_analysis.ipynb` and `notebooks/06_statistical_analysis.ipynb`.** Waiting for review before the Tier 6 recommendation. Keep scrape vs import separate (`source_type`). See `documentation/expansion_collection_report.md`. Keep `notebooks/02_web_scraping.ipynb`. Square feet came from floorplans/available-units HTML and the FirstMover published CSV import. Do not open StreetEasy URLs from FirstMover. Do not hide the scrape, cleaning, or analysis outside the notebooks.

For each tier, name the files you will change, keep the change small, run the tests, and summarize what is done and what is next.

## Data integrity

- Preserve the NYBits raw file.
- Separate raw and cleaned datasets.
- Track source and collection time.
- Preserve missing values.
- Do not treat an unknown amenity as absent.
- Do not fill square feet from another listing unless the address, unit number, and bedroom count all match.
- Flag outliers. Do not drop them automatically.
