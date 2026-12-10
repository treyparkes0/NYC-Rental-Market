"""Deeper inspect for Willoughby and Juliana unit cards."""

from urllib.request import Request, urlopen
from bs4 import BeautifulSoup
import time

UA = (
    "HofstraStudentRentalResearch/1.0 "
    "(Trey Parkes; educational project; contact via Hofstra course)"
)


def fetch(url):
    req = Request(url, headers={"User-Agent": UA})
    with urlopen(req, timeout=30) as resp:
        return resp.read()


for name, url, sel in [
    ("Willoughby", "https://www.willoughbybk.com/floor-plans/", "div.unit-template"),
    ("Juliana", "https://www.thejulianaapartments.com/floor-plans/", "div.mt_fp_unit"),
]:
    if name != "Willoughby":
        time.sleep(4)
    html = fetch(url)
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select(sel)
    print("===", name, "n=", len(cards))
    for card in cards[:3]:
        print("--- raw text ---")
        print(card.get_text("\n", strip=True)[:500])
        print("--- classes in card ---")
        for child in card.find_all(True)[:25]:
            cls = " ".join(child.get("class") or [])
            txt = child.get_text(" ", strip=True)[:80]
            if cls or txt:
                print(f"  {child.name}.{cls}: {txt!r}")
    if name == "Juliana":
        # also try rent_list containers
        rents = soup.select("div.rent_list")
        print("rent_list n=", len(rents))
        if rents:
            print(rents[0].get_text("\n", strip=True)[:400])
        # parent structure around first unit
        if cards:
            parent = cards[0].parent
            print("parent", parent.name, parent.get("class"))
            print(parent.get_text("\n", strip=True)[:600])
