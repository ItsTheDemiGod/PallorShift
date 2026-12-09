"""Perturbation phase (changelog "Phase 4 (perturbation)"): controlled image perturbations for Claim 1, and the
India -> Italy transfer pilot. Design frozen in docs/analysis_plan_v2.1_amendment.md.

Steps (run in this order; `calibrate` is label-blind and ran before the amendment was committed):
  calibrate   magnitude calibration from tissue-masked image statistics (no labels read)
  features    chromatic features of every held-out image under every perturbation x magnitude (no labels read)
  experiment  model on unperturbed training folds, applied to perturbed held-out folds without recalibration
  pilot       India -> Italy transfer with the Italy discontinuity sensitivity analysis
  figures
Private outputs (git-ignored): data/processed/phase4p_features_<dataset>.csv, data/processed/phase4p_oof_<dataset>.csv
Tracked, aggregate only: results/tables/phase4p_*.csv, results/figures/phase4p_*.svg|pdf, logs/phase4p_*.json
Usage: python scripts/phase4p_perturbation.py <step> [--n-jobs 8] [--n-boot 2000]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from PIL import Image

from pallorshift import config
from pallorshift.data import repairs as R
from pallorshift.features import chromatic as CH
from pallorshift.features import perturbations as P

SEED, MIN = config.RANDOM_SEED, config.MIN_CELL
ED_ROOT = config.DATA_RAW / "eyes_defy" / "dataset anemia"
GI_ROOT = config.DATA_RAW / "girija"
MASK_DIR = config.DATA_INTERIM / "phase3_masks_eyes_defy"
TABLES, LOGS, PROC = config.TABLES, config.LOGS, config.DATA_PROCESSED
CAL_FILE = TABLES / "phase4p_magnitude_calibration.csv"
N_CAL_IMAGES = 40


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return o


def fingerprint(root: Path) -> list:
    return sorted((str(p.relative_to(root)), p.stat().st_size, p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file())


# ------------------------------------------------------------------------------------------------ images
def ed_participants() -> pd.DataFrame:
    p = pd.read_csv(PROC / "eyes_defy_repaired_participants.csv")
    return p[~p.excl_no_usable_palpebral.astype(bool)].reset_index(drop=True)


def ed_image(pid: str):
    """Source photograph (EXIF-oriented, box-resampled to the mask size) and the repaired palpebral mask (B8)."""
    _, cohort, num = pid.split("-")
    folder = ED_ROOT / cohort / num
    photo = next(p for p in folder.iterdir() if p.suffix.lower() == ".jpg" and not p.name.startswith("._"))
    mask, size = R.load_eyes_defy_mask(MASK_DIR, pid, "palpebral")
    return np.ascontiguousarray(R.photo_at(Image.open(photo), size)), mask


def gi_participants() -> pd.DataFrame:
    """Repaired Girija analysis set: one conjunctiva image per participant (left where available), duplicates and
    missing Hb excluded, exactly as in Phase 3."""
    p = pd.read_csv(PROC / "girija_repaired_participants.csv")
    im = pd.read_csv(PROC / "phase3_girija_conjunctiva_images.csv", usecols=["participant", "view", "path"])
    im = im.merge(p[["participant", "hb_g_dl", "y_hb_lt_12_5", "excl_cross_participant_duplicate"]], on="participant")
    im = im[im.hb_g_dl.notna() & ~im.excl_cross_participant_duplicate.astype(bool)]
    return im.sort_values(["participant", "view"]).groupby("participant").head(1).reset_index(drop=True)


def gi_image(rel: str):
    rgb = np.asarray(Image.open(GI_ROOT / rel).convert("RGB"))
    return np.ascontiguousarray(rgb), R.girija_tissue_mask(rgb)


# ------------------------------------------------------------------------------------------------ calibrate
def tissue_stats(tab: pd.DataFrame) -> pd.DataFrame:
    """The calibration statistics from the chromatic tables (same definitions as perturbations.colour_statistics)."""
    r, g, b = tab.chr_rgb_r_mean, tab.chr_rgb_g_mean, tab.chr_rgb_b_mean
    return pd.DataFrame({"log_b_over_r": np.log(b / r), "log_g_over_rb": np.log(g / np.sqrt(r * b)),
                         "L_mean": tab.chr_lab_L_mean})


def _effect(name, m, imgs, stat):
    """Median over calibration images of stat(perturbed) - stat(original). Colour perturbations are per-pixel, so
    they are applied to the tissue pixels only (a 1 x k image): identical values, far cheaper."""
    return float(np.nanmedian([P.colour_statistics(P.apply(name, px, m)[0])[stat] - s0[stat] for px, s0 in imgs]))


def _solve(name, target, imgs, stat, lo, hi, tol=1e-3):
    """Magnitude with median effect = target, by bisection on [lo, hi] (effect monotone in m, tested)."""
    flo, fhi = _effect(name, lo, imgs, stat) - target, _effect(name, hi, imgs, stat) - target
    if flo * fhi > 0:
        return (hi if abs(fhi) < abs(flo) else lo), False
    for _ in range(40):
        mid = (lo + hi) / 2
        fm = _effect(name, mid, imgs, stat) - target
        if abs(fm) < tol * max(1.0, abs(target)) or hi - lo < 1e-6 * max(1.0, abs(hi)):
            return mid, True
        lo, flo, hi = (mid, fm, hi) if flo * fm > 0 else (lo, flo, mid)
    return (lo + hi) / 2, True


# physical bounds: Planckian approximation valid to 25000 K; exposure above +1.25 EV clips most tissue pixels, and
# the extractor's clipped-pixel exclusion then makes mean L* saturate (an unreachable target is set to the bound)
BOUNDS = {"white_balance": (-4800.0, 25000.0 - P.REF_K), "illuminant_change": (-3.0, 6.0), "exposure": (-3.0, 1.25),
          "gamma": (-2.0, 2.0), "melanin": (0.0, 3.0)}


def calibrate(a):
    ed = pd.read_csv(PROC / "phase3_eyes_defy_chromatic_palpebral.csv")
    ed = ed[ed.participant.isin(ed_participants().participant)]
    gi = pd.read_csv(PROC / "phase3_girija_conjunctiva_images.csv", low_memory=False)
    gi = gi.merge(gi_participants()[["participant", "view"]], on=["participant", "view"])
    se, sg = tissue_stats(ed), tissue_stats(gi.dropna(subset=["chr_rgb_r_mean"]))
    rng = np.random.default_rng(SEED)
    sample = rng.choice(ed.participant.to_numpy(), N_CAL_IMAGES, replace=False)
    imgs = []
    for pid in sample:
        im, mk = ed_image(pid)
        px = np.ascontiguousarray(im[mk][None])
        imgs.append((px, P.colour_statistics(px)))
    rows = []
    for name, stat in P.CAL_STAT.items():
        sd = float(se[stat].std(ddof=1))
        diff = float(sg[stat].median() - se[stat].median())
        sign = np.sign(diff) if diff != 0 else 1.0
        if name == "melanin":
            sign = -1.0  # melanin can only darken (one-sided); the Girija direction (lighter) is recorded as a mismatch
        targets = {"within_eyes_defy_1sd": sign * sd, "eyes_defy_to_girija": sign * abs(diff),
                   "beyond_2x": sign * 2 * max(abs(diff), sd), "beyond_3x": sign * 3 * max(abs(diff), sd)}
        lo, hi = BOUNDS[name]
        for level, t in targets.items():
            m, ok = _solve(name, t, imgs, stat, *((0.0, hi) if t * _effect(name, hi, imgs, stat) > 0 else (lo, 0.0)))
            rows.append({"perturbation": name, "statistic": stat, "level": level, "target_change": t,
                         "magnitude": round(m, 4), "achieved_change": _effect(name, m, imgs, stat), "reached": ok,
                         "eyes_defy_sd": sd, "eyes_defy_median": float(se[stat].median()),
                         "girija_median": float(sg[stat].median()), "girija_minus_eyes_defy": diff,
                         "direction_matches_girija": bool(np.sign(t) == np.sign(diff)),
                         "n_eyes_defy": len(se), "n_girija": int(sg[stat].notna().sum()), "n_calibration_images": len(imgs)})
    cal = pd.DataFrame(rows)
    # JPEG and the controls are not calibrated on a colour statistic (basis recorded in the amendment)
    fixed = [("jpeg", "quality", "eyes_defy_and_girija_native_q95", 5.0), ("jpeg", "quality", "app_default_q75", 25.0),
             ("jpeg", "quality", "beyond_q50", 50.0), ("jpeg", "quality", "beyond_q25", 75.0),
             ("rotation", "degrees", "small_2deg", 2.0), ("rotation", "degrees", "handheld_5deg", 5.0),
             ("rotation", "degrees", "beyond_10deg", 10.0), ("rotation", "degrees", "beyond_15deg", 15.0),
             ("translation", "pixels", "phase3_alignment_search_6px", 6.0), ("translation", "pixels", "12px", 12.0),
             ("translation", "pixels", "25px", 25.0), ("translation", "pixels", "50px", 50.0)]
    cal = pd.concat([cal, pd.DataFrame([{"perturbation": n, "statistic": s, "level": l, "magnitude": m}
                                        for n, s, l, m in fixed])], ignore_index=True)
    cal.to_csv(CAL_FILE, index=False)
    print(cal.drop(columns=["n_eyes_defy", "n_girija", "n_calibration_images"]).to_string())


def conditions() -> list[tuple[str, float, str]]:
    cal = pd.read_csv(CAL_FILE)
    out = [("none", 0.0, "identity")]
    out += [(r.perturbation, float(r.magnitude), r.level) for r in cal.itertuples()]
    return out


# ------------------------------------------------------------------------------------------------ features (label-blind)
def _features_one(ds, i, pid, rel, conds):
    img, mask = ed_image(pid) if ds == "eyes_defy" else gi_image(rel)
    out = []
    for name, m, level in conds:
        row = {"participant": pid, "perturbation": name, "level": level, "magnitude": m}
        try:
            im2, mk2, _ = (img, mask, None) if name == "none" else P.apply(name, img, m, mask=mask, seed=SEED + i)
            row.update(CH.extract(im2, mk2))
        except ValueError as e:  # e.g. too few unclipped tissue pixels: a real deployment failure, recorded
            row["feature_error"] = str(e)[:120]
        out.append(row)
    return out


def features(a):
    conds = conditions()
    for ds in ("eyes_defy", "girija"):
        parts = ed_participants() if ds == "eyes_defy" else gi_participants()
        rel = parts["path"] if "path" in parts else pd.Series([None] * len(parts))
        before = fingerprint(config.DATA_RAW / ("eyes_defy" if ds == "eyes_defy" else "girija"))
        rows = Parallel(n_jobs=a.n_jobs, batch_size=4)(delayed(_features_one)(ds, i, pid, r, conds)
                                                        for i, (pid, r) in enumerate(zip(parts.participant, rel)))
        assert fingerprint(config.DATA_RAW / ("eyes_defy" if ds == "eyes_defy" else "girija")) == before, "raw changed"
        F = pd.DataFrame([r for rr in rows for r in rr])
        F.to_csv(PROC / f"phase4p_features_{ds}.csv", index=False)
        err = F.groupby(["perturbation", "level"]).apply(lambda d: d.chr_rgb_r_mean.isna().sum(), include_groups=False)
        print(ds, F.participant.nunique(), "participants;", len(conds), "conditions; extraction failures:",
              err[err > 0].to_dict())


# ------------------------------------------------------------------------------------------------ experiment
def model():
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import make_pipeline

    from pallorshift.evaluation.shift import default_model
    return make_pipeline(SimpleImputer(strategy="median", add_indicator=True), default_model())


def labelled(ds) -> pd.DataFrame:
    """Participants with label and Phase 2 fold of record (plan v2 section 7)."""
    folds = pd.read_csv(PROC / "splits" / f"{ds}_folds.csv")[["participant", "fold"]]
    if ds == "eyes_defy":
        p = ed_participants()
        p = p[~p.excl_missing_hb.astype(bool)].assign(y=lambda d: d.y_who_sex_specific.astype(int))
    else:
        p = gi_participants().assign(y=lambda d: d.y_hb_lt_12_5.astype(int))
    return p.merge(folds, on="participant", how="left", validate="one_to_one")


def oof_predictions(ds):
    """Train on UNPERTURBED training folds (+ Platt on the training folds' inner out-of-fold predictions: the
    deployed calibration), apply to every perturbed version of the held-out fold, no recalibration."""
    from pallorshift.evaluation.shift import _fit_calibrated

    lab = labelled(ds)
    assert lab.fold.notna().all(), "participant without a fold of record"
    F = pd.read_csv(PROC / f"phase4p_features_{ds}.csv", low_memory=False)
    cols = CH.chromatic_columns(F.columns)
    F = F.merge(lab[["participant", "y", "fold"]], on="participant")
    base = F[F.perturbation == "none"].set_index("participant").loc[lab.participant]
    out = []
    for k in sorted(lab.fold.unique()):
        tr = base[base.fold != k]
        te_ids = set(lab.participant[lab.fold == k])
        assert not te_ids & set(tr.index), "participant on both sides of the split"
        mdl, platt, _ = _fit_calibrated(model, tr[cols].to_numpy(float), tr.y.to_numpy(), 5, SEED)
        te = F[F.participant.isin(te_ids)]
        raw = mdl.predict_proba(te[cols].to_numpy(float))[:, 1]
        out.append(te[["participant", "perturbation", "level", "magnitude", "y", "fold"]].assign(
            p_raw=raw, p=platt.apply(raw), feature_failed=te.chr_rgb_r_mean.isna().to_numpy()))
    O = pd.concat(out, ignore_index=True)
    # cross-fitted recalibration of each perturbed condition (Platt on the other folds' perturbed predictions):
    # the benefit-forgone comparator; never used for the deployed metrics
    from pallorshift.evaluation.recalibration import PlattScaling
    O["p_recal"] = np.nan
    for _, g in O.groupby(["perturbation", "level"]):
        for k in g.fold.unique():
            fit, ap = g[g.fold != k], g[g.fold == k]
            O.loc[ap.index, "p_recal"] = PlattScaling(clip_eps=1e-6).fit(fit.y.to_numpy(), fit.p.to_numpy()).apply(ap.p.to_numpy())
    O.to_csv(PROC / f"phase4p_oof_{ds}.csv", index=False)
    return O


CLIPP = 1e-6
THRESHOLDS = (0.1, 0.2, 0.3)


def _c(p):
    return np.clip(np.asarray(p, float), CLIPP, 1 - CLIPP)


def m_auroc(y, p):
    from pallorshift.evaluation import calibration as C
    return C.discrimination_metrics(y, _c(p))["auroc"].value


def m_ab(y, p):
    from pallorshift.evaluation import calibration as C
    s = C.calibration_intercept_and_slope(y, _c(p)).slope
    return (s.details["slope_model_intercept"], s.value) if s.ok else (np.nan, np.nan)


def m_ici(y, p):
    from pallorshift.evaluation import calibration as C
    return C.integrated_calibration_index(y, _c(p)).value


def _condition_rows(ds, name, level, mag, y, p0, pk, rk, n_boot):
    from pallorshift.evaluation import calibration as C
    from pallorshift.evaluation.bootstrap import paired_bootstrap_difference as pbd
    from pallorshift.evaluation.shift import benefit_forgone, net_benefit

    s = C.calibration_intercept_and_slope(y, _c(pk)).slope
    a, b = (s.details["slope_model_intercept"], s.value) if s.ok else (np.nan, np.nan)
    se_a, se_b = (s.details["slope_model_intercept_se"], s.details["se"]) if s.ok else (np.nan, np.nan)
    row = {"dataset": ds, "perturbation": name, "level": level, "magnitude": mag, "n": len(y), "events": int(y.sum()),
           "auroc": m_auroc(y, pk), "intercept": a, "intercept_ci_low": a - 1.96 * se_a, "intercept_ci_high": a + 1.96 * se_a,
           "slope": b, "slope_ci_low": b - 1.96 * se_b, "slope_ci_high": b + 1.96 * se_b, "ici": m_ici(y, pk),
           "mean_predicted": float(pk.mean()), "prevalence": float(y.mean())}
    stats_ = {"auroc": m_auroc, "intercept": lambda y_, p_: m_ab(y_, p_)[0], "slope": lambda y_, p_: m_ab(y_, p_)[1],
              "ici": m_ici}
    for k, f in stats_.items():
        if name == "none":
            row.update({f"d_{k}": 0.0, f"d_{k}_ci_low": 0.0, f"d_{k}_ci_high": 0.0, f"d_{k}_mde80": np.nan})
            continue
        r = pbd(lambda y_, a_, b_: f(y_, b_), lambda y_, a_, b_: f(y_, a_), y, p0, pk, n_resamples=n_boot, seed=SEED,
                strata=y)
        # minimum detectable difference at 80% power, two-sided 5%, from the bootstrap SE (A1)
        row.update({f"d_{k}": r.point, f"d_{k}_ci_low": r.lower, f"d_{k}_ci_high": r.upper,
                    f"d_{k}_mde80": 2.8016 * (r.upper - r.lower) / 3.92, f"d_{k}_boot_failed": r.n_failed})
    for t in THRESHOLDS:
        bf = benefit_forgone(y, _c(pk), _c(rk), t)
        r = pbd(lambda y_, a_, b_: net_benefit(y_, _c(b_), t), lambda y_, a_, b_: net_benefit(y_, _c(a_), t),
                y, pk, rk, n_resamples=n_boot, seed=SEED, strata=y)
        row.update({f"nb_deployed_t{t}": bf["nb_deployed"], f"nb_recalibrated_t{t}": bf["nb_recalibrated"],
                    f"benefit_forgone_t{t}": bf["benefit_forgone"], f"benefit_forgone_t{t}_ci_low": r.lower,
                    f"benefit_forgone_t{t}_ci_high": r.upper, f"nb_unperturbed_t{t}": net_benefit(y, _c(p0), t)})
    curve = C.reliability_curve(y, _c(pk))
    sm = curve["smoothed"]
    sm = (sm.assign(dataset=ds, perturbation=name, level=level, magnitude=mag) if sm is not None else None)
    return row, sm


def experiment(a):
    rows, curves, fails = [], [], []
    for ds in ("eyes_defy", "girija"):
        O = oof_predictions(ds)
        base = O[O.perturbation == "none"].set_index("participant")
        jobs = []
        for (name, level), g in O.groupby(["perturbation", "level"], sort=False):
            g = g.set_index("participant").loc[base.index]
            fails.append({"dataset": ds, "perturbation": name, "level": level, "feature_failures": int(g.feature_failed.sum())})
            jobs.append(delayed(_condition_rows)(ds, name, level, float(g.magnitude.iloc[0]), base.y.to_numpy(),
                                                 base.p.to_numpy(), g.p.to_numpy(), g.p_recal.to_numpy(), a.n_boot))
        for r, sm in Parallel(n_jobs=a.n_jobs)(jobs):
            rows.append(r)
            if sm is not None:
                curves.append(sm)
    D = pd.DataFrame(rows).merge(pd.DataFrame(fails), on=["dataset", "perturbation", "level"])
    D["scope"] = np.where(D.dataset == "girija", "MECHANISM test only: Girija label is a donor-deferral cut (Hb<12.5), "
                          "dataset excluded from screening analysis", "Eyes-Defy, WHO sex-specific label; mechanism "
                          "demonstration, not a screening-accuracy claim")
    D.to_csv(TABLES / "phase4p_dose_response.csv", index=False)
    pd.concat(curves).to_csv(TABLES / "phase4p_reliability_curves.csv", index=False)
    V = verdicts(D)
    V.to_csv(TABLES / "phase4p_prediction_verdicts.csv", index=False)
    print(V.to_string())


LEVEL_ORDER = ["identity", "within_eyes_defy_1sd", "eyes_defy_to_girija", "beyond_2x", "beyond_3x"]


def verdicts(D) -> pd.DataFrame:
    """Pre-specified rules of amendment v2.1 section 4."""
    from scipy.stats import spearmanr

    out = []
    for (ds, name), g in D[D.perturbation != "none"].groupby(["dataset", "perturbation"]):
        base = D[(D.dataset == ds) & (D.perturbation == "none")]
        g2 = pd.concat([base, g]).sort_values("magnitude", key=lambda s: s.abs())
        auroc_stable = bool(((g.d_auroc.abs() <= 0.02) | ((g.d_auroc_ci_low <= 0) & (g.d_auroc_ci_high >= 0))).all())
        excl = lambda lo, hi: (lo > 0) | (hi < 0)  # noqa: E731
        cal_moves_all = excl(g.d_intercept_ci_low, g.d_intercept_ci_high) | excl(g.d_slope_ci_low, g.d_slope_ci_high)
        rho = float(spearmanr(np.arange(len(g2)), g2.ici).statistic)
        row = {"dataset": ds, "perturbation": name, "auroc_stable_all_levels": auroc_stable,
               "max_abs_d_auroc": float(g.d_auroc.abs().max()), "spearman_ici_vs_magnitude": rho,
               "monotone_ici": rho >= 0.9, "n_levels_calibration_moved": int(cal_moves_all.sum()),
               "n_levels_auroc_ci_excludes_0": int(excl(g.d_auroc_ci_low, g.d_auroc_ci_high).sum())}
        if name in P.CONTROLS:
            moved = excl(g.d_auroc_ci_low, g.d_auroc_ci_high) | cal_moves_all
            row["prediction"] = "HELD (no appreciable movement)" if not moved.any() else \
                f"FAILED: control moved at {int(moved.sum())} of {len(g)} levels"
        elif name == "jpeg":
            low = g[g.magnitude <= 25]
            moved = excl(low.d_auroc_ci_low, low.d_auroc_ci_high) | excl(low.d_intercept_ci_low, low.d_intercept_ci_high) \
                | excl(low.d_slope_ci_low, low.d_slope_ci_high)
            row["prediction"] = ("HELD (no appreciable change at q95/q75)" if not moved.any()
                                 else "FAILED: change at q95/q75")
        else:
            big = g[g.level.isin(["eyes_defy_to_girija", "beyond_2x", "beyond_3x"])]
            cal_big = bool((excl(big.d_intercept_ci_low, big.d_intercept_ci_high)
                            | excl(big.d_slope_ci_low, big.d_slope_ci_high)).all())
            row["calibration_moves_at_dataset_scale_and_beyond"] = cal_big
            parts = [("AUROC not stable", auroc_stable), ("calibration did not move at dataset scale", cal_big),
                     ("not monotone", rho >= 0.9)]
            failed = [t for t, ok in parts if not ok]
            row["prediction"] = "HELD" if not failed else "FAILED: " + "; ".join(failed)
        out.append(row)
    return pd.DataFrame(out)


# ------------------------------------------------------------------------------------------------ transfer pilot
def pilot(a):
    """India -> Italy, no recalibration (amendment v2.1 sections 2-3). A demonstration of the mechanism under prior
    shift; not a statement about either country."""
    from scipy import special
    from sklearn.model_selection import StratifiedKFold

    from pallorshift.evaluation import calibration as C
    from pallorshift.evaluation.bootstrap import paired_bootstrap_difference as pbd
    from pallorshift.evaluation.recalibration import PlattScaling
    from pallorshift.evaluation.shift import (_fit_calibrated, attribute_shift, benefit_forgone, cell_metrics,
                                              cox_recalibration_test, net_benefit)

    lab = labelled("eyes_defy")
    F = pd.read_csv(PROC / "phase4p_features_eyes_defy.csv", low_memory=False)
    F = F[F.perturbation == "none"].merge(lab[["participant", "y", "cohort", "italy_batch"]], on="participant")
    cols = CH.chromatic_columns(F.columns)
    src, tgt = F[F.cohort == "India"], F[F.cohort == "Italy"]
    mdl, platt, ps = _fit_calibrated(model, src[cols].to_numpy(float), src.y.to_numpy(), 5, SEED)
    pt = platt.apply(mdl.predict_proba(tgt[cols].to_numpy(float))[:, 1])
    ys, yt = src.y.to_numpy(), tgt.y.to_numpy()
    # cross-fitted target recalibration (benefit-forgone comparator only)
    pr = np.full(len(yt), np.nan)
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=SEED).split(pt, yt):
        pr[te] = PlattScaling(clip_eps=CLIPP).fit(yt[tr], pt[tr]).apply(pt[te])

    def frame(name, y, p):
        r = {m["metric"]: m for m in cell_metrics(y, _c(p))}
        cox = cox_recalibration_test(y, _c(p))
        d = {"set": name, "n": len(y), "events": int(y.sum()) if y.sum() >= MIN else f"<{MIN}",
             "non_events": int((1 - y).sum()) if (1 - y).sum() >= MIN else f"<{MIN}", "mean_predicted": float(np.mean(p)),
             "cox_lr_p": cox.details.get("p_value", np.nan), "cox_reason": cox.reason}
        for k in ("auroc", "calibration_intercept", "calibration_slope", "ici"):
            m = r.get(k, {})
            d.update({k: m.get("value", np.nan), f"{k}_ci_low": m.get("ci_low", np.nan),
                      f"{k}_ci_high": m.get("ci_high", np.nan), f"{k}_reason": m.get("reason")})
        if y.sum() < MIN or (1 - y).sum() < MIN:  # hard constraint 5 applied to events
            for k in ("auroc", "calibration_intercept", "calibration_slope", "ici"):
                d.update({k: np.nan, f"{k}_ci_low": np.nan, f"{k}_ci_high": np.nan,
                          f"{k}_reason": f"NOT COMPUTABLE: fewer than {MIN} events or non-events"})
        else:
            d["prevalence"] = float(y.mean())
        return d

    sets = [("India_source_out_of_fold", ys, ps, None), ("Italy_pooled_target_PRIMARY", yt, pt, None)]
    for b in ("Italy_1_31", "Italy_32_123"):
        m = (tgt.italy_batch == b).to_numpy()
        sets.append((f"{b}_target_SENSITIVITY", yt[m], pt[m], m))
    T = pd.DataFrame([frame(n, y, p) for n, y, p, _ in sets])

    # AUROC change target - source: bootstrap within domain x class (sizes fixed), Phase 4 strata option
    yy, pp = np.r_[ys, yt], np.r_[ps, pt]
    dom = np.r_[np.zeros(len(ys)), np.ones(len(yt))]

    def auc_on(which):
        return lambda y_, p_, d_: m_auroc(y_[d_ == which], p_[d_ == which])

    dau = pbd(auc_on(1), auc_on(0), yy, pp, dom, n_resamples=a.n_boot, seed=SEED, strata=dom * 2 + yy)
    att = attribute_shift(yt, _c(pt), ys, _c(ps), seed=SEED)
    comp = att["components"].assign(set="Italy_pooled_target_PRIMARY")
    att_rows = [comp]
    m131 = (tgt.italy_batch == "Italy_1_31").to_numpy()
    try:
        att_rows.append(attribute_shift(yt[m131], _c(pt[m131]), ys, _c(ps), seed=SEED)["components"]
                        .assign(set="Italy_1_31_target_SENSITIVITY"))
    except Exception as e:  # noqa: BLE001 - reported, not hidden
        att_rows.append(pd.DataFrame([{"set": "Italy_1_31_target_SENSITIVITY", "component": "all",
                                       "quantity": f"NOT COMPUTABLE: {e}"}]))
    att_rows.append(pd.DataFrame([{"set": "Italy_32_123_target_SENSITIVITY", "component": "all",
                                   "quantity": f"NOT COMPUTABLE: fewer than {MIN} events"}]))
    A = pd.concat(att_rows, ignore_index=True)
    nb = []
    for t in THRESHOLDS:
        bf = benefit_forgone(yt, _c(pt), _c(pr), t)
        r = pbd(lambda y_, a_, b_: net_benefit(y_, _c(b_), t), lambda y_, a_, b_: net_benefit(y_, _c(a_), t),
                yt, pt, pr, n_resamples=a.n_boot, seed=SEED, strata=yt)
        nb.append({**bf, "ci_low": r.lower, "ci_high": r.upper, "nb_treat_all": yt.mean() - (1 - yt.mean()) * t / (1 - t)})
    NB = pd.DataFrame(nb)
    # achieved power (A1): Phase 2 simulation at these exact sizes, plus the intercept MDE from its Wald SE
    pw = pd.read_csv(TABLES / "phase2_power_claim1_eyes_defy_cohorts.csv")
    pw = pw[pw.held_out == "Italy"][["n", "prevalence", "effect_slope", "power"]]
    se_int = (T.loc[1, "calibration_intercept_ci_high"] - T.loc[1, "calibration_intercept_ci_low"]) / 3.92
    power = {"slope_power_table_italy": pw.to_dict("records"), "intercept_se": se_int,
             "intercept_mde80": 2.8016 * se_int,
             "predicted_prior_component": float(special.logit(yt.mean()) - special.logit(ys.mean()))}
    curves = []
    for n, y, p, _ in sets:
        if y.sum() >= MIN and (1 - y).sum() >= MIN:
            sm = C.reliability_curve(y, _c(p))["smoothed"]
            if sm is not None:
                curves.append(sm.assign(set=n))
            bn = C.reliability_curve(y, _c(p))["binned"].assign(set=n)
            curves.append(bn)
    scope = "Mechanism demonstration under prior shift; NOT a statement about India, Italy or either population"
    T.assign(scope=scope).to_csv(TABLES / "phase4p_pilot_metrics.csv", index=False)
    A.assign(scope=scope).to_csv(TABLES / "phase4p_pilot_attribution.csv", index=False)
    NB.assign(scope=scope).to_csv(TABLES / "phase4p_pilot_net_benefit.csv", index=False)
    pd.concat(curves).assign(scope=scope).to_csv(TABLES / "phase4p_pilot_calibration_curves.csv", index=False)
    summary = {"auroc_change_target_minus_source": [dau.point, dau.lower, dau.upper], "auroc_boot_failed": dau.n_failed,
               "waterfall": att["waterfall"], "flags": att["flags"], "residual_null_p": att["residual_null_p"],
               "power": power, "platt_source": platt.params, "scope": scope}
    (LOGS / "phase4p_pilot_summary.json").write_text(json.dumps(jsonable(summary), indent=1))
    pd.set_option("display.width", 250)
    print(T.to_string()); print(A.to_string()); print(NB.to_string()); print(json.dumps(jsonable(summary), indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["calibrate", "features", "experiment", "pilot", "figures"])
    ap.add_argument("--n-jobs", type=int, default=8)
    ap.add_argument("--n-boot", type=int, default=2000)
    a = ap.parse_args()
    a.n_jobs = min(a.n_jobs, 8)
    {"calibrate": calibrate, "features": features, "experiment": experiment, "pilot": pilot}[a.step](a)


if __name__ == "__main__":
    main()
