"""Phase 12: Claim 1 v2, exactly as registered in docs/claim1_registration_v2.md (tag claim1-v2-registration).

Steps (in order): python scripts/phase12_claim1_v2.py <step> [--n-boot 2000] [--n-jobs 4]
  features  analysis A features, LABEL-BLIND: frozen 191 chromatic features via the Claim 3 loader convention
            (Eyes-Defy combined mask at native resolution; Girija eye, Phase 8.6 manifest, left eye else right)
  a         A-primary (Eyes-Defy -> Girija eye) and A-secondary (Girija eye -> Eyes-Defy), labels at Hb < 12.5
  b         Collings paired devices: equivalence, cross-validated threshold, cross-fitted label-free alignment
  c         fold-repeated Phase 4 dose-response (Eyes-Defy, 20 fold seeds)
  verdict   §7 rule (+ D, the India -> Italy pilot, read from the committed Phase 11c T1)
  figures   F1-F4;  readme  the dated v2 section of results/claim_1/README.md
Private (git-ignored): data/processed/phase12/. Tracked: results/claim_1/v2/ (aggregate only).
"""
import argparse
import json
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

from pallorshift import config
from pallorshift.evaluation import claim1_v2 as V
from pallorshift.evaluation.device_agreement import youden_threshold

SEED, MIN, B_DEF = config.RANDOM_SEED, config.MIN_CELL, 2000
OUT = config.RESULTS / "claim_1" / "v2"
TAB, FIG = OUT / "tables", OUT / "figures"
PRIV = config.DATA_PROCESSED / "phase12"
SEEDS = list(range(42, 62))
THR = (0.2, 0.3)
CAVEAT = ("H-DEF supported by the pre-registered rule, but resting mainly on P1 (whole-number heaping); class = "
          "probable donor-deferral label at Hb <12.5; continuous Hb unusable.")
REG = "docs/claim1_registration_v2.md"


def commit():
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                          cwd=config.PROJECT_ROOT).stdout.strip()


def versions():
    import sklearn
    import scipy
    import statsmodels
    return f"numpy {np.__version__}, scipy {scipy.__version__}, scikit-learn {sklearn.__version__}, " \
           f"statsmodels {statsmodels.__version__}, pandas {pd.__version__}"


def src_note(step):
    return f"scripts/phase12_claim1_v2.py {step} @ {commit()}; {versions()}"


def write(T, name, title):
    from phase11c_claim1 import _md_table
    TAB.mkdir(parents=True, exist_ok=True)
    T.to_csv(TAB / f"{name}.csv", index=False)
    (TAB / f"{name}.md").write_text(f"# {title}\n\n" + _md_table(T), encoding="utf-8")


RAM_GUARD_GB = 1.5  # PI condition (2026-12-12): pause new work below this, never crash


def guarded(jobs, n_jobs, batch):
    """Run joblib delayed jobs in batches; before each batch wait (and say so) while free RAM < RAM_GUARD_GB.
    Execution only: results and their order are identical to one Parallel call."""
    import time
    import psutil
    out = []
    for i in range(0, len(jobs), batch):
        warned = False
        while psutil.virtual_memory().available / 2**30 < RAM_GUARD_GB:
            if not warned:
                print(f"PAUSED low RAM: {psutil.virtual_memory().available / 2**30:.2f} GB free", flush=True)
                warned = True
            time.sleep(10)
        if warned:
            print("RESUMED", flush=True)
        out += Parallel(n_jobs=n_jobs)(jobs[i:i + batch])
        print(f"progress {min(i + batch, len(jobs))}/{len(jobs)}; free RAM "
              f"{psutil.virtual_memory().available / 2**30:.2f} GB", flush=True)
    return out


def pct(d, q=(0.025, 0.975)):
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    return tuple(np.quantile(d, q)) if len(d) else (np.nan, np.nan)


# ------------------------------------------------------------------------------------------------ features (A)
def _feat(site, image_id, key):
    import phase11_claim3_run as R3
    from pallorshift.features import chromatic as CH
    row = {"participant": key, "image_id": image_id}
    try:
        img, R, _ = R3.load(site, image_id)
        row.update(CH.extract(img, R))
    except ValueError as e:  # too few valid pixels: recorded, imputed later (Phase 4 convention)
        row["feature_error"] = str(e)[:120]
    return row


def features(a):
    import phase11_claim3_run as R3
    from phase4p_perturbation import fingerprint
    PRIV.mkdir(parents=True, exist_ok=True)
    ed = R3.image_ids("eyes_defy_conjunctiva")
    man = pd.read_csv(config.DATA_INTERIM / "phase8_6_exclusion_manifest_girija_eye.csv",
                      usecols=["path", "participant", "side", "readable", "exclusion_reason"])  # no class read here
    ok = man[man.exclusion_reason.isna() & man.readable.astype(bool)]
    gi = ok.assign(o=(ok.side != "left").astype(int)).sort_values(["participant", "o"]).groupby("participant").head(1)
    for name, site, items, root in (("eyes_defy", "eyes_defy_conjunctiva", [(i, i) for i in ed], "eyes_defy"),
                                    ("girija_eye", "girija_eye", list(zip(gi.path, gi.participant)), "girija")):
        before = fingerprint(config.DATA_RAW / root)
        rows = guarded([delayed(_feat)(site, i, k) for i, k in items], a.n_jobs, 8 * a.n_jobs)
        assert fingerprint(config.DATA_RAW / root) == before, "raw data changed"
        F = pd.DataFrame(rows)
        F.to_csv(PRIV / f"features_{name}.csv", index=False)
        print(name, len(F), "images; extraction failures:", int(F.get("feature_error", pd.Series()).notna().sum()))


