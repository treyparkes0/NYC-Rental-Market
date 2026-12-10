"""Collect the approved eight-site square-feet pass list. Class-method urllib scrape."""

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from bs4 import BeautifulSoup
import csv
import re
import time
from datetime import datetime
from pathlib import Path

USER_AGENT = (
    "HofstraStudentRentalResearch/1.0 "
    "(Trey Parkes; educational project; contact via Hofstra course)"
)
PAUSE_SECONDS = 4
TIMEOUT = 30
RAW_DIR = Path("data/raw/scraped")
LOG_PATH = Path("outputs/tables/sqft_passlist_request_log.csv")
SUMMARY_PATH = Path("outputs/tables/sqft_passlist_collection_summary.csv")
NYBITS = RAW_DIR / "nybits_listings_raw.csv"

RAW_FIELDS = [
    "listing_id",
    "source_name",
    "listing_url",
    "page_kind",
    "property_name",
    "unit_identifier",
    "borough",
    "neighborhood",
    "city",
    "state",
    "zip_code",
    "latitude",
    "longitude",
    "monthly_rent",
    "bedrooms",
    "bathrooms",
    "square_feet",
    "property_type",
    "availability_date",
    "amenities",
    "listing_description",
    "collected_at",
    "market_group",
    "sample_role",
    "observation_level",
    "rent_type",
    "square_feet_is_approximate",
]


def fetch(url):
    req = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(req, timeout=TIMEOUT) as resp:
            return getattr(resp, "status", 200), resp.read(), resp.geturl(), None
    except HTTPError as e:
        body = e.read() if hasattr(e, "read") else b""
        return e.code, body, url, f"HTTPError {e.code}"
    except URLError as e:
        return None, b"", url, f"URLError {e.reason}"


def page_blocked(text):
    lower = text.lower()
    markers = [
        "access denied",
        "pardon our interruption",
        "cf-challenge",
        "attention required",
        "verify you are human",
    ]
    return any(m in lower for m in markers)


def sample_role(rent, sqft):
    has_rent = bool(rent and str(rent).strip())
    has_sqft = bool(sqft and str(sqft).strip())
    if has_rent and has_sqft:
        return "market_and_size"
    if has_rent:
        return "market"
    return ""


def parse_beds_baths_sqft(text):
    beds = ""
    baths = ""
    sqft = ""
    prop_type = ""
    studio = re.search(r"\bStudio\b", text, re.I)
    bed_m = re.search(r"\b(\d+)\s*(?:bed|br)\b", text, re.I)
    bath_m = re.search(r"\b(\d+(?:\.\d+)?)\s*bath\b", text, re.I)
    sqft_m = re.search(
        r"(\d{3,4}(?:\s*-\s*\d{3,4})?)\s*(?:sq\.?\s*ft\.?|sqft|SF)",
        text,
        re.I,
    )
    if studio:
        beds = "Studio"
        prop_type = "studio"
    elif bed_m:
        beds = bed_m.group(1)
        prop_type = "apartment"
    if bath_m:
        baths = bath_m.group(1)
    if sqft_m:
        sqft = sqft_m.group(1).replace(" ", "")
    return beds, baths, sqft, prop_type


def parse_rent(text):
    m = re.search(
        r"(\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?(?:\s*-\s*\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?)?)\s*/mo",
        text,
        re.I,
    )
    if m:
        return re.sub(r"\s+", "", m.group(1))
    m = re.search(
        r"\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?(?:\s*-\s*\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?)?",
        text,
    )
    if m:
        return re.sub(r"\s+", "", m.group(0))
    return ""


def detect_rent_type(text):
    if re.search(r"total monthly leasing price", text, re.I):
        return "total_monthly_leasing_price"
    if re.search(r"base rent", text, re.I):
        return "base_rent"
    if re.search(r"starting from|from \$", text, re.I):
        return "starting_rent"
    return "listed_rent"


