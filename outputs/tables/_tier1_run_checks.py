"""One-off Tier 1 access and HTML-field checks. Not a collection scraper."""

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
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
PAUSE = 4
TIMEOUT = 30

checks = [
    ["The Roxy", "robots", "https://www.the-roxy.com/robots.txt", "nj_building"],
    ["The Roxy", "homepage", "https://www.the-roxy.com/", "nj_building"],
    ["The Roxy", "availability", "https://www.the-roxy.com/available-units", "nj_building"],
    ["Hoboken Point", "robots", "https://hobokenpoint.com/robots.txt", "nj_building"],
    ["Hoboken Point", "homepage", "https://hobokenpoint.com/", "nj_building"],
    ["Hoboken Point", "floorplans", "https://hobokenpoint.com/floorplans/", "nj_building"],
    ["Harbor 1500", "robots", "https://harbor1500.com/robots.txt", "nj_building"],
    ["Harbor 1500", "homepage", "https://harbor1500.com/", "nj_building"],
    ["Harbor 1500", "floorplans", "https://harbor1500.com/floorplans/", "nj_building"],
    ["The Lively", "robots", "https://www.thelivelyapartments.com/robots.txt", "nj_building"],
    ["The Lively", "homepage", "https://www.thelivelyapartments.com/", "nj_building"],
    ["The Lively", "floorplans", "https://www.thelivelyapartments.com/floorplans", "nj_building"],
    ["Staten Island Urby", "robots", "https://statenislandurby.prospectportal.com/robots.txt", "nyc_building"],
    [
        "Staten Island Urby",
        "availability",
        "https://statenislandurby.prospectportal.com/staten-island/staten-island-urby/conventional/",
        "nyc_building",
    ],
    ["Rudin Residential", "robots", "https://www.rudinresidential.com/robots.txt", "nyc_landlord"],
    ["Rudin Residential", "homepage", "https://www.rudinresidential.com/", "nyc_landlord"],
    [
        "Rudin Residential",
        "availability",
        "https://www.rudinresidential.com/properties/availability",
        "nyc_landlord",
    ],
    [
        "Rudin Residential",
        "building",
        "https://www.rudinresidential.com/properties/300-east-57th-street",
        "nyc_landlord",
    ],
    ["TF Cornerstone", "robots", "https://tfc.com/robots.txt", "nyc_landlord"],
    ["TF Cornerstone", "homepage", "https://tfc.com/", "nyc_landlord"],
    ["TF Cornerstone", "availabilities", "https://tfc.com/availabilities", "nyc_landlord"],
    ["Glenwood", "robots", "https://www.glenwoodnyc.com/robots.txt", "nyc_landlord"],
    ["Glenwood", "homepage", "https://www.glenwoodnyc.com/", "nyc_landlord"],
    ["Glenwood", "search", "https://www.glenwoodnyc.com/search-result/", "nyc_landlord"],
    ["StuyTown", "robots", "https://www.stuytown.com/robots.txt", "nyc_landlord"],
    ["StuyTown", "homepage", "https://www.stuytown.com/", "nyc_landlord"],
    ["Related Rentals", "robots", "https://www.relatedrentals.com/robots.txt", "nyc_landlord"],
    ["Related Rentals", "homepage", "https://www.relatedrentals.com/", "nyc_landlord"],
    ["Two Trees", "robots", "https://www.twotreesny.com/robots.txt", "nyc_landlord"],
    ["Two Trees", "homepage", "https://www.twotreesny.com/", "nyc_landlord"],
]

rent_pattern = re.compile(r"\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?")
sqft_pattern = re.compile(r"\b\d{3,4}\s*(?:sq\.?\s*ft\.?|sqft|SF)\b", re.I)
bed_pattern = re.compile(r"\b(?:studio|\d\s*bed(?:room)?s?)\b", re.I)
unit_pattern = re.compile(r"\b(?:unit|apt\.?|apartment)\s*#?\s*[A-Za-z0-9-]+\b", re.I)
script_json_hint = re.compile(
    r"<script[^>]*>[^<]*(?:__NEXT_DATA__|application/ld\+json|window\.__)",
    re.I,
)
policy_pattern = re.compile(
    r"\b(scrape|scraping|spider|crawler|robot|automated|bot|harvest)\b",
    re.I,
)


def fetch(url):
    req = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(req, timeout=TIMEOUT) as resp:
            status = getattr(resp, "status", 200)
            body = resp.read()
            final = resp.geturl()
            return status, body, final, None
    except HTTPError as e:
        body = e.read() if hasattr(e, "read") else b""
        return e.code, body, url, f"HTTPError {e.code}"
    except URLError as e:
        return None, b"", url, f"URLError {e.reason}"


out_rows = []
html_cache = {}

