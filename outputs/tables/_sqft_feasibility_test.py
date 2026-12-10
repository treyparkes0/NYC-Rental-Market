"""Square-footage feasibility tests for the approved 12-site shortlist.

Feasibility only. No full collection.
"""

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

CANDIDATES = [
    {
        "source_name": "Hamilton Cove",
        "location": "Weehawken, NJ",
        "market_group": "Weehawken",
        "page_kind": "floorplans",
        "test_url": "https://hamiltoncoveapts.com/floorplans/",
        "priority": 1,
        "expected_observation_level": "floorplan",
    },
    {
        "source_name": "Oliver on the Hudson",
        "location": "Jersey City, NJ",
        "market_group": "Jersey City",
        "page_kind": "floorplans",
        "test_url": "https://oliveronthehudson.com/floorplans/",
        "priority": 1,
        "expected_observation_level": "floorplan",
    },
    {
        "source_name": "295J",
        "location": "Jersey City, NJ",
        "market_group": "Jersey City",
        "page_kind": "floorplans",
        "test_url": "https://www.liveat295j.com/floorplans",
        "priority": 1,
        "expected_observation_level": "floorplan",
    },
    {
        "source_name": "Modera Lofts",
        "location": "Jersey City, NJ",
        "market_group": "Jersey City",
        "page_kind": "floorplans",
        "test_url": "https://www.moderalofts.com/jersey-city-nj-apartments/modera-lofts/conventional/",
        "priority": 1,
        "expected_observation_level": "floorplan",
    },
    {
        "source_name": "Cast Iron Lofts",
        "location": "Jersey City, NJ",
        "market_group": "Jersey City",
        "page_kind": "floorplans",
        "test_url": "https://castironlofts.com/floorplans/",
        "priority": 1,
        "expected_observation_level": "floorplan",
    },
    {
        "source_name": "Willoughby",
        "location": "Brooklyn, NY",
        "market_group": "Brooklyn",
        "page_kind": "available_units",
        "test_url": "https://www.willoughbybk.com/floor-plans/",
        "priority": 1,
        "expected_observation_level": "individual_unit",
    },
    {
        "source_name": "461 Dean",
        "location": "Brooklyn, NY",
        "market_group": "Brooklyn",
        "page_kind": "availability",
        "test_url": "https://461dean.com/availability/",
        "priority": 1,
        "expected_observation_level": "floorplan",
    },
    {
        "source_name": "Hearthstone",
        "location": "Astoria, Queens, NY",
        "market_group": "Queens",
        "page_kind": "floorplans",
        "test_url": "https://hearthstoneastoria.com/floorplans/",
        "priority": 2,
        "expected_observation_level": "floorplan",
    },
    {
        "source_name": "Silver Lake Apartments",
        "location": "Staten Island, NY",
        "market_group": "Staten Island",
        "page_kind": "floorplans",
        "test_url": "https://silverlakeapts.com/floorplans/",
        "priority": 2,
        "expected_observation_level": "floorplan",
    },
    {
        "source_name": "Staten Island Urby",
        "location": "Staten Island, NY",
        "market_group": "Staten Island",
        "page_kind": "availability",
        "test_url": "https://statenislandurby.prospectportal.com/staten-island/staten-island-urby/conventional/",
        "priority": 2,
        "expected_observation_level": "floorplan",
        "one_recheck_only": True,
    },
    {
        "source_name": "685 First Avenue",
        "location": "Manhattan, NY",
        "market_group": "Manhattan",
        "page_kind": "availability",
        "test_url": "https://685first.com/availability",
        "priority": 2,
        "expected_observation_level": "individual_unit",
    },
    {
        "source_name": "The Juliana",
        "location": "Hoboken, NJ",
        "market_group": "Hoboken",
        "page_kind": "floor_plans",
        "test_url": "https://www.thejulianaapartments.com/floor-plans/",
        "priority": 2,
        "expected_observation_level": "individual_unit",
    },
]

rent_pattern = re.compile(
    r"\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?(?:\s*-\s*\$?\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?)?"
)
sqft_pattern = re.compile(
    r"\b\d{3,4}(?:\s*[–-]\s*\d{3,4})?\s*(?:sq\.?\s*ft\.?|sqft|SF)\b",
    re.I,
)
approx_pattern = re.compile(r"approximate|approx\.|artist.?s rendering", re.I)
starting_rent_pattern = re.compile(r"starting from|from \$|base rent|total monthly", re.I)
unit_hint = re.compile(r"\b(?:unit|apt\.?)\s*#?\s*[A-Za-z0-9-]+\b", re.I)
ban_pattern = re.compile(
    r"\b(scrape|scraping|spider|crawler|harvest|automated access|bots?)\b",
    re.I,
)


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