def load_a():
    from pallorshift.features import chromatic as CH
    ed = pd.read_csv(PRIV / "features_eyes_defy.csv")
    p = pd.read_csv(config.DATA_PROCESSED / "eyes_defy_repaired_participants.csv")
    ed = ed.merge(p[["participant", "hb_g_dl", "italy_batch"]], on="participant", validate="one_to_one")
    ed = ed[ed.hb_g_dl.notna()].assign(y=lambda d: (d.hb_g_dl < 12.5).astype(int), stratum=lambda d: d.italy_batch)
    gi = pd.read_csv(PRIV / "features_girija_eye.csv")
    man = pd.read_csv(config.DATA_INTERIM / "phase8_6_exclusion_manifest_girija_eye.csv", usecols=["path", "csv_class"])
    gi = gi.merge(man, left_on="image_id", right_on="path", validate="one_to_one")
    gi = gi.assign(y=(gi.csv_class == "Anemia").astype(int), stratum="Girija")
    cols = CH.chromatic_columns(ed.columns)
    assert len(cols) == 191 and cols == CH.chromatic_columns(gi.columns)
    return {"Eyes-Defy": ed.reset_index(drop=True), "Girija eye": gi.reset_index(drop=True)}, cols


# ------------------------------------------------------------------------------------------------ A
def cond_metrics(y, s, t_you):
    p = special.expit(s)
    d = {"n": len(y), "events": int(y.sum()), "prevalence": float(y.mean()), "mean_predicted": float(p.mean()),
         "auroc": V.auroc(y, s), **V.calibration_logit(y, s)}
    d.update({f"nb_{t}": V.net_benefit(y, p, t) for t in THR})
    d.update({f"thr_{k}": v for k, v in V.threshold_metrics(y, p >= t_you).items()})
    return d


def _a_boot(ys, s_home, yt, st, s_recal, pi_s, t_you, n_boot, seed):
    """Independent stratified bootstraps of home and target: threshold differences and benefit forgone (EM
    re-estimated in each target resample; oracle held fixed per participant)."""
    ih, it = V.strat_idx(ys, n_boot, seed), V.strat_idx(yt, n_boot, seed + 1)
    rows = []
    for h, t in zip(ih, it):
        mh = V.threshold_metrics(ys[h], special.expit(s_home[h]) >= t_you, min_cell=1)
        mt = V.threshold_metrics(yt[t], special.expit(st[t]) >= t_you, min_cell=1)
        r = {"d_sens": mt["sens"] - mh["sens"], "d_spec": mt["spec"] - mh["spec"]}
        em = V.em_prior(st[t], pi_s)["s_corrected"]
        kn = V.prior_shift(st[t], pi_s, yt[t].mean())
        for th in THR:
            nb0 = V.net_benefit(yt[t], special.expit(st[t]), th)
            r[f"bf_em_{th}"] = 1000 * (V.net_benefit(yt[t], special.expit(em), th) - nb0)
            r[f"bf_known_{th}"] = 1000 * (V.net_benefit(yt[t], special.expit(kn), th) - nb0)
            if s_recal is not None:
                r[f"bf_oracle_{th}"] = 1000 * (V.net_benefit(yt[t], special.expit(s_recal[t]), th) - nb0)
        rows.append(r)
    return pd.DataFrame(rows)


