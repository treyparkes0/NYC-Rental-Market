"""Standardize rents, beds, baths, and square feet.

Unknown text becomes missing, not zero.
Unknown amenities stay missing. They are not converted to False.

The graded cleaning steps live in notebooks/04_data_cleaning.ipynb.
This module re-exports helpers used by the Tier 4 runner and tests.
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


def clean_listings(listings=None):
    """Run the Tier 4 cleaner and return the cleaned DataFrame.

    If listings is provided, it is ignored. The project cleaner always reads
    the approved raw files so the notebook and the helper stay aligned.
    """
    module = _load_tier4()
    frames = [module.load_nybits()]
    for name in module.HTML_FILES:
        part = module.load_html_file(name)
        if len(part):
            frames.append(part)
    import pandas as pd

    df = pd.concat(frames, ignore_index=True)
    df = module.add_derived(df)
    for col in module.CLEAN_COLS:
        if col not in df.columns:
            df[col] = ""
    return df[module.CLEAN_COLS]
