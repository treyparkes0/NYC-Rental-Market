"""Broad feasibility scan: websites + CSV imports. Test only. No full collect."""

from __future__ import annotations

import csv
import io
import re
import time
import zipfile
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

USER_AGENT = (
    "HofstraStudentRentalResearch/1.0 "
    "(Trey Parkes; educational project; contact via Hofstra course)"
)
PAUSE = 3.5
TIMEOUT = 30
OUT = Path("outputs/tables/broad_source_scan.csv")

# Already collected / blocked / prohibited — skip request
SKIP_NAMES = {
    "NYBits",
    "Hoboken Point",
    "Harbor 1500",
    "The Roxy",
    "Glenwood",
    "Hamilton Cove",
    "Oliver on the Hudson",
    "Cast Iron Lofts",
    "Willoughby",
    "461 Dean",
    "Hearthstone",
    "Silver Lake Apartments",
    "The Juliana",
    "295J",
    "Modera Lofts",
    "Staten Island Urby",
    "685 First Avenue",
    "Rudin",
    "Related",
    "Avalon",
    "Equity",
}

HTML_CANDIDATES = [
    # Manhattan size priority
    {
        "name": "The Biltmore",
        "market": "Manhattan",
        "url": "https://thebiltmoreny.com/floorplans/",
        "kind": "building_floorplans",
    },
    {
        "name": "Hudson Landing",
        "market": "Manhattan",
        "url": "https://hudson-landing.com/floorplans/",
        "kind": "building_floorplans",
    },
    {
        "name": "The Chelsea NYC Greystar",
        "market": "Manhattan",
        "url": "https://www.thechelseanyc.com/floorplans/",
        "kind": "building_floorplans",
    },
    {
        "name": "Anagram NoMad",
        "market": "Manhattan",
        "url": "https://www.anagramnomad.com/floorplans/",
        "kind": "building_floorplans",
    },
    {
        "name": "Two Lincoln Square",
        "market": "Manhattan",
        "url": "https://twolincolnsquare.com/floorplans/",
        "kind": "building_floorplans",
    },
    {
        "name": "Aalto57",
        "market": "Manhattan",
        "url": "https://www.aalto57.com/floorplans/",
        "kind": "building_floorplans",
    },
    {
        "name": "Mima NYC",
        "market": "Manhattan",
        "url": "https://www.liveatmima.com/floorplans/",
        "kind": "building_floorplans",
    },
    {
        "name": "The Eugene",
        "market": "Manhattan",
        "url": "https://www.theeugene.com/floorplans/",
        "kind": "building_floorplans",
    },
    # Bronx
    {
        "name": "Maven Bronx",
        "market": "Bronx",
        "url": "https://www.mavenbx.com/floor-plans/",
        "kind": "building_floorplans",
    },
    {
        "name": "The Arabella Bronx",
        "market": "Bronx",
        "url": "https://www.arabellabx.com/floor-plans/",
        "kind": "building_floorplans",
    },
    {
        "name": "The Arches Mott Haven",
        "market": "Bronx",
        "url": "https://thearches.com/availability/",
        "kind": "availability",
    },
    {
        "name": "Lincoln at Bankside RentCafe",
        "market": "Bronx",
        "url": "https://lincolnbankside.securecafe.com/onlineleasing/lincoln-at-bankside/floorplans.aspx",
        "kind": "rentcafe",
    },
    # Queens / Brooklyn extras
    {
        "name": "Astoria West",
        "market": "Queens",
        "url": "https://www.astoriawest.com/floorplans/",
        "kind": "building_floorplans",
    },
    {
        "name": "The Forge LIC",
        "market": "Queens",
        "url": "https://www.theforgelic.com/floorplans/",
        "kind": "building_floorplans",
    },
    {
        "name": "Eagle Court Brooklyn",
        "market": "Brooklyn",
        "url": "https://www.eaglecourtapts.com/floorplans/",
        "kind": "building_floorplans",
    },
    # NJ PM / Meridia family
    {
        "name": "Hudson Property Management listings",
        "market": "NJ mixed",
        "url": "https://www.hudsonpm.com/property/listings",
        "kind": "pm_listings",
    },
    {
        "name": "Rivet 26 Meridia",
        "market": "Jersey City",
        "url": "https://rivet26.com/floorplans/",
        "kind": "building_floorplans",
    },
    {
        "name": "Meridia Park Ave WNY",
        "market": "West New York",
        "url": "https://www.meridiaparkave.com/floorplans/",
        "kind": "building_floorplans",
    },
    # Staten Island extra
    {
        "name": "The Lighthouse Point SI",
        "market": "Staten Island",
        "url": "https://www.thelighthousepoint.com/floorplans/",
        "kind": "building_floorplans",
    },
]

