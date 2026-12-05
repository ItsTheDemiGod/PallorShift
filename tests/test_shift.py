"""Phase 5: the shift-evaluation framework must recover KNOWN injected shift. All data is synthetic (no dataset is read).

Scenario design (make_stratified_cohort): two undistorted source strata (2000 rows each, prevalence 0.3) and one target
stratum "T" (4000 rows; 25% used to fit target-side calibrators/models, 75% to evaluate). Shift is injected into T only:
    prior      prevalence 0.1                     -> expected intercept shift logit(0.1) - logit(0.3) = -1.350
    covariate  fragile features scaled by 1.6     -> expected calibration slope ~ 1 / 1.6 = 0.625
    both       the two together
    nonlinear  curvature 1.2, scale 0.4           -> linear part ~ 1, curvature left over (not logit-linear)
Flags are tested at alpha = 0.05 with the seeds fixed; all tolerances are CIs produced by the procedures themselves.
"""
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
import pytest
from scipy import special

from pallorshift.evaluation import shift as S
from pallorshift.evaluation.bootstrap import paired_bootstrap_difference
from pallorshift.evaluation.calibration import integrated_calibration_index
from pallorshift.evaluation.synthetic import StratumSpec, make_confounded_cohort, make_stratified_cohort

warnings.filterwarnings("ignore", category=RuntimeWarning)

SCENARIOS = {"null": {}, "prior": dict(prevalence=0.1), "covariate": dict(scale=1.6),
             "both": dict(prevalence=0.1, scale=1.6), "nonlinear": dict(curvature=1.2, scale=0.4)}
DELTA = float(special.logit(0.1) - special.logit(0.3))


def scenario_cohort(kw, seed=11):
    return make_stratified_cohort([StratumSpec(2000), StratumSpec(2000), StratumSpec(4000, **kw, name="T")], seed=seed)


@pytest.fixture(scope="module")
def attributions():
    out = {}
    for name, kw in SCENARIOS.items():
        df, prm = scenario_cohort(kw)
        tr = S.calibration_transfer(df, prm["blocks"]["fragile"], "T", n_boot=200, target_fit_frac=0.25)
        out[name] = (tr, S.attribute_shift(tr.y_eval, tr.p["A"], tr.source_y, tr.source_p, n_null=100))
    return out


SHIFTED = [StratumSpec(1500), StratumSpec(1500, shift=0.8, scale=1.5), StratumSpec(1500, shift=-0.8, scale=0.6),
           StratumSpec(1500, curvature=0.6, shift=0.3), StratumSpec(1500, scale=1.3, curvature=-0.5, shift=-0.4)]


@pytest.fixture(scope="module")
def shifted():
    df, prm = make_stratified_cohort(SHIFTED, seed=42)
    evs = {b: S.evaluate_regimes(df, prm["blocks"][b], b) for b in ("fragile", "robust")}
    return df, prm, evs


def _cell(res, regime, stratum, metric):
    r = res[(res.regime == regime) & (res.stratum == stratum) & (res.metric == metric)]
    assert len(r) == 1
    return r.iloc[0]


# ----------------------------------------------------------------------------------------------- 1 null case
def test_null_case(attributions):
    df, prm = make_stratified_cohort([StratumSpec(1500) for _ in range(4)], seed=7)
    for blk in ("fragile", "robust"):
        res = S.evaluate_regimes(df, prm["blocks"][blk], blk).results
        for st in ("S0", "S1", "S2", "S3"):
            a_loso, a_within = _cell(res, "loso", st, "auroc").value, _cell(res, "within", st, "auroc").value
            assert abs(a_loso - a_within) < 0.01
            b = _cell(res, "loso", st, "calibration_slope")
            a = _cell(res, "loso", st, "calibration_intercept")
            assert b.ci_low <= 1 <= b.ci_high and a.ci_low <= 0 <= a.ci_high
    tr, at = attributions["null"]
    assert tr.calibration_gap.contains(0.0)  # calibration transfer gap ~ 0
    assert tr.discrimination_gap.contains(0.0)
    assert not tr.claim1["claim1_supported"]
    assert not any(at["flags"].values())  # the attribution reports no components


