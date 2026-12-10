"""Build notebooks/03_append_new_listings.ipynb.

The notebook re-requests the approved HTML pages, keeps every saved raw row,
and writes only new cards to a separate file.
"""

from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "notebooks" / "03_append_new_listings.ipynb"


def md(text):
    return new_markdown_cell(text.strip() + "\n")


def code(text):
    return new_code_cell(text.strip() + "\n")


cells = []

cells.append(md("""
# 03. Append new listings

The December raw files stay as they are. This notebook reads them, requests the same approved pages again, and appends a card only when it is not already saved.

A card is the same card when the source, address, unit, bedrooms, square feet, and rent all match. Posting age and the collection time are not part of that match, because those change even when the listing does not. A new address is appended. The same address at a new rent is appended. The same card is skipped.

The new rows go in `data/raw/scraped/appended_new_listings.csv`. `data/raw/scraped/nybits_listings_raw.csv` is never opened for writing. Notebook 02 is not run, so The Lisle and The Langdon are not requested.

This pass can only see the pages as they are tonight. It cannot recover a listing that was never saved.
"""))

cells.append(md("""
## Setup

`urllib.request` fetches each page. `BeautifulSoup` with `html.parser` reads the HTML. `time.sleep(4)` waits between requests. The student User-Agent is the same one used on December 8 and December 9.

The first code cell records the size of every saved raw file. The last cell checks those sizes again.
"""))

cells.append(code(r"""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import ast
import csv
import re
import time
from datetime import datetime

USER_AGENT = "HofstraStudentRentalResearch/1.0 (Trey Parkes; educational project; contact via Hofstra course)"
PAUSE_SECONDS = 4

ROOT = Path.cwd()
if not (ROOT / "data").exists() and (ROOT.parent / "data").exists():
    ROOT = ROOT.parent

RAW_DIR = ROOT / "data" / "raw" / "scraped"
SUPP_DIR = ROOT / "data" / "raw" / "supplemental"
APPEND_PATH = RAW_DIR / "appended_new_listings.csv"
LOG_PATH = ROOT / "outputs" / "tables" / "append_request_log.csv"
SUMMARY_PATH = ROOT / "outputs" / "tables" / "append_collection_summary.csv"
NYBITS_PATH = RAW_DIR / "nybits_listings_raw.csv"

PROTECTED = [
    NYBITS_PATH,
    SUPP_DIR / "firstmover_nyc_2026_11_raw.csv",
]


def file_signature(path):
    if not path.exists():
        return None
    stat = path.stat()
    return (stat.st_size, stat.st_mtime_ns)


before_signatures = {}
for path in sorted(RAW_DIR.glob("*.csv")):
    before_signatures[str(path)] = file_signature(path)
for path in PROTECTED:
    before_signatures[str(path)] = file_signature(path)

print("project root", ROOT)
print("saved raw files", len(before_signatures))
print("nybits bytes", before_signatures[str(NYBITS_PATH)][0])
print("append file exists", APPEND_PATH.exists())
"""))

cells.append(md("""
## Match key

The key is the source, the address, the unit, the bedroom count, the square feet, and the rent. Square feet stay blank when the page does not print them. NYBits has no unit number and no square feet, so those parts of its key stay blank.

`already_saved` means that exact card is in a December file or in the append file from an earlier run. `rent_changed` means the same source, address, unit, bedrooms, and square feet are already saved at a different rent. `new_listing` means that identity was not saved.
"""))

