"""Phase 1 checks that cleaning code does not pretend to be finished."""

from pathlib import Path

import pytest

from src.cleaning.clean_listings import clean_listings

ROOT = Path(__file__).resolve().parents[1]
COLLECTORS = ROOT / "src" / "collectors"


def test_scrapers_do_not_open_pages_yet():
    source = "\n".join(
        path.read_text(encoding="utf-8") for path in COLLECTORS.glob("*.py")
    )
    assert "urlopen(" not in source
    assert "requests.get" not in source


def test_clean_listings_waits_for_phase_4():
    with pytest.raises(RuntimeError, match="Phase 4"):
        clean_listings([])
