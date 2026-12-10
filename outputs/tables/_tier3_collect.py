"""Tier 3 collection for approved HTML pages. Class-method urllib scrape."""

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
LOG_PATH = Path("outputs/tables/tier3_request_log.csv")
SUMMARY_PATH = Path("outputs/tables/tier3_collection_summary.csv")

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
]


def fetch(url):
    req = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(req, timeout=TIMEOUT) as resp:
            body = resp.read()
            return getattr(resp, "status", 200), body, resp.geturl(), None
    except HTTPError as e:
        body = e.read() if hasattr(e, "read") else b""
        return e.code, body, url, f"HTTPError {e.code}"
    except URLError as e:
        return None, b"", url, f"URLError {e.reason}"


def page_blocked(text):
    lower = text.lower()
    # Real block pages, not a form widget that merely mentions captcha.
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
    bed_m = re.search(r"\b(\d+)\s*bed\b", text, re.I)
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
    # Prefer total monthly leasing price style: $3,334 - $3,534 /mo*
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


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RAW_FIELDS, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in RAW_FIELDS})


def parse_greystar_floorplans(source_name, url, city, market_group, html, collected_at):
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("a.jd-fp-floorplan-card")
    rows = []
    skipped_no_rent = 0
    for idx, card in enumerate(cards, start=1):
        text = card.get_text(" ", strip=True)
        title_tag = card.find(class_="jd-fp-card-info__title")
        unit = title_tag.get_text(" ", strip=True) if title_tag is not None else ""
        beds, baths, sqft, prop_type = parse_beds_baths_sqft(text)
        rent = parse_rent(text)
        if not rent:
            skipped_no_rent += 1
            continue
        role = sample_role(rent, sqft)
        rows.append(
            {
                "listing_id": f"{source_name.replace(' ', '').lower()}-{idx}-{unit or 'card'}",
                "source_name": source_name,
                "listing_url": url,
                "page_kind": "floorplans",
                "property_name": source_name,
                "unit_identifier": unit,
                "borough": "",
                "neighborhood": "",
                "city": city,
                "state": "NJ",
                "zip_code": "",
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
                "market_group": market_group,
                "sample_role": role,
            }
        )
    return rows, len(cards), skipped_no_rent


def parse_roxy(url, html, collected_at):
    soup = BeautifulSoup(html, "html.parser")
    lines = [ln.strip() for ln in soup.get_text("\n", strip=True).splitlines() if ln.strip()]
    rows = []
    i = 0
    while i < len(lines):
        m = re.match(r"^Unit\s+([A-Za-z0-9-]+)$", lines[i], re.I)
        if not m:
            i += 1
            continue
        unit = m.group(1)
        detail = lines[i + 1] if i + 1 < len(lines) else ""
        avail = ""
        rent = ""
        # Look ahead a few lines for availability and rent.
        for j in range(i + 1, min(i + 6, len(lines))):
            if re.search(r"/mo", lines[j], re.I) or lines[j].startswith("$"):
                rent = parse_rent(lines[j])
            if re.search(r"available", lines[j], re.I):
                avail = lines[j]
        beds, baths, sqft, prop_type = parse_beds_baths_sqft(detail)
        role = sample_role(rent, sqft)
        if role:
            rows.append(
                {
                    "listing_id": f"theroxy-{unit}",
                    "source_name": "The Roxy",
                    "listing_url": url,
                    "page_kind": "available_units",
                    "property_name": "The Roxy",
                    "unit_identifier": unit,
                    "borough": "",
                    "neighborhood": "",
                    "city": "Jersey City",
                    "state": "NJ",
                    "zip_code": "07304",
                    "latitude": "",
                    "longitude": "",
                    "monthly_rent": rent,
                    "bedrooms": beds,
                    "bathrooms": baths,
                    "square_feet": sqft,
                    "property_type": prop_type,
                    "availability_date": avail,
                    "amenities": "",
                    "listing_description": detail,
                    "collected_at": collected_at,
                    "market_group": "Jersey City",
                    "sample_role": role,
                }
            )
        i += 1
    return rows, len(rows), 0