cells.append(code(r"""
SAVED_FILES = [
    "nybits_listings_raw.csv",
    "hoboken_point_floorplans_raw.csv",
    "harbor_1500_floorplans_raw.csv",
    "the_roxy_available_units_raw.csv",
    "glenwood_search_raw.csv",
    "hamilton_cove_floorplans_raw.csv",
    "oliver_on_the_hudson_floorplans_raw.csv",
    "cast_iron_lofts_floorplans_raw.csv",
    "willoughby_floor_plans_raw.csv",
    "461_dean_availability_raw.csv",
    "hearthstone_floorplans_raw.csv",
    "silver_lake_floorplans_raw.csv",
    "the_juliana_floor_plans_raw.csv",
    "the_biltmore_floorplans_raw.csv",
    "the_arabella_floor_plans_raw.csv",
]

APPEND_FIELDS = [
    "source_name",
    "listing_url",
    "page_kind",
    "property_name",
    "unit_identifier",
    "address",
    "borough",
    "neighborhood",
    "city",
    "state",
    "monthly_rent",
    "bedrooms",
    "bathrooms",
    "square_feet",
    "square_feet_is_approximate",
    "amenities",
    "collected_at",
    "market_group",
    "sample_role",
    "observation_level",
    "rent_type",
    "pricing_note",
    "append_reason",
    "source_file",
]


def norm(value):
    text = "" if value is None else str(value)
    text = text.replace("$", "").replace(",", "")
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text


def card_identity(source, address, unit, beds, sqft):
    return (norm(source), norm(address), norm(unit), norm(beds), norm(sqft))


saved_rents = {}


def remember(identity, rent_norm):
    saved_rents.setdefault(identity, set()).add(rent_norm)


def classify(identity, rent_norm):
    rents = saved_rents.get(identity)
    if rents is None:
        return "new_listing"
    if rent_norm in rents:
        return "already_saved"
    return "rent_changed"


def load_saved_file(path):
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fieldnames = reader.fieldnames or []
    return fieldnames, rows


for file_name in SAVED_FILES:
    path = RAW_DIR / file_name
    fieldnames, rows = load_saved_file(path)
    for row in rows:
        if "source_name" in fieldnames:
            source = row.get("source_name", "")
            address = row.get("property_name", "")
            unit = row.get("unit_identifier", "")
            beds = row.get("bedrooms", "")
            sqft = row.get("square_feet", "")
            rent = row.get("monthly_rent", "")
        else:
            source = "NYBits"
            address = row.get("address", "")
            unit = ""
            beds = row.get("beds", "")
            sqft = ""
            rent = row.get("rent", "")
        remember(card_identity(source, address, unit, beds, sqft), norm(rent))

if APPEND_PATH.exists():
    fieldnames, rows = load_saved_file(APPEND_PATH)
    for row in rows:
        remember(
            card_identity(
                row.get("source_name", ""),
                row.get("address", "") or row.get("property_name", ""),
                row.get("unit_identifier", ""),
                row.get("bedrooms", ""),
                row.get("square_feet", ""),
            ),
            norm(row.get("monthly_rent", "")),
        )

if len(saved_rents) < 100:
    raise RuntimeError("Saved listing keys did not load. No pages will be requested.")

print("saved identities", len(saved_rents))
"""))

cells.append(md("""
## Allowed NYBits pages

The first page of each borough is a GET. Later pages POST the Jump-to-page form. Staten Island is not requested. The form action is refused when it points at `/listings`, `/apartmentlistings`, `/search/` with a question mark, or `/ll/`.

HTTP 403 and HTTP 429 stop NYBits. A page whose visible text says captcha or access denied also stops NYBits. Script and style tags are removed before that check.
"""))

