"""Phase 5b: the corrected Claim 3 block test (bootstrap refit) and multiplicity control. Synthetic data only."""
import os
import sys
import warnings
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [str(SRC), os.environ.get("PYTHONPATH")]))  # joblib workers

import numpy as np
import pandas as pd
import pytest
from joblib import Parallel, delayed
from scipy import stats

from pallorshift.evaluation import shift as S
from pallorshift.evaluation.synthetic import StratumSpec, make_stratified_cohort

warnings.filterwarnings("ignore")


def cohort_with_participants(seed=3):
    """Three strata; participants with 1-4 captures each, and some participants captured in TWO strata (as SEWA's
    indoor/outdoor repeats can fall into different lighting bands)."""
    df, prm = make_stratified_cohort([StratumSpec(900, name="A"), StratumSpec(900, scale=1.4, name="B"),
                                      StratumSpec(600, name="T")], seed=seed)
    rng = np.random.default_rng(seed)
    pid = np.empty(len(df), dtype=object)
    i, k = 0, 0
    while i < len(df):  # consecutive rows (same stratum except at boundaries) share a participant
        m = int(rng.integers(1, 5))
        pid[i:i + m] = f"P{k}"
        i, k = i + m, k + 1
    df["participant"] = pd.Series(pid, dtype="str")
    first_t = int(np.flatnonzero(df.stratum == "T")[0])
    df.loc[first_t - 2:first_t + 1, "participant"] = "CROSS"  # 2 rows in B and 2 in T: captured in two strata
    return df, prm


# ----------------------------------------------------------------------------------------------- 1 group-level resampling
def test_resampling_is_at_group_level():
    df, prm = cohort_with_participants()
    sizes = df.participant.value_counts()
    sampler = S.GroupSampler(df.participant.to_numpy(), df.stratum.to_numpy())
    rng = np.random.default_rng(0)
    for _ in range(20):
        idx = sampler.draw(rng)
        counts = df.participant.iloc[idx].value_counts()
        assert (counts % sizes[counts.index] == 0).all()  # every drawn group appears whole (k copies of all its rows)
        # per drawn copy, the group's rows appear exactly once each
        per_row = pd.Series(idx).value_counts()
        mult = counts / sizes[counts.index]
        assert (per_row.to_numpy() == mult[df.participant.iloc[per_row.index].to_numpy()].to_numpy()).all()
    # row-level ids (no group_col) make every group a single row
    s2 = S.GroupSampler(np.arange(50), np.zeros(50))
    assert len(s2.draw(rng)) == 50
    r = S.block_robustness_test(df, prm["blocks"]["fragile"], prm["blocks"]["robust"], "T", group_col="participant",
                                n_boot=15, seed=1, return_indices=True)
    for idx in r.train_indices:
        counts = df.participant.iloc[idx].value_counts()
        assert (counts % sizes[counts.index] == 0).all()


# ----------------------------------------------------------------------------------------------- 4 held-out stratum excluded
def test_held_out_stratum_and_its_participants_never_in_training():
    df, prm = cohort_with_participants()
    target_people = set(df.participant[df.stratum == "T"])
    shared = df.participant.isin(target_people) & (df.stratum != "T")
    assert shared.any()  # the fixture really has a participant captured on both sides
    r = S.block_robustness_test(df, prm["blocks"]["fragile"], prm["blocks"]["robust"], "T", group_col="participant",
                                n_boot=25, seed=2, return_indices=True)
    assert r.params["n_train_rows_dropped_shared_groups"] == int(shared.sum())
    for idx in r.train_indices:
        assert not (df.stratum.iloc[idx] == "T").any()
        assert not df.participant.iloc[idx].isin(target_people).any()
    with pytest.raises(S.Suppressed):  # fewer than 10 cases in the target
        small, p2 = make_stratified_cohort([StratumSpec(500), StratumSpec(40, 0.2, name="tiny")], seed=1)
        S.block_robustness_test(small, p2["blocks"]["fragile"], p2["blocks"]["robust"], "tiny", n_boot=5)


