"""Feasibility scan for ChatGPT shortlist. Test only. No full collect."""

from __future__ import annotations

import csv
import io
import re
import time
import zipfile
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

UA = (
    "HofstraStudentRentalResearch/1.0 "
    "(Trey Parkes; educational project; contact via Hofstra course)"
)
PAUSE = 3.5
TIMEOUT = 30
OUT = Path("outputs/tables/chatgpt_shortlist_scan.csv")

CANDIDATES = [
    {
        "name": "The Biltmore",
        "market": "Manhattan",
        "url": "https://thebiltmoreny.com/floorplans/",
        "kind": "building_floorplans",
        "priority": 1,
        "notes_hint": "Already strong in prior scan; reconfirm.",
    },
    {
        "name": "The Arabella official",
        "market": "Bronx",
        "url": "https://www.arabellabx.com/floor-plans/",
        "kind": "building_floorplans",
        "priority": 2,
        "notes_hint": "Check installment vs monthly rent language.",
    },
    {
        "name": "The Arabella RentCafe",
        "market": "Bronx",
        "url": "https://www.rentcafe.com/apartments/ny/bronx/the-arabella/default.aspx",
        "kind": "rentcafe",
        "priority": 2,
        "notes_hint": "Compare to official Arabella; stop on 403.",
    },
    {
        "name": "Hudson Lofts Bronx",
        "market": "Bronx",
        "url": "https://www.hudsonloftsny.com/floorplans/the-bronx",
        "kind": "building_floorplans",
        "priority": 3,
        "notes_hint": "ChatGPT strong candidate.",
    },
    {
        "name": "One Ten Rentable",
        "market": "Jersey City",
        "url": "https://www.rentable.co/jersey-city-nj/one-ten",
        "kind": "rentable",
        "priority": 5,
        "notes_hint": "Check HTML vs JS and terms hints.",
    },
    {
        "name": "100 House Rentable building",
        "market": "Jersey City",
        "url": "https://www.rentable.co/jersey-city-nj/100-house",
        "kind": "rentable",
        "priority": 5,
        "notes_hint": "Building page; unit URL from ChatGPT may be too narrow.",
    },
    {
        "name": "100 House Rentable unit page",
        "market": "Jersey City",
        "url": "https://www.rentable.co/jersey-city-nj/100-hoboken-ave-unit-414",
        "kind": "rentable_unit",
        "priority": 5,
        "notes_hint": "Exact ChatGPT URL.",
    },
    {
        "name": "The Enclave Apartments.com",
        "market": "Jersey City",
        "url": "https://www.apartments.com/the-enclave-jersey-city-nj/016f5p0/",
        "kind": "apartments_com",
        "priority": 99,
        "notes_hint": "PROHIBITED platform. Do not collect. Lead only.",
        "prohibited": True,
    },
    {
        "name": "Hudson Property Management",
        "market": "NJ mixed",
        "url": "https://www.hudsonpm.com/property/listings",
        "kind": "pm_listings",
        "priority": 6,
        "notes_hint": "Recount rent+sqft with Cost: pattern.",
    },
]

CSV_CANDIDATES = [
    {
        "name": "FirstMover Nov 2026 CSV",
        "url": "https://raw.githubusercontent.com/benfwalla/firstmover-open-data-project/main/public/data/2026-11.csv",
        "kind": "csv_import",
    },
    {
        "name": "StreetEasy median asking rent ZIP",
        "url": "https://streeteasy-market-data-download.s3.amazonaws.com/rentals/All/medianAskingRent_All.zip",
        "kind": "csv_benchmark_zip",
    },
    {
        "name": "Roofy NYC rents page",
        "url": "https://roofy.io/nyc/rents",
        "kind": "csv_benchmark_page",
    },
    {
        "name": "Budget Leases data page",
        "url": "https://budgetleases.com/data",
        "kind": "csv_benchmark_page",
    },
]

rent_re = re.compile(
    r"\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?(?:\s*-\s*\$?\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?)?"
)
rent_loose = re.compile(r"\$\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?")
sqft_re = re.compile(r"\b\d{3,4}(?:\s*[–-]\s*\d{3,4})?\s*(?:sq\.?\s*ft\.?|sqft|SF)\b", re.I)
installment_re = re.compile(r"installment|prorated|not.*?monthly|lease installment", re.I)
approx_re = re.compile(r"approximate|approx\.|artist.?s rendering", re.I)
ban_re = re.compile(r"\b(scrape|scraping|spider|crawler|harvest|bots?)\b", re.I)


def fetch(url):
    req = Request(url, headers={"User-Agent": UA})
    try:
        with urlopen(req, timeout=TIMEOUT) as resp:
            return getattr(resp, "status", 200), resp.read(), resp.geturl(), None
    except HTTPError as e:
        body = e.read() if hasattr(e, "read") else b""
        return e.code, body, url, f"HTTPError {e.code}"
    except URLError as e:
        return None, b"", url, f"URLError {e.reason}"


