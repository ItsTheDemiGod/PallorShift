"""Phase 5b: validate the corrected Claim 3 block test on SYNTHETIC data only (no dataset is read). Produces:
  results/tables/phase5b_block_test_replicates.csv   every replicate's p-values (synthetic; no participants exist)
  results/tables/phase5b_false_positive_rates.csv    empirical rejection rates under the nulls, with binomial CIs
  results/tables/phase5b_power.csv                   rejection rates under a known differential effect, incl. the
                                                     size-adjusted power of the old (invalid) test
  results/tables/phase5b_claim3_rerun.csv            the Phase 5 Claim 3 dry run through the corrected test, with BH
  results/figures/phase5b_false_positive_rates.{svg,pdf}, phase5b_power_cost.{svg,pdf}
Seeds derive from config.RANDOM_SEED; every replicate has its own seed, so results do not depend on the core count.
"""
import os
import sys
import time
import warnings
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [str(SRC), os.environ.get("PYTHONPATH")]))  # joblib workers

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from pallorshift import config
from pallorshift.evaluation import shift as S
from pallorshift.evaluation.synthetic import StratumSpec, make_stratified_cohort
from pallorshift.utils.figures import save_figure

warnings.filterwarnings("ignore")
SEED = config.RANDOM_SEED
N_REP = 500  # null and alternative replicates per cell: SE of a rate near 0.05 is about 0.01
N_BOOT = 200  # bootstrap resamples per replicate in the validation (the method's default is 1000; checked below)
TRAIN_NS, TARGET_NS = (1000, 4000), (200, 800)
PREV = 0.3
EFFECT_SCALE = 1 / 0.7  # fragile features scaled so the fragile slope is about 0.7 in the target
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "text.color": INK, "axes.titlesize": 9.5, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "legend.frameon": False, "svg.fonttype": "none"})
TESTS = {"p_old": ("Old: fixed fitted models (Phase 5)", BLUE),
         "p_refit_fixed_target": ("Refit, target fixed: |b-1| difference", ORANGE),
         "p_refit": ("Refit, target resampled: |b-1| difference (test of record)", YELLOW),
         "p_refit_signed_slope": ("Refit, target resampled: signed slope difference (descriptive only)", AQUA)}
ALL_P = ["p_old", "p_refit_fixed_target", "p_refit", "p_refit_intercept", "p_refit_signed_slope",
         "p_refit_signed_intercept", "p_refit_fixed_target_signed_slope"]

# The Phase 5 demo design (scripts/phase5_shift_demo.py DEMO_STRATA, fragile_noise 0.6, seed 42), repeated here.
DEMO_STRATA = [StratumSpec(2000, name="A"), StratumSpec(1600, shift=0.8, scale=1.5, name="B"),
               StratumSpec(1200, shift=-0.8, scale=0.6, name="C"), StratumSpec(800, curvature=0.6, shift=0.3, name="D"),
               StratumSpec(400, scale=1.3, curvature=-0.5, shift=-0.4, name="E")]


def conditions():
    out = []
    for nt in TRAIN_NS:
        for ne in TARGET_NS:
            out.append(("null: neither block shifts", nt, ne, 1.0, False, N_BOOT))
            out.append(("alternative: fragile slope ~0.7", nt, ne, EFFECT_SCALE, False, N_BOOT))
    out.append(("null: both blocks shift equally", 4000, 800, EFFECT_SCALE, True, N_BOOT))
    return out


def run_study():
    jobs = []
    for ci, (label, nt, ne, sc, eq, nb) in enumerate(conditions()):
        for r in range(N_REP):
            jobs.append((label, dict(n_train=nt, n_target=ne, prevalence=PREV, target_scale=sc, equal_distortion=eq,
                                     n_boot=nb, seed=SEED + 100_000 * ci + 7 * r)))
    # the method's own default B = 1000, checked at the SEWA-sized null (fewer replicates: it is 5x slower)
    for r in range(200):
        jobs.append(("null: neither block shifts (B=1000 check)",
                     dict(n_train=4000, n_target=800, prevalence=PREV, target_scale=1.0, equal_distortion=False,
                          n_boot=1000, seed=SEED + 900_000 + 7 * r)))

    def one(label, kw):
        return {"condition": label, **S.block_test_replicate(**kw), "n_boot": kw["n_boot"]}

    reps = pd.DataFrame(Parallel(n_jobs=-1)(delayed(one)(*j) for j in jobs))
    # the Phase 5 pipeline exactly (out-of-fold Platt-calibrated models, power_block_difference), to check the Phase 5 figure of 0.19
    ph5 = Parallel(n_jobs=-1)(delayed(S.power_block_difference)(800, pv, 1.0, n_rep=50, n_source=4000,
                                                                seed=SEED + 500_000 + 1000 * k)
                              for pv in (0.3, 0.5) for k in range(10))
    reps.attrs["phase5_pipeline"] = pd.DataFrame(ph5)
    reps.to_csv(config.TABLES / "phase5b_block_test_replicates.csv", index=False)
    return reps


