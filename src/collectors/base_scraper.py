"""Shared checks for every future scraper.

A scraper may run only after the source registry says the site is approved.
"""

APPROVED_STATUS = "approved"


def source_is_approved(permission_status):
    """Return True only for the bare status "approved".

    NYBits is approved_with_conditions. That is not a blanket yes.
    Phase 3 has to enforce the NYBits URL, delay, and stop rules
    before any request. This function still returns False for that status.
    Pending, prohibited, supplemental, blank, and every other status
    also mean "do not collect."
    """
    if permission_status is None:
        return False
    return permission_status.strip().lower() == APPROVED_STATUS