cells.append(code(r"""
stop_nybits = False
pagination_open = True
jump_action = ""
jump_hidden = []
jump_buttons = []
page_first_listing = ""
request_log = []
nybits_rows = []
new_rows = []

queens_name = "Queens"
queens_url = "https://www.nybits.com/search/queens-rentals.html"
other_boroughs = [
    ["Manhattan", "https://www.nybits.com/search/manhattan-rentals.html"],
    ["Brooklyn", "https://www.nybits.com/search/brooklyn-rentals.html"],
    ["Bronx", "https://www.nybits.com/search/bronx-rentals.html"],
]


def action_is_blocked(action_url):
    if action_url is None or action_url == "":
        return True
    lowered = action_url.lower()
    if "/apartmentlistings" in lowered:
        return True
    if "/listings" in lowered:
        return True
    if "/ll/" in lowered:
        return True
    if "/search/" in lowered and "?" in lowered:
        return True
    return False


def nybits_page(borough_name, page_url, form_bytes, search_start):
    global stop_nybits
    global jump_action
    global jump_hidden
    global jump_buttons
    global page_first_listing

    method = "GET"
    if form_bytes is not None:
        method = "POST"
    print("*** Scraping page:", borough_name, "search_start=" + str(search_start), method, page_url, "***")
    requested_at = str(datetime.now())
    try:
        if form_bytes is None:
            request = Request(page_url, headers={"User-Agent": USER_AGENT})
        else:
            request = Request(page_url, data=form_bytes, headers={"User-Agent": USER_AGENT})
        html = urlopen(request, timeout=30)
    except HTTPError as e:
        print(e)
        print("-----------------------HTTPError----------------------")
        request_log.append(["NYBits", borough_name, search_start, page_url, method, e.code, 0, requested_at, ""])
        if e.code == 403 or e.code == 429:
            print("Stopping NYBits on status", e.code)
            stop_nybits = True
        return None
    except URLError as e:
        print("Server could not be found")
        print("-----------------------URLError----------------------")
        request_log.append(["NYBits", borough_name, search_start, page_url, method, "URLError", 0, requested_at, str(e.reason)])
        return None

    status = html.status
    bs = BeautifulSoup(html.read(), "html.parser")
    for tag in bs.find_all("script"):
        tag.decompose()
    for tag in bs.find_all("style"):
        tag.decompose()
    page_text = bs.get_text(" ", strip=True).lower()
    if "captcha" in page_text or "access denied" in page_text:
        print("Stopping NYBits. The page text contains captcha or access denied.")
        request_log.append(["NYBits", borough_name, search_start, page_url, method, status, 0, requested_at, "blocked_page"])
        stop_nybits = True
        return None

    try:
        cards = bs.find_all("article", {"class": "card"})
    except AttributeError:
        print("Tag was not found")
        print("-----------------------AttributeError----------------------")
        request_log.append(["NYBits", borough_name, search_start, page_url, method, status, 0, requested_at, "attribute_error"])
        return None

    print("Status", status, "cards", len(cards))
    request_log.append(["NYBits", borough_name, search_start, page_url, method, status, len(cards), requested_at, ""])
    if len(cards) == 0:
        print("Page has no listings")
        print("---------------------No listings on the page------------------------")
        stop_nybits = True
        return None

    if form_bytes is None:
        jump_action = ""
        jump_hidden = []
        jump_buttons = []
        pagination = bs.find("div", {"class": "sr_pagination"})
        if pagination is not None:
            form = pagination.find("form")
            if form is not None:
                action = form.get("action")
                if action is not None:
                    jump_action = action
                for hidden in form.find_all("input", {"type": "hidden"}):
                    name = hidden.get("name")
                    value = hidden.get("value")
                    if name is not None:
                        if value is None:
                            value = ""
                        jump_hidden.append([name, value])
                for button in form.find_all("input", {"type": "submit"}):
                    name = button.get("name")
                    value = button.get("value")
                    if name is not None:
                        if value is None:
                            value = ""
                        jump_buttons.append([name, value])
    title = cards[0].find("a", {"class": "card__title"})
    address = cards[0].find("p", {"class": "card__adress"})
    bits = []
    if title is not None:
        bits.append(" ".join(title.get_text().split()))
    if address is not None:
        bits.append(" ".join(address.get_text().split()))
    page_first_listing = " | ".join(bits)
    scraped = []
    for card in cards:
        price = card.find("div", {"class": "card__price"})
        info = card.find("p", {"class": "card__info"})
        address = card.find("p", {"class": "card__adress"})
        facilities = card.find("div", {"class": "card__facilities"})
        rent = ""
        if price is not None:
            rent = " ".join(price.get_text().split())
        posting_age = ""
        manager = ""
        if info is not None:
            spans = info.find_all("span")
            if len(spans) > 0:
                posting_age = " ".join(spans[0].get_text().split())
            if len(spans) > 1:
                manager = " ".join(spans[1].get_text().split())
        address_text = ""
        neighborhood = ""
        borough_code = ""
        if address is not None:
            address_text = " ".join(address.get_text().split())
            found = re.findall(r"\(([^,]+),\s*([A-Za-z]{2})\)", address_text)
            if len(found) > 0:
                neighborhood = found[0][0].strip()
                borough_code = found[0][1].strip()
                address_text = address_text.split("(")[0].strip()
        beds = ""
        baths = ""
        amenity_text = ""
        if facilities is not None:
            uls = facilities.find_all("ul")
            if len(uls) > 0:
                lis = uls[0].find_all("li")
                if len(lis) > 0:
                    beds = lis[0].get_text().strip()
                if len(lis) > 1:
                    baths = lis[1].get_text().strip()
            if len(uls) > 1:
                amenity_bits = []
                for li in uls[1].find_all("li"):
                    amenity_bits.append(li.get_text().strip())
                amenity_text = ", ".join(amenity_bits)
        label_bits = []
        for label in card.find_all("span", {"class": "card__label"}):
            label_bits.append(" ".join(label.get_text().split()))
        no_fee = ""
        if len(label_bits) > 0:
            no_fee = ", ".join(label_bits)
        scraped.append([rent, beds, baths, address_text, neighborhood, borough_code, manager, no_fee, posting_age, amenity_text, requested_at, page_url])
    return scraped


def post_body(hidden_pairs, buttons, search_start):
    pairs = []
    for pair in hidden_pairs:
        pairs.append((pair[0], pair[1]))
    needle = "_search_start=" + str(search_start) + "&"
    chosen_name = None
    chosen_value = None
    for button in buttons:
        if needle in button[0]:
            chosen_name = button[0]
            chosen_value = button[1]
    if chosen_name is None:
        return None
    pairs.append((chosen_name, chosen_value))
    return urllib_parse_urlencode(pairs)


import urllib.parse as urllib_parse


def urllib_parse_urlencode(pairs):
    return urllib_parse.urlencode(pairs).encode()
"""))