# ----------------------------------------------------------------------------------------------- 2 leakage
@pytest.mark.parametrize("stratum_col", ["stratum", "instrument", "random3"])
def test_no_leakage_in_any_regime(stratum_col):
    df, prm = make_confounded_cohort(400, 4, strength=0.6, seed=5)
    df["random3"] = pd.Series(np.random.default_rng(0).choice(["a", "b", "c"], len(df)), dtype="str")
    ev = S.evaluate_regimes(df, prm["blocks"]["robust"], "robust", stratum_col=stratum_col)
    assert {r for r, *_ in ev.splits} == set(S.REGIMES)
    for regime in S.REGIMES:
        tested = []
        for r, unit, tr, te in ev.splits:
            if r != regime:
                continue
            assert np.intersect1d(tr, te).size == 0
            tested.append(te)
            if regime == "loso":  # the held-out stratum is entirely absent from training
                assert set(df[stratum_col].iloc[tr]).isdisjoint(set(df[stratum_col].iloc[te]))
            if regime == "within":
                assert df[stratum_col].iloc[np.concatenate([tr, te])].nunique() == 1
        allte = np.concatenate(tested)
        assert len(allte) == len(np.unique(allte)) == len(df)  # every row predicted exactly once per regime
    df2, prm2 = scenario_cohort({})
    tr = S.calibration_transfer(df2, prm2["blocks"]["robust"], "T", n_boot=20)  # asserts disjoint source/fit/eval
    assert tr.params["n_target_fit"] + tr.params["n_target_eval"] == 4000 and tr.params["n_source"] == 4000


# ----------------------------------------------------------------------------------------------- 3 Claim 3 dry run
def test_fragile_block_degrades_more_than_robust_under_loso(shifted):
    """THE Claim 3 dry run. The fragile block's relationship to the outcome is distorted per stratum (monotonically);
    the robust block's is not. Under LOSO the fragile block must lose calibration in every held-out stratum while
    keeping its AUROC (the Claim 1 signature); the robust block must not; and the pooled split must hide it."""
    df, prm, evs = shifted
    tl = pd.concat([S.transfer_loss(e.results) for e in evs.values()]).set_index(["block", "stratum"])
    strata = ["S0", "S1", "S2", "S3", "S4"]
    for st in strata:
        f, r = tl.loc[("fragile", st)], tl.loc[("robust", st)]
        assert f.ici_excess > r.ici_excess + 0.03  # calibration lost to transfer: fragile far worse
        assert abs(f.auroc_loss) < 0.01  # ... while its discrimination does not move
        cd = S.paired_calibration_difference_test(df.y_gold[df.stratum == st],
                                                  evs["fragile"].predictions.p_loso[df.stratum == st],
                                                  evs["robust"].predictions.p_loso[df.stratum == st])
        assert cd["p_value"] < 0.001
    f_dev = tl.loc["fragile"].loc[strata, "cal_dev_loso"].mean()
    r_dev = tl.loc["robust"].loc[strata, "cal_dev_loso"].mean()
    assert f_dev > 1.0 and r_dev < 0.2
    # the pooled random split, reported on ALL rows as the literature does, shows the fragile block as calibrated
    pooled = evs["fragile"].results
    b = _cell(pooled, "pooled", S.ALL, "calibration_slope")
    a = _cell(pooled, "pooled", S.ALL, "calibration_intercept")
    assert b.ci_low <= 1 <= b.ci_high and a.ci_low <= 0 <= a.ci_high


# ----------------------------------------------------------------------------------------------- 4 pooled optimism
def test_pooled_split_overstates_performance(shifted):
    df, prm, evs = shifted
    pr = evs["fragile"].predictions
    y, pp, pl = pr.label.to_numpy(), pr.p_pooled.to_numpy(), pr.p_loso.to_numpy()
    from pallorshift.evaluation.calibration import discrimination_metrics

    d_auc = paired_bootstrap_difference(lambda yy, a, b: discrimination_metrics(yy, a)["auroc"],
                                        lambda yy, a, b: discrimination_metrics(yy, b)["auroc"], y, pp, pl,
                                        n_resamples=300, strata=y)
    d_ici = paired_bootstrap_difference(lambda yy, a, b: integrated_calibration_index(yy, b),
                                        lambda yy, a, b: integrated_calibration_index(yy, a), y, pp, pl,
                                        n_resamples=300, strata=y)
    assert d_auc.lower > 0  # pooled AUROC > LOSO AUROC on the same rows
    assert d_ici.lower > 0  # LOSO ICI > pooled ICI on the same rows
    res = evs["fragile"].results
    assert abs(_cell(res, "pooled", S.ALL, "calibration_slope").value - 1) < 0.1
    assert abs(_cell(res, "loso", S.ALL, "calibration_slope").value - 1) > 0.15


