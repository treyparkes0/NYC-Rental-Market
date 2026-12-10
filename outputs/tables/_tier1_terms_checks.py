"""Fetch terms and policy pages for promising Tier 1 candidates."""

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
PAUSE = 4
TIMEOUT = 30

checks = [
    ["Greystar", "terms", "https://www.greystar.com/terms-of-use"],
    ["Greystar", "privacy", "https://www.greystar.com/privacy/"],
    ["Rudin Residential", "terms", "https://www.rudinresidential.com/terms-use"],
    ["Rudin Residential", "privacy", "https://www.rudinresidential.com/privacy-policy"],
    ["Glenwood", "legal", "https://www.glenwoodnyc.com/legal-disclaimer/"],
    ["Related", "terms", "https://www.related.com/terms-use"],
    ["Urby", "robots", "https://www.urby.com/robots.txt"],
    ["Urby", "homepage", "https://www.urby.com/"],
    [
        "Urby",
        "staten_island",
        "https://www.urby.com/location/staten-island",
    ],
    ["The Roxy", "robots_raw_snip", "https://www.the-roxy.com/robots.txt"],
]

ban_pattern = re.compile(
    r"(scrape|scraping|spider|crawler|robot|automated|bots?|harvest|data.?min)",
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


rows = []
for i, (name, kind, url) in enumerate(checks):
    if i:
        time.sleep(PAUSE)
    requested_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("***", name, kind, url)
    status, body, final, err = fetch(url)
    text = body.decode("utf-8", errors="replace") if body else ""
    soup = BeautifulSoup(body, "html.parser") if body else None
    visible = soup.get_text(" ", strip=True) if soup else text
    hits = sorted(set(m.group(0).lower() for m in ban_pattern.finditer(visible)))
    # Keep nearby snippets for automated/scrape language
    snippets = []
    for m in ban_pattern.finditer(visible):
        start = max(0, m.start() - 80)
        end = min(len(visible), m.end() + 120)
        snippets.append(visible[start:end].replace("\n", " "))
        if len(snippets) >= 6:
            break
    blocked = any(
        token in text.lower()
        for token in [
            "captcha",
            "access denied",
            "pardon our interruption",
            "cf-challenge",
            "attention required",
        ]
    )
    row = {
        "source_name": name,
        "check_kind": kind,
        "url": url,
        "final_url": final,
        "status": "" if status is None else status,
        "error": err or "",
        "blocked_page": "yes" if blocked else "no",
        "policy_words": ",".join(hits),
        "policy_snippets": " || ".join(snippets)[:1200],
        "text_length": len(visible),
        "requested_at": requested_at,
    }
    rows.append(row)
    print(
        " status",
        status,
        "words",
        row["policy_words"],
        "blocked",
        row["blocked_page"],
        "snip0",
        (snippets[0][:100] if snippets else ""),
    )

out = Path("outputs/tables/tier1_terms_checks.csv")
with out.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
print("saved", out)
