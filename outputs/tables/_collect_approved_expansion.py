"""Collect approved expansion sources: Biltmore + Arabella scrapes, FirstMover import.

Class-method urllib only for HTML. FirstMover is a published CSV import.
No StreetEasy listing URLs are opened.
"""

from __future__ import annotations

import csv
import re
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

USER_AGENT = (
    "HofstraStudentRentalResearch/1.0 "
    "(Trey Parkes; educational project; contact via Hofstra course)"
)
PAUSE = 4
TIMEOUT = 60
RAW_SCRAPED = Path("data/raw/scraped")
RAW_SUPP = Path("data/raw/supplemental")
LOG_PATH = Path("outputs/tables/expansion_request_log.csv")
SUMMARY_PATH = Path("outputs/tables/expansion_collection_summary.csv")
NYBITS = RAW_SCRAPED / "nybits_listings_raw.csv"

FIRSTMOVER_URL = (
    "https://raw.githubusercontent.com/benfwalla/firstmover-open-data-project/"
    "main/public/data/2026-11.csv"
)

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
    "source_type",
    "pricing_note",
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
    return any(
        m in lower
        for m in [
            "access denied",
            "pardon our interruption",
            "cf-challenge",
            "attention required",
            "verify you are human",
        ]
    )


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
    # Starting at $3,225 style without comma thousands sometimes
    m = re.search(r"(?:starting at|from)\s*(\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?)", text, re.I)
    if m:
        return re.sub(r"\s+", "", m.group(1))
    return ""


def parse_beds_baths_sqft(text):
    beds = ""
    baths = ""
    sqft = ""
    prop_type = ""
    if re.search(r"\bStudio\b", text, re.I):
        beds = "Studio"
        prop_type = "studio"
    else:
        bed_m = re.search(r"\b(\d+)\s*(?:bed|br|bedroom)\b", text, re.I)
        if bed_m:
            beds = bed_m.group(1)
            prop_type = "apartment"
    bath_m = re.search(r"\b(\d+(?:\.\d+)?)\s*bath", text, re.I)
    if bath_m:
        baths = bath_m.group(1)
    sqft_m = re.search(
        r"(\d{3,4}(?:\s*[–-]\s*\d{3,4})?)\s*(?:sq\.?\s*ft\.?|sqft|SF)",
        text,
        re.I,
    )
    if sqft_m:
        sqft = sqft_m.group(1).replace(" ", "").replace("–", "-")
    return beds, baths, sqft, prop_type


def sample_role(rent, sqft):
    if rent and sqft:
        return "market_and_size"
    if rent:
        return "market"
    return ""


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RAW_FIELDS, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in RAW_FIELDS})


def parse_greystar(source_name, url, city, state, borough, market_group, html, collected_at):
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("a.jd-fp-floorplan-card")
    page_text = soup.get_text(" ", strip=True)
    approx = "yes" if re.search(r"approximate|approx\.|artist.?s rendering", page_text, re.I) else "no"
    installment = "yes" if re.search(r"installment", page_text, re.I) else "no"
    rows = []
    skipped = 0
    for idx, card in enumerate(cards, start=1):
        text = card.get_text(" ", strip=True)
        title = card.find(class_="jd-fp-card-info__title")
        unit = title.get_text(" ", strip=True) if title is not None else ""
        beds, baths, sqft, prop_type = parse_beds_baths_sqft(text)
        rent = parse_rent(text)
        if not rent or not sqft:
            skipped += 1
            continue
        role = sample_role(rent, sqft)
        if role != "market_and_size":
            skipped += 1
            continue
        rent_type = "total_monthly_leasing_price"
        if re.search(r"base rent", text, re.I):
            # still prefer /mo total when present
            if re.search(r"total monthly", text, re.I):
                rent_type = "total_monthly_leasing_price"
            else:
                rent_type = "base_rent"
        rows.append(
            {
                "listing_id": f"{source_name.lower().replace(' ', '')}-{idx}-{unit or 'card'}",
                "source_name": source_name,
                "listing_url": url,
                "page_kind": "floorplans",
                "property_name": source_name,
                "unit_identifier": unit,
                "borough": borough,
                "neighborhood": "",
                "city": city,
                "state": state,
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
                "observation_level": "floorplan",
                "rent_type": rent_type,
                "square_feet_is_approximate": approx,
                "source_type": "scrape",
                "pricing_note": "verify_installment_language" if installment == "yes" else "",
            }
        )
    return rows, len(cards), skipped