# ----------------------------------------------------------------------------------------------- 5 attribution recovery
def _comp(at, quantity):
    c = at["components"]
    return c[c.quantity == quantity].iloc[0]


def test_attribution_prior_shift_only(attributions):
    tr, at = attributions["prior"]
    assert at["flags"] == {"prior": True, "intercept_remainder": False, "covariate": False, "residual": False}
    pred, obs = _comp(at, "predicted_intercept_shift"), _comp(at, "observed_intercept_shift")
    assert pred.value == pytest.approx(DELTA, abs=0.02)  # realised prevalences are exact by construction
    assert obs.ci_low <= DELTA <= obs.ci_high
    slope = _comp(at, "calibration_slope")
    assert slope.ci_low <= 1 <= slope.ci_high


def test_attribution_covariate_shift_only(attributions):
    tr, at = attributions["covariate"]
    assert at["flags"] == {"prior": False, "intercept_remainder": False, "covariate": True, "residual": False}
    assert abs(_comp(at, "predicted_intercept_shift").value) < 0.02
    slope = _comp(at, "calibration_slope")
    assert slope.ci_low <= 1 / 1.6 <= slope.ci_high
    assert tr.claim1["claim1_supported"]  # AUROC gap CI contains 0, (a, b) excludes (0, 1)


def test_attribution_both(attributions):
    tr, at = attributions["both"]
    assert at["flags"] == {"prior": True, "intercept_remainder": False, "covariate": True, "residual": False}
    obs, slope = _comp(at, "observed_intercept_shift"), _comp(at, "calibration_slope")
    assert obs.ci_low <= DELTA <= obs.ci_high
    assert slope.ci_low <= 1 / 1.6 <= slope.ci_high
    w = at["waterfall"]
    assert w["prior_part"] > 0 and w["linear_part"] > 0  # both components visible in one unit (ICI)


def test_attribution_nonlinear_goes_to_residual_not_slope(attributions):
    tr, at = attributions["nonlinear"]
    assert at["flags"]["residual"] and not at["flags"]["covariate"] and not at["flags"]["prior"]
    w = at["waterfall"]
    assert w["ici_after_linear_recalibration"] > 2 * w["residual_null_floor"]
    assert w["ici_after_linear_recalibration"] > 0.5 * w["ici_as_deployed"]  # most of it survives linear recalibration
    assert at["curve"]["smoothed"] is not None  # the curve itself is produced as evidence


# ----------------------------------------------------------------------------------------------- 6 label noise
@pytest.fixture(scope="module")
def noise_cases():
    out = {}
    for name, kw in {"noise_only": dict(label_bias=0.4, label_sd=0.8),
                     "noise_and_covariate": dict(label_bias=0.4, label_sd=0.8, scale=1.6)}.items():
        df, prm = scenario_cohort(kw)
        tr = S.calibration_transfer(df, prm["blocks"]["fragile"], "T", n_boot=20, target_fit_frac=0.25)
        ev = df.loc[tr.eval_index]
        assert np.array_equal(ev.y_gold.to_numpy(), tr.y_eval)
        est = S.estimate_label_noise(ev.latent_z, ev.measured_z)  # from the paired measurements
        kw2 = dict(p=tr.p["A"], y_noisy=ev.y_noisy.to_numpy(), noise_bias=est["bias"], noise_sd=est["sd"], n_sim=300)
        out[name] = {"gold": S.label_noise_attribution(gold_continuous=ev.latent_z.to_numpy(), **kw2),
                     "latent": S.label_noise_attribution(**kw2), "est": est}
    return out