def blocked(text):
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


def score_html(cand):
    requested = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    url = cand["url"]
    row = {
        "source_name": cand["name"],
        "market": cand["market"],
        "kind": cand["kind"],
        "priority": cand["priority"],
        "url": url,
        "final_url": "",
        "status": "",
        "error": "",
        "blocked_page": "no",
        "rent_in_html": "no",
        "sqft_in_html": "no",
        "beds_in_html": "no",
        "same_page_rent_sqft": "no",
        "installment_language": "no",
        "approx_size_language": "no",
        "policy_words": "",
        "rent_sample": "",
        "sqft_sample": "",
        "card_hint": "",
        "estimated_useful_rows": "",
        "recommendation": "reject",
        "notes": cand.get("notes_hint", ""),
        "requested_at": requested,
    }

    if cand.get("prohibited"):
        row["recommendation"] = "reject_prohibited"
        row["notes"] = "Apartments.com is prohibited in source_registry. Lead only. Not requested."
        row["status"] = "skipped"
        return row

    status, body, final, err = fetch(url)
    row["status"] = "" if status is None else status
    row["final_url"] = final
    row["error"] = err or ""

    if status in (403, 429):
        row["recommendation"] = "reject"
        row["notes"] = f"stop_on_status_{status}; {cand.get('notes_hint','')}"
        return row
    if status != 200 or not body:
        row["recommendation"] = "reject"
        row["notes"] = (err or f"status_{status}") + "; " + cand.get("notes_hint", "")
        return row

    text = body.decode("utf-8", errors="replace")
    if blocked(text):
        row["blocked_page"] = "yes"
        row["recommendation"] = "reject"
        row["notes"] = "blocked_page"
        return row

    soup = BeautifulSoup(body, "html.parser")
    visible = soup.get_text(" ", strip=True)
    rents = rent_re.findall(visible)
    if not rents:
        rents = rent_loose.findall(visible)
    sqfts = [m.group(0) for m in sqft_re.finditer(visible)]
    if rents:
        row["rent_in_html"] = "yes"
        row["rent_sample"] = "; ".join(rents[:5])
    if sqfts:
        row["sqft_in_html"] = "yes"
        row["sqft_sample"] = "; ".join(sqfts[:5])
    if re.search(r"\b(?:studio|\d+\s*bed)\b", visible, re.I):
        row["beds_in_html"] = "yes"
    if row["rent_in_html"] == "yes" and row["sqft_in_html"] == "yes":
        row["same_page_rent_sqft"] = "yes"
    if installment_re.search(visible):
        row["installment_language"] = "yes"
    if approx_re.search(visible):
        row["approx_size_language"] = "yes"
    row["policy_words"] = ",".join(sorted({m.group(0).lower() for m in ban_re.finditer(visible)}))

    greystar = len(soup.select("a.jd-fp-floorplan-card"))
    unit_tmpl = len(soup.select("div.unit-template"))
    mt_rows = len(soup.select("div.mt_list_row"))
    row["card_hint"] = f"greystar={greystar}; unit_template={unit_tmpl}; mt_list_row={mt_rows}; text_len={len(visible)}"

    # Hudson PM special count
    if "hudsonpm.com" in url:
        blocks = re.split(r"(?=Bedrooms:)", visible)
        ok = 0
        for block in blocks:
            if not re.search(r"Cost\s*:\s*\$", block, re.I):
                continue
            if re.search(r"Sq\.?Ft\.?\s*:\s*\d+", block, re.I):
                ok += 1
        row["estimated_useful_rows"] = str(ok)
        if ok:
            row["same_page_rent_sqft"] = "yes"
            row["rent_in_html"] = "yes"
            row["sqft_in_html"] = "yes"

    if row["same_page_rent_sqft"] == "yes":
        if cand["market"] in {"Manhattan", "Bronx"}:
            row["recommendation"] = "strong"
        else:
            row["recommendation"] = "possible"
        extra = []
        if row["installment_language"] == "yes":
            extra.append("verify installment vs monthly rent")
        if row["approx_size_language"] == "yes":
            extra.append("approx size language present")
        if cand["kind"] in {"rentable", "rentable_unit"}:
            extra.append("check Rentable terms before collect")
        row["notes"] = "; ".join(extra) if extra else "same-page rent+sqft in get_text()"
    elif row["rent_in_html"] == "yes":
        row["recommendation"] = "partial_market_only"
        row["notes"] = "rent yes; sqft missing in get_text()"
    elif row["sqft_in_html"] == "yes":
        row["recommendation"] = "partial_size_only"
        row["notes"] = "sqft yes; rent missing on this page"
    else:
        row["recommendation"] = "reject"
        row["notes"] = "no rent/sqft in get_text(); likely JS/shell/blocked fields"
    return row