for i, (name, kind, url, category) in enumerate(checks):
    if i:
        time.sleep(PAUSE)
    requested_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("***", name, kind, url)
    status, body, final, err = fetch(url)
    text = body.decode("utf-8", errors="replace") if body else ""
    lower = text.lower()
    blocked = any(
        token in lower
        for token in [
            "captcha",
            "access denied",
            "pardon our interruption",
            "cf-challenge",
            "attention required",
        ]
    )

    robots_notes = ""
    terms_hits = ""
    fields = {
        "rent_in_html": "no",
        "beds_in_html": "no",
        "sqft_in_html": "no",
        "unit_in_html": "no",
        "script_json_hint": "no",
    }

    if kind == "robots" and text:
        ua_star = False
        disallow_all = False
        disallow_lines = []
        for line in text.splitlines():
            line_s = line.strip()
            lower_line = line_s.lower()
            if lower_line.startswith("user-agent:"):
                ua_star = line_s.split(":", 1)[1].strip() == "*"
            elif ua_star and lower_line.startswith("disallow:"):
                path = line_s.split(":", 1)[1].strip()
                disallow_lines.append(line_s)
                if path == "/":
                    disallow_all = True
        robots_notes = "disallow_all=" + str(disallow_all)
        if disallow_lines:
            robots_notes += "; " + " | ".join(disallow_lines[:12])[:300]

    if kind != "robots" and text:
        soup = BeautifulSoup(body, "html.parser")
        links = []
        for a in soup.find_all("a"):
            href = a.get("href") or ""
            label = a.get_text(" ", strip=True).lower()
            if any(k in label for k in ["terms", "terms of use", "terms of service", "privacy"]) or any(
                k in href.lower() for k in ["terms", "privacy", "legal"]
            ):
                links.append(urljoin(final, href))
        unique_links = list(dict.fromkeys(links))
        terms_hits = " | ".join(unique_links[:8])

        visible = soup.get_text(" ", strip=True)
        if rent_pattern.search(visible):
            fields["rent_in_html"] = "yes"
        if bed_pattern.search(visible):
            fields["beds_in_html"] = "yes"
        if sqft_pattern.search(visible):
            fields["sqft_in_html"] = "yes"
        if unit_pattern.search(visible):
            fields["unit_in_html"] = "yes"
        if script_json_hint.search(text):
            fields["script_json_hint"] = "yes"

        html_cache[name + "|" + kind] = {
            "rent_sample": "; ".join(rent_pattern.findall(visible)[:5]),
            "sqft_sample": "; ".join(
                m.group(0) for m in list(sqft_pattern.finditer(visible))[:5]
            ),
            "bed_sample": "; ".join(
                m.group(0) for m in list(bed_pattern.finditer(visible))[:5]
            ),
        }
        policy_matches = sorted(set(m.group(0).lower() for m in policy_pattern.finditer(visible)))
        if policy_matches:
            extra = "policy_words=" + ",".join(policy_matches)
            terms_hits = (terms_hits + " || " + extra) if terms_hits else extra

    stop_reason = ""
    if status in (403, 429):
        stop_reason = f"stop_on_status_{status}"
    if blocked:
        stop_reason = (stop_reason + "; captcha_or_wall") if stop_reason else "captcha_or_wall"

    sample = html_cache.get(name + "|" + kind, {})
    row = {
        "source_name": name,
        "category": category,
        "check_kind": kind,
        "url": url,
        "final_url": final,
        "status": "" if status is None else status,
        "error": err or "",
        "blocked_page": "yes" if blocked else "no",
        "robots_notes": robots_notes,
        "terms_or_policy_links": terms_hits[:500],
        "rent_in_html": fields["rent_in_html"],
        "beds_in_html": fields["beds_in_html"],
        "sqft_in_html": fields["sqft_in_html"],
        "unit_in_html": fields["unit_in_html"],
        "script_json_hint": fields["script_json_hint"],
        "rent_sample": sample.get("rent_sample", ""),
        "sqft_sample": sample.get("sqft_sample", ""),
        "bed_sample": sample.get("bed_sample", ""),
        "stop_reason": stop_reason,
        "requested_at": requested_at,
    }
    out_rows.append(row)
    print(
        " status",
        status,
        "err",
        err,
        "rent",
        row["rent_in_html"],
        "sqft",
        row["sqft_in_html"],
        "beds",
        row["beds_in_html"],
        "stop",
        stop_reason,
    )

out_path = Path("outputs/tables/tier1_source_checks.csv")
out_path.parent.mkdir(parents=True, exist_ok=True)
with out_path.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(out_rows[0].keys()), lineterminator="\n")
    writer.writeheader()
    writer.writerows(out_rows)
print("saved", out_path, "rows", len(out_rows))
