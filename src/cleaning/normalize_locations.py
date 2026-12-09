"""Turn a borough, neighborhood, and county into one market group.

Long Island City is its own group and remains in Queens.
Nassau and Suffolk are their own groups and are not NYC boroughs.
An unrecognized place returns None so the caller can leave it unmatched.
"""

BOROUGH_GROUPS = {
    "manhattan": "Manhattan",
    "mn": "Manhattan",
    "brooklyn": "Brooklyn",
    "bk": "Brooklyn",
    "queens": "Queens",
    "qn": "Queens",
    "bronx": "Bronx",
    "bx": "Bronx",
    "staten island": "Staten Island",
}

# NYBits prints a two-letter borough code. Staten Island has no code on that site.
NYBITS_BOROUGH_CODES = {
    "mn": "Manhattan",
    "qn": "Queens",
    "bk": "Brooklyn",
    "bx": "Bronx",
}

LONG_ISLAND_COUNTIES = {
    "nassau": "Nassau",
    "suffolk": "Suffolk",
}

LIC_NAMES = {"long island city", "lic"}


def _clean(value):
    if value is None:
        return ""
    return str(value).strip().lower()


def borough_from_nybits_code(code):
    """Return the borough name for an NYBits code, or None when the code is unknown.

    MN, QN, BK, and BX are the codes on the NYBits list pages. Long Island
    City is still classified by neighborhood, not by this code.
    """
    return NYBITS_BOROUGH_CODES.get(_clean(code))


def classify_market(borough, neighborhood, county):
    """Return the analytical market group, or None when the place is unknown.

    Long Island City is checked before the Queens borough rule so a LIC
    listing is not folded into the rest of Queens.
    """
    neighborhood_key = _clean(neighborhood)
    borough_key = _clean(borough)
    county_key = _clean(county)

    if neighborhood_key in LIC_NAMES:
        return "Long Island City"
    if borough_key in BOROUGH_GROUPS:
        return BOROUGH_GROUPS[borough_key]
    if county_key in LONG_ISLAND_COUNTIES:
        return LONG_ISLAND_COUNTIES[county_key]
    return None
