"""Geography and source-registry checks."""

import csv
from pathlib import Path

from src.cleaning.normalize_locations import borough_from_nybits_code, classify_market

ROOT = Path(__file__).resolve().parents[1]
GEO_PATH = ROOT / "config" / "geographic_scope.csv"
REGISTRY_PATH = ROOT / "config" / "source_registry.csv"

EXPECTED_MARKETS = {
    "Manhattan",
    "Brooklyn",
    "Queens",
    "Bronx",
    "Staten Island",
    "Jersey City",
    "Hoboken",
    "Weehawken",
    "Union City",
    "West New York",
    "North Bergen",
    "Bayonne",
    "Fort Lee",
    "Newark",
}

NYC_MARKETS = {
    "Manhattan",
    "Brooklyn",
    "Queens",
    "Bronx",
    "Staten Island",
}


def _rows(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def test_geographic_file_covers_every_market():
    rows = _rows(GEO_PATH)
    markets = {row["market_group"] for row in rows}
    assert markets == EXPECTED_MARKETS


def test_long_island_city_stays_in_queens():
    lic_rows = [
        row for row in _rows(GEO_PATH) if row["neighborhood"] == "Long Island City"
    ]
    assert len(lic_rows) == 1
    lic = lic_rows[0]
    assert lic["market_group"] == "Queens"
    assert lic["borough"] == "Queens"
    assert lic["county"] == "Queens"
    assert lic["in_nyc"] == "true"


def test_new_jersey_candidates_are_outside_nyc():
    nj_markets = EXPECTED_MARKETS - NYC_MARKETS
    seen = set()
    for row in _rows(GEO_PATH):
        assert row["market_group"] not in {"Nassau", "Suffolk", "Long Island City"}
        if row["market_group"] in nj_markets:
            seen.add(row["market_group"])
            assert row["in_nyc"] == "false"
            assert row["borough"] == ""
            assert row["zip_code"] == ""
        if row["market_group"] in NYC_MARKETS:
            assert row["in_nyc"] == "true"
    assert seen == nj_markets


def test_zip_codes_are_blank_or_five_digits():
    for row in _rows(GEO_PATH):
        zip_code = row["zip_code"]
        assert zip_code == "" or (len(zip_code) == 5 and zip_code.isdigit())


def test_classify_market_rules():
    assert classify_market("Queens", "Long Island City", "Queens") == "Queens"
    assert classify_market("Queens", "LIC", "Queens") == "Queens"
    assert classify_market("Queens", "Astoria", "Queens") == "Queens"
    assert classify_market("", "Jersey City", "Hudson") == "Jersey City"
    assert classify_market("", "Garden City", "Nassau") is None
    assert classify_market("", "Huntington", "Suffolk") is None
    assert classify_market("", "Somewhere Unknown", "") is None


PENDING_STATUSES = {
    "pending_review",
    "pending_written_consent",
    "requires_trey_approval",
    "blocked",
    "feasibility_pass_awaiting_collection_approval",
}


OUT_OF_SCOPE = {
    "The Lisle": "out_of_scope",
    "The Langdon": "out_of_scope",
    "The Core": "out_of_scope",
    "New Village at Patchogue": "out_of_scope",
    "Nassau or Suffolk property manager": "out_of_scope",
}

PROHIBITED_SITES = [
    "StreetEasy",
    "Apartments.com",
    "Craigslist",
    "Zillow",
    "Trulia",
    "HotPads",
    "Apartment List",
    "RentHop",
    "Nooklyn",
    "Rockrose",
    "Eagle Rock",
    "Equity Apartments",
]


APPROVED_SOURCES = {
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
    "The Biltmore",
    "The Arabella",
    "NYBits New Jersey",
}


def test_approved_sources_match_tier1_decision():
    rows = _rows(REGISTRY_PATH)
    approved = {
        row["website_name"]
        for row in rows
        if row["permission_status"] == "approved_with_conditions"
    }
    assert approved == APPROVED_SOURCES
    assert "approved" not in {row["permission_status"] for row in rows}
    by_name = {row["website_name"]: row["permission_status"] for row in rows}
    for name in OUT_OF_SCOPE:
        assert by_name[name] == OUT_OF_SCOPE[name]
    for name in PROHIBITED_SITES:
        assert by_name[name] == "prohibited"
    for row in rows:
        if row["role"] == "supplemental":
            assert row["permission_status"] == "supplemental"
            continue
        if row["website_name"] in APPROVED_SOURCES:
            continue
        if row["website_name"] in OUT_OF_SCOPE:
            continue
        status = row["permission_status"]
        assert status == "prohibited" or status in PENDING_STATUSES


def test_nybits_borough_codes():
    assert borough_from_nybits_code("MN") == "Manhattan"
    assert borough_from_nybits_code("QN") == "Queens"
    assert borough_from_nybits_code("BK") == "Brooklyn"
    assert borough_from_nybits_code("BX") == "Bronx"
    assert borough_from_nybits_code("SI") is None
    assert classify_market("QN", "Astoria", "Queens") == "Queens"
    assert classify_market("QN", "Long Island City", "Queens") == "Queens"
    assert classify_market("MN", "", "New York") == "Manhattan"
    assert classify_market("BK", "Williamsburg", "Kings") == "Brooklyn"
    assert classify_market("BX", "", "Bronx") == "Bronx"

    codes = {}
    for row in _rows(GEO_PATH):
        codes.setdefault(row["borough"], set()).add(row["nybits_borough_code"])
    assert codes["Manhattan"] == {"MN"}
    assert codes["Brooklyn"] == {"BK"}
    assert codes["Queens"] == {"QN"}
    assert codes["Bronx"] == {"BX"}
    assert codes["Staten Island"] == {""}
    assert codes[""] == {""}
