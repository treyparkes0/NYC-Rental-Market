"""Tier 4 cleaning for all approved raw listing files.

Produces:
- data/processed/listings_cleaned.csv
- outputs/tables/tier4_data_quality.csv
- outputs/tables/tier4_outlier_review.csv
"""

from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.cleaning.normalize_locations import borough_from_nybits_code, classify_market
RAW_DIR = ROOT / "data" / "raw" / "scraped"
OUT_PROCESSED = ROOT / "data" / "processed" / "listings_cleaned.csv"
OUT_QUALITY = ROOT / "outputs" / "tables" / "tier4_data_quality.csv"
OUT_OUTLIERS = ROOT / "outputs" / "tables" / "tier4_outlier_review.csv"

RENT_MIN = 500
RENT_MAX = 25000
SQFT_MIN = 100
SQFT_MAX = 5000

HTML_FILES = [
    "hoboken_point_floorplans_raw.csv",
    "harbor_1500_floorplans_raw.csv",
    "the_roxy_available_units_raw.csv",
    "glenwood_search_raw.csv",
    "hamilton_cove_floorplans_raw.csv",
    "oliver_on_the_hudson_floorplans_raw.csv",
    "cast_iron_lofts_floorplans_raw.csv",
    "willoughby_floor_plans_raw.csv",
    "461_dean_availability_raw.csv",
    "hearthstone_floorplans_raw.csv",
    "silver_lake_floorplans_raw.csv",
    "the_juliana_floor_plans_raw.csv",
]

CLEAN_COLS = [
    "listing_id",
    "source_name",
    "listing_url",
    "page_kind",
    "property_name",
    "unit_identifier",
    "address",
    "borough",
    "neighborhood",
    "city",
    "state",
    "zip_code",
    "monthly_rent_raw",
    "monthly_rent",
    "rent_is_range",
    "bedrooms_raw",
    "bedrooms",
    "bedrooms_label",
    "bathrooms",
    "square_feet_raw",
    "square_feet",
    "sqft_is_range",
    "square_feet_is_approximate",
    "property_type",
    "availability_date",
    "amenities",
    "amenity_count",
    "listing_description",
    "collected_at",
    "market_group",
    "sample_role",
    "in_market_sample",
    "in_size_sample",
    "observation_level",
    "rent_type",
    "affordability_tier",
    "rent_per_bedroom",
    "rent_per_square_foot",
    "log_monthly_rent",
    "outlier_rent_flag",
    "outlier_sqft_flag",
    "duplicate_flag",
    "keep_row",
    "notes",
]


def parse_money_value(text):
    """Return float from a single money token like $3,334 or 3334.14."""
    if text is None or (isinstance(text, float) and math.isnan(text)):
        return None
    s = str(text).strip()
    if not s or s.lower() in {"nan", "none", "contact us"}:
        return None
    m = re.search(r"(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)", s)
    if not m:
        return None
    return float(m.group(1).replace(",", ""))


def parse_rent_field(text):
    """Parse rent text. Ranges become midpoint. Returns rent, is_range."""
    if text is None or (isinstance(text, float) and math.isnan(text)):
        return None, False
    s = str(text).strip()
    if not s or s.lower() in {"nan", "none"}:
        return None, False
    # Drop /month noise
    s = re.sub(r"/mo(nth)?\*?", "", s, flags=re.I)
    parts = re.findall(r"\$?\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?|\$?\s?\d+(?:\.\d{2})?", s)
    vals = [parse_money_value(p) for p in parts]
    vals = [v for v in vals if v is not None]
    if not vals:
        return None, False
    if len(vals) == 1:
        return vals[0], False
    return (vals[0] + vals[1]) / 2.0, True


def parse_sqft_field(text):
    if text is None or (isinstance(text, float) and math.isnan(text)):
        return None, False
    s = str(text).strip()
    if not s or s.lower() in {"nan", "none"}:
        return None, False
    nums = re.findall(r"\d{3,4}", s)
    if not nums:
        return None, False
    vals = [float(n) for n in nums]
    if len(vals) == 1:
        return vals[0], False
    return (vals[0] + vals[1]) / 2.0, True


def parse_beds(text):
    if text is None or (isinstance(text, float) and math.isnan(text)):
        return None, ""
    s = str(text).strip()
    if not s or s.lower() in {"nan", "none"}:
        return None, ""
    if re.search(r"studio", s, re.I):
        return 0.0, "Studio"
    m = re.search(r"(\d+(?:\.\d+)?)", s)
    if not m:
        return None, s
    val = float(m.group(1))
    label = str(int(val)) if val.is_integer() else str(val)
    return val, label


