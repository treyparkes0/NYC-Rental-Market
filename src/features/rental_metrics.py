"""Derived fields used in the analysis.

Planned fields: rent_per_bedroom, amenity_count, market_group, and
log_monthly_rent. NYBits does not publish square feet, so rent per
square foot is not a scraped field. Division by zero or a missing
input stays missing.
"""


def add_rental_metrics(listings):
    """Add derived columns. Not available until Phase 4."""
    raise RuntimeError("Rental metrics start in Phase 4.")
