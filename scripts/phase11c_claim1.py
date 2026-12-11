"""Phase 11c: Claim 1 results package -> results/claim_1/ (tables, figures, README). Claim 3 is NOT touched.

Steps (run in this order): python scripts/phase11c_claim1.py <step> [--n-boot 2000] [--n-jobs 6]
  transfer  Eyes-Defy region transfer. India -> Italy (amendment v2.1 section 5) and Italy -> India (plan v2 section 1,
            "India <-> Italy"), conditions A HOME, B TRANSFERRED, C TRANSFERRED + prior-shift correction, D TRANSFERRED +
            cross-fitted logistic recalibration on the target (oracle); Italy 1-31 / 32-123 strata (v2.1 Decision 2).
            First a REPRODUCTION CHECK against the logged Phase 4 pilot; the step stops if it fails.
  dose      Phase 4 colour-perturbation dose-response on the censoring-repaired score (uncensored deployed logit, D-042),
            both datasets: bootstrap CIs, ICI and benefit forgone recomputed (D-057 part). Reproduction check against
            results/tables/phase8_1_phase4_repaired.csv first. Single fold draw (fold-repeat not run).
  collings  Collings paired-device supporting table from the committed Phase 9 outputs; ICI added (missing there).
  figures   F1-F8.
  readme    results/claim_1/README.md; every number is read from the tables above.
Private (git-ignored): data/processed/phase11c/*.csv (participant-level predictions). Tracked: aggregate only.
"""
import argparse
import subprocess
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy import special
from sklearn.metrics import roc_auc_score

import phase4p_perturbation as P4
from pallorshift import config
from pallorshift.evaluation import calibration as C
from pallorshift.evaluation import decomposition as DEC
from pallorshift.evaluation.device_agreement import youden_threshold
from pallorshift.evaluation.recalibration import PlattScaling
from pallorshift.evaluation.shift import _fit_calibrated, _oof, attribute_shift, decision_curve, net_benefit

SEED, MIN = config.RANDOM_SEED, config.MIN_CELL
OUT = config.RESULTS / "claim_1"
TAB, FIG = OUT / "tables", OUT / "figures"
PRIV = config.DATA_PROCESSED / "phase11c"
SCRIPT = "scripts/phase11c_claim1.py"
TLAB = ("0.1", "0.2", "0.3", "youden")
PRE, EXP = "PRE-SPECIFIED", "EXPLORATORY"
COND = {"A": "HOME (source, cross-validated out-of-fold)", "B": "TRANSFERRED (source model, unchanged)",
        "C": "TRANSFERRED + prior-shift correction", "D": "TRANSFERRED + logistic recalibration on target (oracle)",
        "Lin": "TRANSFERRED + in-sample linear recalibration (attribution waterfall)", "contrast": "paired contrast"}
SCOPE = "Mechanism demonstration under natural region shift; NOT a statement about India, Italy or either population"


def commit():
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                          cwd=config.PROJECT_ROOT).stdout.strip()


# ------------------------------------------------------------------------------------------------ metric helpers
def threshold_metrics(y, p, t, min_cell=MIN):
    """Sensitivity, specificity, PPV, NPV (positive if p >= t) and net benefit at t. A ratio whose denominator is
    below min_cell is NaN (hard constraint 5 for reported point estimates; bootstrap draws pass min_cell=1)."""
    y, treat = np.asarray(y, int), np.asarray(p, float) >= t
    tp, fp = int(np.sum(treat & (y == 1))), int(np.sum(treat & (y == 0)))
    fn, tn = int(np.sum(~treat & (y == 1))), int(np.sum(~treat & (y == 0)))

    def r(k, n):
        return k / n if n >= max(min_cell, 1) else np.nan
    return {"sens": r(tp, tp + fn), "spec": r(tn, tn + fp), "ppv": r(tp, tp + fp), "npv": r(tn, tn + fn),
            "nb": (tp - fp * t / (1 - t)) / len(y)}


def ici_logit(y, s, df=4):
    """ICI, E50, E90 for predictions given on the LOGIT scale, so no probability is clipped (the censoring repair
    carries through). Same smoother as calibration.integrated_calibration_index (natural cubic spline of logit p)."""
    from patsy import dmatrix
    y, s = np.asarray(y, int), np.asarray(s, float)
    fit, _ = C._glm_logit(y, np.asarray(dmatrix(f"cr(x, df={df}, constraints='center')", {"x": s})))
    err = np.abs(np.asarray(fit.mu) - special.expit(s))
    return float(err.mean()), float(np.median(err)), float(np.percentile(err, 90))


def metrics(y, p, t_you, min_cell=MIN):
    """Every T1/T2 quantity for one condition. Calibration measures use the Phase 4 clip (1e-6)."""
    y, p = np.asarray(y, int), np.asarray(p, float)
    pc = P4._c(p)
    cal = C.calibration_intercept_and_slope(y, pc)
    ici = C.integrated_calibration_index(y, pc)
    d = {"n": len(y), "events": int(y.sum()), "prevalence": float(y.mean()), "mean_predicted": float(p.mean()),
         "auroc": float(roc_auc_score(y, pc)), "citl": cal.intercept.value,
         "cal_a": cal.slope.details.get("slope_model_intercept", np.nan), "cal_b": cal.slope.value,
         "ici": ici.value, "e50": ici.details.get("E50", np.nan), "e90": ici.details.get("E90", np.nan),
         "ece_width10": C.expected_calibration_error(y, pc, 10, "equal_width").value,
         "ece_mass10": C.expected_calibration_error(y, pc, 10, "equal_mass").value,
         "brier": C.brier_score(y, pc).value, "scaled_brier": C.brier_skill_score(y, pc).value}
    for k, r in (("citl", cal.intercept), ("cal_b", cal.slope)):  # Wald CIs (the pre-specified interval for a and b)
        d[f"{k}__wlo"], d[f"{k}__whi"] = r.details.get("ci_low", np.nan), r.details.get("ci_high", np.nan)
    a, se = d["cal_a"], cal.slope.details.get("slope_model_intercept_se", np.nan)
    d["cal_a__wlo"], d["cal_a__whi"] = a - 1.959964 * se, a + 1.959964 * se
    for tl in TLAB:
        t = t_you if tl == "youden" else float(tl)
        d.update({f"{m}_{tl}": v for m, v in threshold_metrics(y, p, t, min_cell).items()})
    return d


def evaluate(ys, ps, yt, pt, pr, t_you, delta=None, min_cell=MIN):
    """All conditions and paired contrasts on one (possibly resampled) source/target pair.
    C: logit(p) + delta, delta = logit(prev_target) - logit(prev_source): needs the target PREVALENCE only, no
    individual target label (the Phase 4 attribution's prior correction). D: target recalibration cross-fitted over
    5 folds (Phase 4 comparator), held fixed per participant. Lin: in-sample Platt on the target (attribution)."""
    d = float(special.logit(yt.mean()) - special.logit(ys.mean())) if delta is None else delta
    pcor = special.expit(special.logit(P4._c(pt)) + d)
    out = {"contrast|delta_prior": d}
    for k, (y, p) in {"A": (ys, ps), "B": (yt, pt), "C": (yt, pcor), "D": (yt, pr)}.items():
        out.update({f"{k}|{m}": v for m, v in metrics(y, p, t_you, min_cell).items()})
    plin = PlattScaling(clip_eps=P4.CLIPP).fit(yt, P4._c(pt)).apply(P4._c(pt))
    out["Lin|ici"] = C.integrated_calibration_index(yt, P4._c(plin)).value
    g = lambda k, m: out[f"{k}|{m}"]  # noqa: E731
    out["contrast|d_auroc_B_minus_A"] = g("B", "auroc") - g("A", "auroc")
    out["contrast|ici_reduction_B_to_C"] = g("B", "ici") - g("C", "ici")
    out["contrast|ici_reduction_B_to_C_fraction"] = 1 - g("C", "ici") / g("B", "ici")
    for tl in TLAB:
        out[f"contrast|bf_per1000_BvC_{tl}"] = 1000 * (g("C", f"nb_{tl}") - g("B", f"nb_{tl}"))
        out[f"contrast|bf_per1000_BvD_{tl}"] = 1000 * (g("D", f"nb_{tl}") - g("B", f"nb_{tl}"))
    return out


def make_idx(n_s, n_t, n_boot, seed=SEED):
    """Participant-level, unstratified resampling of source and target independently (prevalence varies)."""
    rng = np.random.default_rng(seed)
    return [(rng.integers(0, n_s, n_s), rng.integers(0, n_t, n_t)) for _ in range(n_boot)]


def _quiet(fn, *a):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return fn(*a)
        except Exception:  # noqa: BLE001 - a failed resample is counted (n_boot_failed), never hidden
            return {}


def boot(fn, idx, n_jobs):
    chunks = np.array_split(np.arange(len(idx)), max(1, n_jobs * 4))
    res = Parallel(n_jobs=n_jobs)(delayed(lambda ch: [_quiet(fn, *idx[i]) for i in ch])(ch) for ch in chunks)
    return pd.DataFrame([r for part in res for r in part]).reindex(range(len(idx)))


def summarise(point, draws, label_fn, extra):
    rows = []
    for key, v in point.items():
        if "__w" in key:
            continue
        cond, metric = key.split("|")
        col = draws[key] if key in draws else pd.Series(dtype=float)
        ok = col[np.isfinite(col.astype(float))]
        lo, hi = (np.quantile(ok, [0.025, 0.975]) if len(ok) and metric not in ("n", "events") else (np.nan, np.nan))
        lab, why = label_fn(cond, metric)
        rows.append({**extra, "condition": cond, "condition_label": COND[cond], "metric": metric, "estimate": v,
                     "ci_low": lo, "ci_high": hi, "ci_method": "participant bootstrap percentile" if len(ok) else "",
                     "n_boot_failed": int(len(draws) - len(ok)) if metric not in ("n", "events") else np.nan,
                     "wald_ci_low": point.get(f"{key}__wlo", np.nan), "wald_ci_high": point.get(f"{key}__whi", np.nan),
                     "label": lab, "label_basis": why})
    return rows


PRE_TRANSFER = {("A", "auroc"), ("B", "auroc"), ("A", "cal_a"), ("A", "cal_b"), ("B", "cal_a"), ("B", "cal_b"),
                ("B", "ici"), ("C", "ici"), ("Lin", "ici"), ("contrast", "delta_prior"),
                ("contrast", "d_auroc_B_minus_A")} | {(c, f"nb_{t}") for c in "BD" for t in ("0.1", "0.2", "0.3")} \
    | {("contrast", f"bf_per1000_BvD_{t}") for t in ("0.1", "0.2", "0.3")}


def transfer_label(direction):
    def f(cond, metric):
        if (cond, metric) in PRE_TRANSFER:
            why = "amendment v2.1 section 5" if direction == "India_to_Italy" else \
                "plan v2 section 1 (India <-> Italy); measures as v2.1 section 5, first executed in Phase 11c"
            return PRE, why + ("; bootstrap CI is a Phase 11c addition" if metric not in ("cal_a", "cal_b") else
                               "; Wald CI pre-specified, bootstrap CI added")
        if metric in ("n", "events", "prevalence", "mean_predicted"):
            return PRE, "descriptive"
        return EXP, "not in amendment v2.1 section 5 (Phase 11c PI request)"
    return f


