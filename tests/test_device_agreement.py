"""ICC implementation (registration §11(d)) and Phase 9 precision-simulation helpers. Synthetic inputs only."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pallorshift.evaluation.device_agreement import bootstrap_weights, icc, icc_two_condition_weighted  # noqa: E402

# Shrout & Fleiss (1979) Table 2: 6 targets x 4 judges; ICC(2,1) = .29, ICC(3,1) = .71
SF = np.array([[9, 2, 5, 8], [6, 1, 3, 2], [8, 4, 6, 8], [7, 1, 2, 6], [10, 5, 6, 9], [6, 2, 4, 7]])


def test_shrout_fleiss_reference():
    r = icc(SF)
    assert round(r["icc_a1"], 2) == 0.29 and round(r["icc_c1"], 2) == 0.71


def test_hand_computed_two_condition():
    # x = [[1,2],[3,3],[5,7]]: grand mean 3.5; row means 1.5, 3, 6 -> SSR = 2*(4+0.25+6.25) = 21, MSR = 10.5;
    # column means 3, 4 -> SSC = 3*(0.25+0.25) = 1.5 = MSC; SST = 23.5 -> SSE = 1, MSE = 0.5
    r = icc([[1, 2], [3, 3], [5, 7]])
    assert r["msr"] == pytest.approx(10.5) and r["msc"] == pytest.approx(1.5) and r["mse"] == pytest.approx(0.5)
    assert r["icc_c1"] == pytest.approx(10 / 11)
    assert r["icc_a1"] == pytest.approx(10 / (11 + 2 * 1.0 / 3))


def test_fast_path_matches_generic_and_weights():
    rng = np.random.default_rng(0)
    a = rng.normal(size=(40, 5))
    b = a + rng.normal(0.4, 0.7, size=(40, 5))
    ia, ic = icc_two_condition_weighted(a, b)
    for j in range(5):
        r = icc(np.c_[a[:, j], b[:, j]])
        assert ia[j] == pytest.approx(r["icc_a1"]) and ic[j] == pytest.approx(r["icc_c1"])
    W = bootstrap_weights(40, 3, rng)
    assert (W.sum(1) == 40).all()
    iaw, _ = icc_two_condition_weighted(a, b, W)
    idx = np.repeat(np.arange(40), W[1].astype(int))  # explicit resample = weights
    assert iaw[1] == pytest.approx(icc_two_condition_weighted(a[idx], b[idx])[0])


def test_level_shift_lowers_absolute_not_consistency():
    rng = np.random.default_rng(1)
    a = rng.normal(size=500)
    r = icc(np.c_[a, a + 2.0])
    assert r["icc_c1"] == pytest.approx(1.0) and r["icc_a1"] < 0.5


def _precision_module():
    spec = importlib.util.spec_from_file_location("phase9_precision", ROOT / "scripts" / "phase9_precision.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_precision_helpers():
    m = _precision_module()
    assert np.median(m.true_iccs(0.8, 191)) == pytest.approx(0.8)
    a, b = m.simulate_family(20000, np.array([0.5, 0.9]), 0.5, np.random.default_rng(2))
    assert icc_two_condition_weighted(a, b)[0] == pytest.approx([0.5, 0.9], abs=0.02)
    cells = pd.DataFrame({"delta_nominal": [0, .02, .05, .10], "delta_true_median_diff": [0, .02, .05, .10],
                          "share_ci_above_0": [.02, .4, .9, 1.0]})
    assert m.mde80(cells) == pytest.approx(0.02 + 0.4 / 0.5 * 0.03)
    assert np.isnan(m.mde80(cells.assign(share_ci_above_0=[0, .1, .2, .3])))


def test_bland_altman_and_threshold_helpers():
    from pallorshift.evaluation.device_agreement import bland_altman, sens_spec, youden_threshold
    ba = bland_altman([1, 2, 3, 4], [2, 4, 4, 6])  # differences 1, 2, 1, 2
    assert ba["bias"] == pytest.approx(1.5) and ba["sd_diff"] == pytest.approx(np.std([1, 2, 1, 2], ddof=1))
    assert ba["loa_high"] == pytest.approx(1.5 + 1.96 * ba["sd_diff"])
    x, y = np.array([1, 2, 3, 4, 5, 6]), np.array([1, 1, 1, 0, 0, 0])
    assert youden_threshold(x, y) == pytest.approx(3.5)  # perfect split, positive below
    assert youden_threshold(-x, y, positive_below=False) == pytest.approx(-3.5)
    s = sens_spec(x, y, 2.5)
    assert (s["sens"], s["spec"]) == (pytest.approx(2 / 3), 1.0) and s["sens_ci_low"] < 2 / 3 < s["sens_ci_high"]
    # tie in J broken toward higher sensitivity: x = [1,2,3,4], y = [1,0,1,0]: t=1.5 (J .5) and t=3.5 (J .5)
    assert youden_threshold([1, 2, 3, 4], [1, 0, 1, 0]) == pytest.approx(3.5)