def rate_table(reps):
    rows = []
    for (cond, nt, ne, nb), g in reps.groupby(["condition", "n_train", "n_target", "n_boot"], sort=False):
        for t in ALL_P:
            p = g[t].dropna()
            k, n = int((p < 0.05).sum()), len(p)
            lo, hi = S.C._wilson(k, n)
            rows.append({"condition": cond, "n_train": nt, "n_target": ne, "n_boot": nb, "test": t,
                         "rejection_rate": k / n, "ci_low": lo, "ci_high": hi, "n_replicates": n,
                         "n_not_estimable": int(len(g) - n)})
    return pd.DataFrame(rows)


def power_table(reps, rates):
    alt = rates[rates.condition.str.startswith("alternative")].copy()
    adj = []
    for _, r in alt.iterrows():
        if r.test != "p_old":
            adj.append(np.nan)
            continue
        null = reps[(reps.condition == "null: neither block shifts") & (reps.n_train == r.n_train)
                    & (reps.n_target == r.n_target)]["p_old"].dropna()
        crit = np.quantile(null, 0.05)  # the p-value cut-off that WOULD give the old test a 5% size
        a = reps[(reps.condition == r.condition) & (reps.n_train == r.n_train) & (reps.n_target == r.n_target)]
        adj.append(float((a["p_old"].dropna() <= crit).mean()))
    alt["size_adjusted_power"] = adj
    alt = alt.rename(columns={"rejection_rate": "power"})
    ref = alt[alt.test == "p_refit_signed_slope"].set_index(["n_train", "n_target"])["power"]
    old = alt[alt.test == "p_old"].set_index(["n_train", "n_target"])
    alt["power_cost_vs_old_raw"] = [old.loc[(a, b), "power"] - ref.loc[(a, b)] if t == "p_refit_signed_slope" else np.nan
                                    for a, b, t in zip(alt.n_train, alt.n_target, alt.test)]
    alt["power_cost_vs_old_size_adjusted"] = [old.loc[(a, b), "size_adjusted_power"] - ref.loc[(a, b)]
                                              if t == "p_refit_signed_slope" else np.nan
                                              for a, b, t in zip(alt.n_train, alt.n_target, alt.test)]
    return alt


def fig_rates(rates):
    null = rates[rates.condition.str.startswith("null")]
    cells = list(dict.fromkeys(zip(null.condition, null.n_train, null.n_target, null.n_boot)))
    labels = [f"train {nt}\ntarget {ne}" + ("\nboth shift" if "equally" in c else "") + (f"\nB={nb}" if nb != N_BOOT else "")
              for c, nt, ne, nb in cells]
    fig, ax = plt.subplots(figsize=(9.5, 3.8))
    x = np.arange(len(cells))
    for k, (t, (lab, col)) in enumerate(TESTS.items()):
        d = null[null.test == t].set_index(["condition", "n_train", "n_target", "n_boot"]).loc[cells]
        xx = x + (k - 1.5) * 0.18
        lo, hi = np.clip(d.rejection_rate - d.ci_low, 0, None), np.clip(d.ci_high - d.rejection_rate, 0, None)
        ax.errorbar(xx, d.rejection_rate, yerr=[lo, hi],
                    fmt="o", color=col, ms=5, mec="white", elinewidth=1.2, label=lab)
    ax.axhline(0.05, color=INK, lw=1, ls="--")
    ax.text(len(cells) - 0.5, 0.053, "nominal 0.05", ha="right", va="bottom", fontsize=8, color=INK)
    ax.set_xticks(x, labels, fontsize=8)
    ax.set_ylabel("False-positive rate (p < 0.05)")
    ax.set_title("Synthetic nulls: false-positive rate of the Claim 3 block test", loc="left")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=2, fontsize=8)
    fig.text(0.01, -0.12, f"Points: rate over {N_REP} null replicates per cell (200 for the B=1000 check); bars: "
             "Wilson 95% CIs. Prevalence 0.3. SEWA-sized: train 4000, target 800.", fontsize=7.5, color=INK2)
    fig.tight_layout()
    save_figure(fig, "phase5b_false_positive_rates", contains_imagery=False)
    plt.close(fig)


