"""Known-answer tests for pallorshift.evaluation.claim1_v2 (Claim 1 v2 registration; synthetic data only)."""
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import special

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pallorshift.evaluation import claim1_v2 as V


def calibrated(n, prev, seed, d=1.7):
    """Binormal scores, logit = log-likelihood ratio + prior logit: perfectly calibrated at prevalence prev."""
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < prev).astype(int)
    x = rng.normal(0, 1, n) + d * y
    return y, d * x - d * d / 2 + special.logit(prev)


def test_planted_calibration_only_shift_is_R1():
    y, s = calibrated(4000, 0.3, 1)
    t = s + 1.5  # same ranking, intercept shift
    d = V.delta_auroc_paired(y, s, t, n_boot=300)
    cls = V.classify_auroc(d["ci90_low"], d["ci90_high"])
    cal = V.calibration_logit(y, t)
    assert cls == "EQUIVALENT" and cal["calibration_fails"]
    assert V.regime(cls, cal["calibration_fails"]) == "R1"


def test_planted_ranking_degradation_is_R2():
    y, s = calibrated(4000, 0.3, 2)
    t = s + np.random.default_rng(3).normal(0, 4, len(s))
    d = V.delta_auroc_paired(y, s, t, n_boot=300)
    cls = V.classify_auroc(d["ci90_low"], d["ci90_high"])
    cal = V.calibration_logit(y, t)
    assert cls == "DEGRADED" and cal["calibration_fails"]
    assert V.regime(cls, cal["calibration_fails"]) == "R2"


def test_no_shift_is_R3():
    y, s = calibrated(3000, 0.3, 4)
    yt, st = calibrated(3000, 0.3, 5)
    d = V.delta_auroc_independent(y, s, yt, st, n_boot=300)
    cal = V.calibration_logit(yt, st)
    assert V.classify_auroc(d["ci90_low"], d["ci90_high"]) == "EQUIVALENT"
    assert not cal["calibration_fails"] and V.regime("EQUIVALENT", False) == "R3"


def test_wide_ci_is_R4():
    y, s = calibrated(40, 0.4, 6)
    yt, st = calibrated(40, 0.4, 7)
    d = V.delta_auroc_independent(y, s, yt, st + 3, n_boot=300)
    cls = V.classify_auroc(d["ci90_low"], d["ci90_high"])
    cal = V.calibration_logit(yt, st + 3)
    assert cls.startswith("INDETERMINATE") and cal["calibration_fails"]
    assert V.regime(cls, True) == "R4"


def test_classify_margins():
    assert V.classify_auroc(-0.04, 0.04) == "EQUIVALENT"
    assert V.classify_auroc(-0.2, -0.06) == "DEGRADED"
    assert V.classify_auroc(-0.06, 0.01) == "INDETERMINATE"
    assert V.classify_auroc(0.06, 0.1) == "INDETERMINATE (improved)"


def test_em_recovers_planted_prevalence():
    # posteriors calibrated to a source prior 0.4, applied to a target drawn at prior 0.15 (pure label shift)
    rng = np.random.default_rng(8)
    y = (rng.random(20000) < 0.15).astype(int)
    x = rng.normal(0, 1, len(y)) + 1.7 * y
    s = 1.7 * x - 1.7 ** 2 / 2 + special.logit(0.4)
    r = V.em_prior(s, 0.4)
    assert r["converged"] and abs(r["pi_hat"] - y.mean()) < 0.01
    assert abs(special.expit(r["s_corrected"]).mean() - y.mean()) < 0.01


def test_em_uses_no_label():
    import inspect
    assert list(inspect.signature(V.em_prior).parameters) == ["s", "pi_s", "tol", "max_iter"]


def test_alignment_fit_and_evaluation_disjoint(monkeypatch):
    """Record every array the fitting steps receive. Per direction: the model, threshold and reference come wholly
    from the source half (values and labels); the evaluation half enters only through its unlabelled target-device
    values, and only in the mapping."""
    rng = np.random.default_rng(10)
    n = 94
    y = (rng.random(n) < 0.4).astype(int)
    lx5 = rng.normal(30 - 6 * y, 4) + np.arange(n) * 1e-4  # distinct values identify participants
    iph = 1.6 * lx5 + rng.normal(0, 2, n) + np.arange(n) * 1e-4
    id_l = {round(v, 8): i for i, v in enumerate(lx5)}
    id_i = {round(v, 8): i for i, v in enumerate(iph)}
    calls = []
    real_ab, real_you = V.logistic_ab, V.youden_threshold
    monkeypatch.setattr(V, "logistic_ab", lambda yy, xx, **k: calls.append(("model", xx, yy)) or real_ab(yy, xx, **k))
    monkeypatch.setattr(V, "youden_threshold", lambda xx, yy, positive_below: calls.append(("thr", xx, yy)) or real_you(xx, yy, positive_below))
    for m in ("mean_ratio", "quantile"):
        calls.clear()
        real_map = V.MAPPINGS[m]
        monkeypatch.setitem(V.MAPPINGS, m, lambda x, ref, f=real_map: calls.append(("map", x, ref)) or f(x, ref))
        a = V.cross_fitted_alignment(lx5, iph, y, 42, m)
        assert [c[0] for c in calls] == ["model", "thr", "map"] * 2
        for d in range(2):
            (_, mx, my), (_, tx, ty), (_, x_ev, ref) = calls[3 * d: 3 * d + 3]
            src = {id_l[round(v, 8)] for v in mx}
            assert src == {id_l[round(v, 8)] for v in tx} == {id_l[round(v, 8)] for v in ref}
            assert np.array_equal(my, y[sorted(src)]) and np.array_equal(ty, y[sorted(src)])
            ev = {id_i[round(v, 8)] for v in x_ev}  # unlabelled target-device values of the evaluation half
            assert not src & ev and len(src) + len(ev) == n
            assert set(np.flatnonzero(a["half"] == a["half"][sorted(ev)[0]])) == ev
        assert np.isfinite(a["s_aligned"]).all()