def run_direction(name, src, tgt, cols, a):
    Xs, ys, Xt, yt = src[cols].to_numpy(float), src.y.to_numpy(), tgt[cols].to_numpy(float), tgt.y.to_numpy()
    factory = lambda: V.tuned_model(SEED, a.n_jobs)  # noqa: E731
    s_home = V.home_oof(factory, Xs, ys)
    deploy = V.fit_deployed(factory, Xs, ys)
    st = deploy(Xt)
    gate = V.competence_gate(ys, s_home, a.n_boot)
    dA = V.delta_auroc_independent(ys, s_home, yt, st, a.n_boot)
    cls = V.classify_auroc(dA["ci90_low"], dA["ci90_high"])
    pi_s = float(ys.mean())
    t_you = youden_threshold(special.expit(s_home), ys, positive_below=False)
    em = V.em_prior(st, pi_s)
    orc = V.oracle_recalibration(yt, st)
    conds = {"home": (ys, s_home), "deployed": (yt, st), "em_corrected": (yt, em["s_corrected"]),
             "known_prevalence_corrected": (yt, V.prior_shift(st, pi_s, yt.mean()))}
    if orc["used"]:
        conds["oracle_recalibrated"] = (yt, orc["s_recal"])
    M = {k: cond_metrics(y_, s_, t_you) for k, (y_, s_) in conds.items()}
    Bt = _a_boot(ys, s_home, yt, st, orc["s_recal"], pi_s, t_you, a.n_boot, SEED)
    cost = {"d_sens": (M["deployed"]["thr_sens"] - M["home"]["thr_sens"], *pct(Bt.d_sens)),
            "d_spec": (M["deployed"]["thr_spec"] - M["home"]["thr_spec"], *pct(Bt.d_spec))}
    for th in THR:
        nb0 = M["deployed"][f"nb_{th}"]
        cost[f"bf_em_{th}"] = (1000 * (M["em_corrected"][f"nb_{th}"] - nb0), *pct(Bt[f"bf_em_{th}"]))
        cost[f"bf_known_{th}"] = (1000 * (M["known_prevalence_corrected"][f"nb_{th}"] - nb0), *pct(Bt[f"bf_known_{th}"]))
        if orc["used"]:
            cost[f"bf_oracle_{th}"] = (1000 * (M["oracle_recalibrated"][f"nb_{th}"] - nb0),
                                       *pct(Bt[f"bf_oracle_{th}"]))
    det = cost["d_sens"][2] < 0 or cost["d_spec"][2] < 0 or any(cost[f"bf_em_{th}"][1] > 0 for th in THR)
    reg = V.regime(cls, M["deployed"]["calibration_fails"])
    chosen_c = float(deploy.model.best_params_["logisticregression__C"]) if hasattr(deploy, "model") else np.nan
    summary = {"analysis": name, "source": src.attrs["name"], "target": tgt.attrs["name"],
               "n_source": len(ys), "events_source": int(ys.sum()), "n_target": len(yt), "events_target": int(yt.sum()),
               "gate_auroc": gate["auroc"], "gate_ci_low": gate["ci_low"], "gate_ci_high": gate["ci_high"],
               "gate_passed": gate["passed"], "auroc_home": M["home"]["auroc"], "auroc_target": M["deployed"]["auroc"],
               "delta_auroc": dA["delta"], "delta_ci90_low": dA["ci90_low"], "delta_ci90_high": dA["ci90_high"],
               "auroc_class": cls, "calibration_fails": M["deployed"]["calibration_fails"], "regime": reg,
               "cost_deterioration": bool(det), "youden_threshold_home": t_you, "pi_source": pi_s,
               "pi_target_observed": float(yt.mean()), "pi_target_em": em["pi_hat"], "em_iterations": em["iterations"],
               "em_converged": em["converged"], "oracle_slope": orc["slope"], "oracle_used": orc["used"],
               "chosen_C": chosen_c, "feature_failures_source": int(src.get("feature_error", pd.Series()).notna().sum()),
               "feature_failures_target": int(tgt.get("feature_error", pd.Series()).notna().sum())}
    pd.DataFrame({"participant": tgt.participant, "y": yt, "s": st}).to_csv(PRIV / f"a_{name}_target.csv", index=False)
    pd.DataFrame({"participant": src.participant, "y": ys, "s": s_home}).to_csv(PRIV / f"a_{name}_home.csv",
                                                                                 index=False)
    return summary, M, cost


def strata_rows(name, frame, s, role):
    rows = []
    for k, g in frame.assign(s=s).groupby("stratum"):
        y = g.y.to_numpy()
        ok = min(y.sum(), len(y) - y.sum()) >= MIN
        r = {"analysis": name, "role": role, "stratum": k, "n": len(y), "events": int(y.sum()) if ok else np.nan,
             "auroc": V.auroc(y, g.s) if ok else np.nan}
        if ok and role == "target":
            c = V.calibration_logit(y, g.s.to_numpy())
            r.update({"citl": c["citl"], "slope": c["slope"], "ici": c["ici"]})
        r["note"] = "" if ok else f"suppressed: < {MIN} events or non-events"
        rows.append(r)
    return rows


