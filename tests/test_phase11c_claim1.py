"""Phase 11c: known-answer tests for the new Claim 1 helpers (threshold metrics, logit-scale ICI, evaluate) and the
save_figure directory option."""
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import special

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import phase11c_claim1 as M  # noqa: E402
from pallorshift import config  # noqa: E402
from pallorshift.evaluation import calibration as C  # noqa: E402
from pallorshift.utils import figures  # noqa: E402


def test_threshold_metrics_known_answer():
    # 12 positives, 18 negatives; treat p >= 0.5: tp 10, fn 2, fp 3, tn 15
    y = np.r_[np.ones(12), np.zeros(18)].astype(int)
    p = np.r_[np.full(10, 0.9), np.full(2, 0.1), np.full(3, 0.6), np.full(15, 0.2)]
    r = M.threshold_metrics(y, p, 0.5)
    assert r["sens"] == pytest.approx(10 / 12) and r["spec"] == pytest.approx(15 / 18)
    assert r["ppv"] == pytest.approx(10 / 13) and r["npv"] == pytest.approx(15 / 17)
    assert r["nb"] == pytest.approx((10 - 3 * 1.0) / 30)
    # denominators below MIN_CELL are suppressed for point estimates, not for bootstrap draws
    r2 = M.threshold_metrics(y, p, 0.85)  # 10 treated (all tp), 20 untreated
    assert r2["ppv"] == pytest.approx(1.0)
    assert np.isnan(M.threshold_metrics(y[:15], p[:15], 0.5)["spec"])  # 3 negatives < 10
    assert M.threshold_metrics(y[:15], p[:15], 0.5, min_cell=1)["spec"] == pytest.approx(0.0)


def test_net_benefit_matches_shift_module():
    from pallorshift.evaluation.shift import net_benefit
    rng = np.random.default_rng(0)
    y, p = rng.integers(0, 2, 200), rng.uniform(size=200)
    for t in (0.1, 0.2, 0.3):
        assert M.threshold_metrics(y, p, t)["nb"] == pytest.approx(net_benefit(y, p, t))


def test_ici_logit_equals_probability_ici_and_survives_saturation():
    rng = np.random.default_rng(1)
    s = rng.normal(0, 2, 2000)
    y = rng.binomial(1, special.expit(0.5 + 0.7 * s))
    ref = C.integrated_calibration_index(y, special.expit(s))
    ici, e50, e90 = M.ici_logit(y, s)
    assert ici == pytest.approx(ref.value, abs=1e-8)
    assert e50 == pytest.approx(ref.details["E50"], abs=1e-8) and e90 == pytest.approx(ref.details["E90"], abs=1e-8)
    # a perfectly calibrated large sample has a small ICI; logits beyond float saturation stay finite
    y2 = rng.binomial(1, special.expit(s))
    assert M.ici_logit(y2, s)[0] < 0.03
    s3 = np.r_[s, -60.0, 60.0]
    assert np.isfinite(M.ici_logit(np.r_[y2, 0, 1], s3)[0])


def test_evaluate_prior_correction_recovers_known_shift():
    # source calibrated at prevalence 0.6; target = same score model at lower prevalence (pure prior shift)
    rng = np.random.default_rng(2)
    n = 4000
    ys = rng.binomial(1, 0.6, n)
    ss = rng.normal(np.where(ys, 1.0, -1.0), 1.0)
    true_logit = lambda s, prev: 2 * s + special.logit(prev)  # noqa: E731 - likelihood ratio exp(2s)
    ps = special.expit(true_logit(ss, 0.6))
    yt = rng.binomial(1, 0.2, n)
    st = rng.normal(np.where(yt, 1.0, -1.0), 1.0)
    pt = special.expit(true_logit(st, 0.6))  # source calibration applied to the target
    out = M.evaluate(ys, ps, yt, pt, special.expit(true_logit(st, 0.2)), t_you=0.5)
    assert out["contrast|delta_prior"] == pytest.approx(special.logit(yt.mean()) - special.logit(ys.mean()))
    assert abs(out["C|citl"]) < 0.1 and abs(out["B|citl"] + 1.79) < 0.15  # logit(.2)-logit(.6) = -1.79
    assert out["B|auroc"] == pytest.approx(out["C|auroc"])  # a monotone correction leaves ranking unchanged
    assert out["contrast|ici_reduction_B_to_C"] > 0.1


def test_save_figure_directory_guard(tmp_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure()
    with pytest.raises(ValueError):
        figures.save_figure(fig, "x", contains_imagery=False, directory=tmp_path)  # outside results/
    with pytest.raises(ValueError):
        figures.save_figure(fig, "x", contains_imagery=False, directory=config.FIGURES_PRIVATE / "sub")
    with pytest.raises(ValueError):
        figures.save_figure(fig, "x", contains_imagery=True, directory=config.RESULTS / "claim_1" / "figures")
    plt.close(fig)