def score_csv(cand):
    requested = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    row = {
        "source_name": cand["name"],
        "market": "benchmark_or_import",
        "kind": cand["kind"],
        "priority": 4 if "FirstMover" in cand["name"] else 8,
        "url": cand["url"],
        "final_url": "",
        "status": "",
        "error": "",
        "blocked_page": "no",
        "rent_in_html": "n/a",
        "sqft_in_html": "n/a",
        "beds_in_html": "n/a",
        "same_page_rent_sqft": "n/a",
        "installment_language": "n/a",
        "approx_size_language": "n/a",
        "policy_words": "",
        "rent_sample": "",
        "sqft_sample": "",
        "card_hint": "",
        "estimated_useful_rows": "",
        "recommendation": "reject",
        "notes": "",
        "requested_at": requested,
    }
    status, body, final, err = fetch(cand["url"])
    row["status"] = "" if status is None else status
    row["final_url"] = final
    row["error"] = err or ""
    if status != 200 or not body:
        row["notes"] = err or f"status_{status}"
        return row

    if cand["kind"] == "csv_import":
        text = body.decode("utf-8", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        fields = reader.fieldnames or []
        n = with_price = with_sqft = 0
        boroughs = {}
        for rec in reader:
            n += 1
            if n > 60000:
                break
            if (rec.get("price") or "").strip():
                with_price += 1
            sq = (rec.get("sqft") or "").strip()
            if sq and sq not in {"0", "0.0"}:
                with_sqft += 1
            b = (rec.get("borough") or "BLANK").strip() or "BLANK"
            boroughs[b] = boroughs.get(b, 0) + 1
        top = sorted(boroughs.items(), key=lambda x: -x[1])[:8]
        row["rent_in_html"] = "yes" if with_price else "no"
        row["sqft_in_html"] = "yes" if with_sqft else "no"
        row["beds_in_html"] = "yes" if "bedrooms" in fields else "no"
        row["same_page_rent_sqft"] = "yes" if with_price and with_sqft else "no"
        row["rent_sample"] = f"rows={n}; with_price={with_price}"
        row["sqft_sample"] = f"with_sqft={with_sqft}"
        row["card_hint"] = "boroughs=" + "; ".join(f"{k}:{v}" for k, v in top)
        row["estimated_useful_rows"] = str(with_sqft)
        row["recommendation"] = "strong_import"
        row["notes"] = "Import only. Keep source label. Do not open StreetEasy URLs in file."
        return row

    if cand["kind"] == "csv_benchmark_zip":
        try:
            with zipfile.ZipFile(io.BytesIO(body)) as zf:
                names = zf.namelist()
                row["card_hint"] = f"zip={names[:3]}"
                for name in names:
                    if name.lower().endswith(".csv"):
                        with zf.open(name) as handle:
                            head = handle.read(400).decode("utf-8", errors="replace")
                        row["rent_sample"] = head.splitlines()[0][:180]
                        break
            row["recommendation"] = "possible_benchmark"
            row["notes"] = "Neighborhood medians only. Not unit listings."
        except Exception as ex:
            row["notes"] = f"zip failed: {ex}"
        return row

    # pages that may link to CSV
    soup = BeautifulSoup(body, "html.parser")
    visible = soup.get_text(" ", strip=True)
    links = []
    for a in soup.find_all("a"):
        href = (a.get("href") or "").lower()
        label = a.get_text(" ", strip=True).lower()
        if ".csv" in href or "csv" in label or "download" in label:
            links.append(a.get("href"))
    row["card_hint"] = f"csvish_links={len(links)}; text_len={len(visible)}"
    row["rent_sample"] = "; ".join((links or [])[:5])
    if links or re.search(r"median|rent|borough|neighborhood", visible, re.I):
        row["recommendation"] = "possible_benchmark"
        row["notes"] = "Benchmark page reachable. Confirm CSV download and license before import."
    else:
        row["recommendation"] = "reject"
        row["notes"] = "No clear CSV/download found in HTML."
    return row


def main():
    rows = []
    for i, cand in enumerate(CANDIDATES):
        if i and not cand.get("prohibited"):
            time.sleep(PAUSE)
        print("***", cand["name"])
        row = score_html(cand)
        print(" ", row["status"], row["recommendation"], row["notes"][:90])
        rows.append(row)

    for i, cand in enumerate(CSV_CANDIDATES):
        time.sleep(PAUSE)
        print("***", cand["name"])
        row = score_csv(cand)
        print(" ", row["status"], row["recommendation"], row["notes"][:90])
        rows.append(row)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    print("saved", OUT)
    for label in ["strong", "strong_import", "possible", "possible_benchmark", "partial_market_only", "partial_size_only", "reject", "reject_prohibited"]:
        names = [r["source_name"] for r in rows if r["recommendation"] == label]
        if names:
            print(label, names)


if __name__ == "__main__":
    main()
