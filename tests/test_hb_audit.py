import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd
import pytest

from pallorshift.data.hb_audit import describe_hb, granularity, near_threshold


def test_near_threshold_boundaries_inclusive_of_margin():
    hb = pd.Series([10.4, 10.5, 10.9, 11.0, 11.5, 11.6])
    r = near_threshold(hb, 11.0, 0.5)
    assert (r["below"], r["above"], r["total"]) == (2, 2, 4)  # 10.5, 10.9 | 11.0, 11.5


def test_granularity_detects_digit_preference_and_two_decimals():
    hb = pd.Series([10.0, 11.0, 12.0, 9.5, 8.5, 10.25])
    g = granularity(hb)
    assert (g["n_one_decimal"], g["n_two_decimal"]) == (5, 1)
    assert g["frac_on_whole"] == pytest.approx(3 / 5) and g["frac_on_half"] == pytest.approx(2 / 5)


def test_describe_hb():
    d = describe_hb(pd.Series([1.0, 2.0, 3.0, 4.0]))
    assert d["n"] == 4 and d["median"] == 2.5 and d["iqr"] == pytest.approx(1.5)