def test_alignment_recovers_planted_scale():
    rng = np.random.default_rng(11)
    y = (rng.random(2000) < 0.4).astype(int)
    lx5 = rng.normal(30 - 6 * y, 4)
    iph = 1.6 * lx5
    for m in ("mean_ratio", "quantile"):
        a = V.cross_fitted_alignment(lx5, iph, y, 42, m)
        raw, al = V.calibration_logit(y, a["s_raw"]), V.calibration_logit(y, a["s_aligned"])
        assert raw["calibration_fails"] and al["ici"] < 0.03 < raw["ici"]


def test_oracle_with_negative_slope_rejected():
    y, s = calibrated(1000, 0.3, 12)
    assert V.oracle_recalibration(y, -s)["used"] is False and V.oracle_recalibration(y, -s)["s_recal"] is None
    r = V.oracle_recalibration(y, 0.5 * s + 1)
    assert r["used"] and r["slope"] > 0 and np.isfinite(r["s_recal"]).all()


def test_competence_gate():
    rng = np.random.default_rng(13)
    y = (rng.random(300) < 0.4).astype(int)
    assert not V.competence_gate(y, rng.normal(0, 1, 300), n_boot=300)["passed"]
    y2, s2 = calibrated(300, 0.4, 14)
    assert V.competence_gate(y2, s2, n_boot=300)["passed"]


def test_oof_youden_out_of_sample():
    rng = np.random.default_rng(15)
    y = (rng.random(94) < 0.4).astype(int)
    x = rng.normal(30 - 6 * y, 4)
    t = V.oof_youden(x, y)
    from sklearn.model_selection import StratifiedKFold
    for tr, te in StratifiedKFold(10, shuffle=True, random_state=42).split(x, y):  # each fold's threshold: other folds
        assert np.all(t[te] == V.youden_threshold(x[tr], y[tr], True))


def test_threshold_metrics_suppression_and_wilson():
    y = np.array([1] * 5 + [0] * 50)
    pos = np.array([1] * 4 + [0] + [1] * 5 + [0] * 45)
    m = V.threshold_metrics(y, pos)
    assert np.isnan(m["sens"]) and np.isnan(m["sens_n"]) and m["spec"] == pytest.approx(0.9) and m["spec_ci_low"] < 0.9 < m["spec_ci_high"]


def test_verdict_rule():
    r = lambda a, reg, cost=True, g=True: {"analysis": a, "gate_passed": g, "regime": reg, "cost_deterioration": cost}  # noqa: E731
    assert V.verdict([r("A-primary", "R1"), r("B", "R4")], False)[0] == "SUPPORTED ON REAL SHIFT"
    assert V.verdict([r("A-primary", "R1", False), r("B", "R3")], False)[0] == "PARTIALLY SUPPORTED"
    assert V.verdict([r("A-primary", "R2"), r("B", "R3")], False)[0] == "PARTIALLY SUPPORTED"
    assert V.verdict([r("A-primary", "R4"), r("B", "R4")], True)[0] == "PARTIALLY SUPPORTED"
    assert V.verdict([r("A-primary", "R3"), r("A-secondary", "R3"), r("B", "R3")], False)[0] == "NOT SUPPORTED"
    assert V.verdict([r("A-primary", "R4"), r("B", "R4")], False)[0].startswith("NOT DETERMINED")
    assert V.verdict([r("A-primary", "R1", g=False), r("B", "R3")], False)[0] == "NOT SUPPORTED"


def test_home_oof_nested_runs():
    rng = np.random.default_rng(16)
    y = (rng.random(120) < 0.4).astype(int)
    X = rng.normal(0, 1, (120, 5)) + y[:, None] * np.array([1, 0, 0, 0, 0])
    s = V.home_oof(lambda: V.tuned_model(), X, y)
    assert np.isfinite(s).all() and V.auroc(y, s) > 0.65