def approx_size(text):
    return "yes" if re.search(r"approximate|approx\.|artist.?s rendering", text, re.I) else "no"


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RAW_FIELDS, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in RAW_FIELDS})


def base_row(job, collected_at, unit, rent, beds, baths, sqft, prop_type, text, idx, page_kind, obs):
    role = sample_role(rent, sqft)
    if not role:
        return None
    # Size sample requires both rent and sqft on this page.
    if role != "market_and_size":
        return None
    slug = re.sub(r"[^a-z0-9]+", "", job["source_name"].lower())
    return {
        "listing_id": f"{slug}-{idx}-{unit or 'card'}",
        "source_name": job["source_name"],
        "listing_url": job["url"],
        "page_kind": page_kind,
        "property_name": job["source_name"],
        "unit_identifier": unit,
        "borough": job.get("borough", ""),
        "neighborhood": job.get("neighborhood", ""),
        "city": job["city"],
        "state": job["state"],
        "zip_code": job.get("zip_code", ""),
        "latitude": "",
        "longitude": "",
        "monthly_rent": rent,
        "bedrooms": beds,
        "bathrooms": baths,
        "square_feet": sqft,
        "property_type": prop_type,
        "availability_date": "",
        "amenities": "",
        "listing_description": text[:300],
        "collected_at": collected_at,
        "market_group": job["market_group"],
        "sample_role": role,
        "observation_level": obs,
        "rent_type": detect_rent_type(text),
        "square_feet_is_approximate": approx_size(text) if job.get("approx_default") != "yes" else "yes",
    }


def parse_greystar(job, html, collected_at):
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("a.jd-fp-floorplan-card")
    rows = []
    skipped = 0
    page_approx = approx_size(soup.get_text(" ", strip=True))
    for idx, card in enumerate(cards, start=1):
        text = card.get_text(" ", strip=True)
        title_tag = card.find(class_="jd-fp-card-info__title")
        unit = title_tag.get_text(" ", strip=True) if title_tag is not None else ""
        beds, baths, sqft, prop_type = parse_beds_baths_sqft(text)
        rent = parse_rent(text)
        if not rent or not sqft:
            skipped += 1
            continue
        row = base_row(
            job,
            collected_at,
            unit,
            rent,
            beds,
            baths,
            sqft,
            prop_type,
            text,
            idx,
            job.get("page_kind", "floorplans"),
            "floorplan",
        )
        if row is None:
            skipped += 1
            continue
        if page_approx == "yes":
            row["square_feet_is_approximate"] = "yes"
        rows.append(row)
    return rows, len(cards), skipped


def parse_willoughby(job, html, collected_at):
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("div.unit-template")
    rows = []
    skipped = 0
    for idx, card in enumerate(cards, start=1):
        text = card.get_text(" ", strip=True)
        unit_tag = card.select_one("div.unit-name")
        plan_tag = card.select_one("h3")
        unit = unit_tag.get_text(" ", strip=True) if unit_tag is not None else ""
        plan = plan_tag.get_text(" ", strip=True) if plan_tag is not None else ""
        unit_id = f"{unit} {plan}".strip()
        beds, baths, sqft, prop_type = parse_beds_baths_sqft(text)
        # Prefer /mo total monthly price from first rent div
        rent = ""
        for rent_div in card.select("div.rent"):
            candidate = parse_rent(rent_div.get_text(" ", strip=True))
            if candidate and "/mo" in rent_div.get_text(" ", strip=True).lower().replace(" ", ""):
                rent = candidate
                break
            if not rent and candidate:
                rent = candidate
        if not rent:
            rent = parse_rent(text)
        if not rent or not sqft:
            skipped += 1
            continue
        avail = ""
        for rent_div in card.select("div.rent"):
            t = rent_div.get_text(" ", strip=True)
            if re.search(r"available", t, re.I):
                avail = t
        row = base_row(
            job,
            collected_at,
            unit_id,
            rent,
            beds,
            baths,
            sqft,
            prop_type,
            text,
            idx,
            "floor_plans",
            "individual_unit",
        )
        if row is None:
            skipped += 1
            continue
        row["availability_date"] = avail
        rows.append(row)
    return rows, len(cards), skipped


