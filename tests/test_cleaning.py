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


def _combined_path():
    return ROOT / "data" / "processed" / "listings_combined.csv"


def test_downtown_jersey_city_maps_to_jersey_city():
    raw_path = ROOT / "data" / "raw" / "scraped" / "nybits_nj_raw.csv"
    combined_path = _combined_path()
    if not raw_path.exists() or not combined_path.exists():
        pytest.skip("NYBits New Jersey raw file or combined file is missing")
    import pandas as pd

    raw = pd.read_csv(raw_path)
    saved = pd.read_csv(combined_path, low_memory=False)
    saved = saved[saved["listing_id"].astype(str).str.startswith("nybits-nj-")]
    assert len(saved) > 0
    assert set(raw["neighborhood"].dropna().unique()) <= {
        "Downtown Jersey City",
        "Jersey City",
        "Hoboken",
        "Weehawken",
        "Union City",
        "West New York",
        "North Bergen",
        "Bayonne",
        "Fort Lee",
        "Newark",
        "Journal Square",
        "The Heights",
        "Bergen/Lafayette",
        "West Side",
        "McGinley Square",
        "Newport",
        "Paulus Hook",
        "Historic Downtown",
        "Waterfront",
    }
    assert (saved["city"] == "Jersey City").all()
    assert (saved["state"] == "NJ").all()
    assert saved["borough"].fillna("").eq("").all()
    assert saved["bedrooms"].notna().all()


def test_jsessionid_is_stripped_from_combined_urls():
    raw_path = ROOT / "data" / "raw" / "scraped" / "nybits_listings_raw.csv"
    combined_path = _combined_path()
    if not raw_path.exists() or not combined_path.exists():
        pytest.skip("NYBits raw file or combined file is missing")
    import pandas as pd

    combined = pd.read_csv(combined_path, low_memory=False)
    assert not combined["listing_url"].fillna("").str.contains("jsessionid", case=False).any()


def test_combined_rows_fall_in_nov_dec_2026():
    raw_path = ROOT / "data" / "raw" / "scraped" / "nybits_listings_raw.csv"
    combined_path = _combined_path()
    if not raw_path.exists() or not combined_path.exists():
        pytest.skip("NYBits raw file or combined file is missing")
    import pandas as pd

    combined = pd.read_csv(combined_path, low_memory=False)
    parsed = pd.to_datetime(combined["collected_at"], format="mixed", errors="coerce")
    assert parsed.notna().all()
    assert parsed.min() >= pd.Timestamp("2026-11-01")
    assert parsed.max() < pd.Timestamp("2027-01-01")


def test_no_cross_source_twins_remain():
    raw_path = ROOT / "data" / "raw" / "scraped" / "nybits_listings_raw.csv"
    combined_path = _combined_path()
    if not raw_path.exists() or not combined_path.exists():
        pytest.skip("NYBits raw file or combined file is missing")
    import pandas as pd

    combined = pd.read_csv(combined_path, low_memory=False)
    scrape = combined.loc[
        combined["source_type"].eq("scrape")
        & combined["building_id"].fillna("").ne("")
        & combined["bedrooms"].notna(),
        ["building_id", "bedrooms", "monthly_rent"],
    ].copy()
    imported = combined.loc[
        combined["source_type"].eq("import")
        & combined["building_id"].fillna("").ne("")
        & combined["bedrooms"].notna(),
        ["building_id", "bedrooms", "monthly_rent"],
    ].copy()
    scrape["bedrooms"] = scrape["bedrooms"].astype(float)
    imported["bedrooms"] = imported["bedrooms"].astype(float)
    pairs = imported.merge(scrape, on=["building_id", "bedrooms"], suffixes=("_import", "_scrape"))
    gap = (pairs["monthly_rent_import"] - pairs["monthly_rent_scrape"]).abs()
    assert int((gap <= 50).sum()) == 0