# ------------------------------------------------------------------------------------------------ transfer
def _direction(F, cols, src_c, tgt_c):
    src, tgt = F[F.cohort == src_c], F[F.cohort == tgt_c]
    Xs, Xt, ys, yt = src[cols].to_numpy(float), tgt[cols].to_numpy(float), src.y.to_numpy(), tgt.y.to_numpy()
    mdl, platt, ps = _fit_calibrated(P4.model, Xs, ys, 5, SEED)
    pt = platt.apply(mdl.predict_proba(Xt)[:, 1])
    from sklearn.model_selection import StratifiedKFold
    pr = np.full(len(yt), np.nan)
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=SEED).split(pt, yt):
        pr[te] = PlattScaling(clip_eps=P4.CLIPP).fit(yt[tr], pt[tr]).apply(pt[te])
    raw_s, _ = _oof(P4.model, Xs, ys, 5, SEED)
    raw_t = mdl.predict_proba(Xt)[:, 1]
    return dict(src=src, tgt=tgt, ys=ys, yt=yt, ps=ps, pt=pt, pr=pr, raw_s=raw_s, raw_t=raw_t, platt=platt.params)


def reproduction_check(fw):
    """STEP 0.3: regenerated India -> Italy point estimates against the logged Phase 4 pilot."""
    logged = pd.read_csv(config.TABLES / "phase4p_pilot_metrics.csv").set_index("set")
    m131 = (fw["tgt"].italy_batch == "Italy_1_31").to_numpy()
    sets = {"India_source_out_of_fold": (fw["ys"], fw["ps"]), "Italy_pooled_target_PRIMARY": (fw["yt"], fw["pt"]),
            "Italy_1_31_target_SENSITIVITY": (fw["yt"][m131], fw["pt"][m131])}
    rows = []
    for name, (y, p) in sets.items():
        pc = P4._c(p)
        cs = C.calibration_intercept_and_slope(y, pc).slope
        new = {"auroc": roc_auc_score(y, pc), "calibration_intercept": cs.details["slope_model_intercept"],
               "calibration_slope": cs.value}
        for k, v in new.items():
            tol = 0.005 if k == "auroc" else 0.02
            old = float(logged.loc[name, k])
            rows.append({"set": name, "quantity": k, "logged_phase4": old, "regenerated": v, "abs_diff": abs(v - old),
                         "tolerance": tol, "pass": abs(v - old) <= tol})
    return pd.DataFrame(rows)


def calibration_curves(y, p, idx_pos, idx, n_jobs, name):
    """Smoothed (spline) calibration curve on a grid over the 1st-99th percentile of p, with a 95% bootstrap band
    (same resamples as the metrics), plus equal-mass binned points with bins < MIN_CELL suppressed."""
    pc = P4._c(p)
    grid = np.linspace(*np.percentile(pc, [1, 99]), 60)
    _, pred, _ = C._smooth_curve(y, pc, "spline", 4, 0.75, None)

    def one(*ix):
        i = ix[idx_pos]
        _, pr_, _ = C._smooth_curve(y[i], pc[i], "spline", 4, 0.75, None)
        return {f"g{j}": v for j, v in enumerate(pr_(grid))}
    D = boot(one, idx, n_jobs)
    band = np.nanquantile(D[[f"g{j}" for j in range(len(grid))]].to_numpy(float), [0.025, 0.975], axis=0)
    sm = pd.DataFrame({"kind": "smoothed", "set": name, "pred": grid, "obs": pred(grid), "ci_low": band[0],
                       "ci_high": band[1]})
    bn = C.reliability_curve(y, pc, n_bins=10, binning="equal_mass")["binned"].rename(
        columns={"mean_pred": "pred", "obs_rate": "obs"}).assign(kind="binned_equal_mass_10", set=name)
    return pd.concat([sm, bn], ignore_index=True)


def score_quantiles(name, domain, y, p):
    rows = []
    for cls in (0, 1):
        v = np.asarray(p)[np.asarray(y) == cls]
        q = np.percentile(v, [5, 25, 50, 75, 95]) if len(v) >= MIN else [np.nan] * 5
        rows.append({"score": name, "domain": domain, "class": "anaemic" if cls else "not anaemic",
                     "n": len(v) if len(v) >= MIN else f"<{MIN}", **dict(zip(("p05", "p25", "p50", "p75", "p95"), q))})
    return rows


def transfer(a):
    from pallorshift.evaluation.bootstrap import paired_bootstrap_difference as pbd
    TAB.mkdir(parents=True, exist_ok=True)
    PRIV.mkdir(parents=True, exist_ok=True)
    lab = P4.labelled("eyes_defy")
    F = pd.read_csv(config.DATA_PROCESSED / "phase4p_features_eyes_defy.csv", low_memory=False)
    F = F[F.perturbation == "none"].merge(lab[["participant", "y", "cohort", "italy_batch"]], on="participant")
    cols = P4.CH.chromatic_columns(F.columns)
    fw = _direction(F, cols, "India", "Italy")

    rep = reproduction_check(fw)
    rep.assign(source=f"{SCRIPT} transfer; logged: results/tables/phase4p_pilot_metrics.csv @ 167e706").to_csv(
        TAB / "reproduction_check.csv", index=False)
    print(rep.to_string())
    if not rep["pass"].all():
        raise SystemExit("REPRODUCTION CHECK FAILED: regenerated pilot does not match the logged Phase 4 values. STOP.")

    bw = _direction(F, cols, "Italy", "India")
    pd.concat([pd.DataFrame({"participant": d["src"].participant, "role": "source_oof", "y": d["ys"], "p": d["ps"],
                             "raw": d["raw_s"], "direction": name}) for name, d in
               (("India_to_Italy", fw), ("Italy_to_India", bw))] +
              [pd.DataFrame({"participant": d["tgt"].participant, "role": "target", "y": d["yt"], "p": d["pt"],
                             "p_recal_crossfit": d["pr"], "raw": d["raw_t"], "italy_batch": d["tgt"].italy_batch,
                             "direction": name}) for name, d in (("India_to_Italy", fw), ("Italy_to_India", bw))]
              ).to_csv(PRIV / "transfer_predictions.csv", index=False)  # participant-level: git-ignored

    t1, t3, t4, curves, dcs, quant = [], [], [], [], [], []
    tag = f"{SCRIPT} transfer @ {commit()}; input data/processed/phase4p_features_eyes_defy.csv"
    for name, d in (("India_to_Italy", fw), ("Italy_to_India", bw)):
        t_you = youden_threshold(d["ps"], d["ys"], positive_below=False)
        point = evaluate(d["ys"], d["ps"], d["yt"], d["pt"], d["pr"], t_you)
        idx = make_idx(len(d["ys"]), len(d["yt"]), a.n_boot)
        fn = (lambda ys, ps, yt, pt, pr, t: lambda i, j: evaluate(ys[i], ps[i], yt[j], pt[j], pr[j], t, min_cell=1))(
            d["ys"], d["ps"], d["yt"], d["pt"], d["pr"], t_you)
        draws = boot(fn, idx, a.n_jobs)
        rows = summarise(point, draws, transfer_label(name), {"direction": name, "youden_threshold_home": t_you})
        # pre-specified AUROC change exactly as Phase 4: bootstrap stratified by domain x class
        yy, pp = np.r_[d["ys"], d["yt"]], np.r_[d["ps"], d["pt"]]
        dom = np.r_[np.zeros(len(d["ys"])), np.ones(len(d["yt"]))]
        dau = pbd(lambda y_, p_, d_: P4.m_auroc(y_[d_ == 1], p_[d_ == 1]),
                  lambda y_, p_, d_: P4.m_auroc(y_[d_ == 0], p_[d_ == 0]), yy, pp, dom, n_resamples=a.n_boot,
                  seed=SEED, strata=dom * 2 + yy)
        rows.append({"direction": name, "youden_threshold_home": t_you, "condition": "contrast",
                     "condition_label": COND["contrast"], "metric": "d_auroc_B_minus_A_phase4_stratified",
                     "estimate": dau.point, "ci_low": dau.lower, "ci_high": dau.upper,
                     "ci_method": "paired bootstrap stratified by domain x class (Phase 4 / v2.1 section 5)",
                     "n_boot_failed": dau.n_failed, "label": PRE, "label_basis": "amendment v2.1 section 5" if
                     name == "India_to_Italy" else "plan v2 section 1; first executed in Phase 11c"})
        for r in rows:
            r["source"] = tag
        t1 += rows
        # attribution (Wald CIs, the pre-specified intervals) + waterfall
        att = attribute_shift(d["yt"], P4._c(d["pt"]), d["ys"], P4._c(d["ps"]), seed=SEED)
        comp = att["components"].assign(direction=name, target="pooled", label=PRE, ci_method="Wald (attribute_shift)")
        t3.append(comp)
        t3.append(pd.DataFrame([{"direction": name, "target": "pooled", "component": "waterfall", "quantity": k,
                                 "value": v, "label": PRE, "ci_method": "point (attribute_shift)"}
                                for k, v in att["waterfall"].items()] +
                               [{"direction": name, "target": "pooled", "component": "residual",
                                 "quantity": "residual_null_p", "value": att["residual_null_p"], "label": PRE,
                                 "ci_method": "parametric bootstrap, 200 replicates"}]))
        # curves, decision curves, score quantiles
        pcor = special.expit(special.logit(P4._c(d["pt"])) + point["contrast|delta_prior"])
        for cname, (yv, pv, pos) in {"A": (d["ys"], d["ps"], 0), "B": (d["yt"], d["pt"], 1), "C": (d["yt"], pcor, 1),
                                      "D": (d["yt"], d["pr"], 1)}.items():
            curves.append(calibration_curves(yv, pv, pos, idx, a.n_jobs, cname).assign(direction=name))
        thr = np.round(np.arange(0.05, 0.5001, 0.01), 2)
        for cname, pv in (("B", d["pt"]), ("C", pcor), ("D", d["pr"])):
            dcs.append(decision_curve(d["yt"], pv, thr).assign(condition=cname, direction=name))
        src_dom, tgt_dom = ("India", "Italy") if name == "India_to_Italy" else ("Italy", "India")
        quant += score_quantiles("deployed calibrated risk", f"{src_dom} (home, out-of-fold)", d["ys"], d["ps"])
        quant += score_quantiles("deployed calibrated risk", f"{tgt_dom} (transferred)", d["yt"], d["pt"])
        quant += score_quantiles("raw model probability (before Platt; ADDED diagnostic)",
                                 f"{src_dom} (home, out-of-fold)", d["ys"], d["raw_s"])
        quant += score_quantiles("raw model probability (before Platt; ADDED diagnostic)", f"{tgt_dom} (transferred)",
                                 d["yt"], d["raw_t"])
        for q in quant[-8:]:
            q["direction"] = name
        if name != "India_to_Italy":
            continue
        # Italy strata (v2.1 Decision 2): same deployed predictions; C uses the POOLED Italy correction (one site-level
        # correction, as deployment would apply it), D the pooled cross-fitted recalibration restricted to the stratum
        for b in ("Italy_1_31", "Italy_32_123"):
            m = (d["tgt"].italy_batch == b).to_numpy()
            yb = d["yt"][m]
            base = {"direction": name, "stratum": b, "n": int(m.sum()),
                    "events": int(yb.sum()) if yb.sum() >= MIN else f"<{MIN}",
                    "non_events": int((1 - yb).sum()) if (1 - yb).sum() >= MIN else f"<{MIN}"}
            if yb.sum() < MIN or (1 - yb).sum() < MIN:
                pc_b = pcor[m]
                for cname, pv in (("B", d["pt"][m]), ("C", pc_b), ("D", d["pr"][m])):
                    t4.append({**base, "condition": cname, "condition_label": COND[cname], "metric": "mean_predicted",
                               "estimate": float(pv.mean()), "label": PRE, "label_basis": "v2.1 Decision 2"})
                t4.append({**base, "condition": "all", "metric": "ALL OTHER METRICS",
                           "label": PRE, "label_basis": f"NOT COMPUTABLE: fewer than {MIN} events or non-events"})
                continue
            delta = point["contrast|delta_prior"]
            pt_b, pr_b = d["pt"][m], d["pr"][m]
            pt_ = evaluate(d["ys"], d["ps"], yb, pt_b, pr_b, t_you, delta=delta)
            idx_b = make_idx(len(d["ys"]), len(yb), a.n_boot)
            fnb = (lambda ys, ps, yt, pt, pr, t, dl: lambda i, j: evaluate(ys[i], ps[i], yt[j], pt[j], pr[j], t, delta=dl,
                                                                            min_cell=1))(
                d["ys"], d["ps"], yb, pt_b, pr_b, t_you, delta)
            rows = summarise(pt_, boot(fnb, idx_b, a.n_jobs), transfer_label(name), base)
            for r in rows:
                r["label"], r["label_basis"] = (PRE if r["label"] == PRE else EXP), "v2.1 Decision 2 / " + r["label_basis"]
                r["source"] = tag
            t4 += [r for r in rows if r["condition"] != "A"]
            att_b = attribute_shift(yb, P4._c(pt_b), d["ys"], P4._c(d["ps"]), seed=SEED)
            t3.append(att_b["components"].assign(direction=name, target=b, label=PRE, ci_method="Wald (attribute_shift)"))
            t3.append(pd.DataFrame([{"direction": name, "target": b, "component": "waterfall", "quantity": k,
                                     "value": v, "label": PRE, "ci_method": "point (attribute_shift)"}
                                    for k, v in att_b["waterfall"].items()]))
    T1 = pd.DataFrame(t1)
    T1.to_csv(TAB / "T1_region_transfer.csv", index=False)
    clin = T1[T1.metric.str.match(r"^(sens|spec|ppv|npv|nb)_") | T1.metric.str.startswith("bf_per1000")]
    clin.to_csv(TAB / "T2_clinical_impact.csv", index=False)
    T3 = pd.concat(t3, ignore_index=True)
    # ICI reduction B -> C with its bootstrap CI (from T1, same resamples) appended to T3
    red = T1[T1.metric.isin(["ici_reduction_B_to_C", "ici_reduction_B_to_C_fraction"]) | ((T1.metric == "ici") &
             T1.condition.isin(["B", "C", "Lin", "D"]))]
    T3 = pd.concat([T3, red.rename(columns={"metric": "quantity", "estimate": "value"}).assign(
        component="ici_bootstrap", target="pooled")[["direction", "target", "component", "condition", "quantity",
                                                      "value", "ci_low", "ci_high", "ci_method", "label"]]],
                   ignore_index=True)
    T3["source"] = tag
    T3.to_csv(TAB / "T3_intercept_decomposition.csv", index=False)
    pd.DataFrame(t4).to_csv(TAB / "T4_italy_strata.csv", index=False)
    pd.concat(curves).assign(label=EXP, source=tag).to_csv(TAB / "F2_calibration_curves.csv", index=False)
    pd.concat(dcs).assign(label=EXP, source=tag).to_csv(TAB / "F4_decision_curves.csv", index=False)
    pd.DataFrame(quant).assign(source=tag).to_csv(TAB / "F6_score_quantiles.csv", index=False)
    pd.DataFrame([{"direction": n, **{f"platt_{k}": v for k, v in d["platt"].items()},
                   "raw_auroc_source_oof": roc_auc_score(d["ys"], d["raw_s"]),
                   "raw_auroc_target": roc_auc_score(d["yt"], d["raw_t"]), "label": EXP + " (ADDED diagnostic)",
                   "source": tag} for n, d in (("India_to_Italy", fw), ("Italy_to_India", bw))]).to_csv(
        TAB / "transfer_raw_score_diagnostic.csv", index=False)
    print(T1[T1.condition.isin(["A", "B", "contrast"])][["direction", "condition", "metric", "estimate", "ci_low",
                                                         "ci_high"]].round(3).to_string())


