"""Phase 1 checks that metrics, tests, and charts are not faked."""

import pytest

from src.analysis.hypothesis_testing import compare_markets
from src.features.rental_metrics import add_rental_metrics
from src.visualization.charts import save_charts


def test_metrics_wait_for_a_real_sample():
    with pytest.raises(RuntimeError, match="Phase 4"):
        add_rental_metrics([])


def test_hypothesis_tests_wait_for_a_real_sample():
    with pytest.raises(RuntimeError, match="Phase 5"):
        compare_markets([])


def test_charts_wait_for_a_real_sample():
    with pytest.raises(RuntimeError, match="Phase 5"):
        save_charts([], "outputs/figures")
