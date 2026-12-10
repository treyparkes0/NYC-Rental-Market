from urllib.request import Request, urlopen
from bs4 import BeautifulSoup
import time

UA = (
    "HofstraStudentRentalResearch/1.0 "
    "(Trey Parkes; educational project; contact via Hofstra course)"
)


def get(url):
    req = Request(url, headers={"User-Agent": UA})
    with urlopen(req, timeout=30) as resp:
        return resp.read()


# Hoboken Point card
html = get("https://hobokenpoint.com/floorplans/")
soup = BeautifulSoup(html, "html.parser")
cards = soup.find_all("div", class_="jd-fp-floorplan-card")
print("HP cards", len(cards))
if cards:
    c = cards[1] if len(cards) > 1 else cards[0]
    print(c.get_text(" | ", strip=True)[:500])
    print("---HTML snippet---")
    print(str(c)[:1500])

time.sleep(4)
html = get("https://harbor1500.com/floorplans/")
soup = BeautifulSoup(html, "html.parser")
cards = soup.find_all("div", class_="jd-fp-floorplan-card")
print("\nH15 cards", len(cards))
if cards:
    # find one with $
    chosen = None
    for c in cards:
        if "$" in c.get_text(" ", strip=True):
            chosen = c
            break
    chosen = chosen or cards[0]
    print(chosen.get_text(" | ", strip=True)[:500])

time.sleep(4)
html = get("https://www.the-roxy.com/available-units")
soup = BeautifulSoup(html, "html.parser")
# look for unit blocks
blocks = soup.find_all("div", class_="sqs-html-content")
print("\nRoxy html blocks", len(blocks))
for b in blocks:
    t = b.get_text(" ", strip=True)
    if "Unit" in t or "$" in t or "sq" in t.lower():
        print("BLOCK:", t[:400])
        print("---")

time.sleep(4)
html = get("https://www.glenwoodnyc.com/search-result/")
soup = BeautifulSoup(html, "html.parser")
cards = soup.find_all("div", class_="apt_listing")
print("\nGlenwood apt_listing", len(cards))
if not cards:
    cards = soup.find_all("div", class_="featured-card")
    print("featured-card", len(cards))
if cards:
    print(cards[0].get_text(" | ", strip=True)[:500])
    print(str(cards[0])[:1200])