def analysis_a(a):
    D, cols = load_a()
    for k, v in D.items():
        v.attrs["name"] = k
    out_sum, out_long, out_cost, out_str = [], [], [], []
    for name, s_, t_ in (("A-primary", "Eyes-Defy", "Girija eye"), ("A-secondary", "Girija eye", "Eyes-Defy")):
        summ, M, cost = run_direction(name, D[s_], D[t_], cols, a)
        summ["girija_caveat"] = CAVEAT
        out_sum.append(summ)
        for cond, m in M.items():
            out_long += [{"analysis": name, "condition": cond, "metric": k, "estimate": v} for k, v in m.items()]
        out_cost += [{"analysis": name, "quantity": k, "estimate": e, "ci_low": lo, "ci_high": hi,
                      "ci": "95% percentile bootstrap (independent home/target; EM re-estimated per resample)"}
                     for k, (e, lo, hi) in cost.items()]
        home = pd.read_csv(PRIV / f"a_{name}_home.csv")
        tgt = pd.read_csv(PRIV / f"a_{name}_target.csv")
        if s_ == "Eyes-Defy":
            out_str += strata_rows(name, D[s_], home.s.to_numpy(), "home (source OOF)")
        if t_ == "Eyes-Defy":
            out_str += strata_rows(name, D[t_], tgt.s.to_numpy(), "target")
        print(pd.Series(summ).to_string())
    S = pd.DataFrame(out_sum).assign(source_note=src_note("a"), registration=REG)
    write(S, "T2a_transfer_summary", "T2a Analysis A: gate, ΔAUROC (90% CI), regime (registration §3, §4 A)")
    L = pd.DataFrame(out_long).assign(girija_caveat=CAVEAT, source_note=src_note("a"))
    write(L, "T2b_transfer_metrics", "T2b Analysis A: every metric per condition")
    Cc = pd.DataFrame(out_cost).assign(source_note=src_note("a"))
    write(Cc, "T3_label_free_correction_and_cost", "T3 Analysis A: transported-threshold change and benefit forgone "
          "per 1,000 against label-free (EM, known-prevalence) and oracle corrections")
    write(pd.DataFrame(out_str).assign(source_note=src_note("a")), "T2c_eyes_defy_strata",
          "T2c Eyes-Defy region / batch strata (descriptive, D-009)")
    # calibration-curve data (equal-mass deciles on the logit; every bin >= 21 participants)
    rows = []
    for name in ("A-primary", "A-secondary"):
        home, tgt = pd.read_csv(PRIV / f"a_{name}_home.csv"), pd.read_csv(PRIV / f"a_{name}_target.csv")
        pi_s = home.y.mean()
        em = V.em_prior(tgt.s.to_numpy(), pi_s)["s_corrected"]
        for cond, y, s in (("home", home.y, home.s), ("deployed", tgt.y, tgt.s), ("em_corrected", tgt.y, em)):
            y, s = np.asarray(y), np.asarray(s)
            for b in np.array_split(np.argsort(s), 10):
                lo, hi = V.wilson(int(y[b].sum()), len(b))
                rows.append({"analysis": name, "condition": cond, "n_bin": len(b), "mean_predicted":
                             float(special.expit(s[b]).mean()), "observed": float(y[b].mean()), "ci_low": lo,
                             "ci_high": hi})
    write(pd.DataFrame(rows), "F2_calibration_curve_data", "F2 data: equal-mass decile calibration points")