cells.append(md("""
## Queens, then the other boroughs

`time.sleep(4)` runs between NYBits requests. Queens page 2 is the pagination check. If that page repeats page 1, later pages are not requested. Manhattan, Brooklyn, and the Bronx use the same Jump-to-page buttons from their own first page.

These rows are held in memory. They are not written back to the December NYBits file.
"""))

cells.append(code(r"""
scraped = nybits_page(queens_name, queens_url, None, 0)
if scraped is not None:
    for row in scraped:
        nybits_rows.append(row)
    queens_first = page_first_listing
    number_of_pages = len(jump_buttons)
    print("Queens page choices", number_of_pages)
    if number_of_pages == 0 or number_of_pages > 40:
        print("Queens Jump-to-page list is missing, empty, or longer than 40. Stopping NYBits pagination.")
        pagination_open = False
        if number_of_pages > 40:
            stop_nybits = True
    else:
        saved_action = jump_action
        saved_hidden = []
        for pair in jump_hidden:
            saved_hidden.append([pair[0], pair[1]])
        saved_buttons = []
        for button in jump_buttons:
            saved_buttons.append([button[0], button[1]])
        if action_is_blocked(saved_action) is True:
            print("Form action is not allowed:", saved_action)
            print("Stopping NYBits.")
            stop_nybits = True
        else:
            if number_of_pages < 2:
                print("Queens has no page 2 choice. The pagination check was not sent.")
                pagination_open = False
            else:
                time.sleep(PAUSE_SECONDS)
                search_start = 20
                form_bytes = post_body(saved_hidden, saved_buttons, search_start)
                if form_bytes is not None:
                    scraped2 = nybits_page(queens_name, saved_action, form_bytes, search_start)
                    if scraped2 is not None:
                        print("Queens page 1 first listing:", queens_first)
                        print("Queens page 2 first listing:", page_first_listing)
                        if queens_first == page_first_listing:
                            print("Queens page 2 matches page 1. Stopping NYBits pagination. Page 2 rows are not kept.")
                            pagination_open = False
                        else:
                            print("Queens page 2 is different from page 1.")
                            for row in scraped2:
                                nybits_rows.append(row)
                            for i in range(number_of_pages):
                                if stop_nybits is False and pagination_open is True:
                                    if i >= 2:
                                        search_start = i * 20
                                        time.sleep(PAUSE_SECONDS)
                                        form_bytes = post_body(saved_hidden, saved_buttons, search_start)
                                        if form_bytes is not None:
                                            scraped_more = nybits_page(queens_name, saved_action, form_bytes, search_start)
                                            if scraped_more is not None:
                                                for row in scraped_more:
                                                    nybits_rows.append(row)
                                        else:
                                            print("No Jump-to-page field for search_start", search_start)
                else:
                    print("No Jump-to-page field for search_start 20. Stopping NYBits pagination.")
                    pagination_open = False

for borough in other_boroughs:
    if stop_nybits is False:
        time.sleep(PAUSE_SECONDS)
        borough_name = borough[0]
        borough_url = borough[1]
        scraped = nybits_page(borough_name, borough_url, None, 0)
        if scraped is not None:
            for row in scraped:
                nybits_rows.append(row)
            number_of_pages = len(jump_buttons)
            print(borough_name, "page choices", number_of_pages)
            if number_of_pages == 0:
                print(borough_name, "Jump-to-page list is missing or empty. No later pages were requested.")
            else:
                if number_of_pages > 40:
                    print(borough_name, "Jump-to-page list is longer than 40. Stopping NYBits.")
                    stop_nybits = True
                else:
                    saved_action = jump_action
                    saved_hidden = []
                    for pair in jump_hidden:
                        saved_hidden.append([pair[0], pair[1]])
                    saved_buttons = []
                    for button in jump_buttons:
                        saved_buttons.append([button[0], button[1]])
                    if action_is_blocked(saved_action) is True:
                        print("Form action is not allowed:", saved_action)
                        print("Stopping NYBits.")
                        stop_nybits = True
                    else:
                        if pagination_open is True:
                            for i in range(number_of_pages):
                                if stop_nybits is False and pagination_open is True:
                                    if i > 0:
                                        search_start = i * 20
                                        time.sleep(PAUSE_SECONDS)
                                        form_bytes = post_body(saved_hidden, saved_buttons, search_start)
                                        if form_bytes is not None:
                                            scraped_more = nybits_page(borough_name, saved_action, form_bytes, search_start)
                                            if scraped_more is not None:
                                                for row in scraped_more:
                                                    nybits_rows.append(row)
                                        else:
                                            print("No Jump-to-page field for search_start", search_start)

print("NYBits cards read tonight", len(nybits_rows))
"""))