def parse_juliana(job, html, collected_at):
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("div.mt_list_row")
    rows = []
    skipped = 0
    for idx, card in enumerate(cards, start=1):
        text = card.get_text(" ", strip=True)
        if not re.search(r"\$\s?\d", text):
            skipped += 1
            continue
        if not re.search(r"sq\.?\s*ft|sqft", text, re.I):
            skipped += 1
            continue
        unit_tag = card.select_one("h4.mt_h4_heading")
        unit = unit_tag.get_text(" ", strip=True) if unit_tag is not None else ""
        beds, baths, sqft, prop_type = parse_beds_baths_sqft(text)
        rent = parse_rent(text)
        if not rent or not sqft:
            skipped += 1
            continue
        avail = ""
        if re.search(r"available", text, re.I):
            avail_m = re.search(r"AVAILABLE\s+(Available\s+Now|[^\s].{0,40})", text, re.I)
            avail = avail_m.group(1).strip() if avail_m else "Available"
        row = base_row(
            job,
            collected_at,
            unit,
            rent,
            beds,
            baths,
            sqft,
            prop_type,
            text,
            idx,
            "floor_plans",
            "individual_unit",
        )
        if row is None:
            skipped += 1
            continue
        row["availability_date"] = avail
        rows.append(row)
    return rows, len(cards), skipped


jobs = [
    {
        "source_name": "Hamilton Cove",
        "url": "https://hamiltoncoveapts.com/floorplans/",
        "parser": "greystar",
        "city": "Weehawken",
        "state": "NJ",
        "market_group": "Weehawken",
        "page_kind": "floorplans",
        "approx_default": "yes",
        "out_name": "hamilton_cove_floorplans_raw.csv",
    },
    {
        "source_name": "Oliver on the Hudson",
        "url": "https://oliveronthehudson.com/floorplans/",
        "parser": "greystar",
        "city": "Jersey City",
        "state": "NJ",
        "market_group": "Jersey City",
        "page_kind": "floorplans",
        "approx_default": "yes",
        "out_name": "oliver_on_the_hudson_floorplans_raw.csv",
    },
    {
        "source_name": "Cast Iron Lofts",
        "url": "https://castironlofts.com/floorplans/",
        "parser": "greystar",
        "city": "Jersey City",
        "state": "NJ",
        "market_group": "Jersey City",
        "page_kind": "floorplans",
        "approx_default": "yes",
        "out_name": "cast_iron_lofts_floorplans_raw.csv",
    },
    {
        "source_name": "Willoughby",
        "url": "https://www.willoughbybk.com/floor-plans/",
        "parser": "willoughby",
        "city": "Brooklyn",
        "state": "NY",
        "borough": "Brooklyn",
        "market_group": "Brooklyn",
        "out_name": "willoughby_floor_plans_raw.csv",
    },
    {
        "source_name": "461 Dean",
        "url": "https://461dean.com/availability/",
        "parser": "greystar",
        "city": "Brooklyn",
        "state": "NY",
        "borough": "Brooklyn",
        "market_group": "Brooklyn",
        "page_kind": "availability",
        "approx_default": "yes",
        "out_name": "461_dean_availability_raw.csv",
    },
    {
        "source_name": "Hearthstone",
        "url": "https://hearthstoneastoria.com/floorplans/",
        "parser": "greystar",
        "city": "Astoria",
        "state": "NY",
        "borough": "Queens",
        "neighborhood": "Astoria",
        "market_group": "Queens",
        "page_kind": "floorplans",
        "approx_default": "yes",
        "out_name": "hearthstone_floorplans_raw.csv",
    },
    {
        "source_name": "Silver Lake Apartments",
        "url": "https://silverlakeapts.com/floorplans/",
        "parser": "greystar",
        "city": "Staten Island",
        "state": "NY",
        "borough": "Staten Island",
        "market_group": "Staten Island",
        "page_kind": "floorplans",
        "approx_default": "yes",
        "out_name": "silver_lake_floorplans_raw.csv",
    },
    {
        "source_name": "The Juliana",
        "url": "https://www.thejulianaapartments.com/floor-plans/",
        "parser": "juliana",
        "city": "Hoboken",
        "state": "NJ",
        "market_group": "Hoboken",
        "out_name": "the_juliana_floor_plans_raw.csv",
    },
]

