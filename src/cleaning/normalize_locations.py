"""Turn a borough, neighborhood, and county into one market group.

The five NYC boroughs are market groups. Long Island City is a Queens neighborhood.
Nearby New Jersey cities inside the project screen are their own market groups.
Nassau County and Suffolk County are out of scope and return None.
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

NJ_MARKETS = {
    "jersey city": "Jersey City",
    "hoboken": "Hoboken",
    "weehawken": "Weehawken",
    "union city": "Union City",
    "west new york": "West New York",
    "north bergen": "North Bergen",
    "bayonne": "Bayonne",
    "fort lee": "Fort Lee",
    "newark": "Newark",
}

LIC_NAMES = {"long island city", "lic"}


def _clean(value):
    if value is None:
        return ""
    return str(value).strip().lower()


def borough_from_nybits_code(code):
    """Return the borough name for an NYBits code, or None when the code is unknown.

    MN, QN, BK, and BX are the codes on the NYBits list pages.
    """
    return NYBITS_BOROUGH_CODES.get(_clean(code))


def classify_market(borough, neighborhood, county):
    """Return the analytical market group, or None when the place is unknown.

    A named New Jersey city is checked first. Long Island City maps to Queens.
    Nassau County and Suffolk County are not market groups.
    """
    neighborhood_key = _clean(neighborhood)
    borough_key = _clean(borough)
    county_key = _clean(county)

    if neighborhood_key in NJ_MARKETS:
        return NJ_MARKETS[neighborhood_key]
    if neighborhood_key in LIC_NAMES:
        return "Queens"
    if borough_key in BOROUGH_GROUPS:
        return BOROUGH_GROUPS[borough_key]
    if county_key in {"nassau", "suffolk"}:
        return None
    return None