cells.append(md("""
## Keep a NYBits card only when it is new

Posting age is stored on the December rows and ignored here. A repeated card is not written again. A changed rent is appended with `append_reason` set to `rent_changed`.
"""))

cells.append(code(r"""
nybits_new = 0
nybits_changed = 0
nybits_saved = 0
for row in nybits_rows:
    rent = row[0]
    beds = row[1]
    baths = row[2]
    address = row[3]
    neighborhood = row[4]
    borough_code = row[5]
    amenity_text = row[9]
    collected_at = row[10]
    source_url = row[11]
    identity = card_identity("NYBits", address, "", beds, "")
    reason = classify(identity, norm(rent))
    if reason == "already_saved":
        nybits_saved = nybits_saved + 1
        continue
    if reason == "rent_changed":
        nybits_changed = nybits_changed + 1
    else:
        nybits_new = nybits_new + 1
    remember(identity, norm(rent))
    new_rows.append({
        "source_name": "NYBits",
        "listing_url": source_url,
        "page_kind": "borough_list",
        "property_name": "",
        "unit_identifier": "",
        "address": address,
        "borough": borough_code,
        "neighborhood": neighborhood,
        "city": "New York",
        "state": "NY",
        "monthly_rent": rent,
        "bedrooms": beds,
        "bathrooms": baths,
        "square_feet": "",
        "square_feet_is_approximate": "",
        "amenities": amenity_text,
        "collected_at": collected_at,
        "market_group": "",
        "sample_role": "market",
        "observation_level": "listing",
        "rent_type": "",
        "pricing_note": "",
        "append_reason": reason,
        "source_file": "appended_new_listings.csv",
    })

print("NYBits already saved", nybits_saved)
print("NYBits new listings", nybits_new)
print("NYBits rent changes", nybits_changed)
"""))

cells.append(md("""
## Approved building pages

Each building has one approved URL. The card parsers are the same functions already shown in the collection notebooks. This notebook loads those functions and does not call their save steps, so the December building files are not rewritten.

Glenwood detail links that appear inside a card are stored as text. They are not requested. FirstMover is not requested. A redirect off the approved host is not parsed. HTTP 403, HTTP 429, or a block page stops that source and the loop moves to the next approved URL.
"""))