def parse_glenwood(url, html, collected_at):
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("div.featured-card")
    rows = []
    for idx, card in enumerate(cards, start=1):
        neigh_tag = card.select_one(".product-area span")
        title_tag = card.select_one(".the-title h3 a")
        id_tag = card.select_one(".the-title .small")
        rent_tag = card.select_one(".monthy-rent span")
        detail_link = card.select_one("a.btn.btn-primary")
        text = card.get_text(" ", strip=True)
        neighborhood = neigh_tag.get_text(" ", strip=True) if neigh_tag is not None else ""
        property_name = title_tag.get_text(" ", strip=True) if title_tag is not None else ""
        listing_id = ""
        if id_tag is not None:
            listing_id = re.sub(r"^ID:\s*", "", id_tag.get_text(" ", strip=True), flags=re.I)
        rent = rent_tag.get_text(" ", strip=True) if rent_tag is not None else parse_rent(text)
        beds = ""
        baths = ""
        bed_m = re.search(r"Bedrooms\s*(S|\d+)", text, re.I)
        bath_m = re.search(r"Bathrooms\s*(\d+(?:\.\d+)?)", text, re.I)
        if bed_m:
            beds = "Studio" if bed_m.group(1).upper() == "S" else bed_m.group(1)
        if bath_m:
            baths = bath_m.group(1)
        # Infer borough-ish market from neighborhood text.
        market = "Manhattan"
        borough = "Manhattan"
        if re.search(r"Riverdale", neighborhood, re.I):
            market = "Bronx"
            borough = "Bronx"
        href = ""
        if detail_link is not None and detail_link.get("href"):
            href = detail_link.get("href")
        elif title_tag is not None and title_tag.get("href"):
            href = title_tag.get("href")
        role = sample_role(rent, "")
        if not role:
            continue
        rows.append(
            {
                "listing_id": f"glenwood-{listing_id or idx}",
                "source_name": "Glenwood",
                "listing_url": href or url,
                "page_kind": "search_result",
                "property_name": property_name,
                "unit_identifier": listing_id,
                "borough": borough,
                "neighborhood": neighborhood,
                "city": "New York",
                "state": "NY",
                "zip_code": "",
                "latitude": "",
                "longitude": "",
                "monthly_rent": rent.replace(" ", ""),
                "bedrooms": beds,
                "bathrooms": baths,
                "square_feet": "",
                "property_type": "studio" if beds == "Studio" else "apartment",
                "availability_date": "",
                "amenities": "",
                "listing_description": "",
                "collected_at": collected_at,
                "market_group": market,
                "sample_role": role,
            }
        )
    return rows, len(cards), 0


jobs = [
    {
        "source_name": "Hoboken Point",
        "url": "https://hobokenpoint.com/floorplans/",
        "parser": "greystar",
        "city": "Weehawken",
        "market_group": "Weehawken",
        "out_name": "hoboken_point_floorplans_raw.csv",
    },
    {
        "source_name": "Harbor 1500",
        "url": "https://harbor1500.com/floorplans/",
        "parser": "greystar",
        "city": "Weehawken",
        "market_group": "Weehawken",
        "out_name": "harbor_1500_floorplans_raw.csv",
    },
    {
        "source_name": "The Roxy",
        "url": "https://www.the-roxy.com/available-units",
        "parser": "roxy",
        "city": "Jersey City",
        "market_group": "Jersey City",
        "out_name": "the_roxy_available_units_raw.csv",
    },
    {
        "source_name": "Glenwood",
        "url": "https://www.glenwoodnyc.com/search-result/",
        "parser": "glenwood",
        "city": "New York",
        "market_group": "",
        "out_name": "glenwood_search_raw.csv",
    },
]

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
            rows, cards_found, skipped = parse_greystar_floorplans(
                job["source_name"],
                job["url"],
                job["city"],
                job["market_group"],
                body,
                collected_at,
            )
        elif job["parser"] == "roxy":
            rows, cards_found, skipped = parse_roxy(job["url"], body, collected_at)
        elif job["parser"] == "glenwood":
            rows, cards_found, skipped = parse_glenwood(job["url"], body, collected_at)

    out_path = RAW_DIR / job["out_name"]
    if rows:
        write_csv(out_path, rows)
    elif out_path.exists():
        # Do not leave a stale file if this run collected zero rows.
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
            "skipped_no_rent": skipped,
            "rows_with_square_feet": with_sqft,
            "requested_at": collected_at,
        }
    )
    summary_rows.append(
        {
            "source_name": job["source_name"],
            "rows_saved": len(rows),
            "with_rent": with_rent,
            "with_bedrooms_or_studio": with_beds,
            "with_square_feet": with_sqft,
            "market_and_size_rows": size_rows,
            "output_file": job["out_name"] if rows else "",
            "notes": stop_reason
            or (
                f"cards_found={cards_found}; skipped_no_rent={skipped}"
            ),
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
        print(" stopped this source; continuing to the next approved source")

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

print("saved", LOG_PATH)
print("saved", SUMMARY_PATH)
print("nybits untouched", (RAW_DIR / "nybits_listings_raw.csv").exists())