def parse_baths(text):
    if text is None or (isinstance(text, float) and math.isnan(text)):
        return None
    s = str(text).strip()
    if not s or s.lower() in {"nan", "none"}:
        return None
    m = re.search(r"(\d+(?:\.\d+)?)", s)
    return float(m.group(1)) if m else None


def amenity_count(text):
    if text is None or (isinstance(text, float) and math.isnan(text)):
        return None
    s = str(text).strip()
    if not s:
        return None
    parts = [p.strip() for p in re.split(r"[,;|/]", s) if p.strip()]
    return len(parts) if parts else None


def affordability_tier(rent):
    if rent is None or (isinstance(rent, float) and math.isnan(rent)):
        return ""
    if rent < 2000:
        return "Budget-conscious"
    if rent < 2750:
        return "Moderate"
    if rent < 3500:
        return "Mid-range"
    if rent < 4500:
        return "Higher-end"
    return "Premium"


def resolve_market(borough, neighborhood, city, market_group, state):
    if isinstance(market_group, str) and market_group.strip():
        return market_group.strip()
    # Try neighborhood, then city as the place name for NJ helpers.
    for place in (neighborhood, city, borough):
        mg = classify_market(borough or "", place or "", "")
        if mg:
            return mg
    if state == "NJ" and isinstance(city, str) and city.strip():
        mg = classify_market("", city.strip(), "")
        if mg:
            return mg
    return ""


def load_nybits():
    path = RAW_DIR / "nybits_listings_raw.csv"
    raw = pd.read_csv(path)
    rows = []
    for i, r in raw.iterrows():
        borough = borough_from_nybits_code(r.get("borough_code"))
        neighborhood = r.get("neighborhood")
        market = classify_market(borough or "", neighborhood or "", "")
        rent, rent_range = parse_rent_field(r.get("rent"))
        beds, beds_label = parse_beds(r.get("beds"))
        baths = parse_baths(r.get("baths"))
        amenities = r.get("amenity_text")
        listing_id = f"nybits-{i+1}-{r.get('borough_code') or 'xx'}"
        rows.append(
            {
                "listing_id": listing_id,
                "source_name": "NYBits",
                "listing_url": r.get("source_url"),
                "page_kind": "borough_list",
                "property_name": r.get("manager") or "",
                "unit_identifier": "",
                "address": r.get("address") or "",
                "borough": borough or "",
                "neighborhood": neighborhood or "",
                "city": "",
                "state": "NY",
                "zip_code": "",
                "monthly_rent_raw": r.get("rent") or "",
                "monthly_rent": rent,
                "rent_is_range": "yes" if rent_range else "no",
                "bedrooms_raw": r.get("beds") or "",
                "bedrooms": beds,
                "bedrooms_label": beds_label,
                "bathrooms": baths,
                "square_feet_raw": "",
                "square_feet": None,
                "sqft_is_range": "no",
                "square_feet_is_approximate": "",
                "property_type": "studio" if beds_label == "Studio" else "apartment",
                "availability_date": "",
                "amenities": amenities if pd.notna(amenities) else "",
                "amenity_count": amenity_count(amenities),
                "listing_description": "",
                "collected_at": r.get("collected_at") or "",
                "market_group": market or "",
                "sample_role": "market",
                "observation_level": "listing",
                "rent_type": "listed_rent",
                "notes": "",
            }
        )
    return pd.DataFrame(rows)


