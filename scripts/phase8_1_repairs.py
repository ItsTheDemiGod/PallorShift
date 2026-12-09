"""Phase 8.1 Part 0: the two repairs fixed in docs/claim1b_registration_v2.md section 0 (run after Commit 1).

  Repair 1  re-run Phase 4's fold procedure, record decision_function (uncensored), verify reproduction (< 1e-6 on
            unclipped rows), recompute Phase 4 point estimates (AUROC, joint a and b, dAUROC) and compare.
  Repair 2  single frozen model per dataset (all participants; Platt on its own 5-fold OOF); apparent clean AUROC and
            sigma2_w; held-out-half sensitivity of sigma2_w.
The generalised method is NOT applied here (its synthetic validation failed; registration section 6).
Private (git-ignored): data/processed/phase8_1_scores_<ds>.csv. Tracked, aggregate: results/tables/phase8_1_*.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
from scipy import special
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

import phase4p_perturbation as P4
from pallorshift import config
from pallorshift.evaluation import decomposition as D
from pallorshift.evaluation.shift import _fit_calibrated, cox_recalibration_test

SEED, TABLES, PROC = config.RANDOM_SEED, config.TABLES, config.DATA_PROCESSED


def frame(ds):
    lab = P4.labelled(ds)
    F = pd.read_csv(PROC / f"phase4p_features_{ds}.csv", low_memory=False)
    cols = P4.CH.chromatic_columns(F.columns)
    F = F.merge(lab[["participant", "y", "fold"]], on="participant")
    return lab, F, cols


def repair1(ds, lab, F, cols):
    base = F[F.perturbation == "none"].set_index("participant").loc[lab.participant]
    out = []
    for k in sorted(lab.fold.unique()):
        tr = base[base.fold != k]
        mdl, platt, _ = _fit_calibrated(P4.model, tr[cols].to_numpy(float), tr.y.to_numpy(), 5, SEED)
        te = F[F.participant.isin(set(lab.participant[lab.fold == k]))]
        raw = mdl.decision_function(te[cols].to_numpy(float))
        out.append(te[["participant", "perturbation", "level", "y", "fold"]].assign(
            raw=raw, s=platt.params["a"] + platt.params["b"] * raw))
    R = pd.concat(out, ignore_index=True)
    O = pd.read_csv(PROC / f"phase4p_oof_{ds}.csv")
    M = R.merge(O[["participant", "perturbation", "level", "p_raw"]], on=["participant", "perturbation", "level"])
    ok = (M.p_raw > 1e-12) & (M.p_raw < 1 - 1e-12)
    e = np.abs(M.raw[ok] - special.logit(M.p_raw[ok]))
    q = np.minimum(M.p_raw[ok], 1 - M.p_raw[ok])
    err = float(e[q > 1e-6].max())
    # registered 1e-6 check, made precision-aware (declared deviation, A3): near p = 1 the STORED logit(p_raw) carries
    # float64 rounding up to 4 eps / (1 - p), so the reference itself cannot hold 1e-6 there
    assert err < 1e-6 and bool((e <= 1e-6 + 4 * np.finfo(float).eps / q).all()), f"refit does not reproduce ({err})"
    print(ds, "rows > 1e-6 (all within float64 bound):", int((e > 1e-6).sum()), "max raw err", float(e.max()))
    rows = []
    clean = M[M.perturbation == "none"]
    auc0 = roc_auc_score(clean.y, clean.s)
    for (pt, lv), g in M.groupby(["perturbation", "level"], sort=False):
        a, b = D.logistic_ab(g.y.to_numpy(), g.s.to_numpy())
        rows.append(dict(dataset=ds, perturbation=pt, level=lv, n_recovered=int((~ok[g.index]).sum()),
                         auroc_new=roc_auc_score(g.y, g.s), intercept_new=a, slope_new=b,
                         d_auroc_new=roc_auc_score(g.y, g.s) - auc0))
    print(ds, "repair 1 reproduction max |raw - logit p_raw| =", f"{err:.1e}")
    return pd.DataFrame(rows), err


def repair2(ds, lab, F, cols):
    base = F[F.perturbation == "none"].set_index("participant").loc[lab.participant]
    X, y = base[cols].to_numpy(float), base.y.to_numpy()
    mdl, platt, _ = _fit_calibrated(P4.model, X, y, 5, SEED)
    S = F[["participant", "perturbation", "level", "y"]].assign(
        s=platt.params["a"] + platt.params["b"] * mdl.decision_function(F[cols].to_numpy(float)))
    S.to_csv(PROC / f"phase8_1_scores_{ds}.csv", index=False)  # git-ignored, participant-level
    s0 = S[S.perturbation == "none"].set_index("participant").loc[lab.participant].s.to_numpy()
    tr, te = train_test_split(np.arange(len(y)), test_size=0.5, stratify=y, random_state=SEED)
    m2, p2, _ = _fit_calibrated(P4.model, X[tr], y[tr], 5, SEED)
    s_ho = p2.params["a"] + p2.params["b"] * m2.decision_function(X[te])
    cox = cox_recalibration_test(y, special.expit(np.clip(s0, -700, 700)))
    return dict(dataset=ds, n=len(y), events=int(y.sum()),
                apparent_auroc=roc_auc_score(y, s0), apparent_sigma2_w=D.pooled_within_class_variance(s0, y),
                apparent_sigma2_w_on_heldout_half=D.pooled_within_class_variance(s0[te], y[te]),
                heldout_auroc=roc_auc_score(y[te], s_ho), heldout_sigma2_w=D.pooled_within_class_variance(s_ho, y[te]),
                apparent_cox_p=cox.details["p_value"], apparent_a=cox.details["a"], apparent_b=cox.details["b"],
                platt_a=platt.params["a"], platt_b=platt.params["b"])


def main():
    r1, r2 = [], []
    for ds in ("eyes_defy", "girija"):
        lab, F, cols = frame(ds)
        t, _ = repair1(ds, lab, F, cols)
        r1.append(t)
        r2.append(repair2(ds, lab, F, cols))
    R1 = pd.concat(r1)
    old = pd.read_csv(TABLES / "phase4p_dose_response.csv")[["dataset", "perturbation", "level", "auroc", "intercept",
                                                              "slope", "d_auroc", "d_auroc_ci_low", "d_auroc_ci_high"]]
    R1 = old.merge(R1, on=["dataset", "perturbation", "level"]).rename(
        columns={"auroc": "auroc_old", "intercept": "intercept_old", "slope": "slope_old", "d_auroc": "d_auroc_old"})
    R1.to_csv(TABLES / "phase8_1_phase4_repaired.csv", index=False)
    R2 = pd.DataFrame(r2)
    R2.to_csv(TABLES / "phase8_1_frozen_model.csv", index=False)
    pd.set_option("display.width", 250)
    for c in ("auroc", "intercept", "slope", "d_auroc"):
        R1[f"chg_{c}"] = R1[f"{c}_new"] - R1[f"{c}_old"]
    print(R1.groupby("dataset")[["chg_auroc", "chg_intercept", "chg_slope", "chg_d_auroc"]].agg(lambda v: v.abs().max()))
    print(R1[R1.n_recovered > 0][["dataset", "perturbation", "level", "n_recovered", "auroc_old", "auroc_new",
                                   "intercept_old", "intercept_new", "slope_old", "slope_new"]].round(3).to_string())
    print(R2.T.to_string())


if __name__ == "__main__":
    main()
