"""Checks for the finished cleaner and for collectors that must not fetch pages."""

from pathlib import Path

import pytest

from src.cleaning.clean_listings import clean_listings

ROOT = Path(__file__).resolve().parents[1]
COLLECTORS = ROOT / "src" / "collectors"
NYBITS = ROOT / "data" / "raw" / "scraped" / "nybits_listings_raw.csv"


def test_scrapers_do_not_open_pages_yet():
    source = "\n".join(
        path.read_text(encoding="utf-8") for path in COLLECTORS.glob("*.py")
    )
    assert "urlopen(" not in source
    assert "requests.get" not in source


def test_clean_listings_returns_the_finished_table():
    if not NYBITS.exists():
        pytest.skip("data/raw/scraped/nybits_listings_raw.csv is missing")
    frame = clean_listings([])
    assert len(frame) >= 400
    for column in (
        "source_type",
        "monthly_rent",
        "square_feet",
        "duplicate_flag",
        "outlier_rent_flag",
        "outlier_sqft_flag",
        "keep_row",
    ):
        assert column in frame.columns
    assert (frame["source_type"] == "scrape").any()
    assert frame["monthly_rent"].notna().any()
