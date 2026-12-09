"""Phase 8.6 pure helpers on synthetic inputs (no real images or data)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pallorshift.data import hb_audit, site_audit, yakimov  # noqa: E402


def test_box_parsing_and_check():
    assert yakimov.parse_boxes("[[1, 2, 3, 4], [5, 6, 7, 8]]") == [[1, 2, 3, 4], [5, 6, 7, 8]]
    for bad in ("", "nan", None, "[[1,2,3]]", "[[1,2,3,4.5]]", "[1,2,3,4]", "[[true,2,3,4]]", "{}"):
        assert yakimov.parse_boxes(bad) is None
    c = yakimov.box_check([10, 20, 60, 120], width=200, height=100)  # top, left, bottom, right
    assert (c["short_side"], c["valid"], c["in_bounds_alt"]) == (50, True, False)  # alt reading: x1=60 ok, y1=120 > 100
    assert not yakimov.box_check([10, 20, 10, 30], 200, 100)["valid"]  # zero height
    assert not yakimov.box_check([10, 20, 60, 220], 200, 100)["valid"]  # right beyond width
    assert yakimov.gl_to_gdl(125.0) == 12.5


def test_hdef_helpers():
    assert hb_audit.whole_number_share([13.0, 12.9, 14.0, 12.04999]) == (3, 4)  # 12.04999 rounds to 12.0
    assert hb_audit.distinct_per_gdl([12.0, 12.1, 12.1, 12.4]) == 3 / 0.5
    assert hb_audit.distinct_per_gdl([13.0, 13.0]) == 1 / 0.1
    assert np.isnan(hb_audit.distinct_per_gdl([]))


def test_exclusion_reason():
    df = pd.DataFrame({"path": ["b", "a", "c", "d", "e", "f"], "participant": ["P1", "P1", "P2", "P3", "P4", "P5"],
                       "sha256": ["x", "x", "y", "y", "z", "w"], "readable": [True, True, True, True, True, False]})
    r = site_audit.exclusion_reason(df)
    assert r.tolist() == ["within_participant_copy", "", "cross_participant_duplicate", "cross_participant_duplicate",
                          "", "unreadable"]  # "a" < "b": the first sorted path of P1's pair is kept