def blocked_page(text):
    lower = text.lower()
    markers = [
        "access denied",
        "pardon our interruption",
        "cf-challenge",
        "attention required",
        "verify you are human",
    ]
    return any(m in lower for m in markers)


def robots_summary(text):
    if not text:
        return "", False
    ua_star = False
    disallow_all = False
    disallow_lines = []
    for line in text.splitlines():
        line_s = line.strip()
        lower = line_s.lower()
        if lower.startswith("user-agent:"):
            ua_star = line_s.split(":", 1)[1].strip() == "*"
        elif ua_star and lower.startswith("disallow:"):
            path = line_s.split(":", 1)[1].strip()
            disallow_lines.append(line_s)
            if path == "/":
                disallow_all = True
    note = "disallow_all=" + str(disallow_all)
    if disallow_lines:
        note += "; " + " | ".join(disallow_lines[:8])[:250]
    return note, disallow_all


def terms_links(soup, final_url):
    links = []
    for a in soup.find_all("a"):
        href = a.get("href") or ""
        label = a.get_text(" ", strip=True).lower()
        if any(k in label for k in ["terms", "terms of use", "terms of service", "privacy", "legal"]) or any(
            k in href.lower() for k in ["terms", "privacy", "legal"]
        ):
            links.append(urljoin(final_url, href))
    return list(dict.fromkeys(links))[:6]


inventory_rows = []
check_rows = []
pass_list = []

