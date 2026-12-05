"""The synthetic generators must deliver the ground truth they claim. Tolerances are in standard errors (4 SE: a
false failure has probability below about 1e-4 per check)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pytest
from scipy import special
from sklearn.metrics import roc_auc_score

from pallorshift.evaluation.calibration import calibration_intercept_and_slope
from pallorshift.evaluation.synthetic import (MONOTONE_KINDS, ShiftSpec, inject_intercept_shift,
                                              inject_monotone_distortion, inject_slope_distortion, make_calibrated,
                                              make_shift_pair, solve_latent)


def hanley_mcneil_se(auc, n1, n0):
    q1, q2 = auc / (2 - auc), 2 * auc**2 / (1 + auc)
    return np.sqrt((auc * (1 - auc) + (n1 - 1) * (q1 - auc**2) + (n0 - 1) * (q2 - auc**2)) / (n1 * n0))


def test_deterministic_given_seed():
    a, b, c = make_calibrated(5000, 0.2, 0.75, seed=3), make_calibrated(5000, 0.2, 0.75, seed=3), make_calibrated(5000, 0.2, 0.75, seed=4)
    assert np.array_equal(a.y, b.y) and np.array_equal(a.p_pred, b.p_pred)
    assert not np.array_equal(a.p_pred, c.p_pred)
    s1 = make_shift_pair(3000, 3000, ShiftSpec(prevalence_target=0.1, label_noise_sd=0.5), seed=9)
    s2 = make_shift_pair(3000, 3000, ShiftSpec(prevalence_target=0.1, label_noise_sd=0.5), seed=9)
    assert np.array_equal(s1.target.y, s2.target.y) and np.array_equal(s1.target.p_true, s2.target.p_true)


@pytest.mark.parametrize("prev,auc", [(0.01, 0.8), (0.1, 0.7), (0.3, 0.8), (0.5, 0.9)])
def test_make_calibrated_hits_targets(prev, auc):
    n = 100_000
    s = make_calibrated(n, prev, auc, seed=11)
    assert np.array_equal(s.p_pred, s.p_true)  # calibrated by construction
    assert abs(s.y.mean() - prev) < 4 * np.sqrt(prev * (1 - prev) / n)
    n1 = int(s.y.sum())
    assert abs(roc_auc_score(s.y, s.p_pred) - auc) < 4 * hanley_mcneil_se(auc, n1, n - n1)
    assert s.params["prevalence"] == prev and s.params["discrimination"] == auc and "sigma" in s.params


def test_solve_latent_rejects_impossible_targets():
    with pytest.raises(ValueError):
        solve_latent(0.0, 0.8)
    with pytest.raises(ValueError):
        solve_latent(0.3, 0.5)
    with pytest.raises(ValueError):
        solve_latent(0.3, 0.9999)


def test_intercept_and_slope_injections_are_exact_and_invertible():
    p = make_calibrated(2000, 0.3, 0.8, seed=1).p_pred
    q, prm = inject_intercept_shift(p, 0.7)
    assert np.allclose(special.logit(q) - special.logit(p), 0.7)
    assert prm["expected_calibration_intercept"] == -0.7
    assert np.allclose(inject_intercept_shift(q, -0.7)[0], p)
    r, prm = inject_slope_distortion(p, 0.5)
    assert np.allclose(special.logit(r), 2 * special.logit(p)) and prm["expected_calibration_slope"] == 0.5
    assert np.allclose(inject_slope_distortion(r, 2.0)[0], p)
    with pytest.raises(ValueError):
        inject_slope_distortion(p, 0.0)


@pytest.mark.parametrize("kind", MONOTONE_KINDS)
def test_monotone_distortion_preserves_order_exactly(kind):
    p = make_calibrated(20000, 0.3, 0.8, seed=2).p_pred
    assert np.allclose(inject_monotone_distortion(p, kind, 0.0)[0], p)  # strength 0 is the identity
    for strength in (0.25, 0.5, 1.0):
        q, prm = inject_monotone_distortion(p, kind, strength)
        assert np.array_equal(np.argsort(p, kind="stable"), np.argsort(q, kind="stable"))
        assert len(np.unique(q)) == len(np.unique(p)) and prm["kind"] == kind and prm["strength"] == strength
        assert not np.allclose(q, p)  # it is a real distortion


def test_monotone_distortion_refuses_floating_point_ties():
    p = np.array([0.5, 0.99, 0.999999, 0.9999999])
    with pytest.raises(ValueError, match="preserve order|exactly 0 or 1"):
        inject_monotone_distortion(p, "beta_cdf", 3.0)  # upper tail saturates to exactly 1.0
    with pytest.raises(ValueError):
        inject_monotone_distortion(p, "nope", 0.5)
    with pytest.raises(ValueError):
        inject_monotone_distortion(p, "power", -0.1)


def test_label_shift_recovers_injected_prior_log_odds():
    """Pure prior shift: the source model's calibration intercept on the target equals logit(pi_t) - logit(pi_s)
    (positive = under-prediction when the target has more cases) and its slope stays 1."""
    for prev_t in (0.1, 0.5):
        sp = make_shift_pair(20000, 60000, ShiftSpec(prevalence_source=0.3, prevalence_target=prev_t), seed=5)
        d = sp.params["prior_log_odds_shift"]
        assert d == pytest.approx(special.logit(prev_t) - special.logit(0.3))
        t = sp.target
        assert abs(t.y.mean() - prev_t) < 4 * np.sqrt(prev_t * (1 - prev_t) / t.n)
        cs = calibration_intercept_and_slope(t.y, t.p_pred)
        assert abs(cs.intercept.value - d) < 4 * cs.intercept.details["se"]
        assert abs(cs.slope.value - 1) < 4 * cs.slope.details["se"]
        assert np.allclose(t.p_true, special.expit(special.logit(t.p_pred) + d))  # ground truth is the shifted posterior


@pytest.mark.parametrize("sd,bias", [(0.8, 0.0), (0.8, 0.5), (0.0, -0.5)])
def test_measurement_noise_ground_truth_is_calibrated(sd, bias):
    """The analytic P(observed label | L) must itself be perfectly calibrated against the noisy observed labels."""
    sp = make_shift_pair(5000, 60000, ShiftSpec(prevalence_source=0.3, prevalence_target=0.2, label_noise_sd=sd,
                                                label_bias=bias), seed=6)
    t = sp.target
    cs = calibration_intercept_and_slope(t.y, t.p_true)
    assert abs(cs.intercept.value) < 4 * cs.intercept.details["se"]
    assert abs(cs.slope.value - 1) < 4 * cs.slope.details["se"]
    if bias > 0:  # an instrument reading "more positive" creates labels beyond the latent truth
        assert t.y.mean() > t.extras["y_latent"].mean()
    if bias < 0:
        assert t.y.mean() < t.extras["y_latent"].mean()


def test_shift_pair_score_distortion_leaves_target_auroc_unchanged():
    spec = ShiftSpec(prevalence_source=0.3, prevalence_target=0.15, distortion_kind="logit_stretch", distortion_strength=1.0)
    sp = make_shift_pair(5000, 20000, spec, seed=8)
    t = sp.target
    undistorted = special.expit(t.extras["logit"])
    assert roc_auc_score(t.y, t.p_pred) == pytest.approx(roc_auc_score(t.y, undistorted), abs=1e-12)
    assert sp.params["distortion"]["kind"] == "logit_stretch"