# ------------------------------------------------------------------------------------------------ B (Collings)
def analysis_b(a):
    from sklearn.model_selection import StratifiedKFold
    import phase9_collings as P9
    d = P9.load()
    xl, xi, y = d.lx5.to_numpy(float), d.iph.to_numpy(float), d.y.to_numpy()
    s_h, s_t, thr = (np.full(len(y), np.nan) for _ in range(3))
    for tr, te in StratifiedKFold(10, shuffle=True, random_state=SEED).split(xl, y):
        a_, b_ = V.logistic_ab(y[tr], xl[tr])
        s_h[te], s_t[te] = a_ + b_ * xl[te], a_ + b_ * xi[te]
    thr = V.oof_youden(xl, y, 10, SEED)
    gate = V.competence_gate(y, s_h, a.n_boot)
    dP = V.delta_auroc_paired(y, s_h, s_t, a.n_boot)
    cls = V.classify_auroc(dP["ci90_low"], dP["ci90_high"])
    ch, ct = V.calibration_logit(y, s_h), V.calibration_logit(y, s_t)
    reg = V.regime(cls, ct["calibration_fails"])
    ph, pt = xl < thr, xi < thr
    mh, mt = V.threshold_metrics(y, ph), V.threshold_metrics(y, pt)
    bd = []
    for i in V.strat_idx(y, a.n_boot, SEED):
        h_, t_ = V.threshold_metrics(y[i], ph[i], 1), V.threshold_metrics(y[i], pt[i], 1)
        bd.append((t_["sens"] - h_["sens"], t_["spec"] - h_["spec"]))
    bd = np.array(bd)
    ds, dsp = (mt["sens"] - mh["sens"], *pct(bd[:, 0])), (mt["spec"] - mh["spec"], *pct(bd[:, 1]))
    det = ds[2] < 0 or dsp[2] < 0
    summ = {"analysis": "B", "source": "LX5 (10-fold CV)", "target": "iPhone 5S (same patients)", "n": len(y),
            "events": int(y.sum()), "gate_auroc": gate["auroc"], "gate_ci_low": gate["ci_low"],
            "gate_ci_high": gate["ci_high"], "gate_passed": gate["passed"], "auroc_home": V.auroc(y, s_h),
            "auroc_target": V.auroc(y, s_t), "auroc_model_free_lx5": V.auroc(y, -xl),
            "auroc_model_free_iphone": V.auroc(y, -xi), "delta_auroc": dP["delta"], "delta_ci90_low": dP["ci90_low"],
            "delta_ci90_high": dP["ci90_high"], "auroc_class": cls, "calibration_fails": ct["calibration_fails"],
            "regime": reg, "cost_deterioration": bool(det), "d_sens": ds[0], "d_sens_ci_low": ds[1],
            "d_sens_ci_high": ds[2], "d_spec": dsp[0], "d_spec_ci_low": dsp[1], "d_spec_ci_high": dsp[2],
            "threshold_median": float(np.median(thr)), "threshold_min": float(thr.min()),
            "threshold_max": float(thr.max())}
    summ |= {f"home_{k}": v for k, v in ch.items()} | {f"target_{k}": v for k, v in ct.items()}
    summ |= {f"home_thr_{k}": v for k, v in mh.items()} | {f"target_thr_{k}": v for k, v in mt.items()}
    summ |= {f"{w}_nb_{t}": V.net_benefit(y, special.expit(s), t) for w, s in (("home", s_h), ("target", s_t))
             for t in THR}
    write(pd.DataFrame([summ]).assign(source_note=src_note("b"), registration=REG), "T4a_collings_equivalence",
          "T4a Collings: gate, paired ΔAUROC (90% CI), calibration, cross-validated threshold (registration §4 B i-ii)")
    rows = []
    for m in V.MAPPINGS:
        for sd in SEEDS:
            al = V.cross_fitted_alignment(xl, xi, y, sd, m)
            pb = al["positive_below"]
            pos = lambda x: np.where(pb, x < al["threshold"], x > al["threshold"])  # noqa: E731
            r = {"mapping": m, "split_seed": sd}
            for k, s, x in (("home", al["s_home"], xl), ("raw", al["s_raw"], xi), ("aligned", al["s_aligned"],
                                                                                    al["mapped"])):
                c = V.calibration_logit(y, s)
                tm = V.threshold_metrics(y, pos(x))
                r |= {f"{k}_citl": c["citl"], f"{k}_slope": c["slope"], f"{k}_ici": c["ici"],
                      f"{k}_fails": c["calibration_fails"], f"{k}_sens": tm["sens"], f"{k}_spec": tm["spec"]}
                r |= {f"{k}_nb_{t}": V.net_benefit(y, special.expit(s), t) for t in THR}
            r["recovery_ici"] = (r["raw_ici"] - r["aligned_ici"]) / (r["raw_ici"] - r["home_ici"])
            r |= {f"bf_aligned_vs_raw_per1000_{t}": 1000 * (r[f"aligned_nb_{t}"] - r[f"raw_nb_{t}"]) for t in THR}
            rows.append(r)
    A = pd.DataFrame(rows)
    write(A.assign(source_note=src_note("b")), "T4b_collings_alignment_splits",
          "T4b Collings label-free alignment, per split (20 splits x 2 mappings; aggregates over 94 patients)")
    num = [c for c in A.columns if c not in ("mapping", "split_seed") and A[c].dtype != bool]
    S = []
    for m, g in A.groupby("mapping"):
        for c in num:
            v = g[c].to_numpy(float)
            S.append({"mapping": m, "metric": c, "median": np.median(v), "p2_5": np.quantile(v, 0.025),
                      "p97_5": np.quantile(v, 0.975), "min": v.min(), "max": v.max()})
        for k in ("home", "raw", "aligned"):
            S.append({"mapping": m, "metric": f"{k}_fails_share", "median": g[f"{k}_fails"].mean()})
    write(pd.DataFrame(S).assign(source_note=src_note("b")), "T4c_collings_alignment_summary",
          "T4c Collings alignment: distribution over 20 splits")
    print(pd.Series(summ).to_string())
    print(pd.DataFrame(S).query("metric in ['raw_ici','aligned_ici','home_ici','recovery_ici','aligned_sens',"
                                "'raw_sens','home_sens','aligned_spec']").round(3).to_string())


# ------------------------------------------------------------------------------------------------ C
def _c_seed(sd, n_boot):
    from sklearn.model_selection import StratifiedKFold
    import phase4p_perturbation as P4
    import phase8_1_repairs as P81
    from pallorshift.evaluation.shift import _fit_calibrated
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        lab, F, cols = P81.frame("eyes_defy")
        base = F[F.perturbation == "none"].set_index("participant").loc[lab.participant]
        y = base.y.to_numpy()
        parts = []
        for tr, te in StratifiedKFold(5, shuffle=True, random_state=sd).split(base, y):
            mdl, platt, _ = _fit_calibrated(P4.model, base[cols].to_numpy(float)[tr], y[tr], 5, sd)
            g = F[F.participant.isin(set(base.index[te]))]
            parts.append(g[["participant", "perturbation", "level", "magnitude"]].assign(
                s=platt.params["a"] + platt.params["b"] * mdl.decision_function(g[cols].to_numpy(float))))
        R = pd.concat(parts)
        order = base.index
        s0 = R[R.perturbation == "none"].set_index("participant").loc[order].s.to_numpy()
        gate = V.competence_gate(y, s0, n_boot, sd)
        rows = []
        for (p, l), g in R.groupby(["perturbation", "level"], sort=False):
            s = g.set_index("participant").loc[order].s.to_numpy()
            c = V.calibration_logit(y, s)
            r = {"seed": sd, "perturbation": p, "level": l, "magnitude": float(g.magnitude.iloc[0]), "n": len(y),
                 "events": int(y.sum()), "gate_auroc": gate["auroc"], "gate_ci_low": gate["ci_low"],
                 "gate_passed": gate["passed"], "auroc": V.auroc(y, s), **c}
            if p != "none":
                d = V.delta_auroc_paired(y, s0, s, n_boot, sd)
                cls = V.classify_auroc(d["ci90_low"], d["ci90_high"])
                r |= {"delta_auroc": d["delta"], "delta_ci90_low": d["ci90_low"], "delta_ci90_high": d["ci90_high"],
                      "auroc_class": cls, "regime": V.regime(cls, c["calibration_fails"])}
            rows.append(r)
    return rows


