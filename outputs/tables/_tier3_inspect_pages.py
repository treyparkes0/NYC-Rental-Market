"""Inspect approved HTML pages for card structure before collection."""

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from bs4 import BeautifulSoup
import re
import time

UA = (
    "HofstraStudentRentalResearch/1.0 "
    "(Trey Parkes; educational project; contact via Hofstra course)"
)

pages = [
    ("Hoboken Point", "https://hobokenpoint.com/floorplans/"),
    ("Harbor 1500", "https://harbor1500.com/floorplans/"),
    ("The Roxy", "https://www.the-roxy.com/available-units"),
    ("Glenwood", "https://www.glenwoodnyc.com/search-result/"),
]


def fetch(url):
    req = Request(url, headers={"User-Agent": UA})
    try:
        with urlopen(req, timeout=30) as resp:
            return getattr(resp, "status", 200), resp.read(), resp.geturl(), None
    except HTTPError as e:
        return e.code, e.read() if hasattr(e, "read") else b"", url, str(e)
    except URLError as e:
        return None, b"", url, str(e.reason)


for i, (name, url) in enumerate(pages):
    if i:
        time.sleep(4)
    print("=" * 80)
    print(name, url)
    status, body, final, err = fetch(url)
    print("status", status, "err", err, "bytes", len(body), "final", final)
    if not body:
        continue
    soup = BeautifulSoup(body, "html.parser")
    # class frequency
    classes = {}
    for tag in soup.find_all(True):
        for c in tag.get("class") or []:
            classes[c] = classes.get(c, 0) + 1
    top = sorted(classes.items(), key=lambda x: (-x[1], x[0]))[:40]
    print("top classes:")
    for c, n in top:
        print(f"  {n:4d} {c}")
    text = soup.get_text(" ", strip=True)
    print("rent hits", len(re.findall(r"\$\s?\d{1,3}(?:,\d{3})+", text)))
    print("sqft hits", len(re.findall(r"\d{3,4}\s*(?:sq\.?\s*ft\.?|sqft|SF)", text, re.I)))
    # print a short window around first rent
    m = re.search(r"\$\s?\d{1,3}(?:,\d{3})+", text)
    if m:
        print("around first rent:", text[max(0, m.start() - 80) : m.end() + 160])
