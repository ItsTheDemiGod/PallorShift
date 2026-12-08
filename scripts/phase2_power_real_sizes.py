"""Phase 2 Task 5: power of the Claim 3 TEST OF RECORD (d_slope_departure via shift.block_robustness_test, both blocks
refitted on bootstrap resamples, target resampled; Phase 5b) and of the Claim 1 single-model slope test, re-simulated
at the REAL leave-one-dataset-out sizes and prevalences. SYNTHETIC cohorts; the only real inputs are the per-dataset
participant counts and anaemia prevalences (label Hb < 12, conjunctiva available), read from
data/processed/combined_participants.csv.
  Claim 3 cells: for each held-out dataset (training = the other dataset), conditions Null B (both blocks slope ~0.7)
  and chromatic slope ~0.5 / 0.7 / 0.85 (structural unshifted). B = 200, 500 replicates per cell (as Phase 5b).
  Claim 1 cells: shift.power_slope_departure at each held-out size and prevalence, slopes 0.6-0.9, 500 replicates.
Writes (synthetic, aggregate): results/tables/phase2_power_{replicates,claim3,claim3_mde,claim1}.csv
Resumable: Claim 3 cells already in the replicates table are skipped.
  --cohorts: the same cells for leave-one-COHORT-out INSIDE Eyes-Defy (India vs Italy, WHO sex-specific label),
  written with the suffix _eyes_defy_cohorts.
Usage: python scripts/phase2_power_real_sizes.py [--n-jobs N] [--cohorts]
"""
import os
import sys
import warnings
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [str(SRC), os.environ.get("PYTHONPATH")]))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy import stats

from pallorshift import config
from pallorshift.evaluation import shift as S
from pallorshift.evaluation.synthetic import StratumSpec, make_stratified_cohort

warnings.filterwarnings("ignore")
SEED, N_REP, N_BOOT = config.RANDOM_SEED, 500, 200
CONDITIONS = {"null B: both blocks slope ~0.7": dict(scale=1 / 0.7, distort_robust=True),
              "power: chromatic slope ~0.5": dict(scale=1 / 0.5),
              "power: chromatic slope ~0.7": dict(scale=1 / 0.7),
              "power: chromatic slope ~0.85": dict(scale=1 / 0.85)}
COHORTS = "--cohorts" in sys.argv
SUFFIX = "_eyes_defy_cohorts" if COHORTS else ""
REPS = config.TABLES / f"phase2_power_replicates{SUFFIX}.csv"


def replicate(cond, n_train, p_train, n_target, p_target, seed):
    df, prm = make_stratified_cohort([StratumSpec(n_train, p_train, name="train"),
                                      StratumSpec(n_target, p_target, name="target", **CONDITIONS[cond])],
                                     reference_prevalence=p_train, seed=seed)
    try:
        r = S.block_robustness_test(df, prm["blocks"]["fragile"], prm["blocks"]["robust"], "target", n_boot=N_BOOT,
                                    resample_target=True, seed=seed + 1)
    except S.Suppressed:
        return np.nan, np.nan
    t = r.table.set_index("statistic").loc["d_slope_departure"]
    return t.p_value, t.point