rent_re = re.compile(
    r"\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?(?:\s*-\s*\$?\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?)?"
)
sqft_re = re.compile(r"\b\d{3,4}(?:\s*[–-]\s*\d{3,4})?\s*(?:sq\.?\s*ft\.?|sqft|SF)\b", re.I)
bed_re = re.compile(r"\b(?:studio|\d+\s*bed)\b", re.I)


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


def score_html(name, market, url, kind):
    requested = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status, body, final, err = fetch(url)
    row = {
        "source_name": name,
        "market": market,
        "kind": kind,
        "url": url,
        "final_url": final,
        "status": "" if status is None else status,
        "error": err or "",
        "blocked_page": "no",
        "rent_in_html": "no",
        "sqft_in_html": "no",
        "beds_in_html": "no",
        "same_page_rent_sqft": "no",
        "rent_sample": "",
        "sqft_sample": "",
        "card_hint": "",
        "recommendation": "reject",
        "notes": "",
        "requested_at": requested,
    }
    if status in (403, 429):
        row["recommendation"] = "reject"
        row["notes"] = f"stop_on_status_{status}"
        return row
    if status != 200 or not body:
        row["recommendation"] = "reject"
        row["notes"] = err or f"status_{status}"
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
    sqfts = [m.group(0) for m in sqft_re.finditer(visible)]
    beds = bed_re.findall(visible)
    if rents:
        row["rent_in_html"] = "yes"
        row["rent_sample"] = "; ".join(rents[:4])
    if sqfts:
        row["sqft_in_html"] = "yes"
        row["sqft_sample"] = "; ".join(sqfts[:4])
    if beds:
        row["beds_in_html"] = "yes"
    if rents and sqfts:
        row["same_page_rent_sqft"] = "yes"

    greystar = len(soup.select("a.jd-fp-floorplan-card"))
    unit_tmpl = len(soup.select("div.unit-template"))
    mt_rows = len(soup.select("div.mt_list_row"))
    row["card_hint"] = f"greystar_cards={greystar}; unit_template={unit_tmpl}; mt_list_row={mt_rows}"

    if row["same_page_rent_sqft"] == "yes":
        if market in {"Manhattan", "Bronx"}:
            row["recommendation"] = "strong"
        else:
            row["recommendation"] = "possible"
        row["notes"] = "same-page rent+sqft in get_text()"
    elif row["rent_in_html"] == "yes":
        row["recommendation"] = "partial_market_only"
        row["notes"] = "rent yes, sqft missing or not in get_text()"
    elif row["sqft_in_html"] == "yes":
        row["recommendation"] = "partial_size_only"
        row["notes"] = "sqft yes, rent missing on this page"
    else:
        row["recommendation"] = "reject"
        row["notes"] = "no rent/sqft in get_text(); likely JS or marketing shell"
    return row