# ------------------------------------------------------------------------------------------------ dose-response
def _dose_stats(y, s, sr, groups, n_boot, seed=SEED):
    """Per-resample stats on the uncensored logit s; resamples identical to Phase 4's (strata = label, seed 42)."""
    from pallorshift.evaluation.bootstrap import _indices
    rng = np.random.default_rng(seed)

    def st(i):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                a, b = DEC.logistic_ab(y[i], s[i])
                ici = ici_logit(y[i], s[i])[0]
                r = {"auroc": roc_auc_score(y[i], s[i]), "a": a, "b": b, "ici": ici}
                for t in (0.1, 0.2, 0.3):
                    r[f"nbf_{t}"] = 1000 * (net_benefit(y[i], special.expit(sr[i]), t) -
                                            net_benefit(y[i], special.expit(s[i]), t))
                return r
            except Exception:  # noqa: BLE001 - counted as failed
                return {}
    point = st(np.arange(len(y)))
    a, b, se_a, se_b = DEC.logistic_ab(y, s, se=True)
    point.update({"a_wlo": a - 1.959964 * se_a, "a_whi": a + 1.959964 * se_a, "b_wlo": b - 1.959964 * se_b,
                  "b_whi": b + 1.959964 * se_b})
    draws = pd.DataFrame([st(_indices(len(y), groups, rng)) for _ in range(n_boot)])
    return point, draws.reindex(columns=["auroc", "a", "b", "ici", "nbf_0.1", "nbf_0.2", "nbf_0.3"])


def dose(a):
    import phase8_1_repairs as P81
    TAB.mkdir(parents=True, exist_ok=True)
    PRIV.mkdir(parents=True, exist_ok=True)
    logged8 = pd.read_csv(config.TABLES / "phase8_1_phase4_repaired.csv")
    logged4 = pd.read_csv(config.TABLES / "phase4p_dose_response.csv")
    out, reps = [], []
    for ds in ("eyes_defy", "girija"):
        lab, F, cols = P81.frame(ds)
        base = F[F.perturbation == "none"].set_index("participant").loc[lab.participant]
        parts = []
        for k in sorted(lab.fold.unique()):  # Phase 8.1 repair 1: the Phase 4 fold procedure, uncensored logit
            tr = base[base.fold != k]
            mdl, platt, _ = _fit_calibrated(P4.model, tr[cols].to_numpy(float), tr.y.to_numpy(), 5, SEED)
            te = F[F.participant.isin(set(lab.participant[lab.fold == k]))]
            parts.append(te[["participant", "perturbation", "level", "magnitude", "y", "fold"]].assign(
                s=platt.params["a"] + platt.params["b"] * mdl.decision_function(te[cols].to_numpy(float))))
        R = pd.concat(parts, ignore_index=True)
        R["s_recal"] = np.nan  # cross-fitted logistic recalibration of each condition, on the logit (no clip)
        for _, g in R.groupby(["perturbation", "level"]):
            for k in g.fold.unique():
                fit, ap = g[g.fold != k], g[g.fold == k]
                a_, b_ = DEC.logistic_ab(fit.y.to_numpy(), fit.s.to_numpy())
                R.loc[ap.index, "s_recal"] = a_ + b_ * ap.s.to_numpy()
        R.to_csv(PRIV / f"dose_scores_{ds}.csv", index=False)  # participant-level: git-ignored
        order = lab.participant.to_numpy()
        conds = [(p, l, g.set_index("participant").loc[order]) for (p, l), g in
                 R.groupby(["perturbation", "level"], sort=False)]
        # reproduction check against the Phase 8.1 repaired point estimates
        for p, l, g in conds:
            aa, bb = DEC.logistic_ab(g.y.to_numpy(), g.s.to_numpy())
            ref = logged8[(logged8.dataset == ds) & (logged8.perturbation == p) & (logged8.level == l)].iloc[0]
            reps.append({"dataset": ds, "perturbation": p, "level": l,
                         "d_auroc": abs(roc_auc_score(g.y, g.s) - ref.auroc_new), "d_a": abs(aa - ref.intercept_new),
                         "d_b": abs(bb - ref.slope_new)})
        y = conds[0][2].y.to_numpy()
        groups = [np.flatnonzero(y == v) for v in np.unique(y)]
        res = Parallel(n_jobs=a.n_jobs)(delayed(_dose_stats)(g.y.to_numpy(), g.s.to_numpy(), g.s_recal.to_numpy(),
                                                             groups, a.n_boot) for _, _, g in conds)
        p0, d0 = next(r for (p, _, _), r in zip(conds, res) if p == "none")
        for (p, l, g), (pt, dr) in zip(conds, res):
            row = {"dataset": ds, "perturbation": p, "level": l, "magnitude": float(g.magnitude.iloc[0]), "n": len(g),
                   "events": int(g.y.sum())}
            for k in ("auroc", "a", "b", "ici"):
                ok = dr[k].dropna()
                dd = (dr[k] - d0[k]).dropna()
                row.update({k: pt[k], f"{k}_ci_low": ok.quantile(0.025), f"{k}_ci_high": ok.quantile(0.975),
                            f"d_{k}": pt[k] - p0[k], f"d_{k}_ci_low": dd.quantile(0.025) if p != "none" else 0.0,
                            f"d_{k}_ci_high": dd.quantile(0.975) if p != "none" else 0.0})
            row.update({"a_wald_ci_low": pt["a_wlo"], "a_wald_ci_high": pt["a_whi"], "b_wald_ci_low": pt["b_wlo"],
                        "b_wald_ci_high": pt["b_whi"]})
            for t in (0.1, 0.2, 0.3):
                ok = dr[f"nbf_{t}"].dropna()
                row.update({f"nb_forgone_per1000_t{t}": pt[f"nbf_{t}"], f"nb_forgone_per1000_t{t}_ci_low":
                            ok.quantile(0.025), f"nb_forgone_per1000_t{t}_ci_high": ok.quantile(0.975)})
            row["n_boot_failed"] = int(dr.auroc.isna().sum())
            out.append(row)
    T6 = pd.DataFrame(out)
    old = logged4[["dataset", "perturbation", "level", "auroc", "intercept", "slope", "ici", "feature_failures",
                   "benefit_forgone_t0.2"]].rename(columns={"auroc": "auroc_phase4_logged",
                                                            "intercept": "a_phase4_logged", "slope": "b_phase4_logged",
                                                            "ici": "ici_phase4_logged",
                                                            "benefit_forgone_t0.2": "nb_forgone_t0.2_phase4_logged"})
    old["nb_forgone_t0.2_phase4_logged"] *= 1000
    T6 = T6.merge(old, on=["dataset", "perturbation", "level"], how="left")
    T6["label"] = PRE
    T6["label_basis"] = ("amendment v2.1 section 4 (measures); level CIs and the logit-scale recalibration comparator "
                         "are Phase 11c additions; SINGLE FOLD DRAW (Phase 2 folds of record; fold-repeat not run)")
    T6["scope"] = np.where(T6.dataset == "girija", "MECHANISM only: donor-deferral cut, excluded from screening",
                           "Eyes-Defy, WHO sex-specific label; mechanism, not screening accuracy")
    T6["source"] = (f"{SCRIPT} dose @ {commit()}; inputs data/processed/phase4p_features_<ds>.csv, Phase 2 folds; "
                    "uncensored deployed logit (D-042); checked against phase8_1_phase4_repaired.csv @ 19d7aa9")
    T6.to_csv(TAB / "T6_dose_response.csv", index=False)
    rp = pd.DataFrame(reps)
    rp.to_csv(TAB / "reproduction_check_dose.csv", index=False)
    print("dose reproduction max |diff|:", rp[["d_auroc", "d_a", "d_b"]].max().to_dict())
    if not ((rp.d_auroc <= 0.005) & (rp.d_a <= 0.02) & (rp.d_b <= 0.02)).all():
        raise SystemExit("DOSE REPRODUCTION CHECK FAILED against phase8_1_phase4_repaired.csv. STOP.")