def main():
    n_jobs = min(8, int(sys.argv[sys.argv.index("--n-jobs") + 1]) if "--n-jobs" in sys.argv else 8)
    if COHORTS:
        ed = pd.read_csv(config.DATA_PROCESSED / "eyes_defy_participants.csv")
        real = ed[ed.y_who_sex_specific.notna()].groupby("cohort").y_who_sex_specific.agg(["size", "mean"])
    else:
        comb = pd.read_csv(config.DATA_PROCESSED / "combined_participants.csv")
        real = comb.groupby("dataset").y_gold.agg(["size", "mean"])
    print(real)
    pairs = [(t, [s for s in real.index if s != t][0]) for t in real.index]  # (held out, trained on)
    done = pd.read_csv(REPS) if REPS.exists() else pd.DataFrame(columns=["held_out", "condition"])
    for ci, cond in enumerate(CONDITIONS):
        for pi, (tgt, src) in enumerate(pairs):
            if ((done.held_out == tgt) & (done.condition == cond)).any():
                continue
            nt, pt, ns, ps = int(real.loc[tgt, "size"]), real.loc[tgt, "mean"], int(real.loc[src, "size"]), real.loc[src, "mean"]
            base = SEED + 5_000_000 + 1_000_000 * ci + 100_000 * pi
            out = Parallel(n_jobs=n_jobs, batch_size=2)(delayed(replicate)(cond, ns, ps, nt, pt, base + 7 * r) for r in range(N_REP))
            d = pd.DataFrame(out, columns=["p", "point"]).assign(held_out=tgt, trained_on=src, n_target=nt, prev_target=pt,
                                                                  n_train=ns, prev_train=ps, condition=cond)
            d.to_csv(REPS, mode="a", header=not REPS.exists(), index=False)
            print(f"{cond} | held out {tgt} ({nt}, prev {pt:.3f}) <- {src} ({ns}): rejection {(d.p < 0.05).mean():.3f}", flush=True)
    reps = pd.read_csv(REPS)
    rows = []
    for (tgt, cond), g in reps.groupby(["held_out", "condition"], sort=False):
        p = g.p.dropna()
        k, n = int((p < 0.05).sum()), len(p)
        lo, hi = S.C._wilson(k, n) if n else (np.nan, np.nan)
        rows.append({"held_out": tgt, "trained_on": g.trained_on.iat[0], "n_target": g.n_target.iat[0],
                     "prev_target": g.prev_target.iat[0], "n_train": g.n_train.iat[0], "prev_train": g.prev_train.iat[0],
                     "condition": cond, "rejection_rate": k / n if n else np.nan, "ci_low": lo, "ci_high": hi,
                     "n_replicates": n, "n_not_estimable": int(len(g) - n),
                     "rejections_chromatic_worse": int(((g.p < 0.05) & (g.point > 0)).sum()),
                     "rejections_structural_worse": int(((g.p < 0.05) & (g.point < 0)).sum()),
                     "mean_point": g.point.mean(), "sd_point": g.point.std()})
    c3 = pd.DataFrame(rows)
    c3.to_csv(config.TABLES / f"phase2_power_claim3{SUFFIX}.csv", index=False)
    # minimum detectable departure: probit(power) linear in delta = 1 - slope, least squares over the three effects
    mde = []
    for tgt, g in c3[c3.condition.str.startswith("power")].groupby("held_out"):
        delta = 1 - g.condition.str.extract(r"~([\d.]+)")[0].astype(float).to_numpy()
        z = stats.norm.ppf(np.clip(g.rejection_rate.to_numpy(dtype=float), 1e-3, 1 - 1e-3))
        b, a = np.polyfit(delta, z, 1)
        row = {"held_out": tgt, "n_target": g.n_target.iat[0], "prev_target": g.prev_target.iat[0], "n_train": g.n_train.iat[0]}
        for pw in (0.8, 0.7):
            d = (stats.norm.ppf(pw) - a) / b if b > 0 else np.inf
            row[f"mde_slope_power_{pw}"] = 1 - d
            row[f"mde_method_power_{pw}"] = "interpolation" if delta.min() <= d <= delta.max() else "EXTRAPOLATION"
        mde.append(row)
    pd.DataFrame(mde).to_csv(config.TABLES / f"phase2_power_claim3_mde{SUFFIX}.csv", index=False)
    # Claim 1: single-model calibration-slope departure (Wald CI excludes 1)
    c1 = Parallel(n_jobs=n_jobs)(delayed(S.power_slope_departure)(int(real.loc[t, "size"]), float(real.loc[t, "mean"]), sl,
                                                                   n_rep=N_REP, seed=SEED + 9_000_000 + 1000 * i)
                                  for i, (t, sl) in enumerate([(t, sl) for t in real.index for sl in (0.6, 0.7, 0.8, 0.85, 0.9)]))
    c1 = pd.DataFrame(c1).assign(held_out=[t for t in real.index for _ in range(5)])
    c1.to_csv(config.TABLES / f"phase2_power_claim1{SUFFIX}.csv", index=False)
    print(c3.round(3).to_string(), pd.DataFrame(mde).round(3).to_string(), c1.round(3).to_string(), sep="\n\n")


if __name__ == "__main__":
    main()