# ----------------------------------------------------------------------------------------------- 6 determinism
def test_determinism():
    df, prm = cohort_with_participants()
    run = lambda seed: S.block_robustness_test(df, prm["blocks"]["fragile"], prm["blocks"]["robust"], "T",
                                               group_col="participant", n_boot=30, seed=seed)
    a, b, c = run(5), run(5), run(6)
    pd.testing.assert_frame_equal(a.table, b.table)
    pd.testing.assert_frame_equal(a.draws, b.draws)
    assert not a.draws.equals(c.draws)
    assert S.block_test_replicate(1000, 200, n_boot=20, seed=9) == S.block_test_replicate(1000, 200, n_boot=20, seed=9)


# ----------------------------------------------------------------------------------------------- 2-3 size and power
# Regression thresholds from the full study (scripts/phase5b_block_test_validation.py and
# scripts/phase5b_statistic_comparison.py; 500 replicates, B = 200, SEWA configuration 4000 training / 800 target rows,
# prevalence 0.3) for the test of record, d_slope_departure with the target resampled:
#   Null A (neither block shifts) 0.000 (Wilson upper 0.008); Null B (both blocks slope ~0.7) 0.058; power at a
#   chromatic slope of ~0.7 with the structural block unshifted 0.556.
# The suite uses fewer replicates and B = 100. Each bound is the binomial 0.1% tail at the study rate, so a correct
# implementation fails a check with probability < 0.001: Null A at 100 replicates fails above 3/100 (0.03), Null B at
# 200 replicates above 23/200 (0.115), power at 200 replicates below 89/200 (0.445). The Null B bound catches gross
# size inflation (the old Phase 5 test reached about 0.09-0.10 unconditionally, and 0.19 for one source draw); it
# cannot separate 0.058 from 0.09 at this replicate count, which only the full study can.
N_NULL_A_REP, NULL_A_UPPER = 100, 0.03
N_SIZE_REP, SIZE_UPPER = 200, 0.115
N_POWER_REP, POWER_SCALE, POWER_LOWER = 200, 1 / 0.7, 0.445


def _rates(n_rep, scale, seed0, n_boot, equal_distortion=False):  # 8 workers: a 32-worker run hit low memory (Phase 5b)
    reps = Parallel(n_jobs=8)(delayed(S.block_test_replicate)(4000, 800, 0.3, scale, equal_distortion, n_boot,
                                                               seed0 + 7 * r) for r in range(n_rep))
    return pd.DataFrame(reps)


def test_null_a_neither_block_shifted_is_conservative():
    """Null A: no claim can be made wrongly here, so conservatism is harmless; this only guards against inflation."""
    r = _rates(N_NULL_A_REP, 1.0, 50_000, 100)
    rate = (r.p_refit.dropna() < 0.05).mean()
    assert rate <= NULL_A_UPPER, f"Null A false-positive rate {rate:.3f}"


def test_null_b_equally_shifted_blocks_size_is_nominal_at_sewa_size():
    """Null B: both blocks equally miscalibrated, the null that could yield a false Claim 3. Size must stay nominal."""
    r = _rates(N_SIZE_REP, POWER_SCALE, 55_000, 100, equal_distortion=True)
    rate = (r.p_refit.dropna() < 0.05).mean()
    assert rate <= SIZE_UPPER, f"Null B false-positive rate {rate:.3f}"


def test_known_differential_robustness_is_detected():
    r = _rates(N_POWER_REP, POWER_SCALE, 60_000, 100)
    rate = (r.p_refit.dropna() < 0.05).mean()
    assert rate >= POWER_LOWER, f"power {rate:.3f}"