def load_html_file(filename):
    path = RAW_DIR / filename
    if not path.exists():
        return pd.DataFrame()
    raw = pd.read_csv(path)
    rows = []
    for i, r in raw.iterrows():
        rent, rent_range = parse_rent_field(r.get("monthly_rent"))
        beds, beds_label = parse_beds(r.get("bedrooms"))
        baths = parse_baths(r.get("bathrooms"))
        sqft, sqft_range = parse_sqft_field(r.get("square_feet"))
        sample_role = str(r.get("sample_role") or "").strip()
        if not sample_role:
            if rent is not None and sqft is not None:
                sample_role = "market_and_size"
            elif rent is not None:
                sample_role = "market"
        approx = r.get("square_feet_is_approximate")
        if pd.isna(approx) or approx == "":
            approx = ""
        market = resolve_market(
            r.get("borough") or "",
            r.get("neighborhood") or "",
            r.get("city") or "",
            r.get("market_group") or "",
            r.get("state") or "",
        )
        rows.append(
            {
                "listing_id": r.get("listing_id") or f"{filename}-{i+1}",
                "source_name": r.get("source_name") or "",
                "listing_url": r.get("listing_url") or "",
                "page_kind": r.get("page_kind") or "",
                "property_name": r.get("property_name") or "",
                "unit_identifier": r.get("unit_identifier") or "",
                "address": "",
                "borough": r.get("borough") or "",
                "neighborhood": r.get("neighborhood") or "",
                "city": r.get("city") or "",
                "state": r.get("state") or "",
                "zip_code": "" if pd.isna(r.get("zip_code")) else str(r.get("zip_code")),
                "monthly_rent_raw": r.get("monthly_rent") or "",
                "monthly_rent": rent,
                "rent_is_range": "yes" if rent_range else "no",
                "bedrooms_raw": r.get("bedrooms") or "",
                "bedrooms": beds,
                "bedrooms_label": beds_label,
                "bathrooms": baths,
                "square_feet_raw": r.get("square_feet") or "",
                "square_feet": sqft,
                "sqft_is_range": "yes" if sqft_range else "no",
                "square_feet_is_approximate": approx,
                "property_type": r.get("property_type") or (
                    "studio" if beds_label == "Studio" else "apartment"
                ),
                "availability_date": r.get("availability_date") or "",
                "amenities": r.get("amenities") or "",
                "amenity_count": amenity_count(r.get("amenities")),
                "listing_description": r.get("listing_description") or "",
                "collected_at": r.get("collected_at") or "",
                "market_group": market,
                "sample_role": sample_role,
                "observation_level": r.get("observation_level") or "",
                "rent_type": r.get("rent_type") or "",
                "notes": "",
            }
        )
    return pd.DataFrame(rows)


def add_derived(df):
    df = df.copy()
    df["in_market_sample"] = df["monthly_rent"].notna()
    df["in_size_sample"] = df["monthly_rent"].notna() & df["square_feet"].notna()
    # Normalize sample_role wording
    df.loc[df["in_size_sample"], "sample_role"] = df.loc[
        df["in_size_sample"], "sample_role"
    ].replace({"": "market_and_size", "size": "market_and_size"})
    df.loc[df["in_market_sample"] & ~df["in_size_sample"], "sample_role"] = "market"

    df["affordability_tier"] = df["monthly_rent"].map(affordability_tier)
    df["rent_per_bedroom"] = None
    mask_beds = df["bedrooms"].notna() & (df["bedrooms"] >= 1) & df["monthly_rent"].notna()
    df.loc[mask_beds, "rent_per_bedroom"] = (
        df.loc[mask_beds, "monthly_rent"] / df.loc[mask_beds, "bedrooms"]
    )
    df["rent_per_square_foot"] = None
    mask_sq = df["in_size_sample"]
    df.loc[mask_sq, "rent_per_square_foot"] = (
        df.loc[mask_sq, "monthly_rent"] / df.loc[mask_sq, "square_feet"]
    )
    df["log_monthly_rent"] = None
    mask_rent = df["monthly_rent"].notna() & (df["monthly_rent"] > 0)
    df.loc[mask_rent, "log_monthly_rent"] = df.loc[mask_rent, "monthly_rent"].map(
        lambda x: math.log(x)
    )

    df["outlier_rent_flag"] = "no"
    rent_out = df["monthly_rent"].notna() & (
        (df["monthly_rent"] < RENT_MIN) | (df["monthly_rent"] > RENT_MAX)
    )
    df.loc[rent_out, "outlier_rent_flag"] = "yes"

    df["outlier_sqft_flag"] = "no"
    sq_out = df["square_feet"].notna() & (
        (df["square_feet"] < SQFT_MIN) | (df["square_feet"] > SQFT_MAX)
    )
    df.loc[sq_out, "outlier_sqft_flag"] = "yes"

    # Duplicate detection: same source + unit + rent + beds + sqft (+ address for NYBits)
    key = (
        df["source_name"].fillna("").astype(str)
        + "|"
        + df["unit_identifier"].fillna("").astype(str)
        + "|"
        + df["address"].fillna("").astype(str)
        + "|"
        + df["monthly_rent"].fillna(-1).astype(str)
        + "|"
        + df["bedrooms"].fillna(-1).astype(str)
        + "|"
        + df["square_feet"].fillna(-1).astype(str)
    )
    df["duplicate_flag"] = key.duplicated(keep="first").map({True: "yes", False: "no"})

    # Keep all rows with a rent. Flagged outliers stay. Duplicates stay but flagged.
    df["keep_row"] = df["monthly_rent"].notna().map({True: "yes", False: "no"})
    return df