def analysis_c(a):
    rows = guarded([delayed(_c_seed)(sd, a.n_boot) for sd in SEEDS], a.n_jobs, a.n_jobs)
    P = pd.DataFrame([r for rr in rows for r in rr])
    write(P.assign(source_note=src_note("c")), "T5b_dose_response_per_seed",
          "T5b Fold-repeated dose-response, per seed and condition (Eyes-Defy, WHO label, palpebral mask)")
    out = []
    for (p, l), g in P.groupby(["perturbation", "level"], sort=False):
        g = g[g.gate_passed]
        r = {"perturbation": p, "level": l, "magnitude": g.magnitude.iloc[0] if len(g) else np.nan,
             "n_seeds_gate_passed": len(g)}
        for k in ("auroc", "delta_auroc", "citl", "slope", "ici"):
            if k in g and g[k].notna().any():
                r |= {f"{k}_median": g[k].median(), f"{k}_p2_5": g[k].quantile(0.025),
                      f"{k}_p97_5": g[k].quantile(0.975)}
        if p != "none":
            r |= {f"median_seed_ci90_{b}": g[f"delta_ci90_{b}"].median() for b in ("low", "high")}
            cnt = g.regime.value_counts()
            r |= {f"seeds_{k}": int(cnt.get(k, 0)) for k in ("R1", "R2", "R3", "R4")}
            r["modal_regime"] = cnt.idxmax() if len(cnt) else ""
            r["shows_R1"] = bool(len(g) and cnt.get("R1", 0) >= 0.5 * len(g))
        out.append(r)
    S = pd.DataFrame(out).assign(source_note=src_note("c"), registration=REG,
                                 scope="Eyes-Defy, WHO sex-specific label, palpebral mask; controlled perturbation, "
                                       "not a natural shift; summary over gate-passing seeds")
    write(S, "T5_dose_response_fold_repeat", "T5 Fold-repeated dose-response (20 seeds): regimes per condition")
    print(S[["perturbation", "level", "n_seeds_gate_passed", "delta_auroc_median", "citl_median", "slope_median",
             "seeds_R1", "seeds_R2", "seeds_R3", "seeds_R4", "modal_regime"]].round(3).to_string())


