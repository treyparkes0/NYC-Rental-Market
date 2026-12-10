from urllib.request import Request, urlopen
from bs4 import BeautifulSoup
import re

UA = (
    "HofstraStudentRentalResearch/1.0 "
    "(Trey Parkes; educational project; contact via Hofstra course)"
)
req = Request(
    "https://www.hudsonpm.com/property/listings",
    headers={"User-Agent": UA},
)
with urlopen(req, timeout=30) as resp:
    html = resp.read()
text = BeautifulSoup(html, "html.parser").get_text("\n", strip=True)
blocks = re.split(r"(?=Bedrooms:)", text)
ok = 0
rent_only = 0
for block in blocks:
    if "Cost" not in block:
        continue
    cost = re.search(r"Cost\s*:\s*\$([0-9]+(?:\.[0-9]+)?)", block, re.I)
    sqft = re.search(r"Sq\.?Ft\.?\s*:\s*([0-9]+)", block, re.I)
    if cost and sqft:
        ok += 1
    elif cost:
        rent_only += 1
print("cards_with_rent_and_numeric_sqft", ok)
print("rent_only", rent_only)
print("blocks", len(blocks))