def quality_table(df):
    rows = []
    rows.append({"metric": "rows_total", "value": len(df), "notes": "All stacked raw rows after mapping"})
    rows.append(
        {
            "metric": "rows_with_rent",
            "value": int(df["monthly_rent"].notna().sum()),
            "notes": "Market-sample candidates",
        }
    )
    rows.append(
        {
            "metric": "rows_kept",
            "value": int((df["keep_row"] == "yes").sum()),
            "notes": "keep_row=yes when monthly_rent parsed",
        }
    )
    rows.append(
        {
            "metric": "market_sample_rows",
            "value": int(df["in_market_sample"].sum()),
            "notes": "Rent present",
        }
    )
    rows.append(
        {
            "metric": "size_sample_rows",
            "value": int(df["in_size_sample"].sum()),
            "notes": "Same-page rent and square feet",
        }
    )
    rows.append(
        {
            "metric": "studios",
            "value": int((df["bedrooms_label"] == "Studio").sum()),
            "notes": "Studios stay in market sample",
        }
    )
    rows.append(
        {
            "metric": "rent_ranges_midpoint",
            "value": int((df["rent_is_range"] == "yes").sum()),
            "notes": "Range rents stored as midpoint",
        }
    )
    rows.append(
        {
            "metric": "sqft_ranges_midpoint",
            "value": int((df["sqft_is_range"] == "yes").sum()),
            "notes": "Range sizes stored as midpoint",
        }
    )
    rows.append(
        {
            "metric": "outlier_rent_flags",
            "value": int((df["outlier_rent_flag"] == "yes").sum()),
            "notes": f"Outside {RENT_MIN}-{RENT_MAX}; kept",
        }
    )
    rows.append(
        {
            "metric": "outlier_sqft_flags",
            "value": int((df["outlier_sqft_flag"] == "yes").sum()),
            "notes": f"Outside {SQFT_MIN}-{SQFT_MAX}; kept",
        }
    )
    rows.append(
        {
            "metric": "duplicate_flags",
            "value": int((df["duplicate_flag"] == "yes").sum()),
            "notes": "Exact key duplicates; kept and flagged",
        }
    )
    rows.append(
        {
            "metric": "missing_market_group",
            "value": int(((df["market_group"].fillna("") == "") & df["in_market_sample"]).sum()),
            "notes": "Priced rows with no market group",
        }
    )
    for source, n in df.groupby("source_name").size().items():
        rows.append({"metric": f"source::{source}", "value": int(n), "notes": "Rows by source"})
    for market, n in df.loc[df["in_market_sample"]].groupby("market_group").size().items():
        rows.append(
            {
                "metric": f"market::{market or 'BLANK'}",
                "value": int(n),
                "notes": "Market-sample rows by market_group",
            }
        )
    return pd.DataFrame(rows)


def main():
    frames = [load_nybits()]
    for name in HTML_FILES:
        part = load_html_file(name)
        if len(part):
            frames.append(part)
    df = pd.concat(frames, ignore_index=True)
    df = add_derived(df)
    for col in CLEAN_COLS:
        if col not in df.columns:
            df[col] = ""
    df = df[CLEAN_COLS]

    OUT_PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_PROCESSED, index=False, lineterminator="\n")

    quality = quality_table(df)
    OUT_QUALITY.parent.mkdir(parents=True, exist_ok=True)
    quality.to_csv(OUT_QUALITY, index=False, lineterminator="\n")

    outliers = df[(df["outlier_rent_flag"] == "yes") | (df["outlier_sqft_flag"] == "yes")][
        [
            "listing_id",
            "source_name",
            "market_group",
            "monthly_rent",
            "square_feet",
            "outlier_rent_flag",
            "outlier_sqft_flag",
            "keep_row",
            "notes",
        ]
    ]
    outliers.to_csv(OUT_OUTLIERS, index=False, lineterminator="\n")

    nybits = RAW_DIR / "nybits_listings_raw.csv"
    print("processed", OUT_PROCESSED, "rows", len(df))
    print("kept", int((df["keep_row"] == "yes").sum()))
    print("market", int(df["in_market_sample"].sum()))
    print("size", int(df["in_size_sample"].sum()))
    print("outliers", len(outliers))
    print("duplicates", int((df["duplicate_flag"] == "yes").sum()))
    print("nybits untouched", nybits.exists(), nybits.stat().st_size)
    print("quality", OUT_QUALITY)


if __name__ == "__main__":
    main()