# ------------------------------------------------------------------------------------------------ Collings
def collings(a):
    import phase9_collings as P9
    TAB.mkdir(parents=True, exist_ok=True)
    d = P9.load()
    lx, ip, y = d.lx5.to_numpy(float), d.iph.to_numpy(float), d.y.to_numpy()

    def icis(l, i, yy):
        be = P9.fit_lx5(l, yy)
        return {dev: C.integrated_calibration_index(yy, special.expit(be[0] + be[1] * x)).value
                for dev, x in (("lx5", l), ("iph", i))}
    pt = icis(lx, ip, y)
    idx = np.random.default_rng(SEED).integers(0, len(d), (a.n_boot, len(d)))  # Phase 9's resamples
    dr = pd.DataFrame([_quiet(icis, lx[i], ip[i], y[i]) for i in idx])
    mod = pd.read_csv(config.TABLES / "phase9_collings_model.csv").set_index("statistic")
    thr = pd.read_csv(config.TABLES / "phase9_collings_threshold.csv")
    agr = pd.read_csv(config.TABLES / "phase9_collings_agreement.csv")
    agr = agr[agr.ci_method == "bootstrap percentile"].set_index("statistic")
    src9 = "results/tables/phase9_collings_{}.csv (scripts/phase9_collings.py, commit 80f07db)"
    rows = []
    for dev, nm in (("lx5", "Panasonic LX5 (source)"), ("iph", "iPhone 5S (transferred)")):
        for st, lab in (("auroc", "AUROC (model-free, lower EI = paler)"),
                        ("cal_intercept_joint", "calibration intercept a (joint), LX5 model"),
                        ("cal_slope", "calibration slope b, LX5 model"), ("citl", "calibration-in-the-large, LX5 model")):
            r = mod.loc[f"{dev}_{st}"]
            rows.append({"device": nm, "quantity": lab, "estimate": r.estimate, "ci_low": r.ci_low,
                         "ci_high": r.ci_high, "ci_method": "bootstrap percentile, LX5 model refitted per resample",
                         "label": PRE, "label_basis": "Claim 3 registration section 10 (D-100); supporting for Claim 1",
                         "source": src9.format("model")})
        ok = dr[dev].dropna()
        rows.append({"device": nm, "quantity": "ICI, LX5 model", "estimate": pt[dev], "ci_low": ok.quantile(0.025),
                     "ci_high": ok.quantile(0.975), "ci_method": "bootstrap percentile, LX5 model refitted per resample",
                     "label": EXP, "label_basis": "missing from Phase 9 outputs; recomputed in Phase 11c",
                     "source": f"{SCRIPT} collings @ {commit()}; input data/raw/collings (CC0, tabular)"})
    for _, r in thr.iterrows():
        for m in ("sens", "spec"):
            rows.append({"device": r.device, "quantity": f"{m} at {r.threshold_source} (EI < {r.threshold:.2f})",
                         "estimate": r[m], "ci_low": r[f"{m}_ci_low"], "ci_high": r[f"{m}_ci_high"],
                         "ci_method": "Wilson", "label": PRE if "own" not in r.threshold_source else EXP,
                         "label_basis": "Claim 3 registration section 10; LX5 threshold chosen IN-SAMPLE (apparent)",
                         "source": src9.format("threshold")})
    for st, lab in (("ratio_iph_over_lx5", "device-mean ratio iPhone / LX5"), ("mean_lx5", "mean EI LX5"),
                    ("mean_iph", "mean EI iPhone"), ("icc_a1", "ICC(A,1)"), ("icc_c1", "ICC(C,1)"),
                    ("spearman", "Spearman rho")):
        r = agr.loc[st]
        rows.append({"device": "both", "quantity": lab, "estimate": r.estimate, "ci_low": r.ci_low,
                     "ci_high": r.ci_high, "ci_method": "bootstrap percentile", "label": PRE,
                     "label_basis": "Claim 3 registration section 10", "source": src9.format("agreement")})
    T5 = pd.DataFrame(rows).assign(n=len(d), events=int(y.sum()))
    T5.to_csv(TAB / "T5_collings_device_shift.csv", index=False)
    # calibration curves of the LX5 model on both devices (5 equal-mass bins: 10 would leave bins < 10)
    be = P9.fit_lx5(lx, y)
    cv = []
    for dev, x in (("lx5", lx), ("iph", ip)):
        p = special.expit(be[0] + be[1] * x)
        rc = C.reliability_curve(y, p, n_bins=5, binning="equal_mass")
        cv.append(rc["binned"].assign(kind="binned_equal_mass_5", device=dev))
        cv.append(rc["smoothed"].rename(columns={"smoothed_obs": "obs"}).assign(kind="smoothed", device=dev))
    pd.concat(cv).rename(columns={"mean_pred": "pred", "obs_rate": "obs"}).assign(
        label=EXP, source=f"{SCRIPT} collings @ {commit()}").to_csv(TAB / "F7_collings_calibration_curves.csv",
                                                                       index=False)
    print(T5.round(3).to_string())


# ------------------------------------------------------------------------------------------------ figures
PAL = {"A": "#0072B2", "B": "#D55E00", "C": "#009E73", "D": "#CC79A7"}  # Okabe-Ito; validated, + marker shapes
MK = {"A": "o", "B": "s", "C": "^", "D": "D"}


def _save(fig, name):
    from pallorshift.utils.figures import save_figure
    save_figure(fig, name, contains_imagery=False, directory=FIG)


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="both", color="#e5e5e5", lw=0.5)
    ax.set_axisbelow(True)


def _ci(ax, x, e, lo, hi, color, marker="o", horizontal=False, ms=7):
    """Point plus its CI drawn as a line (a percentile CI need not contain the point, e.g. ICI near its floor)."""
    x, e, lo, hi = (np.atleast_1d(np.asarray(v, float)) for v in (x, e, lo, hi))
    for xi, l, h in zip(x, lo, hi):
        if np.isfinite(l) and np.isfinite(h):
            ax.plot([l, h], [xi, xi], color=color, lw=1.2) if horizontal else ax.plot([xi, xi], [l, h], color=color, lw=1.2)
    ax.plot(*((e, x) if horizontal else (x, e)), marker=marker, color=color, ms=ms, ls="none")


def _t1(T1, direction, cond, metric):
    r = T1[(T1.direction == direction) & (T1.condition == cond) & (T1.metric == metric)].iloc[0]
    return r.estimate, r.ci_low, r.ci_high