# ------------------------------------------------------------------------------------------------ verdict
def verdict(a):
    A = pd.read_csv(TAB / "T2a_transfer_summary.csv")
    Bc = pd.read_csv(TAB / "T4a_collings_equivalence.csv")
    Cc = pd.read_csv(TAB / "T5_dose_response_fold_repeat.csv")
    T1 = pd.read_csv(config.RESULTS / "claim_1" / "tables" / "T1_region_transfer.csv")
    d = T1[(T1.direction == "India_to_Italy") & (T1.condition == "A") & (T1.metric == "auroc")].iloc[0]
    real = [{"analysis": r.analysis, "gate_passed": bool(r.gate_passed), "regime": r.regime,
             "cost_deterioration": bool(r.cost_deterioration)} for r in A.itertuples()]
    b = Bc.iloc[0]
    real.append({"analysis": "B", "gate_passed": bool(b.gate_passed), "regime": b.regime,
                 "cost_deterioration": bool(b.cost_deterioration)})
    c_r1 = bool(Cc.shows_R1.fillna(False).astype(bool).any())
    v, why = V.verdict(real, c_r1)
    rows = [{**r, "role": "PRIMARY" if r["analysis"] == "A-primary" else "supporting (real shift)",
             "in_verdict": r["gate_passed"], "status": "" if r["gate_passed"] else "UNINFORMATIVE (gate failed)"}
            for r in real]
    rows.append({"analysis": "C", "role": "supporting (controlled perturbation)", "gate_passed":
                 bool((Cc.n_seeds_gate_passed > 0).all()), "regime": "R1 in: " + ", ".join(
                     f"{r.perturbation}/{r.level}" for r in Cc[Cc.shows_R1.fillna(False).astype(bool)].itertuples())
                 or "no condition shows R1", "in_verdict": True, "status": f"C shows R1: {c_r1}"})
    rows.append({"analysis": "D (India -> Italy pilot)", "role": "CAUTIONARY", "gate_passed": bool(d.ci_low >= V.GATE),
                 "regime": "not classified", "in_verdict": False,
                 "status": f"UNINFORMATIVE: home AUROC {d.estimate:.3f} [{d.ci_low:.3f}, {d.ci_high:.3f}] (Phase 11c T1)"})
    rows.append({"analysis": "OVERALL", "role": "§7 rule", "regime": v, "status": why})
    write(pd.DataFrame(rows).assign(source_note=src_note("verdict"), registration=REG), "T6_verdict",
          "T6 Overall Claim 1 verdict (registration §7, applied in order)")
    gates = [{"source_model": "A-primary: Eyes-Defy (combined mask, Hb<12.5)", **{k: A.iloc[0][k] for k in
              ("gate_auroc", "gate_ci_low", "gate_ci_high", "gate_passed")}},
             {"source_model": "A-secondary: Girija eye (class Hb<12.5)", **{k: A.iloc[1][k] for k in
              ("gate_auroc", "gate_ci_low", "gate_ci_high", "gate_passed")}},
             {"source_model": "B: Collings LX5 EI (10-fold CV)", **{k: b[k] for k in
              ("gate_auroc", "gate_ci_low", "gate_ci_high", "gate_passed")}}]
    P = pd.read_csv(TAB / "T5b_dose_response_per_seed.csv").query("perturbation == 'none'")
    gates.append({"source_model": "C: Eyes-Defy pooled Phase 4 model (20 seeds; median)",
                  "gate_auroc": P.gate_auroc.median(), "gate_ci_low": P.gate_ci_low.median(), "gate_ci_high": np.nan,
                  "gate_passed": f"{int(P.gate_passed.sum())}/{len(P)} seeds"})
    gates.append({"source_model": "D: India -> Italy pilot (Phase 11c, not re-run)", "gate_auroc": d.estimate,
                  "gate_ci_low": d.ci_low, "gate_ci_high": d.ci_high, "gate_passed": bool(d.ci_low >= V.GATE)})
    write(pd.DataFrame(gates).assign(gate_rule="home AUROC lower 95% CI >= 0.65", source_note=src_note("verdict")),
          "T1_competence_gate", "T1 Competence gate per source model (registration §2)")
    print(v, "|", why)


# ------------------------------------------------------------------------------------------------ figures
PAL = {"A-primary": "#0072B2", "A-secondary": "#009E73", "B": "#D55E00", "C": "#555555", "D": "#CC79A7"}


