"""Geography and Phase 2 source-registry checks."""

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
    "Long Island City",
    "Bronx",
    "Staten Island",
    "Nassau",
    "Suffolk",
}

NYC_MARKETS = {
    "Manhattan",
    "Brooklyn",
    "Queens",
    "Long Island City",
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
        row for row in _rows(GEO_PATH) if row["market_group"] == "Long Island City"
    ]
    assert len(lic_rows) == 1
    lic = lic_rows[0]
    assert lic["borough"] == "Queens"
    assert lic["county"] == "Queens"
    assert lic["neighborhood"] == "Long Island City"
    assert lic["in_nyc"] == "true"


def test_nassau_and_suffolk_are_outside_nyc():
    for row in _rows(GEO_PATH):
        if row["market_group"] in {"Nassau", "Suffolk"}:
            assert row["in_nyc"] == "false"
            assert row["borough"] == ""
            assert row["county"] == row["market_group"]
        if row["market_group"] in NYC_MARKETS:
            assert row["in_nyc"] == "true"


def test_zip_codes_are_blank_or_five_digits():
    for row in _rows(GEO_PATH):
        zip_code = row["zip_code"]
        assert zip_code == "" or (len(zip_code) == 5 and zip_code.isdigit())


def test_classify_market_rules():
    assert classify_market("Queens", "Long Island City", "Queens") == "Long Island City"
    assert classify_market("Queens", "LIC", "Queens") == "Long Island City"
    assert classify_market("Queens", "Astoria", "Queens") == "Queens"
    assert classify_market("", "Garden City", "Nassau") == "Nassau"
    assert classify_market("", "Huntington", "Suffolk") == "Suffolk"
    assert classify_market("", "Somewhere Unknown", "") is None


PENDING_STATUSES = {"pending_review", "pending_written_consent"}


def test_nybits_is_the_only_approved_source():
    rows = _rows(REGISTRY_PATH)
    approved = [
        row for row in rows if row["permission_status"] == "approved_with_conditions"
    ]
    assert [row["website_name"] for row in approved] == ["NYBits"]
    assert "approved" not in {row["permission_status"] for row in rows}
    for row in rows:
        if row["role"] == "supplemental":
            assert row["permission_status"] == "supplemental"
            continue
        if row["website_name"] == "NYBits":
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
    assert classify_market("QN", "Long Island City", "Queens") == "Long Island City"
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