def parse_arabella(html, url, collected_at):
    """Arabella floor-plans page: plan blocks with starting-at rent and sqft."""
    soup = BeautifulSoup(html, "html.parser")
    page_text = soup.get_text(" ", strip=True)
    installment = "yes" if re.search(r"installment", page_text, re.I) else "no"
    approx = "yes" if re.search(r"approximate|approx\.|artist.?s rendering", page_text, re.I) else "no"

    rows = []
    skipped = 0
    # Prefer repeated plan cards if present
    cards = soup.select("div.floorplan-block, div.fp-card, div.unit-template, article, div.plan")
    if len(cards) < 3:
        # Fallback: split on Starting at / floor plan labels in text blocks
        cards = []
        for tag in soup.find_all(["div", "section", "li"]):
            t = tag.get_text(" ", strip=True)
            if re.search(r"\$\s?\d{1,3},\d{3}", t) and re.search(r"sq\.?\s*ft|sqft", t, re.I):
                if 40 < len(t) < 800:
                    cards.append(tag)

    seen = set()
    for idx, card in enumerate(cards, start=1):
        text = card.get_text(" ", strip=True)
        key = re.sub(r"\s+", " ", text.lower())[:180]
        if key in seen:
            continue
        seen.add(key)
        beds, baths, sqft, prop_type = parse_beds_baths_sqft(text)
        rent = parse_rent(text)
        if not rent:
            m = re.search(r"Starting at\s*(\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?)", text, re.I)
            if m:
                rent = re.sub(r"\s+", "", m.group(1))
        if not rent or not sqft:
            skipped += 1
            continue
        # unit / plan name
        unit = ""
        h = card.find(["h2", "h3", "h4"])
        if h is not None:
            unit = h.get_text(" ", strip=True)
        if not unit:
            um = re.search(r"\b([A-Z]?\d+[A-Z]?)\b", text)
            unit = um.group(1) if um else f"plan-{idx}"
        rows.append(
            {
                "listing_id": f"arabella-{idx}-{unit}",
                "source_name": "The Arabella",
                "listing_url": url,
                "page_kind": "floor_plans",
                "property_name": "The Arabella",
                "unit_identifier": unit,
                "borough": "Bronx",
                "neighborhood": "Fordham",
                "city": "Bronx",
                "state": "NY",
                "zip_code": "",
                "latitude": "",
                "longitude": "",
                "monthly_rent": rent,
                "bedrooms": beds,
                "bathrooms": baths,
                "square_feet": sqft,
                "property_type": prop_type or ("studio" if beds == "Studio" else "apartment"),
                "availability_date": "",
                "amenities": "",
                "listing_description": text[:300],
                "collected_at": collected_at,
                "market_group": "Bronx",
                "sample_role": "market_and_size",
                "observation_level": "floorplan",
                "rent_type": "starting_rent",
                "square_feet_is_approximate": approx,
                "source_type": "scrape",
                "pricing_note": (
                    "site_warns_rates_may_be_lease_installments"
                    if installment == "yes"
                    else "verify_monthly_vs_installment"
                ),
            }
        )
    return rows, len(cards), skipped


def import_firstmover(collected_at):
    status, body, final, err = fetch(FIRSTMOVER_URL)
    out_path = RAW_SUPP / "firstmover_nyc_2026_11_raw.csv"
    log = {
        "source_name": "FirstMover NYC Open Data",
        "url": FIRSTMOVER_URL,
        "final_url": final,
        "status": "" if status is None else status,
        "error": err or "",
        "blocked_page": "no",
        "stop_reason": "",
        "cards_found": "",
        "rows_saved": 0,
        "skipped_incomplete": "",
        "rows_with_square_feet": "",
        "source_type": "import",
        "requested_at": collected_at,
    }
    if status != 200 or not body:
        log["stop_reason"] = err or f"status_{status}"
        return [], log

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(body)

    # Count without rewriting schema; cleaning maps later.
    text = body.decode("utf-8", errors="replace")
    reader = csv.DictReader(io := __import__("io").StringIO(text))
    n = 0
    with_sqft = 0
    for rec in reader:
        n += 1
        sq = (rec.get("sqft") or "").strip()
        if sq and sq not in {"0", "0.0"}:
            with_sqft += 1
    log["rows_saved"] = n
    log["rows_with_square_feet"] = with_sqft
    log["cards_found"] = n
    print("FirstMover saved", out_path, "rows", n, "with_sqft", with_sqft)
    return [{"output_file": str(out_path), "rows": n, "with_sqft": with_sqft}], log


