"""One-page HTML structure inspect for the approved pass-list sites."""

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from bs4 import BeautifulSoup
import time
from pathlib import Path

USER_AGENT = (
    "HofstraStudentRentalResearch/1.0 "
    "(Trey Parkes; educational project; contact via Hofstra course)"
)
PAUSE = 4

SITES = [
    ("Hamilton Cove", "https://hamiltoncoveapts.com/floorplans/"),
    ("Oliver on the Hudson", "https://oliveronthehudson.com/floorplans/"),
    ("Cast Iron Lofts", "https://castironlofts.com/floorplans/"),
    ("Willoughby", "https://www.willoughbybk.com/floor-plans/"),
    ("461 Dean", "https://461dean.com/availability/"),
    ("Hearthstone", "https://hearthstoneastoria.com/floorplans/"),
    ("Silver Lake Apartments", "https://silverlakeapts.com/floorplans/"),
    ("The Juliana", "https://www.thejulianaapartments.com/floor-plans/"),
]

SELECTORS = [
    "a.jd-fp-floorplan-card",
    "div.jd-fp-floorplan-card",
    "div.floorplan-card",
    "div.fp-card",
    "article.floorplan",
    "div.floor-plan",
    "li.floorplan",
    "div.availability-card",
    "tr",
    "div.card",
    "a.floorplan",
    "[class*='floorplan']",
    "[class*='FloorPlan']",
    "[class*='unit']",
]


def fetch(url):
    req = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(req, timeout=30) as resp:
            return getattr(resp, "status", 200), resp.read(), resp.geturl()
    except HTTPError as e:
        return e.code, e.read() if hasattr(e, "read") else b"", url
    except URLError as e:
        return None, b"", url


out = Path("outputs/tables/_sqft_card_inspect.txt")
lines = []
for i, (name, url) in enumerate(SITES):
    if i:
        time.sleep(PAUSE)
    status, body, final = fetch(url)
    lines.append(f"=== {name} status={status} url={url}")
    if status != 200 or not body:
        lines.append("  no html")
        continue
    soup = BeautifulSoup(body, "html.parser")
    for sel in SELECTORS:
        try:
            found = soup.select(sel)
        except Exception:
            continue
        if not found:
            continue
        sample = found[0].get_text(" ", strip=True)[:180]
        classes = found[0].get("class")
        lines.append(f"  {sel}: n={len(found)} class={classes} sample={sample!r}")
    # top class name frequencies containing fp/floor/unit/avail
    from collections import Counter

    c = Counter()
    for tag in soup.find_all(True):
        for cls in tag.get("class") or []:
            low = cls.lower()
            if any(k in low for k in ["floor", "fp-", "unit", "avail", "plan", "rent"]):
                c[f"{tag.name}.{cls}"] += 1
    lines.append("  top classes: " + ", ".join(f"{k}={v}" for k, v in c.most_common(12)))

out.write_text("\n".join(lines), encoding="utf-8")
print(out.read_text(encoding="utf-8"))
