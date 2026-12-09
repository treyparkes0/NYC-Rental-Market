"""HTML listing scraper, filled in during Phase 3.

Class sequence, once a source is approved:

1. Open the page with urllib.request.urlopen.
2. Parse with BeautifulSoup(html, "html.parser").
3. find_all the repeated listing card.
4. find each field. If the tag is None, store a missing value.
5. Call get_text() only after the None check, then strip().
6. Save the raw rows with the csv module.

This module does not open a website.
"""


def scrape_listings(source_id):
    """Collect listings for one approved source.

    Phase 3 replaces this guard with the class scraping sequence.
    """
    raise RuntimeError(
        "Scraping is not implemented. "
        "Approve a source in config/source_registry.csv during Phase 2 first. "
        f"Requested source: {source_id}"
    )