nybits_before = NYBITS.stat().st_size if NYBITS.exists() else None

log_rows = []
summary_rows = []

for i, job in enumerate(jobs):
    if i:
        time.sleep(PAUSE_SECONDS)
    collected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("***", job["source_name"], job["url"])
    status, body, final, err = fetch(job["url"])
    text = body.decode("utf-8", errors="replace") if body else ""
    blocked = page_blocked(text)
    stop_reason = ""
    if status in (403, 429):
        stop_reason = f"stop_on_status_{status}"
    if blocked:
        stop_reason = (stop_reason + "; blocked_page") if stop_reason else "blocked_page"

    rows = []
    cards_found = 0
    skipped = 0
    if status == 200 and not blocked and body:
        if job["parser"] == "greystar":
            rows, cards_found, skipped = parse_greystar(job, body, collected_at)
        elif job["parser"] == "willoughby":
            rows, cards_found, skipped = parse_willoughby(job, body, collected_at)
        elif job["parser"] == "juliana":
            rows, cards_found, skipped = parse_juliana(job, body, collected_at)

    out_path = RAW_DIR / job["out_name"]
    if rows:
        write_csv(out_path, rows)
    elif out_path.exists():
        out_path.unlink()

    with_rent = sum(1 for r in rows if r["monthly_rent"])
    with_beds = sum(1 for r in rows if r["bedrooms"])
    with_sqft = sum(1 for r in rows if r["square_feet"])
    size_rows = sum(1 for r in rows if r["sample_role"] == "market_and_size")

    log_rows.append(
        {
            "source_name": job["source_name"],
            "url": job["url"],
            "final_url": final,
            "status": "" if status is None else status,
            "error": err or "",
            "blocked_page": "yes" if blocked else "no",
            "stop_reason": stop_reason,
            "cards_found": cards_found,
            "rows_saved": len(rows),
            "skipped_incomplete": skipped,
            "rows_with_square_feet": with_sqft,
            "requested_at": collected_at,
        }
    )
    summary_rows.append(
        {
            "source_name": job["source_name"],
            "market_group": job["market_group"],
            "rows_saved": len(rows),
            "with_rent": with_rent,
            "with_bedrooms_or_studio": with_beds,
            "with_square_feet": with_sqft,
            "market_and_size_rows": size_rows,
            "output_file": job["out_name"] if rows else "",
            "notes": stop_reason or f"cards_found={cards_found}; skipped_incomplete={skipped}",
        }
    )
    print(
        " status",
        status,
        "rows",
        len(rows),
        "sqft",
        with_sqft,
        "size_rows",
        size_rows,
        "stop",
        stop_reason,
    )
    if status in (403, 429) or blocked:
        print(" stopped this source; continuing to next approved source")

LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
with LOG_PATH.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(log_rows[0].keys()), lineterminator="\n")
    writer.writeheader()
    writer.writerows(log_rows)

with SUMMARY_PATH.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(
        handle, fieldnames=list(summary_rows[0].keys()), lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(summary_rows)

nybits_after = NYBITS.stat().st_size if NYBITS.exists() else None
print("saved", LOG_PATH)
print("saved", SUMMARY_PATH)
print("size sample rows", sum(r["market_and_size_rows"] for r in summary_rows))
print("nybits untouched", nybits_before == nybits_after, nybits_after)