for i, cand in enumerate(CANDIDATES):
    name = cand["source_name"]
    test_url = cand["test_url"]
    from urllib.parse import urlparse

    parsed = urlparse(test_url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    inventory_rows.append(
        {
            "source_name": name,
            "location": cand["location"],
            "market_group": cand["market_group"],
            "page_kind": cand["page_kind"],
            "test_url": test_url,
            "priority": cand["priority"],
            "expected_observation_level": cand["expected_observation_level"],
            "notes": "Feasibility shortlist approved Dec 9, 2026. Test only.",
        }
    )

    # robots
    if i:
        time.sleep(PAUSE)
    requested_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("*** robots", name, robots_url)
    r_status, r_body, r_final, r_err = fetch(robots_url)
    r_text = r_body.decode("utf-8", errors="replace") if r_body else ""
    robots_notes, disallow_all = robots_summary(r_text)
    check_rows.append(
        {
            "source_name": name,
            "check_kind": "robots",
            "url": robots_url,
            "final_url": r_final,
            "status": "" if r_status is None else r_status,
            "error": r_err or "",
            "blocked_page": "no",
            "robots_notes": robots_notes,
            "terms_links": "",
            "rent_in_html": "no",
            "sqft_in_html": "no",
            "same_page_rent_and_sqft": "no",
            "unit_hint_in_html": "no",
            "approx_size_language": "no",
            "rent_type_hint": "",
            "observation_level_guess": "",
            "rent_sample": "",
            "sqft_sample": "",
            "policy_words": "",
            "test_status": "fail" if (r_status in (403, 429) or disallow_all) else "pass",
            "stop_reason": (
                f"stop_on_status_{r_status}"
                if r_status in (403, 429)
                else ("robots_disallow_all" if disallow_all else "")
            ),
            "requested_at": requested_at,
        }
    )

    # One HTML page test
    time.sleep(PAUSE)
    requested_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("*** page", name, test_url)
    status, body, final, err = fetch(test_url)
    text = body.decode("utf-8", errors="replace") if body else ""
    blocked = blocked_page(text) if text else False
    stop_reason = ""
    if status in (403, 429):
        stop_reason = f"stop_on_status_{status}"
    if blocked:
        stop_reason = (stop_reason + "; blocked_page") if stop_reason else "blocked_page"

    rent_yes = "no"
    sqft_yes = "no"
    same = "no"
    unit_yes = "no"
    approx = "no"
    rent_type = ""
    obs = ""
    rent_sample = ""
    sqft_sample = ""
    terms = ""
    policy_words = ""

    if status == 200 and body and not blocked:
        soup = BeautifulSoup(body, "html.parser")
        visible = soup.get_text(" ", strip=True)
        terms = " | ".join(terms_links(soup, final))
        rents = rent_pattern.findall(visible)
        sqfts = [m.group(0) for m in sqft_pattern.finditer(visible)]
        if rents:
            rent_yes = "yes"
            rent_sample = "; ".join(rents[:5])
        if sqfts:
            sqft_yes = "yes"
            sqft_sample = "; ".join(sqfts[:5])
        if rent_yes == "yes" and sqft_yes == "yes":
            same = "yes"
        if unit_hint.search(visible):
            unit_yes = "yes"
        if approx_pattern.search(visible):
            approx = "yes"
        if re.search(r"total monthly leasing price", visible, re.I):
            rent_type = "total_monthly_leasing_price"
        elif re.search(r"base rent", visible, re.I):
            rent_type = "base_rent"
        elif re.search(r"starting from", visible, re.I):
            rent_type = "starting_rent"
        elif rent_yes == "yes":
            rent_type = "listed_rent"
        if same == "yes":
            if cand["expected_observation_level"] == "individual_unit" and unit_yes == "yes":
                obs = "individual_unit"
            else:
                obs = "floorplan"
        policy_words = ",".join(sorted(set(m.group(0).lower() for m in ban_pattern.finditer(visible))))

    # Score
    if stop_reason:
        test_status = "fail"
    elif same == "yes":
        test_status = "pass"
    elif rent_yes == "yes" or sqft_yes == "yes":
        test_status = "partial"
    else:
        test_status = "fail"

    # Urby one-recheck rule: do not continue to alternate URLs in this script.
    if cand.get("one_recheck_only") and test_status == "fail":
        stop_reason = (stop_reason + "; one_recheck_only_stop") if stop_reason else "one_recheck_only_stop"

    check_rows.append(
        {
            "source_name": name,
            "check_kind": "html_page",
            "url": test_url,
            "final_url": final,
            "status": "" if status is None else status,
            "error": err or "",
            "blocked_page": "yes" if blocked else "no",
            "robots_notes": "",
            "terms_links": terms[:500],
            "rent_in_html": rent_yes,
            "sqft_in_html": sqft_yes,
            "same_page_rent_and_sqft": same,
            "unit_hint_in_html": unit_yes,
            "approx_size_language": approx,
            "rent_type_hint": rent_type,
            "observation_level_guess": obs,
            "rent_sample": rent_sample,
            "sqft_sample": sqft_sample,
            "policy_words": policy_words,
            "test_status": test_status,
            "stop_reason": stop_reason,
            "requested_at": requested_at,
        }
    )

    if test_status == "pass":
        pass_list.append(
            {
                "source_name": name,
                "location": cand["location"],
                "market_group": cand["market_group"],
                "test_url": test_url,
                "observation_level_guess": obs,
                "rent_type_hint": rent_type,
                "square_feet_is_approximate": approx,
                "estimated_usefulness": "high" if cand["priority"] == 1 else "medium",
                "recommendation": "Approve for later collection after Trey review",
            }
        )

    print(
        " ",
        name,
        "status",
        status,
        "rent",
        rent_yes,
        "sqft",
        sqft_yes,
        "same",
        same,
        "result",
        test_status,
        stop_reason,
    )

out_dir = Path("outputs/tables")
out_dir.mkdir(parents=True, exist_ok=True)

inv_path = out_dir / "sqft_candidate_inventory.csv"
with inv_path.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(inventory_rows[0].keys()), lineterminator="\n")
    writer.writeheader()
    writer.writerows(inventory_rows)

checks_path = out_dir / "sqft_feasibility_checks.csv"
with checks_path.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(check_rows[0].keys()), lineterminator="\n")
    writer.writeheader()
    writer.writerows(check_rows)

pass_path = out_dir / "sqft_feasibility_pass_list.csv"
with pass_path.open("w", newline="", encoding="utf-8") as handle:
    fields = [
        "source_name",
        "location",
        "market_group",
        "test_url",
        "observation_level_guess",
        "rent_type_hint",
        "square_feet_is_approximate",
        "estimated_usefulness",
        "recommendation",
    ]
    writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(pass_list)

print("saved", inv_path)
print("saved", checks_path)
print("saved", pass_path)
print("pass count", len(pass_list))
print("nybits untouched", Path("data/raw/scraped/nybits_listings_raw.csv").exists())