def main():
    nybits_before = NYBITS.stat().st_size if NYBITS.exists() else None
    logs = []
    summaries = []

    # 1) FirstMover import
    collected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("*** FirstMover import")
    fm_summary, fm_log = import_firstmover(collected_at)
    logs.append(fm_log)
    if fm_summary:
        summaries.append(
            {
                "source_name": "FirstMover NYC Open Data",
                "market_group": "NYC+NJ import",
                "rows_saved": fm_summary[0]["rows"],
                "with_rent": fm_summary[0]["rows"],
                "with_square_feet": fm_summary[0]["with_sqft"],
                "market_and_size_rows": fm_summary[0]["with_sqft"],
                "source_type": "import",
                "output_file": "firstmover_nyc_2026_11_raw.csv",
                "notes": "Published CSV import. Do not open StreetEasy URLs in file.",
            }
        )

    # 2) Biltmore
    time.sleep(PAUSE)
    bilt_url = "https://thebiltmoreny.com/floorplans/"
    collected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("*** The Biltmore", bilt_url)
    status, body, final, err = fetch(bilt_url)
    text = body.decode("utf-8", errors="replace") if body else ""
    blocked = page_blocked(text) if text else False
    stop = ""
    if status in (403, 429):
        stop = f"stop_on_status_{status}"
    if blocked:
        stop = (stop + "; blocked_page") if stop else "blocked_page"
    rows = []
    cards = skipped = 0
    if status == 200 and body and not blocked:
        rows, cards, skipped = parse_greystar(
            "The Biltmore",
            bilt_url,
            "New York",
            "NY",
            "Manhattan",
            "Manhattan",
            body,
            collected_at,
        )
    out = RAW_SCRAPED / "the_biltmore_floorplans_raw.csv"
    if rows:
        write_csv(out, rows)
    elif out.exists():
        out.unlink()
    logs.append(
        {
            "source_name": "The Biltmore",
            "url": bilt_url,
            "final_url": final,
            "status": "" if status is None else status,
            "error": err or "",
            "blocked_page": "yes" if blocked else "no",
            "stop_reason": stop,
            "cards_found": cards,
            "rows_saved": len(rows),
            "skipped_incomplete": skipped,
            "rows_with_square_feet": sum(1 for r in rows if r["square_feet"]),
            "source_type": "scrape",
            "requested_at": collected_at,
        }
    )
    summaries.append(
        {
            "source_name": "The Biltmore",
            "market_group": "Manhattan",
            "rows_saved": len(rows),
            "with_rent": sum(1 for r in rows if r["monthly_rent"]),
            "with_square_feet": sum(1 for r in rows if r["square_feet"]),
            "market_and_size_rows": sum(1 for r in rows if r["sample_role"] == "market_and_size"),
            "source_type": "scrape",
            "output_file": out.name if rows else "",
            "notes": stop or f"cards_found={cards}; skipped={skipped}",
        }
    )
    print(" Biltmore rows", len(rows), "stop", stop)

    # 3) Arabella
    time.sleep(PAUSE)
    ara_url = "https://www.arabellabx.com/floor-plans/"
    collected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("*** The Arabella", ara_url)
    status, body, final, err = fetch(ara_url)
    text = body.decode("utf-8", errors="replace") if body else ""
    blocked = page_blocked(text) if text else False
    stop = ""
    if status in (403, 429):
        stop = f"stop_on_status_{status}"
    if blocked:
        stop = (stop + "; blocked_page") if stop else "blocked_page"
    rows = []
    cards = skipped = 0
    if status == 200 and body and not blocked:
        rows, cards, skipped = parse_arabella(body, ara_url, collected_at)
    out = RAW_SCRAPED / "the_arabella_floor_plans_raw.csv"
    if rows:
        write_csv(out, rows)
    elif out.exists():
        out.unlink()
    logs.append(
        {
            "source_name": "The Arabella",
            "url": ara_url,
            "final_url": final,
            "status": "" if status is None else status,
            "error": err or "",
            "blocked_page": "yes" if blocked else "no",
            "stop_reason": stop,
            "cards_found": cards,
            "rows_saved": len(rows),
            "skipped_incomplete": skipped,
            "rows_with_square_feet": sum(1 for r in rows if r["square_feet"]),
            "source_type": "scrape",
            "requested_at": collected_at,
        }
    )
    summaries.append(
        {
            "source_name": "The Arabella",
            "market_group": "Bronx",
            "rows_saved": len(rows),
            "with_rent": sum(1 for r in rows if r["monthly_rent"]),
            "with_square_feet": sum(1 for r in rows if r["square_feet"]),
            "market_and_size_rows": sum(1 for r in rows if r["sample_role"] == "market_and_size"),
            "source_type": "scrape",
            "output_file": out.name if rows else "",
            "notes": stop or f"cards_found={cards}; skipped={skipped}; installment note flagged",
        }
    )
    print(" Arabella rows", len(rows), "stop", stop)

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(logs[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(logs)
    with SUMMARY_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summaries[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(summaries)

    nybits_after = NYBITS.stat().st_size if NYBITS.exists() else None
    print("saved", LOG_PATH)
    print("saved", SUMMARY_PATH)
    print("nybits untouched", nybits_before == nybits_after, nybits_after)


if __name__ == "__main__":
    main()
