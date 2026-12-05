"""Correctness proofs for the calibration framework on synthetic data with known ground truth.

Tolerance policy:
- Regression estimates (calibration intercept and slope): within 4 of the method's OWN standard error. A false
  failure has probability about 6e-5 per check; the SEs themselves are checked by a coverage test.
- Binned errors (ECE, ACE, MCE) under perfect calibration have a known positive noise floor. Within a bin, outcomes are
  independent Bernoulli(p_i), so the bin gap mean(y) - mean(p) has mean 0 and SE_b = sqrt(sum p_i(1-p_i)) / n_b.
  Hence E[ECE] <= sum_b w_b sqrt(2/pi) SE_b (half-normal mean), and the tolerance adds 4 SDs of the sum.
  MCE tolerance: 4 * max_b SE_b.
- ICI (spline with k = df + 1 parameters): a correctly specified logistic GLM has sum of leverages k, so the average
  prediction variance is about (k/n) * mean p(1-p), and E|error| is about sqrt(2/pi) * sqrt(k/n * mean p(1-p)).
  The tolerance is 3 times that.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pytest

from pallorshift.evaluation import calibration as C
from pallorshift.evaluation.bootstrap import bootstrap_ci, paired_bootstrap_difference
from pallorshift.evaluation.recalibration import IsotonicCalibration, PlattScaling, TemperatureScaling
from pallorshift.evaluation.synthetic import (MONOTONE_KINDS, inject_intercept_shift, inject_monotone_distortion,
                                              inject_slope_distortion, make_calibrated)


# ----------------------------------------------------------------------------------------------- helpers
def null_bounds(p, n_bins=10, binning="equal_mass", df=4):
    bins = C.bin_indices(p, n_bins, binning)
    n = len(p)
    se = np.array([np.sqrt(np.sum(p[b] * (1 - p[b]))) / len(b) for b in bins])
    w = np.array([len(b) / n for b in bins])
    ece_mean = np.sum(w * np.sqrt(2 / np.pi) * se)
    ece_sd = np.sqrt(np.sum(w**2 * (1 - 2 / np.pi) * se**2))
    ici = 3 * np.sqrt(2 / np.pi) * np.sqrt((df + 1) / n * np.mean(p * (1 - p)))
    return {"ece": ece_mean + 4 * ece_sd, "mce": 4 * se.max(), "ici": ici}


def cal_metrics(y, p):
    cs = C.calibration_intercept_and_slope(y, p)
    return {"ece": C.expected_calibration_error(y, p).value, "mce": C.maximum_calibration_error(y, p).value,
            "ace": C.adaptive_calibration_error(y, p).value, "ici": C.integrated_calibration_index(y, p).value,
            "slope": cs.slope.value, "slope_se": cs.slope.details["se"], "citl": cs.intercept.value,
            "citl_se": cs.intercept.details["se"], "auroc": C.discrimination_metrics(y, p)["auroc"].value}


@pytest.fixture(scope="module")
def calib():
    return make_calibrated(50_000, 0.3, 0.8, seed=42)


# ----------------------------------------------------------------------------------------------- 1 null case
def test_null_case_all_metrics_at_ideal(calib):
    y, p = calib.y, calib.p_pred
    b = null_bounds(p)
    m = cal_metrics(y, p)
    assert m["ece"] < b["ece"] and m["ace"] < b["ece"]
    assert m["mce"] < b["mce"]
    assert m["ici"] < b["ici"]
    assert abs(m["slope"] - 1) < 4 * m["slope_se"]
    assert abs(m["citl"]) < 4 * m["citl_se"]
    oe = C.observed_expected_ratio(y, p)
    assert abs(np.log(oe.value)) < 4 / np.sqrt(oe.details["observed"])
    sce = C.signed_calibration_error(y, p)
    assert abs(sce.value) < 4 * np.sqrt(np.sum(p * (1 - p))) / len(p)  # = mean(p) - mean(y)


def test_slope_confidence_interval_coverage():
    """The Wald CIs must be honest: about 95% coverage of the true slope (1) and intercept (0) over 200 replicates."""
    hit_s = hit_i = 0
    for seed in range(200):
        s = make_calibrated(2000, 0.3, 0.8, seed=1000 + seed)
        cs = C.calibration_intercept_and_slope(s.y, s.p_pred)
        hit_s += cs.slope.details["ci_low"] <= 1 <= cs.slope.details["ci_high"]
        hit_i += cs.intercept.details["ci_low"] <= 0 <= cs.intercept.details["ci_high"]
    # Binomial(200, 0.95): 4-SD band is about [0.888, 1.0]
    assert 0.89 <= hit_s / 200 <= 1.0 and 0.89 <= hit_i / 200 <= 1.0


# ----------------------------------------------------------------------------------------------- 2-3 recovery
@pytest.mark.parametrize("delta", [-1.0, -0.5, -0.2, 0.2, 0.5, 1.0])
def test_recovers_injected_intercept_shift(calib, delta):
    """SIGN CONVENTION: inject_intercept_shift adds +delta to logit(p) (delta > 0 = over-prediction). The calibration
    intercept is defined so that a > 0 means UNDER-prediction, so the recovered intercept must equal -delta."""
    q, prm = inject_intercept_shift(calib.p_pred, delta)
    cs = C.calibration_intercept_and_slope(calib.y, q)
    assert abs(cs.intercept.value - prm["expected_calibration_intercept"]) < 4 * cs.intercept.details["se"]
    assert abs(cs.slope.value - 1) < 4 * cs.slope.details["se"]  # an intercept shift must not look like a slope error
    oe = C.observed_expected_ratio(calib.y, q).value
    assert (oe < 1) if delta > 0 else (oe > 1)  # over-prediction gives O/E < 1
    assert np.sign(C.signed_calibration_error(calib.y, q).value) == np.sign(delta)  # positive = over-prediction


@pytest.mark.parametrize("slope", [0.5, 0.7, 0.85, 1.25, 1.5, 2.0])
def test_recovers_injected_slope(calib, slope):
    """slope < 1 = overconfident (too extreme); slope > 1 = underconfident."""
    q, prm = inject_slope_distortion(calib.p_pred, slope)
    cs = C.calibration_intercept_and_slope(calib.y, q)
    assert abs(cs.slope.value - prm["expected_calibration_slope"]) < 4 * cs.slope.details["se"]


# ----------------------------------------------------------------------------------------------- 4 monotone in strength
SWEEPS = {
    "intercept+": lambda p, s: inject_intercept_shift(p, s)[0],
    "intercept-": lambda p, s: inject_intercept_shift(p, -s)[0],
    "slope_over": lambda p, s: inject_slope_distortion(p, 1 / (1 + s))[0],
    "slope_under": lambda p, s: inject_slope_distortion(p, 1 + s)[0],
    **{k: (lambda kk: lambda p, s: inject_monotone_distortion(p, kk, s)[0])(k) for k in MONOTONE_KINDS},
}


@pytest.mark.parametrize("family", list(SWEEPS))
def test_metrics_increase_monotonically_with_distortion_strength(calib, family):
    strengths = [0.0, 0.25, 0.5, 0.75, 1.0]
    vals = {k: [] for k in ("ece", "mce", "ace", "ici")}
    for s in strengths:
        q = SWEEPS[family](calib.p_pred, s)
        m = cal_metrics(calib.y, q)
        for k in vals:
            vals[k].append(m[k])
    for k, v in vals.items():
        assert np.all(np.diff(v) > 0), f"{family}: {k} not strictly increasing: {np.round(v, 4)}"


# ----------------------------------------------------------------------------------------------- 5 CENTRAL TEST
@pytest.mark.parametrize("kind", MONOTONE_KINDS)
@pytest.mark.parametrize("strength", [0.25, 0.5, 1.0])
def test_monotone_distortion_invisible_to_auroc_but_not_to_calibration(calib, kind, strength):
    """THE MATHEMATICAL BASIS OF CLAIM 1. AUROC = P(score_case > score_noncase) depends only on the ORDER of the
    scores, so it is exactly invariant under any strictly increasing transformation. Calibration depends on the
    score VALUES. A shift that acts monotonically on the scores (as lighting or a camera white balance acting on a
    colour-based score plausibly does) therefore leaves discrimination untouched while degrading calibration as much as
    the transformation allows. Discrimination is structurally blind to monotone miscalibration, so a robustness claim
    resting on AUROC cannot detect this failure."""
    y, p = calib.y, calib.p_pred
    q, _ = inject_monotone_distortion(p, kind, strength)
    base, dist = cal_metrics(y, p), cal_metrics(y, q)
    b = null_bounds(p)
    # (i) discrimination unchanged to floating-point tolerance
    assert dist["auroc"] == pytest.approx(base["auroc"], abs=1e-12)
    # (ii) calibration degrades substantially. The null bound b[...] is already a 4-SD upper limit on the noise floor of a
    # perfectly calibrated model; "substantial" = more than twice that bound, and an increase of more than one bound.
    # The calibration slope must also move by more than 10 of its SEs and more than 0.1.
    assert dist["ece"] > 2 * b["ece"] and dist["ece"] > base["ece"] + b["ece"]
    assert dist["ici"] > 2 * b["ici"] and dist["ici"] > base["ici"] + b["ici"]
    assert abs(dist["slope"] - 1) > max(0.1, 10 * dist["slope_se"])
    assert abs(dist["slope"] - 1) > abs(base["slope"] - 1) + 0.1


# ----------------------------------------------------------------------------------------------- 6 base rate
PREVALENCES = [0.01, 0.05, 0.10, 0.30, 0.50]


@pytest.fixture(scope="module")
def prevalence_sweep():
    return {pi: make_calibrated(100_000, pi, 0.8, seed=7) for pi in PREVALENCES}


def test_base_rate_perfect_calibration(prevalence_sweep):
    """Under perfect calibration: intercept, slope, O/E, ECE, ACE, MCE and ICI stay at their ideal value within the
    noise tolerance at EVERY prevalence (no drift in the null). Brier score and AUPRC drift strongly with prevalence
    even though calibration is perfect and AUROC is fixed, so they are base-rate sensitive and not comparable across
    domains."""
    brier, auprc = [], []
    for pi, s in prevalence_sweep.items():
        y, p = s.y, s.p_pred
        m, b = cal_metrics(y, p), null_bounds(p)
        assert abs(m["slope"] - 1) < 4 * m["slope_se"], pi
        assert abs(m["citl"]) < 4 * m["citl_se"], pi
        assert m["ece"] < b["ece"] and m["ace"] < b["ece"] and m["mce"] < b["mce"], pi
        assert m["ici"] < b["ici"], pi
        oe = C.observed_expected_ratio(y, p)
        assert abs(np.log(oe.value)) < 4 / np.sqrt(oe.details["observed"]), pi
        brier.append(C.brier_score(y, p).value)
        auprc.append(C.discrimination_metrics(y, p)["auprc"].value)
    assert np.all(np.diff(brier) > 0) and brier[-1] > 10 * brier[0]  # Brier grows about like pi(1 - pi)
    assert np.all(np.diff(auprc) > 0) and auprc[-1] > 5 * auprc[0]  # AUPRC tracks the base rate


def test_base_rate_fixed_miscalibration(prevalence_sweep):
    """The SAME logit-scale miscalibration (slope 0.7) at different prevalences: logit-scale metrics (slope) recover
    0.7 at every prevalence, while probability-scale metrics (ECE, ICI) shrink as prevalence falls. ECE and ICI are
    therefore base-rate sensitive IN SCALE: a lower ECE in a low-prevalence domain does not mean better calibration.
    The JOINT recalibration intercept stays at 0 at every prevalence, whereas the slope-fixed intercept (CITL) does
    not, because it absorbs the slope error."""
    eces, icis, citl = [], [], []
    for pi, s in prevalence_sweep.items():
        q, _ = inject_slope_distortion(s.p_pred, 0.7)
        m = cal_metrics(s.y, q)
        assert abs(m["slope"] - 0.7) < 4 * m["slope_se"], pi
        cs = C.calibration_intercept_and_slope(s.y, q).slope.details  # joint model: intercept stays 0 at every prevalence
        assert abs(cs["slope_model_intercept"]) < 4 * cs["slope_model_intercept_se"], pi
        citl.append(m["citl"])
        eces.append(m["ece"])
        icis.append(m["ici"])
    assert eces[-1] > 3 * eces[0] and icis[-1] > 3 * icis[0]
    # the slope-FIXED intercept absorbs the slope error by an amount that depends on prevalence (location of the logits)
    assert abs(citl[0] - citl[-1]) > 0.3


# ----------------------------------------------------------------------------------------------- 7 binning
def _ece_range(y, p, binning):
    v = [C.expected_calibration_error(y, p, k, binning).value for k in (5, 10, 15, 20)]
    return max(v) - min(v), v


def test_binning_sensitivity_low_prevalence_miscalibrated():
    """In the regime the equal-width warning is about (low prevalence, skewed predictions, real miscalibration),
    equal-mass ECE varies less across bin counts 5/10/15/20 than equal-width ECE, on every one of 10 seeds."""
    for seed in range(10):
        s = make_calibrated(20_000, 0.05, 0.8, seed=seed)
        q, _ = inject_slope_distortion(s.p_pred, 0.7)
        r_mass, _ = _ece_range(s.y, q, "equal_mass")
        r_width, _ = _ece_range(s.y, q, "equal_width")
        assert r_mass < r_width, seed


def test_binning_noise_floor_tradeoff_under_perfect_calibration():
    """The counter-case, measured in Phase 4 and contrary to the usual blanket advice. Under PERFECT calibration at
    low prevalence, equal-mass ECE has a HIGHER noise floor than equal-width ECE (equal-width packs most predictions
    into a few large bins; equal-mass gives every bin only n/B points), and both floors rise with the bin count.
    Neither binning is uniformly better, so ECE values are only comparable at matched n, B and binning."""
    mass, width, mass5 = [], [], []
    for seed in range(10):
        s = make_calibrated(2000, 0.05, 0.8, seed=seed)
        mass.append(C.expected_calibration_error(s.y, s.p_pred, 20, "equal_mass").value)
        width.append(C.expected_calibration_error(s.y, s.p_pred, 20, "equal_width").value)
        mass5.append(C.expected_calibration_error(s.y, s.p_pred, 5, "equal_mass").value)
    assert np.mean(mass) > np.mean(width)
    assert np.mean(mass) > np.mean(mass5)  # the floor rises with the bin count


# ----------------------------------------------------------------------------------------------- 8 recalibration
def test_recalibration_restores_calibration_and_preserves_auroc(calib):
    y = calib.y
    cases = [
        (PlattScaling(), inject_slope_distortion(inject_intercept_shift(calib.p_pred, 0.6)[0], 0.6)[0], 0.0),
        (TemperatureScaling(), inject_slope_distortion(calib.p_pred, 0.6)[0], 0.0),
        (IsotonicCalibration(), inject_monotone_distortion(calib.p_pred, "beta_cdf", 1.0)[0], 0.005),
    ]
    for rc, q, auc_tol in cases:
        before = cal_metrics(y, q)
        r = rc.fit(y, q).apply(q)
        after_ece = C.expected_calibration_error(y, r).value
        after_ici = C.integrated_calibration_index(y, r, clip_eps=1e-6).value
        assert after_ece < 0.25 * before["ece"], type(rc).__name__
        assert after_ici < 0.25 * before["ici"], type(rc).__name__
        auc_after = C.discrimination_metrics(y, r)["auroc"].value
        if auc_tol == 0:  # strictly increasing maps: exact
            assert auc_after == pytest.approx(before["auroc"], abs=1e-12)
        else:  # isotonic creates ties on its flat steps
            assert abs(auc_after - before["auroc"]) < auc_tol
    assert cases[0][0].params["b"] > 0 and cases[1][0].params["temperature"] > 0


def test_temperature_scaling_cannot_fix_calibration_in_the_large(calib):
    """A documented limitation: one scalar in logit space can rescale but not shift, so a pure intercept error survives."""
    q, _ = inject_intercept_shift(calib.p_pred, 0.8)
    r = TemperatureScaling().fit(calib.y, q).apply(q)
    assert abs(C.calibration_intercept_and_slope(calib.y, r).intercept.value) > 0.4
    r2 = PlattScaling().fit(calib.y, q).apply(q)
    assert abs(C.calibration_intercept_and_slope(calib.y, r2).intercept.value) < 0.02


# ----------------------------------------------------------------------------------------------- 9 edge cases
ALL = [C.brier_score, C.brier_skill_score, C.expected_calibration_error, C.maximum_calibration_error,
       C.adaptive_calibration_error, C.signed_calibration_error, C.integrated_calibration_index,
       C.observed_expected_ratio]


@pytest.mark.parametrize("fn", ALL + [C.calibration_intercept_and_slope, C.discrimination_metrics, C.reliability_curve])
def test_mismatched_and_invalid_inputs_raise(fn):
    with pytest.raises(ValueError, match="length mismatch"):
        fn(np.array([0, 1, 0]), np.array([0.2, 0.3]))
    with pytest.raises(ValueError):
        fn(np.array([0, 1, 2] * 5), np.full(15, 0.5))  # non-binary labels
    with pytest.raises(ValueError):
        fn(np.array([0, 1] * 10), np.array([0.5] * 19 + [1.2]))  # probability > 1
    with pytest.raises(ValueError):
        fn(np.array([0, 1] * 10), np.array([0.5] * 19 + [np.nan]))


def _flatten(r):
    if isinstance(r, dict):
        return list(r.values())
    if isinstance(r, tuple):
        return list(r)
    return [r]


@pytest.mark.parametrize("fn", ALL + [C.calibration_intercept_and_slope, C.discrimination_metrics])
def test_small_n_is_suppressed(fn):
    for r in _flatten(fn(np.array([0, 1] * 4 + [1]), np.full(9, 0.4))):
        assert np.isnan(r.value) and r.reason.startswith("suppressed") and r.n == 9


def test_single_class():
    y, p = np.zeros(200, dtype=int), np.linspace(0.01, 0.6, 200)
    for fn in (C.brier_skill_score, C.integrated_calibration_index):
        r = fn(y, p)
        assert np.isnan(r.value) and "only class 0" in r.reason
    for r in _flatten(C.calibration_intercept_and_slope(y, p)) + _flatten(C.discrimination_metrics(y, p)):
        assert np.isnan(r.value) and r.reason
    for fn in (C.brier_score, C.expected_calibration_error, C.signed_calibration_error, C.observed_expected_ratio):
        r = fn(y, p)  # still defined with one class, but flagged
        assert np.isfinite(r.value) and "only class 0" in r.note
    assert C.observed_expected_ratio(y, p).value == 0.0


def test_exact_zero_and_one_probabilities():
    s = make_calibrated(2000, 0.3, 0.8, seed=1)
    y, p = s.y, s.p_pred.copy()
    p[:5], p[5:10] = 0.0, 1.0
    for r in _flatten(C.calibration_intercept_and_slope(y, p)) + [C.integrated_calibration_index(y, p)]:
        assert np.isnan(r.value) and "exactly 0 or 1" in r.reason
    r = C.calibration_intercept_and_slope(y, p, clip_eps=1e-6).slope
    assert np.isfinite(r.value) and "10 predictions clipped" in r.note
    assert np.isfinite(C.expected_calibration_error(y, p).value)  # binned metrics are fine with 0/1
    with pytest.raises(ValueError, match="exactly 0 or 1"):
        PlattScaling().fit(y, p)
    assert np.isfinite(PlattScaling(clip_eps=1e-6).fit(y, p).apply(p)).all()


def test_reliability_curve_flags_thin_bins():
    s = make_calibrated(3000, 0.05, 0.8, seed=2)
    rc = C.reliability_curve(s.y, s.p_pred, n_bins=20, binning="equal_width")
    b = rc["binned"]
    assert b["n"].sum() == 3000 and b["suppressed"].any()
    assert b.loc[b["suppressed"], "obs_rate"].isna().all() and b.loc[~b["suppressed"], "obs_rate"].notna().all()
    assert rc["smoothed"] is not None and rc["smoothed"]["smoothed_obs"].between(0, 1).all()


# ----------------------------------------------------------------------------------------------- bootstrap
def test_bootstrap_ci_and_paired_difference(calib):
    y, p = calib.y[:5000], calib.p_pred[:5000]
    q, _ = inject_monotone_distortion(p, "logit_stretch", 1.0)
    auc = lambda yy, pp, qq: C.discrimination_metrics(yy, pp)["auroc"]
    auc_q = lambda yy, pp, qq: C.discrimination_metrics(yy, qq)["auroc"]
    ece_p = lambda yy, pp, qq: C.expected_calibration_error(yy, pp)
    ece_q = lambda yy, pp, qq: C.expected_calibration_error(yy, qq)
    r = bootstrap_ci(lambda yy, pp: C.discrimination_metrics(yy, pp)["auroc"], y, p, n_resamples=300, seed=1)
    assert r.lower < r.point < r.upper and r.n_failed == 0 and r.n == 5000
    # paired difference: identical-order scores, so the AUROC difference is exactly 0 on every resample
    d_auc = paired_bootstrap_difference(auc_q, auc, y, p, q, n_resamples=300, seed=1)
    assert d_auc.point == 0 and d_auc.lower == 0 and d_auc.upper == 0
    # ...while the ECE difference is clearly positive
    d_ece = paired_bootstrap_difference(ece_q, ece_p, y, p, q, n_resamples=300, seed=1)
    assert d_ece.lower > 0
    # deterministic given the seed
    assert paired_bootstrap_difference(ece_q, ece_p, y, p, q, n_resamples=50, seed=3) == \
        paired_bootstrap_difference(ece_q, ece_p, y, p, q, n_resamples=50, seed=3)


def test_stratified_bootstrap_keeps_stratum_sizes():
    y = np.array([0, 1] * 50)
    dom = np.array([0] * 30 + [1] * 70)
    seen = []
    bootstrap_ci(lambda yy, dd: seen.append((dd == 0).sum()) or 0.0, y, dom, n_resamples=20, seed=0, strata=dom)
    assert set(seen) == {30}