def test_squared_departure_gives_identical_p_values():
    """(b-1)^2 is a strictly increasing function of |b-1|, so every bootstrap draw has the same sign of the block
    difference and the sign-based bootstrap p-value is identical: x^2 - y^2 = (|x| - |y|)(|x| + |y|)."""
    df, prm = make_stratified_cohort([StratumSpec(1500, name="S"), StratumSpec(600, scale=1.3, name="T")], seed=4)
    r = S.block_robustness_test(df, prm["blocks"]["fragile"], prm["blocks"]["robust"], "T", n_boot=60, seed=3)
    d = r.draws.dropna(subset=["d_slope_departure", "d_slope_sq_departure"])
    assert (np.sign(d.d_slope_departure) == np.sign(d.d_slope_sq_departure)).all()
    t = r.table.set_index("statistic")
    assert t.loc["d_slope_departure", "p_value"] == t.loc["d_slope_sq_departure", "p_value"]
    assert np.isfinite(t.loc[["d_ici", "d_wald"], "p_value"]).all()


def test_claim3_demo_strongly_distorted_strata_detected():
    """The Phase 5 dry-run strata with strong fragile distortion are still detected by the corrected test."""
    df, prm = make_stratified_cohort([StratumSpec(2000, name="A"), StratumSpec(1600, shift=0.8, scale=1.5, name="B"),
                                      StratumSpec(1200, shift=-0.8, scale=0.6, name="C")], fragile_noise=0.6, seed=42)
    for st in ("A", "C"):
        t = S.block_robustness_test(df, prm["blocks"]["fragile"], prm["blocks"]["robust"], st, n_boot=200,
                                    seed=1).table.set_index("statistic")
        assert t.loc["d_slope_departure", "ci_low"] > 0 and t.loc["d_slope_departure", "p_value"] < 0.01


# ----------------------------------------------------------------------------------------------- 5 FDR control
def _fdp(reject, is_null):
    r = reject.sum()
    return (reject & is_null).sum() / max(r, 1)


@pytest.mark.parametrize("family", ["global_null", "mixed", "correlated_null"])
def test_benjamini_hochberg_controls_fdr(family):
    rng = np.random.default_rng(11)
    m, n_fam, alpha = 10, 4000, 0.05
    fdps, powers = [], []
    for _ in range(n_fam):
        if family == "global_null":
            p, null = rng.uniform(size=m), np.ones(m, bool)
        elif family == "mixed":  # 7 true nulls, 3 alternatives (one-sided z with mean 3)
            z = rng.normal(size=m) + np.r_[np.zeros(7), np.full(3, 3.0)]
            p, null = stats.norm.sf(z), np.r_[np.ones(7, bool), np.zeros(3, bool)]
        else:  # equicorrelated (rho 0.5) one-sided null z: positive dependence, as LOSO tests sharing training data
            z = np.sqrt(0.5) * rng.normal() + np.sqrt(0.5) * rng.normal(size=m)
            p, null = stats.norm.sf(z), np.ones(m, bool)
        rej = S.fdr_bh(p, alpha).reject.to_numpy()
        fdps.append(_fdp(rej, null))
        if not null.all():
            powers.append(rej[~null].mean())
    fdr = np.mean(fdps)
    bound = alpha * (7 / 10 if family == "mixed" else 1.0)  # BH controls FDR at alpha * m0 / m
    assert fdr <= bound + 3 * np.sqrt(alpha * (1 - alpha) / n_fam)
    if family == "mixed":
        assert np.mean(powers) > 0.5  # and it is not trivially conservative


def test_fdr_bh_family_excludes_suppressed_strata():
    out = S.fdr_bh([0.01, np.nan, 0.04, 0.20], labels=["d1", "d2", "d3", "d4"])
    assert out.family_size.iloc[0] == 3 and not out.in_family.iloc[1] and not out.reject.iloc[1]
    assert out.p_adjusted.iloc[0] == pytest.approx(0.03) and out.p_adjusted.iloc[2] == pytest.approx(0.06)
    with pytest.raises(ValueError):
        S.fdr_bh([1.2])