def figures(a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from phase11c_claim1 import _ci, _style
    from pallorshift.utils.figures import save_figure
    save = lambda f, n: save_figure(f, n, contains_imagery=False, directory=FIG)  # noqa: E731
    A = pd.read_csv(TAB / "T2a_transfer_summary.csv")
    Bc = pd.read_csv(TAB / "T4a_collings_equivalence.csv").iloc[0]
    S = pd.read_csv(TAB / "T5_dose_response_fold_repeat.csv").query("perturbation != 'none'")
    # F1: the key figure. ΔAUROC with 90% CI against the ±0.05 equivalence band
    rows = [(f"{r.analysis}: {r.source} → {r.target}", r.delta_auroc, r.delta_ci90_low, r.delta_ci90_high, r.regime,
             PAL[r.analysis]) for r in A.itertuples()]
    rows.append(("B: Collings LX5 → iPhone", Bc.delta_auroc, Bc.delta_ci90_low, Bc.delta_ci90_high, Bc.regime, PAL["B"]))
    rows += [(f"C: {r.perturbation} / {r.level}", r.delta_auroc_median, r.median_seed_ci90_low,
              r.median_seed_ci90_high, f"{r.modal_regime} ({int(r[f'seeds_{r.modal_regime}'])}/"
              f"{int(r.n_seeds_gate_passed)})", PAL["C"]) for _, r in S.iterrows()]
    fig, ax = plt.subplots(figsize=(8.5, 0.28 * len(rows) + 1.6))
    ax.axvspan(-0.05, 0.05, color="#e8eef6", zorder=0)
    ax.axvline(0, color="#999999", lw=0.8)
    for k, (lab, e, lo, hi, reg, col) in enumerate(rows):
        _ci(ax, [k], [e], [lo], [hi], col, horizontal=True, ms=5)
        ax.text(1.01, k, reg, transform=ax.get_yaxis_transform(), va="center", fontsize=7, color="#333333")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("ΔAUROC (target − source home), 90% CI; shaded = equivalence margin ±0.05")
    ax.set_title("Claim 1 v2: does discrimination hold? (C: median over 20 fold seeds, median per-seed 90% CI)",
                 fontsize=9, loc="left")
    _style(ax)
    fig.tight_layout()
    save(fig, "F1_delta_auroc_equivalence")
    plt.close(fig)
    # F2: calibration curves, source home vs target deployed vs EM-corrected
    Cv = pd.read_csv(TAB / "F2_calibration_curve_data.csv")
    fig, axs = plt.subplots(1, 2, figsize=(9, 4.2))
    st = {"home": ("source home (OOF)", "#0072B2", "o"), "deployed": ("target, deployed", "#D55E00", "s"),
          "em_corrected": ("target, label-free EM correction", "#009E73", "^")}
    for ax, (name, g) in zip(axs, Cv.groupby("analysis")):
        ax.plot([0, 1], [0, 1], color="#999999", lw=0.8, ls="--")
        for cond, h in g.groupby("condition"):
            lab, col, mk = st[cond]
            ax.errorbar(h.mean_predicted, h.observed, yerr=[h.observed - h.ci_low, h.ci_high - h.observed],
                        color=col, marker=mk, ms=5, lw=1.2, capsize=0, label=lab)
        r = A[A.analysis == name].iloc[0]
        ax.set_title(f"{name}: {r.source} → {r.target}", fontsize=9, loc="left")
        ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="mean predicted risk (decile)", ylabel="observed proportion (Wilson CI)")
        _style(ax)
    axs[0].legend(fontsize=7, frameon=False, loc="upper left")
    fig.text(0.01, 0.01, "Girija label: " + CAVEAT, fontsize=6, wrap=True)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save(fig, "F2_calibration_curves")
    plt.close(fig)
    # F3: Collings before / after label-free alignment, 20 splits
    T = pd.read_csv(TAB / "T4b_collings_alignment_splits.csv")
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.6))
    for ax, (met, lab) in zip(axs, (("ici", "ICI"), ("sens", "sensitivity at source threshold"),
                                    ("spec", "specificity at source threshold"))):
        for j, (m, g) in enumerate(T.groupby("mapping")):
            for i, (k, col) in enumerate((("home", "#0072B2"), ("raw", "#D55E00"), ("aligned", "#009E73"))):
                v = g[f"{k}_{met}"].to_numpy()
                x = i + 0.25 * (j - 0.5) + np.linspace(-0.05, 0.05, len(v))
                ax.plot(x, v, ls="none", marker="o" if m == "mean_ratio" else "^", ms=4, color=col, alpha=0.8)
                ax.plot([i + 0.25 * (j - 0.5) - 0.1, i + 0.25 * (j - 0.5) + 0.1], [np.median(v)] * 2, color="#222222",
                        lw=1.5)
        ax.set_xticks(range(3), ["LX5 (home)", "iPhone raw", "iPhone aligned"], fontsize=8)
        ax.set_ylabel(lab)
        _style(ax)
    axs[0].set_title("Collings: 20 cross-fitted splits; ○ mean-ratio, △ quantile; bar = median", fontsize=8,
                     loc="left")
    fig.tight_layout()
    save(fig, "F3_collings_alignment")
    plt.close(fig)
    # F4: dose-response with seed bands
    P = pd.read_csv(TAB / "T5_dose_response_fold_repeat.csv").query("perturbation != 'none'")
    perts = list(dict.fromkeys(P.perturbation))
    fig, axs = plt.subplots(2, len(perts), figsize=(max(4.0, 2.0 * len(perts)), 4.8), sharey="row", squeeze=False)
    for j, p in enumerate(perts):
        g = P[P.perturbation == p]
        x = np.arange(len(g))
        # calibration slope, not calibration-in-the-large: the latter diverges where deployed logits saturate (E2)
        for i, (k, lab) in enumerate((("delta_auroc", "ΔAUROC"), ("slope", "calibration slope (ideal 1)"))):
            ax = axs[i, j]
            ax.fill_between(x, g[f"{k}_p2_5"], g[f"{k}_p97_5"], color="#b9d3ea", lw=0)
            ax.plot(x, g[f"{k}_median"], color="#0072B2", marker="o", ms=4, lw=1.5)
            ax.axhline(0 if k == "delta_auroc" else 1, color="#999999", lw=0.8)
            if k == "delta_auroc":
                ax.axhspan(-0.05, 0.05, color="#e8eef6", zorder=0)
                ax.set_title(p, fontsize=8)
            ax.set_xticks(x, [f"L{n + 1}" for n in x], fontsize=7)
            if j == 0:
                ax.set_ylabel(lab, fontsize=8)
            _style(ax)
    fig.suptitle("Fold-repeated dose-response (Eyes-Defy; median and 2.5-97.5 percentiles over 20 seeds; "
                 "L1-L4 = registered levels in order)", fontsize=8, x=0.01, ha="left")
    fig.tight_layout()
    save(fig, "F4_dose_response_seed_bands")
    plt.close(fig)


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["features", "a", "b", "c", "verdict", "figures", "readme"])
    ap.add_argument("--n-boot", type=int, default=B_DEF)
    ap.add_argument("--n-jobs", type=int, default=4)
    a = ap.parse_args()
    PRIV.mkdir(parents=True, exist_ok=True)
    if a.step == "readme":
        import phase12_readme
        return phase12_readme.main()
    {"features": features, "a": analysis_a, "b": analysis_b, "c": analysis_c, "verdict": verdict,
     "figures": figures}[a.step](a)
    with open(PRIV / "run_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"step": a.step, "commit": commit(), "n_boot": a.n_boot, "versions": versions()}) + "\n")


if __name__ == "__main__":
    main()
