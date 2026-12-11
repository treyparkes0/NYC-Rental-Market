# How the scraping works

This is a plain-English walkthrough of the graded scrape. The code lives in `notebooks/02_web_scraping.ipynb` (NYBits borough list pages) and `notebooks/03_nybits_nj_collection.ipynb` (the NYBits New Jersey list page). Building floor-plan pages are in `notebooks/03_additional_html_collection.ipynb` and `notebooks/03_square_footage_collection.ipynb`.

`RUN_SCRAPE` is `False` in every one of those notebooks. With that switch off, the request cells print a message and do not open a website.

Notebook 02 already has a markdown cell before each code cell, so no explainer cells were added there, and its code was not changed.

## The request

Notebook 02 sets the switch, the student User-Agent, and a 4-second pause:

```python
RUN_SCRAPE=False

USER_AGENT='HofstraStudentRentalResearch/1.0 (Trey Parkes; educational project; contact via Hofstra course)'
PAUSE_SECONDS=4
```

The page function builds a `urllib.request.Request` with that User-Agent, then opens it:

```python
request=Request(page_url, headers={'User-Agent': USER_AGENT})
html=urlopen(request, timeout=30)
```

Later pages of a borough use the Jump-to-page POST. The same User-Agent goes on that request. Between requests the loop calls `time.sleep(PAUSE_SECONDS)`, which waits 4 seconds. The class notes do not pause, so the pause was added for this project.

The New Jersey notebook uses the same User-Agent and the same 4-second pause. Its start URL is `https://www.nybits.com/search/new_jersey-rentals.html`, which has no question mark.

## What gets parsed

The HTML is parsed with BeautifulSoup and `html.parser`. Script and style tags are removed before the page text is read, so a price that exists only inside a script tag is not collected.

```python
bs=BeautifulSoup(html.read(), 'html.parser')
scripts=bs.find_all('script')
cards=bs.find_all('article', {'class':'card'})
```

Each card is an `article` with class `card`. Inside a card, `find` reads the price, the info line, and the address. If a tag is missing, that field stays missing. The notebook never opens the link on the card. It never opens an individual listing page.

A URL with `?` is treated as blocked when it sits under `/search/`:

```python
if '/search/' in lowered and '?' in lowered:
    return True
```

The same helper also blocks `/listings`, `/apartmentlistings`, and `/ll/`. Those paths are disallowed in the NYBits robots.txt that was saved for this project.

On December 10, 2026 the New Jersey list page returned 20 cards. The Jump-to-page form action contained a question mark, so later pages were not requested. Three anchors that contained a question mark were skipped. No plain pagination link without a query string was on the page.

## What gets saved

Each raw row stores `collected_at` from `datetime.now()` and the page URL that was requested. The NYBits writer uses the `csv` module:

```python
writer.writerow(['rent', 'beds', 'baths', 'address', 'neighborhood', 'borough_code', 'manager', 'no_fee', 'posting_age', 'amenity_text', 'collected_at', 'source_url'])
```

The original file `data/raw/scraped/nybits_listings_raw.csv` is not overwritten. A later run that actually collects would write a separate rerun file.

## When the notebook stops

HTTP 403 and HTTP 429 set a stop flag. The loop does not retry, and it does not send a second header.

```python
if e.code==403 or e.code==429:
    print('Stopping NYBits on status', e.code)
    stop_nybits=True
```

If the page text contains "captcha" or "access denied", the same stop flag is set. The New Jersey notebook also stops on a login wall. There is no retry.

`RUN_SCRAPE` is checked before any request:

```python
if RUN_SCRAPE==False:
    print('RUN_SCRAPE is False. NYBits pages were not requested.')
```

## Robots, terms, and the registry

Before a source was collected, its terms and robots.txt were reviewed and written into `config/source_registry.csv`. `permission_status` is the decision (`approved_with_conditions`, `prohibited`, `out_of_scope`, and so on). `evidence_status` is `recorded` when that review was written down, and `missing` when it was not. Missing stays missing.

NYBits borough pages and the NYBits New Jersey list page are `approved_with_conditions`. The New Jersey robots file for that day is `documentation/nybits_robots_2026-12-10.txt`. User-agent `*` disallows `/listings`, `/apartmentlistings`, `/search/*?*`, and `/ll/`. The New Jersey list page has no query string, so the `/search/*?*` rule does not apply to that one URL.

StreetEasy listing pages, Zillow listing pages, and the other prohibited listing sites were not requested.

## Building pages

Square feet on the scraped side come from floor-plan and available-units pages, when the same HTML page prints rent and size for that unit or floor plan. Notebook 03 uses the same User-Agent and a 4-second pause:

```python
req = Request(url, headers={"User-Agent": USER_AGENT})
```

```python
if status in (403, 429):
```

Examples that were approved and collected include Hoboken Point (`https://hobokenpoint.com/floorplans/`) and Harbor 1500 (`https://harbor1500.com/floorplans/`). One failed building does not restart the others with a new header.

## Ten questions a professor may ask

**1. Why these sites?**
NYBits list pages print rent, beds, and baths in regular HTML, and the robots file tells us which paths to avoid. The building pages print rent and square feet on the same floor-plan page. StreetEasy and Zillow listing pages are prohibited, so they were not scraped. FirstMover is a published CSV, not a scrape.

**2. How did you avoid being blocked?**
The User-Agent names the student and the course. The pause is 4 seconds. Only list pages and approved floor-plan pages were requested. A 403, a 429, a CAPTCHA, or a login wall stops that source. There is no second header and no retry.

**3. Is it legal or ethical?**
The project followed the published robots.txt and the terms notes recorded in the source registry. Disallowed paths were not requested. `RUN_SCRAPE` stays False so a re-run does not hit the sites again. I am not claiming a court reviewed it. I am saying the collection stayed inside the rules we wrote down.

**4. Why combine the scrape with the FirstMover CSV?**
The scrape is mostly new or no-fee buildings, and it is thin outside Manhattan. FirstMover is the broad market, 13,836 rows, and it is labeled `import`. The analysis keeps both in one sample and uses source as a control. The 22.8 percent scraped premium is a finding about that segment.

**5. How did you handle duplicates?**
NYBits New Jersey started at 20 cards. After the within-file duplicate check, 16 rows were appended. Exact-key repeats in the combined file are flagged and kept. Cross-source duplicate rows are listed in `outputs/tables/cross_source_duplicates_removed.csv` (133 rows in that table).

**6. Why only 20 New Jersey cards?**
That is all the December 10, 2026 list page returned. The next pages existed only as a Jump-to-page form whose action contained a question mark, and those URLs were not requested. All 20 cards were Downtown Jersey City.

**7. What would you do with more time?**
I would not scrape prohibited sites. I would look for more permitted building pages that already print rent and size, and I would add a real commute-time source instead of guessing travel times. Staten Island and Fort Lee are still thin.

**8. Why not open each listing?**
The robots rules and the project rules limit collection to list pages and the Jump-to-page POST. Opening a listing URL would leave that boundary. Fields that are not on the card stay missing. NYBits cards have no square feet and no ZIP, and those were not invented.

**9. Why is `RUN_SCRAPE` False?**
The pages were already collected. A notebook re-run for grading or for the analysis should not request the sites again. Turning it on is a new collection, not a refresh of the charts.

**10. Are these signed leases?**
No. They are asking rents and floor plans on the day the page was saved. A landlord can change the rent. The tests describe this snapshot. They do not prove that one neighborhood causes a lower rent.