cells.append(code(r"""
SKIP_FUNCTIONS = {"import_firstmover", "main", "write_csv"}


def load_parsers(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    body = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name not in SKIP_FUNCTIONS:
            body.append(node)
    module = ast.Module(body=body, type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {
        "BeautifulSoup": BeautifulSoup,
        "re": re,
        "csv": csv,
        "datetime": datetime,
        "Path": Path,
        "Request": Request,
        "urlopen": urlopen,
        "HTTPError": HTTPError,
        "URLError": URLError,
        "time": time,
    }
    exec(compile(module, str(path), "exec"), namespace)
    return namespace


tier3 = load_parsers(ROOT / "outputs" / "tables" / "_tier3_collect.py")
sqft = load_parsers(ROOT / "outputs" / "tables" / "_sqft_passlist_collect.py")
expansion = load_parsers(ROOT / "outputs" / "tables" / "_collect_approved_expansion.py")

APPROVED_URLS = {
    "https://hobokenpoint.com/floorplans/",
    "https://harbor1500.com/floorplans/",
    "https://www.the-roxy.com/available-units",
    "https://www.glenwoodnyc.com/search-result/",
    "https://hamiltoncoveapts.com/floorplans/",
    "https://oliveronthehudson.com/floorplans/",
    "https://castironlofts.com/floorplans/",
    "https://www.willoughbybk.com/floor-plans/",
    "https://461dean.com/availability/",
    "https://hearthstoneastoria.com/floorplans/",
    "https://silverlakeapts.com/floorplans/",
    "https://www.thejulianaapartments.com/floor-plans/",
    "https://thebiltmoreny.com/floorplans/",
    "https://www.arabellabx.com/floor-plans/",
}


def page_blocked(text):
    lowered = text.lower()
    markers = [
        "access denied",
        "pardon our interruption",
        "cf-challenge",
        "attention required",
        "verify you are human",
    ]
    return any(marker in lowered for marker in markers)


def fetch_approved(url):
    print("*** Request", url)
    requested_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if url not in APPROVED_URLS:
        print("URL is not on the approved list. Not requested.")
        request_log.append(["building", "", "", url, "GET", "not_approved", 0, requested_at, "not_approved"])
        return None, b"", url, "not_approved", requested_at
    try:
        request = Request(url, headers={"User-Agent": USER_AGENT})
        response = urlopen(request, timeout=30)
    except HTTPError as e:
        print(e)
        print("-----------------------HTTPError----------------------")
        if e.code == 403 or e.code == 429:
            print("Stopping this source on status", e.code)
        request_log.append(["building", "", "", url, "GET", e.code, 0, requested_at, "HTTPError " + str(e.code)])
        return e.code, b"", url, "HTTPError " + str(e.code), requested_at
    except URLError as e:
        print("Server could not be found")
        print("-----------------------URLError----------------------")
        request_log.append(["building", "", "", url, "GET", "URLError", 0, requested_at, str(e.reason)])
        return None, b"", url, "URLError " + str(e.reason), requested_at
    status = response.status
    body = response.read()
    final = response.geturl()
    if urlparse(final).netloc != urlparse(url).netloc:
        print("Redirect left the approved host. Rows not kept.")
        request_log.append(["building", "", "", url, "GET", status, 0, requested_at, "redirect_off_host"])
        return status, b"", final, "redirect_off_host", requested_at
    text = body.decode("utf-8", errors="replace")
    if page_blocked(text):
        print("Stopping this source. The page is a block page.")
        request_log.append(["building", "", "", url, "GET", status, 0, requested_at, "blocked_page"])
        return status, b"", final, "blocked_page", requested_at
    request_log.append(["building", "", "", url, "GET", status, "", requested_at, ""])
    return status, body, final, None, requested_at


def blank_append(row, reason):
    item = {}
    for field in APPEND_FIELDS:
        item[field] = ""
    item["source_name"] = row.get("source_name", "")
    item["listing_url"] = row.get("listing_url", "")
    item["page_kind"] = row.get("page_kind", "")
    item["property_name"] = row.get("property_name", "")
    item["unit_identifier"] = row.get("unit_identifier", "")
    item["address"] = row.get("property_name", "")
    item["borough"] = row.get("borough", "")
    item["neighborhood"] = row.get("neighborhood", "")
    item["city"] = row.get("city", "")
    item["state"] = row.get("state", "")
    item["monthly_rent"] = row.get("monthly_rent", "")
    item["bedrooms"] = row.get("bedrooms", "")
    item["bathrooms"] = row.get("bathrooms", "")
    item["square_feet"] = row.get("square_feet", "")
    item["square_feet_is_approximate"] = row.get("square_feet_is_approximate", "")
    item["amenities"] = row.get("amenities", "")
    item["collected_at"] = row.get("collected_at", "")
    item["market_group"] = row.get("market_group", "")
    item["sample_role"] = row.get("sample_role", "")
    item["observation_level"] = row.get("observation_level", "")
    item["rent_type"] = row.get("rent_type", "")
    item["pricing_note"] = row.get("pricing_note", "")
    item["append_reason"] = reason
    item["source_file"] = "appended_new_listings.csv"
    return item


def take_new(rows):
    added = 0
    changed = 0
    saved = 0
    for row in rows:
        identity = card_identity(
            row.get("source_name", ""),
            row.get("property_name", ""),
            row.get("unit_identifier", ""),
            row.get("bedrooms", ""),
            row.get("square_feet", ""),
        )
        reason = classify(identity, norm(row.get("monthly_rent", "")))
        if reason == "already_saved":
            saved = saved + 1
            continue
        if reason == "rent_changed":
            changed = changed + 1
        else:
            added = added + 1
        remember(identity, norm(row.get("monthly_rent", "")))
        new_rows.append(blank_append(row, reason))
    return added, changed, saved


summary_rows = [
    {
        "source_name": "NYBits",
        "rows_read": len(nybits_rows),
        "already_saved": nybits_saved,
        "new_listings": nybits_new,
        "rent_changes": nybits_changed,
        "stop_reason": "stop_nybits" if stop_nybits else "",
    }
]

building_jobs = [
    {"source_name": "Hoboken Point", "url": "https://hobokenpoint.com/floorplans/", "parser": "tier3_greystar", "city": "Weehawken", "market_group": "Weehawken"},
    {"source_name": "Harbor 1500", "url": "https://harbor1500.com/floorplans/", "parser": "tier3_greystar", "city": "Weehawken", "market_group": "Weehawken"},
    {"source_name": "The Roxy", "url": "https://www.the-roxy.com/available-units", "parser": "roxy"},
    {"source_name": "Glenwood", "url": "https://www.glenwoodnyc.com/search-result/", "parser": "glenwood"},
    {"source_name": "Hamilton Cove", "url": "https://hamiltoncoveapts.com/floorplans/", "parser": "sqft_greystar", "city": "Weehawken", "state": "NJ", "market_group": "Weehawken", "page_kind": "floorplans", "approx_default": "yes"},
    {"source_name": "Oliver on the Hudson", "url": "https://oliveronthehudson.com/floorplans/", "parser": "sqft_greystar", "city": "Jersey City", "state": "NJ", "market_group": "Jersey City", "page_kind": "floorplans", "approx_default": "yes"},
    {"source_name": "Cast Iron Lofts", "url": "https://castironlofts.com/floorplans/", "parser": "sqft_greystar", "city": "Jersey City", "state": "NJ", "market_group": "Jersey City", "page_kind": "floorplans", "approx_default": "yes"},
    {"source_name": "Willoughby", "url": "https://www.willoughbybk.com/floor-plans/", "parser": "willoughby", "city": "Brooklyn", "state": "NY", "borough": "Brooklyn", "market_group": "Brooklyn"},
    {"source_name": "461 Dean", "url": "https://461dean.com/availability/", "parser": "sqft_greystar", "city": "Brooklyn", "state": "NY", "borough": "Brooklyn", "market_group": "Brooklyn", "page_kind": "availability", "approx_default": "yes"},
    {"source_name": "Hearthstone", "url": "https://hearthstoneastoria.com/floorplans/", "parser": "sqft_greystar", "city": "Astoria", "state": "NY", "borough": "Queens", "neighborhood": "Astoria", "market_group": "Queens", "page_kind": "floorplans", "approx_default": "yes"},
    {"source_name": "Silver Lake Apartments", "url": "https://silverlakeapts.com/floorplans/", "parser": "sqft_greystar", "city": "Staten Island", "state": "NY", "borough": "Staten Island", "market_group": "Staten Island", "page_kind": "floorplans", "approx_default": "yes"},
    {"source_name": "The Juliana", "url": "https://www.thejulianaapartments.com/floor-plans/", "parser": "juliana", "city": "Hoboken", "state": "NJ", "market_group": "Hoboken"},
    {"source_name": "The Biltmore", "url": "https://thebiltmoreny.com/floorplans/", "parser": "expansion_greystar", "city": "New York", "state": "NY", "borough": "Manhattan", "market_group": "Manhattan"},
    {"source_name": "The Arabella", "url": "https://www.arabellabx.com/floor-plans/", "parser": "arabella"},
]

for job in building_jobs:
    time.sleep(PAUSE_SECONDS)
    status, body, final, err, collected_at = fetch_approved(job["url"])
    rows = []
    cards = 0
    skipped = 0
    if status == 200 and body and err is None:
        kind = job["parser"]
        if kind == "tier3_greystar":
            rows, cards, skipped = tier3["parse_greystar_floorplans"](job["source_name"], job["url"], job["city"], job["market_group"], body, collected_at)
        elif kind == "roxy":
            rows, cards, skipped = tier3["parse_roxy"](job["url"], body, collected_at)
        elif kind == "glenwood":
            rows, cards, skipped = tier3["parse_glenwood"](job["url"], body, collected_at)
        elif kind == "sqft_greystar":
            rows, cards, skipped = sqft["parse_greystar"](job, body, collected_at)
        elif kind == "willoughby":
            rows, cards, skipped = sqft["parse_willoughby"](job, body, collected_at)
        elif kind == "juliana":
            rows, cards, skipped = sqft["parse_juliana"](job, body, collected_at)
        elif kind == "expansion_greystar":
            rows, cards, skipped = expansion["parse_greystar"](job["source_name"], job["url"], job["city"], job["state"], job["borough"], job["market_group"], body, collected_at)
        elif kind == "arabella":
            rows, cards, skipped = expansion["parse_arabella"](body, job["url"], collected_at)
    added, changed, saved = take_new(rows)
    print(job["source_name"], "status", status, "read", len(rows), "new", added, "rent changes", changed, "already saved", saved, "stop", err or "")
    summary_rows.append({
        "source_name": job["source_name"],
        "rows_read": len(rows),
        "already_saved": saved,
        "new_listings": added,
        "rent_changes": changed,
        "stop_reason": err or "",
    })
"""))

