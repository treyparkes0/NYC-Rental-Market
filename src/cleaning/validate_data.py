"""Flag missing, duplicate, and out-of-range rows.

Flags do not delete rows. The graded quality table is written by Tier 4.
"""

from pathlib import Path
import importlib.util


def _load_tier4():
    path = Path(__file__).resolve().parents[2] / "outputs" / "tables" / "_tier4_clean.py"
    spec = importlib.util.spec_from_file_location("tier4_clean", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def validate_listings(listings):
    """Return the Tier 4 data-quality summary for a cleaned listings table."""
    module = _load_tier4()
    return module.quality_table(listings)