def test_label_noise_alone_is_not_reported_as_covariate_shift(noise_cases):
    c = noise_cases["noise_only"]
    assert c["est"]["bias"] == pytest.approx(0.4, abs=0.05) and c["est"]["sd"] == pytest.approx(0.8, abs=0.05)
    g = c["gold"]
    assert not g["exceeds_label_noise"] and "consistent with label noise" in g["verdict"]
    assert g["table"]["noise_effect_consistent"].all()
    t = g["table"].set_index("metric")
    assert t.loc["auroc", "noise_effect_observed"] < 0 and t.loc["calibration_slope", "noise_effect_observed"] < 0
    assert not c["latent"]["exceeds_label_noise"]


def test_label_noise_and_covariate_shift_are_separated(noise_cases):
    g = noise_cases["noise_and_covariate"]["gold"]
    assert g["exceeds_label_noise"]
    assert g["table"]["noise_effect_consistent"].all()  # the noise part is still the size label noise predicts
    assert g["excess"]["calibration_slope_vs_gold"] < 0.8  # the covariate part, measured against gold labels
    assert noise_cases["noise_and_covariate"]["latent"]["exceeds_label_noise"]


# ----------------------------------------------------------------------------------------------- 7 confounding
def test_confounding_known_positive_and_negative():
    for strength, expected in ((1.0, True), (0.0, False)):
        df, _ = make_confounded_cohort(1000, 4, strength=strength, seed=3)
        df["light"] = np.random.default_rng(0).normal(size=len(df))  # continuous stratum variable, independent
        out, tabs = S.confounding_check(df, ["stratum", "light"], ["instrument"])
        row = out[(out.stratum_col == "stratum") & (out.instrument_col == "instrument")].iloc[0]
        assert bool(row.confounded) == expected
        assert (row.p_value < 1e-6) if expected else (row.p_value > 0.05)
        assert not out[out.stratum_col == "light"].confounded.any()


def test_confounding_suppresses_thin_cells_and_handles_missing():
    df, _ = make_confounded_cohort(200, 3, strength=1.0, seed=4)
    df.loc[df.instrument == "venous_lab", "instrument"] = np.nan  # availability coded as missing
    out, tabs = S.confounding_check(df, ["stratum"], ["instrument"])
    tab = tabs[("stratum", "instrument", "availability_and_type")]
    assert "missing" in tab.columns
    assert tab.isna().any().any()  # the S0 capillary cell (~10 expected, < 10 realised here) is suppressed
    assert bool(out.confounded.iloc[0])


# ----------------------------------------------------------------------------------------------- 8 net benefit
def test_net_benefit_hand_computed():
    y = np.array([1, 1, 1, 0, 0, 0, 0, 0, 0, 0])
    p = np.array([0.9, 0.6, 0.2, 0.7, 0.4, 0.1, 0.1, 0.1, 0.05, 0.05])
    # pt = 0.25: treated = rows 0, 1, 3, 4 -> TP = 2, FP = 2: NB = 2/10 - 2/10 * (0.25/0.75) = 2/15
    assert S.net_benefit(y, p, 0.25) == pytest.approx(2 / 15)
    # pt = 0.5: treated = rows 0, 1, 3 -> TP = 2, FP = 1: NB = 0.2 - 0.1 * 1 = 0.1
    assert S.net_benefit(y, p, 0.5) == pytest.approx(0.1)
    # pt = 0.1: p >= 0.1 treats rows 0-7 -> TP = 3, FP = 5: NB = 0.3 - 0.5 / 9
    assert S.net_benefit(y, p, 0.1) == pytest.approx(0.3 - 0.5 / 9)
    dc = S.decision_curve(y, p, [0.25, 0.5])
    assert dc.nb_treat_all.tolist() == pytest.approx([0.3 - 0.7 / 3, 0.3 - 0.7])  # prevalence 0.3
    assert dc.nb_treat_none.tolist() == [0.0, 0.0]
    bf = S.benefit_forgone(y, p, np.where(y == 1, 0.9, 0.1), 0.25)  # a perfect recalibration recovers TP=3, FP=0
    assert bf["benefit_forgone"] == pytest.approx(0.3 - 2 / 15)
    with pytest.raises(ValueError):
        S.net_benefit(y, p, 1.0)