def figures(a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    FIG.mkdir(parents=True, exist_ok=True)
    T1 = pd.read_csv(TAB / "T1_region_transfer.csv")
    T3 = pd.read_csv(TAB / "T3_intercept_decomposition.csv")
    T5 = pd.read_csv(TAB / "T5_collings_device_shift.csv")
    T6 = pd.read_csv(TAB / "T6_dose_response.csv")
    Cv = pd.read_csv(TAB / "F2_calibration_curves.csv")
    DCv = pd.read_csv(TAB / "F4_decision_curves.csv")
    Q = pd.read_csv(TAB / "F6_score_quantiles.csv")
    fwd = "India_to_Italy"
    ne = lambda c: (int(_t1(T1, fwd, c, "n")[0]), int(_t1(T1, fwd, c, "events")[0]))  # noqa: E731

    # F1 ----------------------------------------------------------------------------------------------------------
    fig, ax = plt.subplots(2, 4, figsize=(12, 5.6))
    mets = [("auroc", "AUROC", 0.5), ("cal_a", "calibration intercept a (joint)", 0.0),
            ("cal_b", "calibration slope b", 1.0), ("ici", "ICI", 0.0)]
    (nA, eA), (nB, eB) = ne("A"), ne("B")
    for j, (m, lab, ref) in enumerate(mets):
        for i, c in enumerate("AB"):
            e, lo, hi = _t1(T1, fwd, c, m)
            if m in ("cal_a", "cal_b"):  # pre-specified Wald interval for a and b
                r = T1[(T1.direction == fwd) & (T1.condition == c) & (T1.metric == m)].iloc[0]
                lo, hi = r.wald_ci_low, r.wald_ci_high
            _ci(ax[0, j], i, e, lo, hi, PAL[c], MK[c], ms=8)
        ax[0, j].axhline(ref, color="grey", lw=0.8, ls=":")
        ax[0, j].set(xticks=[0, 1], xticklabels=[f"India, home\nn={nA}, ev={eA}", f"Italy, transf.\nn={nB}, ev={eB}"],
                     title=lab, xlim=(-0.6, 1.6))
        _style(ax[0, j])
    c5 = {"auroc": "AUROC (model-free, lower EI = paler)", "cal_a": "calibration intercept a (joint), LX5 model",
          "cal_b": "calibration slope b, LX5 model", "ici": "ICI, LX5 model"}
    ev5 = int(T5.events.iloc[0])
    for j, (m, lab, ref) in enumerate(mets):
        for i, (dev, c) in enumerate((("Panasonic LX5 (source)", "A"), ("iPhone 5S (transferred)", "B"))):
            r = T5[(T5.device == dev) & (T5.quantity == c5[m])].iloc[0]
            _ci(ax[1, j], i, r.estimate, r.ci_low, r.ci_high, PAL[c], MK[c], ms=8)
        ax[1, j].axhline(ref, color="grey", lw=0.8, ls=":")
        ax[1, j].set(xticks=[0, 1], xticklabels=[f"LX5 (source)\nn=94, ev={ev5}", f"iPhone 5S\nn=94, ev={ev5}"],
                     title=lab, xlim=(-0.6, 1.6))
        _style(ax[1, j])
    ax[0, 0].set_ylabel("Eyes-Defy region transfer\n(India → Italy)")
    ax[1, 0].set_ylabel("Collings paired devices\n(supporting)")
    fig.suptitle("Discrimination (AUROC) and calibration, home vs transferred; dotted = ideal (AUROC: chance). "
                 "Bars: 95% CI (a, b: Wald; others: bootstrap)", fontsize=9)
    fig.text(0.01, -0.03, "Row 1: the India model has no home discrimination (AUROC ≈ 0.5); HOME a, b are ≈ (0, 1) by "
             "construction (Platt fitted on these predictions). Row 2: Collings LX5 model on its own device is apparent "
             "(in-sample). PRE-SPECIFIED: AUROC, a, b, ICI (transfer); Collings AUROC/a/b; Collings ICI EXPLORATORY.",
             fontsize=7, wrap=True)
    fig.tight_layout()
    _save(fig, "F1_auroc_vs_calibration")
    plt.close(fig)

    # F2 ----------------------------------------------------------------------------------------------------------
    fig, ax = plt.subplots(2, 3, figsize=(12, 6), gridspec_kw={"height_ratios": [3, 1]}, sharex="col")
    for j, c in enumerate("ABC"):
        cv = Cv[(Cv.direction == fwd) & (Cv.set == c)]
        sm, bn = cv[cv.kind == "smoothed"], cv[cv.kind != "smoothed"]
        ax[0, j].plot([0, 1], [0, 1], color="grey", lw=0.8, ls=":")
        ax[0, j].fill_between(sm.pred, sm.ci_low, sm.ci_high, color=PAL[c], alpha=0.2, lw=0)
        ax[0, j].plot(sm.pred, sm.obs, color=PAL[c], lw=2)
        bn = bn[~bn.suppressed.astype(bool)]
        _ci(ax[0, j], bn.pred, bn.obs, bn.ci_low, bn.ci_high, PAL[c], MK[c], ms=5)
        n, e = ne(c)
        ax[0, j].set(xlim=(0, 1), ylim=(0, 1), title=f"{COND[c].split(' (')[0]}\nn={n}, events={e}",
                     ylabel="observed proportion" if j == 0 else None)
        _style(ax[0, j])
        q = Q[(Q.direction == fwd) & (Q.score == "deployed calibrated risk")]
        dom = "India (home, out-of-fold)" if c == "A" else "Italy (transferred)"
        q = q[q.domain == dom]
        shift = point_delta = None  # noqa: F841
        for k, (_, r) in enumerate(q.iterrows()):
            vals = [r.p05, r.p25, r.p50, r.p75, r.p95]
            if c == "C":  # corrected risk = expit(logit p + delta): map the quantiles through the same monotone shift
                dl = _t1(T1, fwd, "contrast", "delta_prior")[0]
                vals = list(special.expit(special.logit(np.clip(vals, 1e-6, 1 - 1e-6)) + dl))
            ax[1, j].plot([vals[0], vals[4]], [k, k], color="#555555", lw=1)
            ax[1, j].plot([vals[1], vals[3]], [k, k], color=PAL[c], lw=6, solid_capstyle="butt")
            ax[1, j].plot([vals[2]], [k], "|", color="black", ms=10)
        ax[1, j].set(yticks=[0, 1], yticklabels=["not anaemic", "anaemic"], ylim=(-0.6, 1.6),
                     xlabel="predicted risk")
        _style(ax[1, j])
    fig.suptitle("Calibration curves, India → Italy (spline, 95% bootstrap band; points: equal-mass deciles with "
                 "Wilson CI, bins < 10 suppressed). Lower panels: 5-25-50-75-95th percentiles of predicted risk",
                 fontsize=9)
    fig.text(0.01, -0.03, "EXPLORATORY figure. The India source Platt slope is ≈ 0, so every condition's predictions are near-constant and each curve collapses to a near-vertical segment: no calibration curve exists across a risk range. TRANSFERRED predictions span ≈ 0.67-0.75, so its spline is fitted over a "
             "narrow range and is unreliable (Phase 4 removed it for this reason); trust the binned points. "
             "Rug/histogram replaced by percentile summaries (no participant-level marks; cells < 10).", fontsize=7,
             wrap=True)
    fig.tight_layout()
    _save(fig, "F2_calibration_curves")
    plt.close(fig)

    # F3 ----------------------------------------------------------------------------------------------------------
    fm = [("auroc", "AUROC"), ("ece_width10", "ECE (10 equal-width bins)"), ("ici", "ICI"),
          ("citl", "calibration-in-the-large"), ("cal_b", "calibration slope b"), ("brier", "Brier score")]
    fig, ax = plt.subplots(1, 6, figsize=(14, 3.4), sharey=True)
    for j, (m, lab) in enumerate(fm):
        for i, c in enumerate("ABCD"):
            e, lo, hi = _t1(T1, fwd, c, m)
            _ci(ax[j], i, e, lo, hi, PAL[c], MK[c], horizontal=True)
        ax[j].set(title=lab, yticks=range(4), ylim=(3.5, -0.5))
        _style(ax[j])
    ax[0].set_yticklabels([f"{c}: {COND[c].split(' (')[0]}\nn={ne(c)[0]}, ev={ne(c)[1]}" for c in "ABCD"], fontsize=7)
    fig.suptitle("Metric panel, India → Italy (95% participant bootstrap CIs, B = 2,000)", fontsize=9)
    fig.text(0.01, -0.06, "ECE depends on prevalence (F2): India 71.6% vs Italy 18.9%, so ECE is not comparable between "
             "A and B-D. D is an oracle (uses target labels). PRE-SPECIFIED: AUROC A/B, ICI B/C; all other cells "
             "EXPLORATORY.", fontsize=7, wrap=True)
    fig.tight_layout()
    _save(fig, "F3_metric_forest")
    plt.close(fig)

    # F4 ----------------------------------------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    dc = DCv[DCv.direction == fwd]
    for c in "BCD":
        g = dc[dc.condition == c]
        ax.plot(g.threshold, g.nb_model, color=PAL[c], lw=2, label=COND[c].split(" (")[0], marker=MK[c], markevery=5)
    g = dc[dc.condition == "B"]
    ax.plot(g.threshold, g.nb_treat_all, color="black", lw=1, ls="--", label="treat all")
    ax.axhline(0, color="grey", lw=1, label="treat none")
    for t in (0.2, 0.3):
        ax.axvline(t, color="#999999", lw=0.8, ls=":")
    ax.set(xlabel="threshold probability", ylabel="net benefit", ylim=(-0.3, 0.25), xlim=(0.05, 0.5),
           title=f"Decision curves, Italy (n={ne('B')[0]}, events={ne('B')[1]}); 0.2 and 0.3 marked")
    ax.legend(fontsize=7, frameon=False)
    _style(ax)
    fig.text(0.01, -0.04, "Net benefit at 0.1/0.2/0.3 for B and D is PRE-SPECIFIED; the curves and C are EXPLORATORY. "
             "D is an oracle (cross-fitted recalibration with target labels).", fontsize=7, wrap=True)
    fig.tight_layout()
    _save(fig, "F4_decision_curves")
    plt.close(fig)

    # F5 ----------------------------------------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7, 4))
    qs = [("predicted_intercept_shift", "predicted prior\ncomponent", PAL["A"]),
          ("observed_intercept_shift", "observed\nintercept shift", PAL["B"]),
          ("unexplained_intercept_remainder", "unexplained\nremainder", "#777777")]
    tg = [("pooled", "Italy pooled"), ("Italy_1_31", "Italy 1-31 (sensitivity)")]
    for gi, (t, tl) in enumerate(tg):
        for k, (q, ql, col) in enumerate(qs):
            r = T3[(T3.direction == fwd) & (T3.target == t) & (T3.quantity == q)].iloc[0]
            x = gi * 4 + k
            ax.bar(x, r.value, color=col, width=0.8)
            _ci(ax, x, r.value, r.ci_low, r.ci_high, "black", "_", ms=1)
            ax.text(x, 0.15 if r.value < 0 else -0.35, ql, ha="center", fontsize=7)
        n_t = int(T3[(T3.direction == fwd) & (T3.target == t)].n_target.dropna().iloc[0])
        ax.text(gi * 4 + 1, 1.3, f"{tl}, n={n_t}", ha="center", fontsize=8)
    ax.axhline(0, color="black", lw=0.8)
    ax.set(xticks=[], ylabel="logit units", ylim=(-3.3, 1.6),
           title="Intercept decomposition, India → Italy (Wald 95% CI; PRE-SPECIFIED)")
    _style(ax)
    fig.text(0.01, -0.04, "Italy 32-123 not computable (< 10 events). The source model's predictions are near-constant, "
             "so recovering the prior component is close to arithmetic on prevalences (prior_art_v1 F6 caveat).",
             fontsize=7, wrap=True)
    fig.tight_layout()
    _save(fig, "F5_intercept_decomposition")
    plt.close(fig)

    # F6 ----------------------------------------------------------------------------------------------------------
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
    for j, sc in enumerate(["deployed calibrated risk", "raw model probability (before Platt; ADDED diagnostic)"]):
        q = Q[(Q.direction == fwd) & (Q.score == sc)].reset_index(drop=True)
        for k, r in q.iterrows():
            col = PAL["A"] if r.domain.startswith("India") else PAL["B"]
            ax[j].plot([r.p05, r.p95], [k, k], color="#555555", lw=1)
            ax[j].plot([r.p25, r.p75], [k, k], color=col, lw=7, solid_capstyle="butt")
            ax[j].plot([r.p50], [k], "|", color="black", ms=12)
        ax[j].set(yticks=range(len(q)), yticklabels=[f"{r.domain.split(' (')[0]} {r['class']} (n={r.n})"
                                                     for _, r in q.iterrows()],
                  xlabel="predicted probability", title=sc, ylim=(len(q) - 0.5, -0.5))
        _style(ax[j])
    fig.suptitle("Predicted-risk distributions by true class, India (home, out-of-fold) vs Italy (transferred): "
                 "5-25-50-75-95th percentiles", fontsize=9)
    fig.text(0.01, -0.05, "EXPLORATORY. The deployed (Platt) risk of the India model is near-constant (slope of the "
             "source Platt fit ≈ 0), so its ranking on Italy is set by the sign of that slope; the raw score ranks "
             "Italy in the opposite order (see transfer_raw_score_diagnostic.csv).", fontsize=7, wrap=True)
    fig.tight_layout()
    _save(fig, "F6_score_distributions")
    plt.close(fig)

    # F7 ----------------------------------------------------------------------------------------------------------
    import phase9_collings as P9
    d = P9.load()
    Cc = pd.read_csv(TAB / "F7_collings_calibration_curves.csv")
    fig, ax = plt.subplots(1, 3, figsize=(13, 4))
    ax[0].scatter(d.lx5, d.iph, s=14, c=np.where(d.y, PAL["B"], "#888888"), edgecolor="white", lw=0.5)
    lim = [min(d.lx5.min(), d.iph.min()) - 2, max(d.lx5.max(), d.iph.max()) + 2]
    ax[0].plot(lim, lim, color="grey", lw=0.8, ls=":")
    ratio = T5[T5.quantity == "device-mean ratio iPhone / LX5"].iloc[0]
    ax[0].set(xlabel="palpebral EI, Panasonic LX5", ylabel="palpebral EI, iPhone 5S",
              title=f"Device scatter (orange = Hb < 110 g/L, n={int(d.y.sum())});\nmean ratio "
                    f"{ratio.estimate:.2f} [{ratio.ci_low:.2f}, {ratio.ci_high:.2f}]")
    _style(ax[0])
    ax[1].plot([0, 1], [0, 1], color="grey", lw=0.8, ls=":")
    for dev, c, nm in (("lx5", "A", "LX5 (apparent)"), ("iph", "B", "iPhone 5S")):
        g = Cc[Cc.device == dev]
        sm, bn = g[g.kind == "smoothed"], g[g.kind != "smoothed"]
        ax[1].plot(sm.pred, sm.obs, color=PAL[c], lw=2, label=nm)
        bn = bn[~bn.suppressed.astype(bool)]
        _ci(ax[1], bn.pred, bn.obs, bn.ci_low, bn.ci_high, PAL[c], MK[c], ms=5)
    ax[1].set(xlim=(0, 1), ylim=(0, 1), xlabel="predicted risk (LX5 model)", ylabel="observed proportion",
              title=f"Calibration of the LX5 model, n=94, events={int(d.y.sum())}\n(5 equal-mass bins, Wilson CI)")
    ax[1].legend(fontsize=7, frameon=False)
    _style(ax[1])
    th = T5[T5.quantity.str.startswith(("sens", "spec"))].reset_index(drop=True)
    for k, r in th.iterrows():
        c = "A" if r.device == "lx5" else ("B" if "transferred" in r.quantity else "D")
        _ci(ax[2], k, r.estimate, r.ci_low, r.ci_high, PAL[c], MK[c], horizontal=True)
    ax[2].set(yticks=range(len(th)), yticklabels=[f"{r.device}: {r.quantity}" for _, r in th.iterrows()],
              xlim=(0, 1.05), ylim=(len(th) - 0.5, -0.5), title="Threshold transfer (Wilson 95% CI)")
    ax[2].tick_params(axis="y", labelsize=6)
    _style(ax[2])
    fig.suptitle("SUPPORTING: Collings et al. 2016 paired devices (published EI; one centre; 2013-era devices)", fontsize=9)
    fig.text(0.01, -0.05, "LX5 threshold chosen IN-SAMPLE (apparent); iPhone own-Youden row is descriptive. "
             "PRE-SPECIFIED (Claim 3 registration section 10) except the calibration curves (EXPLORATORY).",
             fontsize=7, wrap=True)
    fig.tight_layout()
    _save(fig, "F7_collings_device_shift")
    plt.close(fig)

    # F8 ----------------------------------------------------------------------------------------------------------
    ed = T6[T6.dataset == "eyes_defy"]
    types = [p for p in ed.perturbation.unique() if p != "none"]
    base = ed[ed.perturbation == "none"].iloc[0]
    fig, ax = plt.subplots(2, len(types), figsize=(2.1 * len(types), 5.2), sharey="row")
    for j, p in enumerate(types):
        g = pd.concat([base.to_frame().T, ed[ed.perturbation == p].sort_values("magnitude", key=abs)])
        x = np.arange(len(g))
        for i, (m, ref) in enumerate((("auroc", 0.5), ("b", 1.0))):
            lo = g[f"{m}_ci_low"].astype(float) if m == "auroc" else g["b_wald_ci_low"].astype(float)
            hi = g[f"{m}_ci_high"].astype(float) if m == "auroc" else g["b_wald_ci_high"].astype(float)
            ax[i, j].fill_between(x, lo, hi, color=PAL["A"], alpha=0.2, lw=0)
            ax[i, j].plot(x, g[m].astype(float), color=PAL["A"], marker="o", lw=2)
            ax[i, j].axhline(ref, color="grey", lw=0.8, ls=":")
            _style(ax[i, j])
        if p == "white_balance":
            for xx, (_, r) in zip(x, g.iterrows()):
                if r.level in ("beyond_2x", "beyond_3x"):
                    ax[0, j].annotate(f"{float(r.auroc):.3f}", (xx, float(r.auroc)), textcoords="offset points",
                                      xytext=(0, -14), ha="center", fontsize=7)
        ax[0, j].set_title(p.replace("_", " "), fontsize=8)
        ax[1, j].set_xticks(x, ["0"] + [str(v).replace("within_eyes_defy_1sd", "1SD").replace("eyes_defy_to_girija",
                                                                                                "ED→G")
                                        .replace("beyond_", "").replace("eyes_defy_and_girija_native_", "").replace("app_default_", "")
                                        .replace("small_", "").replace("handheld_", "").replace("phase3_alignment_search_", "")
                                        .replace("deg", "°") for v in g.level[1:]], rotation=60, fontsize=6)
        ax[0, j].set_xticks(x, [""] * len(x))
    ax[0, 0].set_ylabel("AUROC (bootstrap CI)")
    ax[1, 0].set_ylabel("calibration slope b (Wald CI)")
    fig.suptitle(f"SUPPORTING: Phase 4 perturbation dose-response, Eyes-Defy (n={int(base.n)}, events="
                 f"{int(base.events)}), censoring-repaired score; SINGLE FOLD DRAW", fontsize=9)
    fig.text(0.01, -0.03, "PRE-SPECIFIED (amendment v2.1 section 4). White balance 2×/3×: AUROC below 0.5 (ranking "
             "inverted). Slope axis clipped to [-1, 2] where CIs are wider.", fontsize=7, wrap=True)
    for j in range(len(types)):
        ax[1, j].set_ylim(-1, 2)
    fig.tight_layout()
    _save(fig, "F8_dose_response")
    plt.close(fig)
    print("figures written to", FIG)


# ------------------------------------------------------------------------------------------------ markdown copies
def _f(e, lo=np.nan, hi=np.nan, d=3):
    if e is None or (isinstance(e, float) and not np.isfinite(e)):
        return "n/a"
    if isinstance(e, str):
        return e
    s = f"{e:.{d}f}"
    return s + (f" [{lo:.{d}f}, {hi:.{d}f}]" if np.isfinite(lo) and np.isfinite(hi) else "")


def _md_table(T):
    """Markdown table without the optional tabulate dependency; floats to 3 decimals."""
    cell = lambda v: f"{v:.3f}" if isinstance(v, float) and np.isfinite(v) else ("" if isinstance(v, float) else str(v))  # noqa: E731
    return "\n".join(["| " + " | ".join(map(str, T.columns)) + " |", "|" + "---|" * len(T.columns)] +
                      ["| " + " | ".join(cell(v) for v in row) + " |" for row in T.itertuples(index=False)]) + "\n"


def markdown(a):
    head = lambda title, lines: [f"# {title}", ""] + [f"- {x}" for x in lines] + [""]  # noqa: E731
    T1 = pd.read_csv(TAB / "T1_region_transfer.csv")
    order = [m for m in T1.metric.unique()]
    for fname, title, sub in (("T1_region_transfer", "T1 Region transfer (Eyes-Defy)", None),
                              ("T2_clinical_impact", "T2 Clinical impact (thresholds 0.1/0.2/0.3/HOME Youden)", None)):
        T = pd.read_csv(TAB / f"{fname}.csv")
        L = head(title, [f"Source: {T.source.iloc[0]}", SCOPE,
                         "Label per cell: P = PRE-SPECIFIED, E = EXPLORATORY (basis in the CSV column label_basis).",
                         "CI: participant bootstrap percentile, B = 2,000, seed 42 (unstratified; source and target "
                         "resampled independently); a and b also carry the pre-specified Wald CI in the CSV.",
                         "Thresholds: positive if predicted risk ≥ t; PPV/NPV/sens/spec with denominator < 10 are n/a."])
        for dr in T.direction.unique():
            g = T[T.direction == dr]
            you = g.youden_threshold_home.iloc[0]
            n = {c: (int(T1[(T1.direction == dr) & (T1.condition == c) & (T1.metric == "n")].estimate.iloc[0]),
                     int(T1[(T1.direction == dr) & (T1.condition == c) & (T1.metric == "events")].estimate.iloc[0]))
                 for c in "AB"}
            L += [f"## {dr.replace('_', ' ')} (HOME n={n['A'][0]}, events={n['A'][1]}; target n={n['B'][0]}, "
                  f"events={n['B'][1]}; HOME Youden threshold {you:.3f})", "",
                  "| metric | A HOME | B TRANSFERRED | C + prior correction | D + recalibration (oracle) |",
                  "|---|---|---|---|---|"]
            for m in [x for x in order if x in set(g.metric)]:
                cells = []
                for c in "ABCD":
                    r = g[(g.condition == c) & (g.metric == m)]
                    cells.append("" if r.empty else f"{_f(r.estimate.iloc[0], r.ci_low.iloc[0], r.ci_high.iloc[0], 0 if m in ('n', 'events') else 3)} "
                                 f"({r.label.iloc[0][0]})")
                if any(cells):
                    L.append(f"| {m} | " + " | ".join(cells) + " |")
            cg = g[g.condition.isin(["contrast", "Lin"])]
            if len(cg):
                L += ["", "| paired contrast / other | estimate [95% CI] | label |", "|---|---|---|"]
                for _, r in cg.iterrows():
                    L.append(f"| {r.condition}: {r.metric} | {_f(r.estimate, r.ci_low, r.ci_high)} | {r.label} |")
            L.append("")
        (TAB / f"{fname}.md").write_text("\n".join(L), encoding="utf-8")
    simple = {"T3_intercept_decomposition": ("T3 Intercept decomposition and ICI reduction",
                                             ["direction", "target", "component", "condition", "quantity", "value",
                                              "ci_low", "ci_high", "ci_method", "label"]),
              "T4_italy_strata": ("T4 Italy stratified sensitivity analysis (v2.1 Decision 2; PRE-SPECIFIED)",
                                  ["stratum", "n", "events", "non_events", "condition", "metric", "estimate", "ci_low",
                                   "ci_high", "label", "label_basis"]),
              "T5_collings_device_shift": ("T5 Collings paired-device shift (SUPPORTING)",
                                           ["device", "quantity", "estimate", "ci_low", "ci_high", "ci_method", "label"]),
              "T6_dose_response": ("T6 Phase 4 colour-perturbation dose-response, censoring-repaired (SUPPORTING; "
                                   "SINGLE FOLD DRAW)",
                                   ["dataset", "perturbation", "level", "magnitude", "n", "events", "auroc", "d_auroc",
                                    "a", "d_a", "b", "d_b", "ici", "d_ici", "nb_forgone_per1000_t0.2",
                                    "auroc_phase4_logged", "b_phase4_logged", "feature_failures"]),
              "reproduction_check": ("Reproduction check (STEP 0.3), India → Italy pilot", None),
              "reproduction_check_dose": ("Reproduction check, dose-response vs Phase 8.1 repaired", None)}
    for fname, (title, cols) in simple.items():
        T = pd.read_csv(TAB / f"{fname}.csv")
        if fname == "T6_dose_response":
            for k in ("auroc", "a", "b", "ici"):
                T[k] = [_f(e, lo, hi) for e, lo, hi in zip(T[k], T[f"{k}_ci_low"], T[f"{k}_ci_high"])]
                T[f"d_{k}"] = [_f(e, lo, hi) for e, lo, hi in zip(T[f"d_{k}"], T[f"d_{k}_ci_low"], T[f"d_{k}_ci_high"])]
            k = "nb_forgone_per1000_t0.2"
            T[k] = [_f(e, lo, hi, 0) for e, lo, hi in zip(T[k], T[f"{k}_ci_low"], T[f"{k}_ci_high"])]
        elif cols and "ci_low" in cols:
            v = "value" if "value" in T else "estimate"
            T[v] = [_f(e, lo, hi) if not isinstance(e, str) else e for e, lo, hi in zip(T[v], T.ci_low, T.ci_high)]
            cols = [c for c in cols if c not in ("ci_low", "ci_high")]
        T = T[cols] if cols else T
        lines = [f"Source: {pd.read_csv(TAB / f'{fname}.csv').get('source', pd.Series(['see CSV'])).iloc[0]}"]
        if fname == "T6_dose_response":
            lines += ["PRE-SPECIFIED measures (amendment v2.1 section 4); a, b on the uncensored logit (D-042); level "
                      "CIs bootstrap stratified on the label, Δ CIs paired bootstrap (Phase 4 resamples); "
                      "nb_forgone vs cross-fitted logistic recalibration of the logit; SINGLE FOLD DRAW."]
        md = _md_table(T)
        (TAB / f"{fname}.md").write_text("\n".join(head(title, lines)) + "\n" + md, encoding="utf-8")
    print("markdown copies written")


# ------------------------------------------------------------------------------------------------ README
class _Ref:
    """Formats a table cell and records a footnote naming the exact table row and column it came from."""

    def __init__(self):
        self.T = {f.stem: pd.read_csv(f) for f in TAB.glob("*.csv")}
        self.notes = {}

    def row(self, table, **keys):
        r = self.T[table]
        for k, v in keys.items():
            r = r[r[k] == v]
        assert len(r) == 1, (table, keys, len(r))
        return r.iloc[0]

    def __call__(self, table, col=None, d=3, ci=True, wald=False, **keys):
        r = self.row(table, **keys)
        col = col or ("estimate" if "estimate" in r.index else "value")
        if wald:
            lo, hi = r.wald_ci_low, r.wald_ci_high
        elif table == "T6_dose_response":
            lo, hi = r.get(f"{col}_ci_low", np.nan), r.get(f"{col}_ci_high", np.nan)
        else:
            lo, hi = r.get("ci_low", np.nan), r.get("ci_high", np.nan)
        s = _f(float(r[col]), *((lo, hi) if ci else (np.nan, np.nan)), d=d)
        key = f"`results/claim_1/tables/{table}.csv`: " + ", ".join(f"{k} = {v}" for k, v in keys.items()) + \
              f"; column `{col}`" + (" with the Wald CI" if wald else "")
        fid = self.notes.setdefault(key, len(self.notes) + 1)
        return f"{s}[^{fid}]"

    def val(self, table, col=None, **keys):
        r = self.row(table, **keys)
        return float(r[col or ("estimate" if "estimate" in r.index else "value")])


def readme(a):
    R = _Ref()
    fw, bw, ed = "India_to_Italy", "Italy_to_India", "eyes_defy"
    t1 = lambda c, m, dr=fw, **k: R("T1_region_transfer", direction=dr, condition=c, metric=m, **k)  # noqa: E731
    t3 = lambda q, tg="pooled", dr=fw, **k: R("T3_intercept_decomposition", direction=dr, target=tg, quantity=q, **k)  # noqa: E731
    t5 = lambda dev, q: R("T5_collings_device_shift", device=dev, quantity=q)  # noqa: E731
    t6 = lambda p, lv, col, **k: R("T6_dose_response", dataset=ed, perturbation=p, level=lv, col=col, **k)  # noqa: E731
    mde = lambda d: 2.8016 * (R.row("T1_region_transfer", direction=d, condition="contrast",  # noqa: E731
                                    metric="d_auroc_B_minus_A_phase4_stratified").ci_high -
                              R.row("T1_region_transfer", direction=d, condition="contrast",
                                    metric="d_auroc_B_minus_A_phase4_stratified").ci_low) / 3.92
    import json
    sep = json.loads((config.LOGS / 'phase4p_pilot_summary.json').read_text())['raw_score_diagnostic_ADDED'][
        'raw_auroc_for_italy_range_membership_1_31_vs_32_123']
    rep = R.T["reproduction_check"]
    repd = R.T["reproduction_check_dose"]
    T6 = R.T["T6_dose_response"]
    e6 = T6[T6.dataset == ed]
    chg = (e6.auroc - e6.auroc_phase4_logged).abs()
    L = []
    w = L.append
    w("# Claim 1 results package (Phase 11c)\n")
    w(f"Generated by `{SCRIPT} readme` from the tables in `results/claim_1/tables/`; every number below is read from a "
      "table cell named in its footnote. Inputs at commit `" + str(R.T["T1_region_transfer"].source.iloc[0]).split("@ ")[1]
      .split(";")[0] + "` plus this phase's script. Claim 3 was not touched. "
      "Scope: mechanism evidence about Claim 1; nothing here is a statement about India, Italy or any population.\n")
    w("**Claim 1** (current wording): calibration transfers worse than discrimination, and the field's AUROC-centred "
      "metrics are blind to it.\n")
    w("**Reproduction check (STEP 0.3).** The participant-level India → Italy predictions were never saved in Phase 4, "
      "so they were regenerated with the committed pipeline (`phase4p_perturbation.py`, seed 42). "
      f"All {len(rep)} logged point estimates were reproduced; the largest absolute difference was "
      f"{rep.abs_diff.max():.1e} (tolerances 0.005 AUROC, 0.02 intercept/slope; `reproduction_check.csv`). The "
      f"dose-response refit reproduced the Phase 8.1 repaired estimates to {repd[['d_auroc', 'd_a', 'd_b']].max().max():.1e} "
      "(`reproduction_check_dose.csv`).\n")

    w("## 1. Results statement\n")
    w(f"1. **The pre-specified Eyes-Defy transfer (India → Italy) cannot show 'discrimination holds', because there was "
      f"no discrimination to hold.** The India model's home AUROC was {t1('A', 'auroc')}, and on Italy its deployed "
      f"ranking was inverted, AUROC {t1('B', 'auroc')} (change {t1('contrast', 'd_auroc_B_minus_A_phase4_stratified')}). "
      "Both discrimination and calibration failed here; this transfer is evidence about the prior-shift mechanism only.")
    w(f"2. **Calibration failed by about the prior shift.** Calibration-in-the-large on Italy was {t1('B', 'citl')} "
      f"logits and ICI {t1('B', 'ici')}; the predicted prior component was {t3('predicted_intercept_shift')} against an "
      f"observed intercept shift of {t3('observed_intercept_shift')} (remainder {t3('unexplained_intercept_remainder')}).")
    w(f"3. **A label-free prior correction (target prevalence only) removed most of the miscalibration:** ICI fell by "
      f"{t1('contrast', 'ici_reduction_B_to_C')}, a fraction of {t1('contrast', 'ici_reduction_B_to_C_fraction')}; "
      "AUROC does not change under this correction by construction.")
    w(f"4. **The miscalibration has a clinical price.** Against an oracle recalibration on Italy (same ranking), the "
      f"deployed model forwent {t1('contrast', 'bf_per1000_BvD_0.2', d=0)} net true positives per 1,000 at threshold 0.2 "
      f"and {t1('contrast', 'bf_per1000_BvD_0.3', d=0)} at 0.3 (pre-specified).")
    w(f"5. **Pooling hides the Italy batch structure.** Italy pooled prevalence is {t1('B', 'prevalence')}, but "
      f"{R('T4_italy_strata', stratum='Italy_1_31', condition='B', metric='prevalence')} in Italy 1-31, where the "
      f"pooled prior correction left calibration-in-the-large at {R('T4_italy_strata', stratum='Italy_1_31', condition='C', metric='citl')}"
      f" and ICI {R('T4_italy_strata', stratum='Italy_1_31', condition='C', metric='ici')}; Italy 32-123 has fewer than "
      "10 events and is not computable.")
    w(f"6. **The reverse direction (Italy → India; named in plan v2 §1, first run here) shows the Claim 1 pattern, with "
      f"caveats.** AUROC went from {t1('A', 'auroc', dr=bw)} to {t1('B', 'auroc', dr=bw)} (change "
      f"{t1('contrast', 'd_auroc_B_minus_A_phase4_stratified', dr=bw)}; minimum detectable change at 80% power "
      f"{mde(bw):.2f}, computed from that CI as 2.80 × width / 3.92, so AUROC stability is INCONCLUSIVE, not shown), while calibration failed: calibration-in-the-large "
      f"{t1('B', 'citl', dr=bw)}, slope {t1('B', 'cal_b', dr=bw, wald=True)}, ICI {t1('B', 'ici', dr=bw)}. The prior "
      f"correction removed only {t1('contrast', 'ici_reduction_B_to_C_fraction', dr=bw)} of the ICI and left an "
      f"intercept remainder of {t3('unexplained_intercept_remainder', dr=bw)} logits.")
    w(f"7. **Supporting, paired devices (Collings 2016):** the same participants' colour index ranked anaemia equally on "
      f"both cameras (AUROC {t5('Panasonic LX5 (source)', 'AUROC (model-free, lower EI = paler)')} vs "
      f"{t5('iPhone 5S (transferred)', 'AUROC (model-free, lower EI = paler)')}), but the LX5 model on iPhone values had "
      f"slope {t5('iPhone 5S (transferred)', 'calibration slope b, LX5 model')} and ICI "
      f"{t5('iPhone 5S (transferred)', 'ICI, LX5 model')}, and the transferred threshold's sensitivity fell to "
      f"{R('T5_collings_device_shift', device='iph', quantity='sens at lx5 Youden, transferred (EI < 17.95)')}. "
      "This is the cleanest 'AUROC holds, calibration breaks' result in the package.")
    w(f"8. **Supporting, perturbation dose-response (repaired; single fold draw):** strong colour shift breaks ranking "
      f"as well (white balance 2×/3× AUROC {t6('white_balance', 'beyond_2x', 'auroc')} / "
      f"{t6('white_balance', 'beyond_3x', 'auroc')}), the two-failure-mode result, while mild gamma moved the "
      f"intercept (Δa {t6('gamma', 'within_eyes_defy_1sd', 'd_a')}) with ΔAUROC "
      f"{t6('gamma', 'within_eyes_defy_1sd', 'd_auroc')}.")
    w("\n**Limitations of the statement as a whole:** n = 217 (Eyes-Defy) and 94 (Collings); every Eyes-Defy contrast "
      "confounds region with device set-up, population, age, batch and prevalence; details are adjacent to each "
      "result in section 3.\n")

    w("## 2. What AUROC showed vs what calibration showed\n")
    w("| setting | AUROC | calibration | reading |")
    w("|---|---|---|---|")
    w(f"| India → Italy (pre-specified) | {t1('A', 'auroc')} → {t1('B', 'auroc')} | ICI {t1('A', 'ici')} → "
      f"{t1('B', 'ici')} | both failed; no home discrimination |")
    w(f"| Italy → India (plan v2 §1) | {t1('A', 'auroc', dr=bw)} → {t1('B', 'auroc', dr=bw)} | ICI {t1('A', 'ici', dr=bw)} → "
      f"{t1('B', 'ici', dr=bw)} | AUROC change inconclusive (MDE {mde(bw):.2f}); calibration failed |")
    w(f"| Collings LX5 → iPhone (supporting) | {t5('Panasonic LX5 (source)', 'AUROC (model-free, lower EI = paler)')} → "
      f"{t5('iPhone 5S (transferred)', 'AUROC (model-free, lower EI = paler)')} | ICI "
      f"{t5('Panasonic LX5 (source)', 'ICI, LX5 model')} → {t5('iPhone 5S (transferred)', 'ICI, LX5 model')} | "
      "AUROC held; calibration failed |")
    w(f"| White balance 2× (supporting) | {t6('none', 'identity', 'auroc')} → {t6('white_balance', 'beyond_2x', 'auroc')} | "
      f"ICI {t6('none', 'identity', 'ici')} → {t6('white_balance', 'beyond_2x', 'ici')} | both failed (ranking inverted) |")
    w(f"| Gamma 1 SD (supporting) | {t6('none', 'identity', 'auroc', ci=False)} → "
      f"{t6('gamma', 'within_eyes_defy_1sd', 'auroc')} | a {t6('none', 'identity', 'a', ci=False)} → "
      f"{t6('gamma', 'within_eyes_defy_1sd', 'a')} | intercept moved, AUROC change within CI (exploratory reading) |\n")

    w("## 3. Results with their limitations (B11)\n")
    w("### 3.1 India → Italy, conditions A-D (T1, T2, T3; F1-F6)\n")
    you = R.val('T1_region_transfer', col='youden_threshold_home', direction=fw, condition='A', metric='auroc')
    w(f"- HOME Youden threshold carried over unchanged: "
      f"{R('T1_region_transfer', col='youden_threshold_home', ci=False, direction=fw, condition='A', metric='auroc')}. "
      f"Benefit forgone B vs D at that threshold is {t1('contrast', 'bf_per1000_BvD_youden', d=0)} per 1,000: above "
      f"1,000 is possible because the threshold weighs each false positive t/(1 − t) = {you / (1 - you):.2f} times, and "
      "it sits inside the near-constant prediction range.")
    w(f"- Oracle recalibration (D, uses target labels): AUROC {t1('D', 'auroc')} (cross-fitted refit reverses the inverted "
      f"ranking), ICI {t1('D', 'ici')}. Exploratory reference only.")
    w(f"- **Limitations, adjacent:** India and Italy differ at once in device set-up, population, age, recruitment, "
      f"capture batch and prevalence ({t1('A', 'prevalence', ci=False)} vs {t1('B', 'prevalence', ci=False)}); colour identifies the country almost perfectly (Islomova et al., "
      "site AUROC 0.998; prior_art_v1 V38). The India model's deployed predictions are near-constant (source Platt "
      f"slope {R('transfer_raw_score_diagnostic', col='platt_b', ci=False, d=4, direction=fw)}), so recovering the prior "
      "component is close to arithmetic on prevalences (prior_art_v1 F6 caveat). HOME a and b are (0, 1) by "
      "construction (Platt fitted on those out-of-fold predictions). HOME ICI percentile CIs exclude the point estimate "
      "(the ICI noise floor biases resampled values upward). ECE depends on prevalence (prior_art_v1 F2), so ECE is not "
      "comparable between HOME and Italy. 95 source participants for 191 features.\n")
    w("### 3.2 Italy strata (T4; v2.1 Decision 2)\n")
    w(f"- Italy 1-31: n = 31, events 21, non-events 10 (the minimum). Deployed AUROC "
      f"{R('T4_italy_strata', stratum='Italy_1_31', condition='B', metric='auroc')}, ICI "
      f"{R('T4_italy_strata', stratum='Italy_1_31', condition='B', metric='ici')}; stratum-specific attribution: predicted "
      f"{t3('predicted_intercept_shift', tg='Italy_1_31')}, observed {t3('observed_intercept_shift', tg='Italy_1_31')}.")
    w(f"- Italy 32-123: n = 91, fewer than 10 events: NOT COMPUTABLE (mean deployed prediction "
      f"{R('T4_italy_strata', stratum='Italy_32_123', condition='B', metric='mean_predicted', ci=False)}).")
    w("- **Limitations, adjacent:** the 1-31 / 32-123 split is an observed prevalence discontinuity "
      "(amendment v2.1 Decision 2: 21 of 31 vs fewer than 10 of 91), not an asserted batch cause (D-009; found first by "
      "Islomova et al.). At n = 31 the intercept MDE80 is about 1.3 logits (Phase 4 report §5), so a null shift there is INCONCLUSIVE. Condition C in the strata uses the POOLED Italy correction "
      "(one site-level correction, as deployment would apply it).\n")
    w("### 3.3 Italy → India (T1, T2, T3)\n")
    w(f"- Net benefit forgone vs the oracle recalibration at 0.2: {R('T1_region_transfer', direction=bw, condition='contrast', metric='bf_per1000_BvD_0.2', d=0)} per 1,000.")
    w(f"- **Limitations, adjacent:** the Italy model's home AUROC is computed over Italy pooled, where the 1-31 / 32-123 "
      "discontinuity (21 of 31 vs fewer than 10 of 91 anaemic, median age about 70 vs 45; amendment v2.1 Decision 2) is itself "
      f"predictable from the image (the India model's raw score separates the two Italy ranges at AUROC {sep:.3f}, "
      "logs/phase4p_pilot_summary.json @ 167e706; prior_art_v1 F9), so much of its home "
      "discrimination may be batch and age signal rather than anaemia. 23 source events for 191 features. This "
      "direction was named in plan v2 §1 but its measures were detailed only for India → Italy (v2.1 §5), and it was "
      "run after the India → Italy result was known.\n")
    w("### 3.4 Collings paired devices (T5, F7; supporting)\n")
    w(f"- Device-mean ratio iPhone / LX5 {t5('both', 'device-mean ratio iPhone / LX5')}; calibration-in-the-large of the "
      f"LX5 model on iPhone {t5('iPhone 5S (transferred)', 'calibration-in-the-large, LX5 model')}.")
    w("- **Limitations, adjacent:** n = 94 at one haemato-oncology centre; 2013-era devices; a single published colour "
      "summary (erythema index), not images or a learned model; the LX5 threshold and model are fitted in-sample, so "
      "LX5 'home' calibration is apparent; anaemia = Hb < 110 g/L for both sexes.\n")
    w("### 3.5 Perturbation dose-response (T6, F8; supporting)\n")
    w(f"- {len(e6)} Eyes-Defy conditions; largest |AUROC change| against the Phase 4 logged (censored) value: "
      f"{chg.max():.3f} ({e6.loc[chg.idxmax(), 'perturbation']} {e6.loc[chg.idxmax(), 'level']}). Girija rows are in "
      "T6 as mechanism-only.")
    w("- **Limitations, adjacent:** SINGLE FOLD DRAW (Phase 2 folds of record; the fold-repeat was not run); one linear "
      "model on one frozen chromatic feature set; perturbations act on the analysis-resolution image; Eyes-Defy's "
      "pooled baseline AUROC may be partly site signal.\n")

    w("## 4. Novelty position\n")
    w("Godau et al. (prior_art_v1 V6) already established the general mechanism: under prevalence shift, image-analysis "
      "models miscalibrate and a prevalence-aware correction restores calibration, shown on simulated subsampling. The "
      "contrast between rank metrics and calibration (F1) and the prevalence dependence of ECE (F2) are also "
      "established. What remains of Claim 1's contribution (D-114) is measurement: the first calibration-beside-"
      "discrimination evaluation in surface-image anaemia screening, on natural cross-site and real paired-device "
      "shifts where acquisition and prevalence shift act together (the case Godau sets aside), with the prior component "
      "predicted and checked, and its clinical cost in net benefit. This package does not support the strong form "
      "('AUROC is blind') for strong colour shift: there, AUROC detects the failure (F7, D-010).\n")
    w("## 5. Reporting standard\n")
    w("TRIPOD+AI item 12e asks authors to \"specify all measures and plots used (and their rationale) to evaluate model "
      "performance (e.g., discrimination, calibration, clinical utility)\" (prior_art_v1 V53). It names calibration as an "
      "example, not a mandate. Of the 26 on-topic anaemia studies screened in full text, none specified or reported a "
      "calibration measure (prior_art_v1 S2c: 0 of 26).\n")
    w("## 6. PRE-SPECIFIED vs EXPLORATORY\n")
    w("- PRE-SPECIFIED (amendment v2.1 §5, plan v2 §3): India → Italy AUROC and its change (stratified bootstrap), "
      "joint a and b with Wald CIs, the attribution (prior predicted / observed / remainder, slope, residual ICI and the "
      "ICI waterfall), net benefit and benefit forgone at 0.1/0.2/0.3 against the cross-fitted recalibration; Italy "
      "strata (v2.1 Decision 2); the Phase 4 dose-response measures (v2.1 §4); Collings AUROC, a, b, threshold transfer "
      "and agreement (Claim 3 registration §10).")
    w("- PRE-SPECIFIED design, first executed here: Italy → India (plan v2 §1, §8).")
    w("- EXPLORATORY (Phase 11c additions): bootstrap CIs on level metrics; calibration-in-the-large; ICI for HOME "
      "and D, E50, E90, ECE (both binnings), Brier, scaled Brier; sensitivity, specificity, PPV, NPV; the HOME Youden "
      "threshold; condition C beyond its ICI and condition D beyond net benefit; benefit forgone B vs C; decision "
      "curves; calibration curves and their bands; score distributions; the raw-score diagnostic; Collings ICI and "
      "calibration curves.\n")
    w("## 7. Agreement with earlier recorded Claim 1 numbers\n")
    w(f"- India → Italy pilot: reproduced exactly (section 0). The ICI waterfall {t3('ici_as_deployed', ci=False)} → "
      f"{t3('ici_after_prior_correction', ci=False)} → {t3('ici_after_linear_recalibration', ci=False, component='waterfall')} matches Phase 4.")
    w(f"- Dose-response: repaired (uncensored) estimates replace the Phase 4 logged values. Example: white balance 2× "
      f"AUROC {t6('white_balance', 'beyond_2x', 'auroc', ci=False)} (Phase 4 logged "
      f"{t6('white_balance', 'beyond_2x', 'auroc_phase4_logged', ci=False)}), slope "
      f"{t6('white_balance', 'beyond_2x', 'b', ci=False)} (logged {t6('white_balance', 'beyond_2x', 'b_phase4_logged', ci=False)}); "
      f"net benefit forgone at 0.2: {t6('white_balance', 'beyond_2x', 'nb_forgone_per1000_t0.2', d=0)} per 1,000 "
      f"(logged {t6('white_balance', 'beyond_2x', 'nb_forgone_t0.2_phase4_logged', d=0, ci=False)}).")
    lv = e6[e6.level == "eyes_defy_to_girija"]
    excl = lv[(lv.d_auroc_ci_high < 0) | (lv.d_auroc_ci_low > 0)].perturbation.tolist()
    w(f"- D-010 AUROC verdict re-checked on the repaired numbers (T6): at the Eyes-Defy → Girija magnitude the ΔAUROC CI "
      f"excludes 0 for {', '.join(excl)}; it does not for "
      f"{', '.join(sorted(set(lv.perturbation) - set(excl)))}. This is the same pattern as logged in Phase 4.")
    for dsn in ("eyes_defy", "girija"):
        e = T6[T6.dataset == dsn]
        parts = []
        for k, o in (("auroc", "auroc_phase4_logged"), ("a", "a_phase4_logged"), ("b", "b_phase4_logged"),
                     ("ici", "ici_phase4_logged"), ("nb_forgone_per1000_t0.2", "nb_forgone_t0.2_phase4_logged")):
            dd = (e[k] - e[o]).abs()
            parts.append(f"{k} {dd.max():.3f} ({e.loc[dd.idxmax(), 'perturbation']} {e.loc[dd.idxmax(), 'level']})")
        w(f"- Largest |repaired − Phase 4 logged| change, {dsn}: " + "; ".join(parts) + ". Changes concentrate in the "
          "strongest perturbations, where the censored rows were (D-042).")
    w("")
    w("## 8. Index\n")
    idx = [("tables/T1_region_transfer", "region transfer, all metrics × conditions A-D, both directions"),
           ("tables/T2_clinical_impact", "sensitivity, specificity, PPV, NPV, net benefit, benefit forgone per 1,000"),
           ("tables/T3_intercept_decomposition", "prior / observed / remainder (Wald), ICI waterfall and ICI reduction"),
           ("tables/T4_italy_strata", "Italy 1-31 / 32-123 sensitivity analysis (32-123 not computable)"),
           ("tables/T5_collings_device_shift", "Collings paired devices (supporting)"),
           ("tables/T6_dose_response", "Phase 4 perturbation dose-response, repaired, both datasets (supporting)"),
           ("tables/reproduction_check", "STEP 0.3 reproduction check"),
           ("tables/reproduction_check_dose", "dose-response reproduction against Phase 8.1"),
           ("tables/transfer_raw_score_diagnostic", "source Platt parameters and raw-score AUROCs (ADDED diagnostic)"),
           ("tables/F2_calibration_curves", "data behind F2"), ("tables/F4_decision_curves", "data behind F4"),
           ("tables/F6_score_quantiles", "data behind F2 lower panels and F6"),
           ("tables/F7_collings_calibration_curves", "data behind F7 (middle panel)"),
           ("figures/F1_auroc_vs_calibration", "AUROC next to a, b, ICI: India → Italy and Collings LX5 → iPhone"),
           ("figures/F2_calibration_curves", "calibration curves HOME / TRANSFERRED / + prior correction"),
           ("figures/F3_metric_forest", "AUROC, ECE, ICI, calibration-in-the-large, slope, Brier for A-D"),
           ("figures/F4_decision_curves", "net benefit 0.05-0.50, B / C / D / treat-all / treat-none"),
           ("figures/F5_intercept_decomposition", "predicted vs observed intercept shift and remainder"),
           ("figures/F6_score_distributions", "predicted-risk percentiles by class, India vs Italy"),
           ("figures/F7_collings_device_shift", "Collings scatter, calibration, threshold transfer"),
           ("figures/F8_dose_response", "AUROC and slope vs perturbation magnitude, Eyes-Defy")]
    for f, d in idx:
        w(f"- `{f}` — {d}")
    w("\nTables: CSV plus a Markdown copy. Figures: SVG and PDF only (the repository's figure rule and pre-commit "
      "guard block PNG).\n")
    w("## Footnotes\n")
    for k, i in R.notes.items():
        w(f"[^{i}]: {k}")
    (OUT / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("README written,", len(R.notes), "footnotes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["transfer", "dose", "collings", "figures", "markdown", "readme", "all"])
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--n-jobs", type=int, default=6)
    a = ap.parse_args()
    steps = {"transfer": transfer, "dose": dose, "collings": collings, "figures": figures, "markdown": markdown,
             "readme": readme}
    for s in (steps if a.step == "all" else [a.step]):
        steps[s](a)


if __name__ == "__main__":
    main()