def inspect_firstmover():
    """Find a CSV link and sample borough/sqft coverage without storing full file long-term."""
    requested = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    base = "https://www.firstmovernyc.com/open-data"
    status, body, final, err = fetch(base)
    rows = []
    meta = {
        "source_name": "FirstMover NYC Open Data page",
        "market": "NYC+NJ",
        "kind": "csv_import_page",
        "url": base,
        "final_url": final,
        "status": "" if status is None else status,
        "error": err or "",
        "blocked_page": "no",
        "rent_in_html": "n/a",
        "sqft_in_html": "n/a",
        "beds_in_html": "n/a",
        "same_page_rent_sqft": "n/a",
        "rent_sample": "",
        "sqft_sample": "",
        "card_hint": "",
        "recommendation": "reject",
        "notes": "",
        "requested_at": requested,
    }
    if status != 200 or not body:
        meta["notes"] = err or "page_failed"
        return [meta]

    soup = BeautifulSoup(body, "html.parser")
    links = []
    for a in soup.find_all("a"):
        href = a.get("href") or ""
        label = a.get_text(" ", strip=True).lower()
        if href.lower().endswith(".csv") or "csv" in label or "download" in label:
            links.append(urljoin(final, href))
    # also raw hrefs that look like data files
    for a in soup.find_all("a"):
        href = a.get("href") or ""
        if any(x in href.lower() for x in [".csv", "listings", "open-data", "download"]):
            links.append(urljoin(final, href))
    links = list(dict.fromkeys(links))
    meta["card_hint"] = f"candidate_links={len(links)}"
    meta["notes"] = " | ".join(links[:8])
    rows.append(meta)

    # Try a few likely CDN/path patterns if page links are empty
    probe_urls = links[:5]
    if not probe_urls:
        # common patterns; may 404
        probe_urls = [
            "https://www.firstmovernyc.com/data/november-2026.csv",
            "https://www.firstmovernyc.com/open-data/november-2026.csv",
        ]

    for i, csv_url in enumerate(probe_urls):
        if i:
            time.sleep(PAUSE)
        st, b, fin, e = fetch(csv_url)
        r = {
            "source_name": "FirstMover CSV probe",
            "market": "NYC+NJ",
            "kind": "csv_import_file",
            "url": csv_url,
            "final_url": fin,
            "status": "" if st is None else st,
            "error": e or "",
            "blocked_page": "no",
            "rent_in_html": "n/a",
            "sqft_in_html": "n/a",
            "beds_in_html": "n/a",
            "same_page_rent_sqft": "n/a",
            "rent_sample": "",
            "sqft_sample": "",
            "card_hint": "",
            "recommendation": "reject",
            "notes": "",
            "requested_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        if st == 200 and b and (b[:200].lstrip().startswith(b"id,") or b"," in b[:500] or b"price" in b[:2000].lower()):
            # parse a sample
            try:
                text = b.decode("utf-8", errors="replace")
                sample = pd_safe_counts(text)
                r.update(sample)
                r["recommendation"] = "strong_import"
                r["notes"] = "Published CSV import candidate. Label as import. Do not open StreetEasy URLs."
            except Exception as ex:
                r["notes"] = f"downloaded but parse failed: {ex}"
                r["recommendation"] = "possible"
        else:
            r["notes"] = e or f"not_csv_or_status_{st}"
        rows.append(r)
        if r["recommendation"] == "strong_import":
            break
    return rows


def pd_safe_counts(text):
    """Light csv parse without requiring pandas installed quirks."""
    reader = csv.DictReader(io.StringIO(text))
    fields = reader.fieldnames or []
    n = 0
    with_price = 0
    with_sqft = 0
    boroughs = {}
    for row in reader:
        n += 1
        if n > 50000:
            break
        price = (row.get("price") or row.get("rent") or "").strip()
        sqft = (row.get("sqft") or row.get("square_feet") or "").strip()
        boro = (row.get("borough") or row.get("Borough") or "").strip() or "BLANK"
        if price:
            with_price += 1
        if sqft and sqft not in {"0", "0.0"}:
            with_sqft += 1
        boroughs[boro] = boroughs.get(boro, 0) + 1
    top = sorted(boroughs.items(), key=lambda x: -x[1])[:8]
    return {
        "rent_in_html": "yes" if with_price else "no",
        "sqft_in_html": "yes" if with_sqft else "no",
        "beds_in_html": "yes" if "bedrooms" in fields else "no",
        "same_page_rent_sqft": "yes" if with_price and with_sqft else "no",
        "rent_sample": f"rows_scanned={n}; with_price={with_price}",
        "sqft_sample": f"with_sqft={with_sqft}; fields={','.join(fields[:12])}",
        "card_hint": "boroughs=" + "; ".join(f"{k}:{v}" for k, v in top),
    }


def inspect_streeteasy_median():
    url = "https://streeteasy-market-data-download.s3.amazonaws.com/rentals/All/medianAskingRent_All.zip"
    requested = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status, body, final, err = fetch(url)
    row = {
        "source_name": "StreetEasy median asking rent ZIP",
        "market": "NYC neighborhoods",
        "kind": "csv_import_zip",
        "url": url,
        "final_url": final,
        "status": "" if status is None else status,
        "error": err or "",
        "blocked_page": "no",
        "rent_in_html": "n/a",
        "sqft_in_html": "n/a",
        "beds_in_html": "n/a",
        "same_page_rent_sqft": "n/a",
        "rent_sample": "",
        "sqft_sample": "",
        "card_hint": "",
        "recommendation": "reject",
        "notes": "",
        "requested_at": requested,
    }
    if status == 200 and body:
        try:
            with zipfile.ZipFile(io.BytesIO(body)) as zf:
                names = zf.namelist()
                row["card_hint"] = f"zip_files={names[:5]}"
                # peek first csv
                for name in names:
                    if name.lower().endswith(".csv"):
                        with zf.open(name) as handle:
                            head = handle.read(2500).decode("utf-8", errors="replace")
                        row["rent_sample"] = head.splitlines()[0][:200]
                        row["sqft_sample"] = " | ".join(head.splitlines()[1:3])[:200]
                        break
            row["recommendation"] = "possible_benchmark"
            row["notes"] = "Neighborhood medians benchmark only. Not unit-level size sample."
        except Exception as ex:
            row["notes"] = f"zip parse failed: {ex}"
    else:
        row["notes"] = err or f"status_{status}"
    return row


def inspect_zori():
    url = "https://files.zillowstatic.com/research/public_csvs/zori/Zip_zori_uc_sfrcondomfr_sm_month.csv"
    requested = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status, body, final, err = fetch(url)
    row = {
        "source_name": "Zillow ZORI ZIP CSV",
        "market": "ZIP index",
        "kind": "csv_import_file",
        "url": url,
        "final_url": final,
        "status": "" if status is None else status,
        "error": err or "",
        "blocked_page": "no",
        "rent_in_html": "n/a",
        "sqft_in_html": "no",
        "beds_in_html": "no",
        "same_page_rent_sqft": "no",
        "rent_sample": "",
        "sqft_sample": "",
        "card_hint": "",
        "recommendation": "low_priority_index",
        "notes": "",
        "requested_at": requested,
    }
    if status == 200 and body:
        text = body.decode("utf-8", errors="replace")
        lines = text.splitlines()
        row["rent_sample"] = lines[0][:220] if lines else ""
        row["card_hint"] = f"lines~={len(lines)}"
        row["notes"] = "Rent index by ZIP, not listing rows. Out of main question unless used as benchmark."
    else:
        row["notes"] = err or f"status_{status}"
        row["recommendation"] = "reject"
    return row


def main():
    results = []
    for i, cand in enumerate(HTML_CANDIDATES):
        if cand["name"] in SKIP_NAMES:
            continue
        if i:
            time.sleep(PAUSE)
        print("***", cand["name"], cand["url"])
        row = score_html(cand["name"], cand["market"], cand["url"], cand["kind"])
        print(
            " ",
            row["status"],
            row["recommendation"],
            "rent",
            row["rent_in_html"],
            "sqft",
            row["sqft_in_html"],
            row["notes"][:80],
        )
        results.append(row)

    print("*** FirstMover")
    time.sleep(PAUSE)
    results.extend(inspect_firstmover())
    print("*** StreetEasy median zip")
    time.sleep(PAUSE)
    results.append(inspect_streeteasy_median())
    print("*** ZORI")
    time.sleep(PAUSE)
    results.append(inspect_zori())

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)

    # summary counts
    strong = [r for r in results if r["recommendation"] in {"strong", "strong_import"}]
    possible = [r for r in results if r["recommendation"] in {"possible", "possible_benchmark"}]
    partial = [r for r in results if str(r["recommendation"]).startswith("partial")]
    print("saved", OUT)
    print("strong", len(strong), [r["source_name"] for r in strong])
    print("possible", len(possible), [r["source_name"] for r in possible])
    print("partial", len(partial), [r["source_name"] for r in partial])


if __name__ == "__main__":
    main()