def fig_power(pw):
    cells = list(dict.fromkeys(zip(pw.n_train, pw.n_target)))
    fig, ax = plt.subplots(figsize=(9.5, 3.6))
    x = np.arange(len(cells))
    series = [("p_old", "power", "Old test, raw (inflated size)", BLUE, "o"),
              ("p_old", "size_adjusted_power", "Old test, size-adjusted to 5%", BLUE, "s"),
              ("p_refit_fixed_target", "power", "Refit, target fixed (invalid size)", ORANGE, "o"),
              ("p_refit", "power", "Refit, target resampled: |b-1| difference (test of record)", YELLOW, "o"),
              ("p_refit_signed_slope", "power", "Refit, target resampled: signed slope (descriptive; tests direction)",
               AQUA, "o")]
    for k, (t, col, lab, colr, mk) in enumerate(series):
        d = pw[pw.test == t].set_index(["n_train", "n_target"]).loc[cells]
        ax.plot(x + (k - 2) * 0.15, d[col], mk, color=colr, ms=6, mec="white", label=lab,
                mfc=colr if mk == "o" else "white", mew=1.5 if mk == "s" else 0.8)
    ax.axhline(0.8, color=INK2, lw=0.8, ls="--")
    ax.set_xticks(x, [f"train {a}\ntarget {b}" for a, b in cells], fontsize=8)
    ax.set_ylim(0, 1.02)
    ax.set_ylabel("Power (p < 0.05)")
    ax.set_title("Synthetic: power to detect a fragile block with slope ~0.7 vs an invariant robust block", loc="left")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=2, fontsize=8)
    fig.tight_layout()
    save_figure(fig, "phase5b_power_cost", contains_imagery=False)
    plt.close(fig)


def claim3_rerun():
    df, prm = make_stratified_cohort(DEMO_STRATA, fragile_noise=0.6, seed=SEED)
    fa, fb = prm["blocks"]["fragile"], prm["blocks"]["robust"]
    ev = {b: S.evaluate_regimes(df, prm["blocks"][b], b, seed=SEED) for b in ("fragile", "robust")}
    rows = []
    for st in [s.name for s in DEMO_STRATA]:
        m = (df.stratum == st).to_numpy()
        old = S.paired_calibration_difference_test(df.y_gold[m], ev["fragile"].predictions.p_loso[m],
                                                   ev["robust"].predictions.p_loso[m])
        row = {"held_out_stratum": st, "n_target": int(m.sum()), "p_old_fixed_model": old["p_value"]}
        for rt, tag in ((True, "refit"), (False, "refit_fixed_target")):
            r = S.block_robustness_test(df, fa, fb, st, n_boot=1000, resample_target=rt, seed=SEED)
            t = r.table.set_index("statistic")
            for k in S.BLOCK_STATS:
                row.update({f"{tag}_{k}_point": t.loc[k, "point"], f"{tag}_{k}_ci_low": t.loc[k, "ci_low"],
                            f"{tag}_{k}_ci_high": t.loc[k, "ci_high"], f"{tag}_{k}_p": t.loc[k, "p_value"]})
            row[f"{tag}_n_boot_used"] = int(t.loc["d_slope_departure", "n_boot_used"])
            row.update({"slope_fragile": r.params["point_slope_a"], "slope_robust": r.params["point_slope_b"]})
        rows.append(row)
    out = pd.DataFrame(rows)
    for k in S.BLOCK_STATS:
        bh = S.fdr_bh(out[f"refit_{k}_p"], labels=out.held_out_stratum)
        out[f"refit_{k}_p_bh"], out[f"refit_{k}_reject_bh"] = bh.p_adjusted.to_numpy(), bh.reject.to_numpy()
    out.to_csv(config.TABLES / "phase5b_claim3_rerun.csv", index=False)
    return out


def main():
    config.ensure_dirs()
    t0 = time.time()
    c3 = claim3_rerun()
    print(c3.round(4).T.to_string())
    reps = run_study()
    rates = rate_table(reps)
    ph5 = reps.attrs["phase5_pipeline"].groupby("prevalence").agg(rate=("power", "mean"), n_rep=("n_rep", "sum"))
    for pv, r in ph5.iterrows():
        k = int(round(r.rate * r.n_rep))
        lo, hi = S.C._wilson(k, int(r.n_rep))
        rates.loc[len(rates)] = {"condition": f"null: neither block shifts (Phase 5 pipeline, prevalence {pv})",
                                 "n_train": 4000, "n_target": 800, "n_boot": 0, "test": "p_old_phase5_platt_pipeline",
                                 "rejection_rate": r.rate, "ci_low": lo, "ci_high": hi, "n_replicates": int(r.n_rep),
                                 "n_not_estimable": 0}
    rates.to_csv(config.TABLES / "phase5b_false_positive_rates.csv", index=False)
    pw = power_table(reps, rates)
    pw.to_csv(config.TABLES / "phase5b_power.csv", index=False)
    print(rates.round(3).to_string())
    print(pw[["n_train", "n_target", "test", "power", "size_adjusted_power", "power_cost_vs_old_raw",
              "power_cost_vs_old_size_adjusted"]].round(3).to_string())
    fig_rates(rates)
    fig_power(pw)
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