cells.append(md("""
## Save the new rows

The append file is the only raw file this notebook writes. If it already exists, tonight's new cards are added at the bottom. The December files are checked by size and modified time. A change in one of those files stops the notebook before the new file is treated as a replacement.
"""))

cells.append(code(r"""
after_signatures = {}
for path in sorted(RAW_DIR.glob("*.csv")):
    if path.resolve() == APPEND_PATH.resolve():
        continue
    after_signatures[str(path)] = file_signature(path)
for path in PROTECTED:
    after_signatures[str(path)] = file_signature(path)

for saved_path, signature in before_signatures.items():
    if Path(saved_path).resolve() == APPEND_PATH.resolve():
        continue
    if after_signatures.get(saved_path) != signature:
        raise RuntimeError(saved_path + " changed. Saved raw files must stay unchanged.")

write_header = not APPEND_PATH.exists()
APPEND_PATH.parent.mkdir(parents=True, exist_ok=True)
with APPEND_PATH.open("a", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=APPEND_FIELDS, lineterminator="\n")
    if write_header:
        writer.writeheader()
    for row in new_rows:
        writer.writerow(row)

LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
with LOG_PATH.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(["group", "borough", "search_start", "url", "method", "status", "cards", "requested_at", "note"])
    writer.writerows(request_log)

with SUMMARY_PATH.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=["source_name", "rows_read", "already_saved", "new_listings", "rent_changes", "stop_reason"], lineterminator="\n")
    writer.writeheader()
    writer.writerows(summary_rows)

print("appended rows this run", len(new_rows))
print("append file", APPEND_PATH)
print("nybits bytes still", file_signature(NYBITS_PATH)[0])
for item in summary_rows:
    print(item["source_name"], "read", item["rows_read"], "already saved", item["already_saved"], "new", item["new_listings"], "rent changes", item["rent_changes"], "stop", item["stop_reason"])
"""))

cells.append(md("""
## What this run added

`already_saved` is a card that was already in the December files. `new_listings` is a card that was not. `rent_changes` is the same place at a different rent. Both of those last two groups are in the append file, with tonight's `collected_at`.

The December scrape is still the December 8 and December 9 snapshot. The append file is the later snapshot. Days before the first save are still not in either file.
"""))

nb = new_notebook(cells=cells, metadata={"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}})
nbformat.write(nb, OUT)
print("wrote", OUT, "cells", len(cells))