# ----------------------------------------------------------------------------------------------- 9 suppression
def test_small_stratum_is_suppressed_everywhere():
    df, prm = make_stratified_cohort([StratumSpec(800), StratumSpec(800), StratumSpec(8, name="tiny")], seed=2)
    res = S.evaluate_regimes(df, prm["blocks"]["robust"], "robust").results
    tiny = res[res.stratum == "tiny"]
    assert set(tiny.regime) == set(S.REGIMES) and tiny.value.isna().all()
    assert tiny.reason.str.contains("suppressed").all()
    assert res[res.stratum == "S0"].query("role == 'primary'").value.notna().all()
    with pytest.raises(S.Suppressed):
        S.calibration_transfer(df, prm["blocks"]["robust"], "tiny", n_boot=10)
    t = df[df.stratum == "tiny"]
    with pytest.raises(S.Suppressed):
        S.attribute_shift(t.y_gold, np.full(len(t), 0.3), df.y_gold, np.full(len(df), 0.3))
    with pytest.raises(S.Suppressed):
        S.estimate_label_noise(t.latent_z, t.measured_z)
    assert np.isnan(S.net_benefit(t.y_gold, np.full(len(t), 0.3), 0.2))
    assert np.isnan(S.cell_metrics(t.y_gold, np.full(len(t), 0.3))[0]["value"])


# ----------------------------------------------------------------------------------------------- 10 determinism
def test_determinism():
    def run(seed):
        df, prm = scenario_cohort(dict(scale=1.4, prevalence=0.2), seed=seed)
        ev = S.evaluate_regimes(df, prm["blocks"]["fragile"], "fragile", seed=seed)
        tr = S.calibration_transfer(df, prm["blocks"]["fragile"], "T", n_boot=30, seed=seed)
        at = S.attribute_shift(tr.y_eval, tr.p["A"], tr.source_y, tr.source_p, n_null=20, seed=seed)
        return df, ev.results, tr, at

    a, b, c = run(3), run(3), run(4)
    pd.testing.assert_frame_equal(a[0], b[0])
    pd.testing.assert_frame_equal(a[1], b[1])
    assert a[2].claim1 == b[2].claim1 and np.array_equal(a[2].p["A"], b[2].p["A"])
    pd.testing.assert_frame_equal(a[3]["components"], b[3]["components"])
    assert not a[0].equals(c[0])


def test_generator_dtypes_and_recorded_truth():
    df, prm = make_stratified_cohort([StratumSpec(300, 0.2, shift=0.5, scale=1.2, label_bias=0.3)], seed=1)
    assert isinstance(df["stratum"].dtype, pd.StringDtype) and isinstance(df["instrument"].dtype, pd.StringDtype)
    assert df["y_gold"].dtype == np.int8 and df["y_noisy"].dtype == np.int8
    assert df["y_gold"].mean() == pytest.approx(0.2)  # exact by class resampling
    rec = prm["strata"][0]
    assert rec["shift"] == 0.5 and rec["scale"] == 1.2 and rec["label_bias"] == 0.3 and prm["robust_block"] == "robust"
    assert set(prm["blocks"]["fragile"]) | set(prm["blocks"]["robust"]) <= set(df.columns)
    with pytest.raises(ValueError):
        make_stratified_cohort([StratumSpec(100, scale=-1)])


# ----------------------------------------------------------------------------------------------- power helpers
def test_power_has_correct_size_and_grows_with_n():
    null = S.power_slope_departure(400, 0.3, 1.0, n_rep=100, seed=1)
    assert null["power"] <= 0.12  # nominal 0.05; 100 replicates
    lo, hi = (S.power_slope_departure(n, 0.3, 0.7, n_rep=60, seed=2)["power"] for n in (50, 400))
    assert hi > lo and hi > 0.8
    t = pd.DataFrame({"n": [25, 50, 100, 200], "power": [0.1, 0.4, 0.7, 0.9]})
    assert S.minimum_n(t) == pytest.approx(np.exp(np.log(100) + 0.1 / 0.2 * np.log(2)))
    assert np.isnan(S.minimum_n(t.assign(power=[0.1, 0.2, 0.3, 0.4])))
