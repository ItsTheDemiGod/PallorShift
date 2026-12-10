"""Claim 3 analysis: registration v2 §6-§10 (`docs/claim3_registration_v2.md`, frozen at ccca847, tag
`claim3-v2-registration`) with every §14 entry: K1-K18, the Phase 10.1 amendment and clarifications, and the Phase 11a
"Analysis clarification before real data" AC1-AC23. Written and tested on SYNTHETIC features only, and committed
before any real-image Claim 3 feature existed (D-117).

Input: the runner's unit files (`scripts/phase11_claim3_run.py`), <units>/<site>/<image>/<member>_<level>.json, status
"ok" (features) or "blocked" (64 px floor); a unit without a file is a failed unit (AC1).

- Robustness (no labels): participant flow, §3 NaN rule, per-feature ICC(A,1) / ICC(C,1) with participant-cluster
  percentile bootstrap CIs, Zwanenburg class, within-subject CV (descriptive, D-110), family summaries, Δ per member,
  arm and level (and per tier), the §7 verdict, H3-T1, Girija left vs right palm (§9b), Eyes-Defy Italy strata.
- Informativeness (labels are read ONLY by `load_labels`, which only `informativeness` calls): per-feature |AUROC - 0.5|,
  nested-CV family AUROC (§6.3), matched-information H3-X (§6.4), model-level secondary and H3-S (§6.5, Eyes-Defy),
  India vs Italy (§9a). Every Girija informativeness output carries the D-095 caveat verbatim.
"""
from __future__ import annotations

import json
import subprocess
import warnings
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from pallorshift import config
from pallorshift.config import MIN_CELL, RANDOM_SEED
from pallorshift.evaluation.device_agreement import bootstrap_weights
from pallorshift.features import structural as S

CAVEAT = ("H-DEF supported by the pre-registered rule, but resting mainly on P1 (whole-number heaping); class = "
          "probable donor-deferral label at Hb <12.5; continuous Hb unusable.")
MEMBERS = ("white_balance", "exposure", "gamma", "gaussian_blur", "downsample", "jpeg")
ARMS = {"photo": MEMBERS[:3], "res": MEMBERS[3:]}
LEVELS = ("mild", "moderate", "strong")
CLEAN = ("clean", "clean")
SETTINGS = [(m, lv) for m in MEMBERS for lv in LEVELS]
PRIMARY = ("eyes_defy_conjunctiva", "girija_palm")
SECONDARY = ("girija_eye",)
# §8 MDE of record, upper ends (rho = 0.9, "the realistic one"); Girija eye uses Girija palm's (AC10)
MDE = {"eyes_defy_conjunctiva": 0.083, "girija_palm": 0.041, "girija_eye": 0.041}
N_BOOT = 2000
N_CHROM = 191
NAN_SHARE_MAX, BLOCKED_SHARE_MAX = 0.05, 0.10
ROBUST_ICC, T1_ICC, T1_SHARE = 0.90, 0.99, 0.95
CS = 10.0 ** np.arange(-3, 3)  # §6.3: C in {1e-3, ..., 1e2}, 6 values
TOP_K = 10
UNDEFINED_REL_SS = 1e-20  # AC4: total sum of squares below this share of n * mean square = numerically constant
CLIPP = 1e-6


# ------------------------------------------------------------------------------------------------ data
@dataclass
class Site:
    """One site's unit outputs: X[setting] = (n_images, 264) values (NaN unless the unit is "ok")."""
    name: str
    images: list
    participant: np.ndarray
    side: np.ndarray | None
    chrom: list
    X: dict
    status: dict
    stratum: np.ndarray | None = None
    release: dict | None = None

    @property
    def features(self) -> list:
        return list(self.chrom) + list(S.FEATURES)


def _stratum(site: str, images) -> np.ndarray | None:
    """Eyes-Defy Italy sensitivity strata (amendment v2.1), from the participant ID only (no label)."""
    if site != "eyes_defy_conjunctiva":
        return None
    out = []
    for i in images:
        _, cohort, num = i.split("-")
        out.append("India" if cohort == "India" else ("Italy_1_31" if int(num) <= 31 else "Italy_32_123"))
    return np.array(out)


def site_index(site: str, units=None):
    """(images, participant per image, side per image or None, release counts) exactly as the runner lists them."""
    if site == "eyes_defy_conjunctiva":
        m = pd.read_csv(config.DATA_PROCESSED / "phase3_eyes_defy_masks.csv", usecols=["participant", "kind", "used"])
        imgs = sorted(m[(m.kind == "forniceal_palpebral") & m.used.astype(bool)].participant.unique())
        rel = pd.read_csv(config.DATA_PROCESSED / "eyes_defy_repaired_participants.csv", usecols=["participant"])
        return imgs, np.array(imgs), None, {"participants_in_release": int(rel.participant.nunique()),
                                            "participants_with_combined_mask": len(imgs)}
    if site in ("girija_palm", "girija_eye"):
        man = pd.read_csv(config.DATA_INTERIM / f"phase8_6_exclusion_manifest_{site}.csv",
                          usecols=["path", "participant", "side", "readable", "exclusion_reason"])  # no csv_class
        keep = man[man.exclusion_reason.isna() & man.readable.astype(bool)].sort_values("path")
        rel = {"images_in_release": len(man), "participants_in_release": int(man.participant.nunique()),
               "images_excluded_by_manifest": int(man.exclusion_reason.notna().sum()),
               "images_after_manifest": len(keep), "participants_after_manifest": int(keep.participant.nunique())}
        return list(keep.path), keep.participant.to_numpy(), keep.side.to_numpy(), rel
    imgs = sorted(p.name for p in (Path(units) / site).iterdir() if p.is_dir())  # synthetic / test sites
    return imgs, np.array(imgs), None, {}


def unit_path(units, site, image, member, level) -> Path:
    return Path(units) / site / image.replace("/", "__") / f"{member}_{level}.json"


def load_site(units, site: str) -> Site:
    images, participant, side, release = site_index(site, units)
    keys = [CLEAN] + SETTINGS
    jobs = [(k, i, unit_path(units, site, img, *k)) for k in keys for i, img in enumerate(images)]

    def read(p):
        try:
            return json.loads(p.read_text())
        except FileNotFoundError:
            return None

    with ThreadPoolExecutor(16) as ex:
        recs = list(ex.map(read, [p for *_, p in jobs]))
    first = next((r for r in recs if r and r["status"] == "ok"), None)
    if first is None:
        raise ValueError(f"no ok unit at {site}")
    chrom = [k for k in first["features"] if k.startswith("chr_") and k != "chr_n_pixels"]
    if len(chrom) != N_CHROM or any(f not in first["features"] for f in S.FEATURES):
        raise ValueError("unit features are not the registered 191 + 73")
    names = chrom + list(S.FEATURES)
    X = {k: np.full((len(images), len(names)), np.nan) for k in keys}
    status = {k: np.full(len(images), "failed", dtype=object) for k in keys}
    for (k, i, _), r in zip(jobs, recs):
        if r is None:
            continue
        if r["site"] != site or r["image"] != images[i] or (r["perturbation"], r["level"]) != k:
            raise ValueError(f"unit file does not match its path: {site} {images[i]} {k}")
        status[k][i] = r["status"]
        if r["status"] == "ok":
            X[k][i] = [np.nan if r["features"][f] is None else r["features"][f] for f in names]
    return Site(site, list(images), np.asarray(participant), side, chrom, X, status, _stratum(site, images), release)


# ------------------------------------------------------------------------------------------------ ICC
def icc_masked(a, b, W=None):
    """ICC(A,1), ICC(C,1) for k = 2 conditions, per feature (columns), leaving out per feature every row where either
    value is not finite (K6 ii). W: None or (B, n) bootstrap counts. Returns two (B, F) arrays (B = 1 if W is None).
    Undefined (fewer than 2 rows, numerically constant data, zero denominator) -> NaN, never 1 (K6 iii, AC4). Data are
    centred per feature first (ICC is location-invariant) to avoid cancellation in the sums."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.ndim == 1:
        a, b = a[:, None], b[:, None]
    W = np.ones((1, len(a))) if W is None else np.atleast_2d(np.asarray(W, float))
    M = np.isfinite(a) & np.isfinite(b)
    Mf = M.astype(float)
    cnt = Mf.sum(0)
    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        c = np.where(M, (a + b) / 2, 0.0).sum(0) / np.maximum(cnt, 1)
        scale2 = np.where(M, (a * a + b * b) / 2, 0.0).sum(0) / np.maximum(cnt, 1)
        a0, b0 = np.where(M, a - c, 0.0), np.where(M, b - c, 0.0)
        n = W @ Mf
        sa, sb = W @ a0, W @ b0
        saa, sbb, sab = W @ (a0 * a0), W @ (b0 * b0), W @ (a0 * b0)
        g = (sa + sb) / (2 * n)
        sst = saa + sbb - 2 * n * g ** 2
        ssr = 2 * ((saa + 2 * sab + sbb) / 4 - n * g ** 2)
        ssc = n * ((sa / n - g) ** 2 + (sb / n - g) ** 2)
        sse = sst - ssr - ssc
        msr, msc, mse = ssr / (n - 1), ssc, sse / (n - 1)
        ia = (msr - mse) / (msr + mse + 2 * (msc - mse) / n)
        ic = (msr - mse) / (msr + mse)
    bad = (n < 2) | ~(sst > UNDEFINED_REL_SS * n * scale2)
    ia = np.where(bad | ~np.isfinite(ia), np.nan, ia)
    ic = np.where(bad | ~np.isfinite(ic), np.nan, ic)
    return ia, ic


def wcv(a, b) -> np.ndarray:
    """Within-subject CV per feature (descriptive, D-110; AC7): sqrt(mean (a - b)^2 / 2) / |mean of a and b|."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    M = np.isfinite(a) & np.isfinite(b)
    with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        s2 = np.nanmean(np.where(M, (a - b) ** 2 / 2, np.nan), 0)
        m = np.nanmean(np.where(M, (a + b) / 2, np.nan), 0)
        return np.where(m != 0, np.sqrt(s2) / np.abs(m), np.nan)


def _pct(draws, axis=0):
    """95% percentile interval over the finite draws (NaN where none)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanpercentile(np.asarray(draws, float), [2.5, 97.5], axis=axis)


def _nanmedian(x, axis=None):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmedian(x, axis=axis)


def zclass(point, lo, hi) -> str:
    """Zwanenburg et al. 2019 class from the ICC(A,1) CI (§6.1)."""
    if not np.isfinite(point):
        return "undefined"
    if np.isfinite(lo) and lo >= ROBUST_ICC:
        return "robust"
    if np.isfinite(hi) and hi < ROBUST_ICC:
        return "non-robust"
    return "indeterminate"


def participant_weights(participant, n_boot, seed=RANDOM_SEED) -> np.ndarray:
    """(n_boot, n_rows) participant-cluster bootstrap counts expanded to rows (images of one participant together)."""
    codes, uniq = pd.factorize(pd.Series(participant))
    return bootstrap_weights(len(uniq), n_boot, np.random.default_rng(seed))[:, codes]


# ------------------------------------------------------------------------------------------------ robustness
def eligible_structural(member: str) -> tuple:
    """§6.2, K3: white balance = 18 luminance; exposure, gamma = Tier 2 + Tier 3 (49); resolution members = all 73."""
    return S.eligible(member)


def _tier(f: str) -> int:
    return S.TIERS.get(f, 0)


@dataclass
class Robustness:
    site: str
    stratum: str
    names: list
    evaluated: dict
    blocked_share: dict
    dropped: set
    point: dict      # setting -> (F,) ICC(A,1)
    boot: dict       # setting -> (B, F) ICC(A,1)
    icc: pd.DataFrame
    nan: pd.DataFrame


def robustness(site: Site, n_boot=N_BOOT, seed=RANDOM_SEED, rows=None, stratum="all", base=None) -> Robustness:
    """`base` (the site-level result) fixes the floor decisions and §3 drops for a stratum analysis (K6 i, K9; AC19)."""
    rows = np.ones(len(site.images), bool) if rows is None else np.asarray(rows, bool)
    names = site.features
    W = participant_weights(site.participant[rows], n_boot, seed)
    keys = [CLEAN] + SETTINGS
    blocked = {k: float((site.status[k][rows] == "blocked").mean()) for k in keys}
    ev = {k: k == CLEAN or blocked[k] <= BLOCKED_SHARE_MAX for k in keys}  # K9
    dropped, nan_rows = set(), []
    if base is not None:
        ev, dropped = dict(base.evaluated), set(base.dropped)
    for k in keys:  # §3 NaN rule once per site over every evaluated setting, failed units counting as NaN (K6 i, AC2)
        if not ev[k] or base is not None:
            continue
        nb = site.status[k][rows] != "blocked"
        share = (~np.isfinite(site.X[k][rows][nb])).mean(0) if nb.any() else np.zeros(len(names))
        for f, s in zip(names, share):
            if s > 0:
                nan_rows.append({"site": site.name, "stratum": stratum, "member": k[0], "level": k[1], "feature": f,
                                 "nan_share": float(s), "n_images": int(nb.sum())})
            if s > NAN_SHARE_MAX:
                dropped.add(f)
    a = site.X[CLEAN][rows]
    point, boot, out = {}, {}, []
    for k in SETTINGS:
        if not ev[k]:
            continue
        b = site.X[k][rows]
        (pa,), (pc,) = icc_masked(a, b)
        ba, bc = icc_masked(a, b, W)
        lo_a, hi_a = _pct(ba)
        lo_c, hi_c = _pct(bc)
        point[k], boot[k] = pa, ba
        elig = set(eligible_structural(k[0]))
        npair = (np.isfinite(a) & np.isfinite(b)).sum(0)
        cv = wcv(a, b)
        und = (~np.isfinite(ba)).sum(0)
        for j, f in enumerate(names):
            out.append({"site": site.name, "stratum": stratum, "member": k[0], "level": k[1], "feature": f,
                        "family": "structural" if f in S.TIERS else "chromatic", "tier": _tier(f),
                        "eligible": f in elig or f not in S.TIERS, "dropped_nan_rule": f in dropped,
                        "n_pairs": int(npair[j]), "icc_a1": pa[j], "icc_a1_lo": lo_a[j], "icc_a1_hi": hi_a[j],
                        "icc_c1": pc[j], "icc_c1_lo": lo_c[j], "icc_c1_hi": hi_c[j],
                        "zwanenburg_class": zclass(pa[j], lo_a[j], hi_a[j]), "wcv_descriptive": cv[j],
                        "n_boot_undefined": int(und[j])})
    return Robustness(site.name, stratum, names, ev, blocked, dropped, point, boot, pd.DataFrame(out),
                      pd.DataFrame(nan_rows))


def default_sets(r: Robustness, chrom: list) -> tuple[dict, dict]:
    """Per member: eligible structural and chromatic features, minus §3 drops (K3, K6 i)."""
    st = {m: [f for f in eligible_structural(m) if f not in r.dropped] for m in MEMBERS}
    ch = {m: [f for f in chrom if f not in r.dropped] for m in MEMBERS}
    return st, ch


def deltas(r: Robustness, struct_sets: dict, chrom_sets: dict, label="primary") -> pd.DataFrame:
    """Δ_member = median ICC(A,1) struct - median chrom (K1); arm = mean of its three members, undefined if any member
    is (K2). Features whose full-data ICC is undefined are left out of every resample too (AC4); per resample, undefined
    ICCs are left out of that resample's median (K6 iii)."""
    pos = {f: j for j, f in enumerate(r.names)}
    rows, B = [], next(iter(r.boot.values())).shape[0] if r.boot else 0
    for lv in LEVELS:
        mem_pt, mem_bt = {}, {}
        for m in MEMBERS:
            k = (m, lv)
            row = {"site": r.site, "stratum": r.stratum, "set": label, "level": lv, "member": m, "arm": None}
            if not r.evaluated[k]:
                rows.append(row | {"delta": np.nan, "status": "not evaluated (64 px floor)"})
                continue
            p = r.point[k]
            js = [pos[f] for f in struct_sets[m] if np.isfinite(p[pos[f]])]
            jc = [pos[f] for f in chrom_sets[m] if np.isfinite(p[pos[f]])]
            if not js or not jc:
                rows.append(row | {"delta": np.nan, "n_struct": len(js), "n_chrom": len(jc),
                                   "status": "no defined feature in a family"})
                continue
            mem_pt[m] = float(np.median(p[js]) - np.median(p[jc]))
            mem_bt[m] = _nanmedian(r.boot[k][:, js], 1) - _nanmedian(r.boot[k][:, jc], 1)
            lo, hi = _pct(mem_bt[m])
            rows.append(row | {"delta": mem_pt[m], "lo": lo, "hi": hi, "n_struct": len(js), "n_chrom": len(jc),
                               "median_struct": float(np.median(p[js])), "median_chrom": float(np.median(p[jc])),
                               "n_boot_undefined": int((~np.isfinite(mem_bt[m])).sum()), "status": "ok"})
        for arm, mems in ARMS.items():
            row = {"site": r.site, "stratum": r.stratum, "set": label, "level": lv, "member": None, "arm": arm}
            if not all(m in mem_pt for m in mems):
                rows.append(row | {"delta": np.nan, "status": "undefined: a member is not evaluable (K2)"})
                continue
            bt = np.mean([mem_bt[m] for m in mems], 0)
            lo, hi = _pct(bt)
            rows.append(row | {"delta": float(np.mean([mem_pt[m] for m in mems])), "lo": lo, "hi": hi,
                               "n_boot_undefined": int((~np.isfinite(bt)).sum()), "n_boot": B, "status": "ok"})
    return pd.DataFrame(rows)


def tier_deltas(r: Robustness, chrom: list) -> pd.DataFrame:
    """Δ per structural tier (descriptive, AC8): eligible ∩ tier minus drops, against the same chromatic set."""
    st, ch = default_sets(r, chrom)
    return pd.concat([deltas(r, {m: [f for f in st[m] if _tier(f) == t] for m in MEMBERS}, ch, f"tier{t}")
                      for t in (1, 2, 3)], ignore_index=True)


def family_summary(r: Robustness) -> pd.DataFrame:
    """§6.2: per member, level and family (and tier): median ICC(A,1), share robust / indeterminate / non-robust."""
    d = r.icc[~r.icc.dropped_nan_rule]
    groups = {"chromatic": d.family == "chromatic", "structural_eligible": (d.family == "structural") & d.eligible,
              "structural_all": d.family == "structural", "tier1": d.tier == 1, "tier2": d.tier == 2,
              "tier3": d.tier == 3}
    out = []
    for (m, lv), g in d.groupby(["member", "level"], sort=False):
        for name, mask in groups.items():
            x = g[mask.loc[g.index]]
            cls = x.zwanenburg_class.value_counts()
            n = len(x)
            out.append({"site": r.site, "stratum": r.stratum, "member": m, "level": lv, "family": name,
                        "n_features": n, "median_icc_a1": float(x.icc_a1.median()) if n else np.nan,
                        "median_icc_c1": float(x.icc_c1.median()) if n else np.nan,
                        "median_wcv_descriptive": float(x.wcv_descriptive.median()) if n else np.nan,
                        **{f"share_{c}": cls.get(c, 0) / n if n else np.nan
                           for c in ("robust", "indeterminate", "non-robust", "undefined")}})
    return pd.DataFrame(out)


def half_status(arm: str, point, lo, hi, mde) -> str:
    """One half of H3-X at one site and level (§7; AC9, AC10)."""
    if not (np.isfinite(point) and np.isfinite(lo) and np.isfinite(hi)):
        return "undefined"
    if (arm == "photo" and lo > 0) or (arm == "res" and hi < 0):
        return "holds"
    if (arm == "photo" and hi < 0) or (arm == "res" and lo > 0):
        return "opposite direction"
    if np.isfinite(mde) and abs(point) < mde:
        return "INCONCLUSIVE"
    return "not detected (|delta| >= MDE, CI contains 0)" if np.isfinite(mde) else "not detected (no MDE registered)"


def verdict(delta: pd.DataFrame, primary=PRIMARY, level="strong", mde=MDE) -> dict:
    """§7 at one level from the arm rows of the primary set, stratum "all"."""
    d = delta[(delta.stratum == "all") & (delta.set == "primary") & delta.arm.notna() & (delta.level == level)]
    halves, named = {}, {}
    for s in primary:
        halves[s] = {}
        for arm in ARMS:
            x = d[(d.site == s) & (d.arm == arm)]
            pt, lo, hi = (x[c].iloc[0] if len(x) and c in x else np.nan for c in ("delta", "lo", "hi"))
            halves[s][arm] = {"delta": pt, "lo": lo, "hi": hi, "mde": mde.get(s, np.nan),
                              "status": half_status(arm, pt, lo, hi, mde.get(s, np.nan))}
        h = halves[s]
        if all(np.isfinite(h[a]["lo"]) and h[a]["lo"] > 0 for a in ARMS):
            named[s] = "structural dominance"
        elif all(np.isfinite(h[a]["hi"]) and h[a]["hi"] < 0 for a in ARMS):
            named[s] = "chromatic dominance"
        else:
            named[s] = None
    holds = {s: {a: halves[s][a]["status"] == "holds" for a in ARMS} for s in primary}
    if all(all(v.values()) for v in holds.values()):
        v, which = "CONFIRMED", []
    else:
        which = [f"both halves at {s}" for s in primary if all(holds[s].values())]
        which += [f"{a} half at every primary site" for a in ARMS if all(holds[s][a] for s in primary)]
        v = "PARTIALLY CONFIRMED" if which else "NOT CONFIRMED"
    return {"level": level, "verdict": v, "partial_which": which, "halves": halves, "named_outcomes": named,
            "primary_sites": list(primary)}


def h3_t1(r: Robustness) -> pd.DataFrame:
    """H3-T1 (§7): share of Tier 1 features (after §3 drops) with ICC(A,1) >= 0.99, per photometric member and level;
    an undefined ICC counts as not meeting it (AC11)."""
    t1 = [f for f in S.FEATURES if _tier(f) == 1 and f not in r.dropped]
    pos = {f: j for j, f in enumerate(r.names)}
    out = []
    for m in ARMS["photo"]:
        for lv in LEVELS:
            p = r.point[(m, lv)][[pos[f] for f in t1]]
            ok = np.isfinite(p) & (p >= T1_ICC)
            short = [f"{f}={v:.4f}" for f, v, o in zip(t1, p, ok) if not o]
            out.append({"site": r.site, "stratum": r.stratum, "member": m, "level": lv, "n_tier1": len(t1),
                        "share_ge_099": ok.mean(),
                        "pass": bool(ok.mean() >= T1_SHARE), "min_icc_a1": float(np.nanmin(p)) if np.isfinite(p).any()
                        else np.nan, "shortfall": "; ".join(short)})
    return pd.DataFrame(out)


def left_right(site: Site, dropped: set, n_boot=N_BOOT, seed=RANDOM_SEED) -> pd.DataFrame:
    """§9(b) Girija left vs right palm: per-feature ICC(A,1) between sides on clean images (participants with both),
    summarised as the median per family and tier with participant bootstrap CIs."""
    d = pd.DataFrame({"p": site.participant, "side": site.side, "i": range(len(site.images))})
    d = d[site.status[CLEAN] == "ok"]
    w = d.pivot_table(index="p", columns="side", values="i", aggfunc="first").dropna()
    if not {"left", "right"} <= set(w.columns) or len(w) < MIN_CELL:
        return pd.DataFrame()
    a, b = site.X[CLEAN][w.left.astype(int)], site.X[CLEAN][w.right.astype(int)]
    (pt,), _ = icc_masked(a, b)
    bt, _ = icc_masked(a, b, participant_weights(w.index.to_numpy(), n_boot, seed))
    names = site.features
    fam = {"chromatic": [f for f in site.chrom], "structural": list(S.FEATURES),
           **{f"tier{t}": [f for f in S.FEATURES if _tier(f) == t] for t in (1, 2, 3)}}
    out = []
    for k, fs in fam.items():
        j = [names.index(f) for f in fs if f not in dropped and np.isfinite(pt[names.index(f)])]
        lo, hi = _pct(_nanmedian(bt[:, j], 1))
        out.append({"site": site.name, "family": k, "n_participants": len(w), "n_features": len(j),
                    "median_icc_a1": float(np.median(pt[j])), "lo": lo, "hi": hi,
                    "note": "between-side (natural within-person) variation, not a measurement-noise floor"})
    return pd.DataFrame(out)


def flow(site: Site, r: Robustness) -> pd.DataFrame:
    """§3 participant flow: release -> manifests -> listed -> clean extracted -> per setting (ok / blocked / failed)."""
    out = [{"site": site.name, "stage": k, "images": v if "image" in k else None,
            "participants": v if "participant" in k else None} for k, v in (site.release or {}).items()]
    P = lambda m: int(pd.Series(site.participant[m]).nunique())  # noqa: E731
    allm = np.ones(len(site.images), bool)
    out.append({"site": site.name, "stage": "listed for the run", "images": len(site.images), "participants": P(allm)})
    ok_all = ok_or_blocked = allm.copy()
    for k in [CLEAN] + SETTINGS:
        st = site.status[k]
        for s in ("ok", "blocked", "failed"):
            out.append({"site": site.name, "stage": f"{k[0]}/{k[1]}: {s}", "images": int((st == s).sum()),
                        "participants": P(st == s), "level_evaluated": r.evaluated[k],
                        "blocked_share": r.blocked_share[k]})
        if r.evaluated[k]:
            ok_all = ok_all & (st == "ok")
            ok_or_blocked = ok_or_blocked & (st != "failed")
    out.append({"site": site.name, "stage": "all features extracted at every evaluated setting", "images":
                int(ok_all.sum()), "participants": P(ok_all)})
    out.append({"site": site.name, "stage": "no failed unit at any evaluated setting (floor blocks allowed)",
                "images": int(ok_or_blocked.sum()), "participants": P(ok_or_blocked)})
    out.append({"site": site.name, "stage": f"features dropped by the §3 NaN rule: {len(r.dropped)}",
                "images": None, "participants": None})
    return pd.DataFrame(out)


# ------------------------------------------------------------------------------------------------ informativeness
def load_labels(site: str) -> pd.Series:
    """Labels of record (participant -> 0/1). Called ONLY by `informativeness`."""
    if site == "eyes_defy_conjunctiva":
        p = pd.read_csv(config.DATA_PROCESSED / "eyes_defy_repaired_participants.csv",
                        usecols=["participant", "y_who_sex_specific", "excl_missing_hb"])
        p = p[~p.excl_missing_hb.astype(bool)]
        return p.set_index("participant").y_who_sex_specific.astype(int)
    if site in ("girija_palm", "girija_eye"):
        m = pd.read_csv(config.DATA_INTERIM / f"phase8_6_exclusion_manifest_{site}.csv",
                        usecols=["participant", "csv_class"]).dropna()
        c = m.csv_class.str.strip()
        if len(set(c)) != 2 or "Anemia" not in set(c):
            raise ValueError(f"unexpected Girija class values: {sorted(set(c))}")
        y = (c == "Anemia").astype(int).groupby(m.participant).agg(["min", "max"])
        if (y["min"] != y["max"]).any():
            raise ValueError("a Girija participant has two classes")
        return y["max"]
    raise ValueError(site)


def auroc_w(x, y, W=None) -> np.ndarray:
    """AUROC (ties = 1/2) of score x for binary y under bootstrap count weights W (B, n); rows with non-finite x are
    left out. Returns (B,) (B = 1 if W is None)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    W = np.ones((1, len(x))) if W is None else np.atleast_2d(np.asarray(W, float))
    ok = np.isfinite(x)
    x, y, W = x[ok], y[ok], W[:, ok]
    if not len(x):
        return np.full(len(W), np.nan)
    o = np.argsort(x, kind="mergesort")
    x, y, W = x[o], y[o], W[:, o]
    starts = np.r_[0, np.flatnonzero(np.diff(x) != 0) + 1]
    pos_g = np.add.reduceat(W * y, starts, axis=1)
    neg_g = np.add.reduceat(W * (1 - y), starts, axis=1)
    below = np.cumsum(neg_g, 1) - neg_g
    den = pos_g.sum(1) * neg_g.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, (pos_g * (below + 0.5 * neg_g)).sum(1) / den, np.nan)


def joint_ab(y, p, W=None, iters=100) -> tuple[np.ndarray, np.ndarray]:
    """Joint logistic recalibration logit P(y) = a + b logit(p) (the (a, b) of `calibration_intercept_and_slope`), by
    Newton steps vectorised over bootstrap weights. Non-convergence (e.g. separation) -> NaN."""
    from scipy.special import expit, logit

    y = np.asarray(y, float)
    lp = logit(np.clip(np.asarray(p, float), CLIPP, 1 - CLIPP))
    W = np.ones((1, len(y))) if W is None else np.atleast_2d(np.asarray(W, float))
    beta = np.zeros((len(W), 2))
    conv = np.zeros(len(W), bool)
    with np.errstate(all="ignore"):
        for _ in range(iters):
            mu = expit(beta[:, :1] + beta[:, 1:] * lp)
            v, r = W * mu * (1 - mu), W * (y - mu)
            g0, g1 = r.sum(1), (r * lp).sum(1)
            h00, h01, h11 = v.sum(1), (v * lp).sum(1), (v * lp * lp).sum(1)
            det = h00 * h11 - h01 ** 2
            d = np.column_stack([(h11 * g0 - h01 * g1) / det, (h00 * g1 - h01 * g0) / det])
            d[~np.isfinite(d)] = 0
            beta += np.clip(d, -5, 5)
            conv = np.abs(d).max(1) < 1e-10
            if conv.all():
                break
    ok = conv & np.isfinite(beta).all(1) & (np.abs(beta) < 50).all(1)
    return np.where(ok, beta[:, 0], np.nan), np.where(ok, beta[:, 1], np.nan)


def _model():
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import make_pipeline

    from pallorshift.evaluation.shift import default_model  # project's model: StandardScaler + LogisticRegression (L2)
    return make_pipeline(SimpleImputer(strategy="median", add_indicator=True), default_model())


def _assert_disjoint(groups, splits):
    for tr, te in splits:
        if set(groups[tr]) & set(groups[te]):
            raise AssertionError("participant on both sides of a split")


def outer_folds(groups, y, fold_of_record=None, seed=RANDOM_SEED) -> list:
    """§6.3 outer folds: Eyes-Defy = fold of record per row; Girija = StratifiedGroupKFold(5, shuffle, 42)."""
    from sklearn.model_selection import StratifiedGroupKFold

    groups = np.asarray(groups)
    if fold_of_record is not None:
        f = np.asarray(fold_of_record)
        splits = [(np.flatnonzero(f != k), np.flatnonzero(f == k)) for k in np.unique(f)]
    else:
        splits = list(StratifiedGroupKFold(5, shuffle=True, random_state=seed).split(np.zeros(len(y)), y, groups))
    _assert_disjoint(groups, splits)
    return splits


def nested_cv(X, y, groups, folds, seed=RANDOM_SEED) -> dict:
    """§6.3: per outer fold, a 5-fold inner grid over C (grouped by participant, AC13) maximising AUROC, refit on the
    outer training rows; returns out-of-fold P(y=1) per row, the fitted models, chosen C and the splits."""
    from sklearn.exceptions import ConvergenceWarning
    from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold

    X, y, groups = np.asarray(X, float), np.asarray(y, int), np.asarray(groups)
    oof, models, chosen, inner_all = np.full(len(y), np.nan), [], [], []
    n_warn = 0
    for tr, te in folds:
        inner = list(StratifiedGroupKFold(5, shuffle=True, random_state=seed).split(X[tr], y[tr], groups[tr]))
        _assert_disjoint(groups[tr], inner)
        inner_all.append([(tr[a], tr[b]) for a, b in inner])
        gs = GridSearchCV(_model(), {"pipeline__logisticregression__C": CS}, scoring="roc_auc", cv=inner)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ConvergenceWarning)
            gs.fit(X[tr], y[tr])
        n_warn += sum(issubclass(w.category, ConvergenceWarning) for w in caught)
        oof[te] = gs.predict_proba(X[te])[:, 1]
        models.append(gs.best_estimator_)
        chosen.append(float(gs.best_params_["pipeline__logisticregression__C"]))
    return {"oof": oof, "models": models, "C": chosen, "folds": folds, "inner": inner_all,
            "convergence_warnings": n_warn}


def _by_participant(values, participant) -> pd.Series:
    """Mean over a participant's rows (Girija image-level predictions or features -> participant, §6.3, AC12)."""
    return pd.DataFrame(np.asarray(values, float)).groupby(np.asarray(participant)).mean()


def _girija(site: str) -> bool:
    return site.startswith("girija")


def folds_of_record() -> pd.Series:
    """Phase 2 Eyes-Defy outer folds of record (participant -> fold); the label column of the file is not read."""
    fr = pd.read_csv(config.DATA_PROCESSED / "splits" / "eyes_defy_folds.csv", usecols=["participant", "fold"])
    return fr.set_index("participant").fold


def informativeness(site: Site, y: pd.Series | None = None, n_boot=N_BOOT, seed=RANDOM_SEED, fold_map=None) -> dict:
    """H3-I (§6.3): per-feature univariate |AUROC - 0.5| on clean (participant level) and per-family nested-CV AUROC.
    Labels are loaded here only (if not given)."""
    if y is None:
        y = load_labels(site.name)
    caveat = CAVEAT if _girija(site.name) else ""
    ok = (site.status[CLEAN] == "ok") & pd.Series(site.participant).isin(y.index).to_numpy()
    rows = np.flatnonzero(ok)
    part = site.participant[rows]
    Xp = _by_participant(site.X[CLEAN][rows], part)
    yp = y.loc[Xp.index].to_numpy(int)
    feats = []
    strata = [("all", np.ones(len(yp), bool))]
    if site.stratum is not None:
        smap = dict(zip(site.participant, site.stratum))
        sp = np.array([smap[p] for p in Xp.index])
        strata += [(s, sp == s) for s in np.unique(sp)]
    for sname, m in strata:
        if yp[m].sum() < MIN_CELL or (1 - yp[m]).sum() < MIN_CELL:
            feats.append({"site": site.name, "stratum": sname, "caveat": caveat,
                          "note": "not computable: fewer than 10 events or non-events"})
            continue
        W = bootstrap_weights(int(m.sum()), n_boot, np.random.default_rng(seed))
        for j, f in enumerate(site.features):
            x = Xp[j].to_numpy()[m]
            (pt,) = auroc_w(x, yp[m])
            bt = auroc_w(x, yp[m], W)
            lo, hi = _pct(bt)
            alo, ahi = _pct(np.abs(bt - 0.5))
            feats.append({"site": site.name, "stratum": sname, "feature": f,
                          "family": "structural" if f in S.TIERS else "chromatic", "tier": _tier(f), "auroc": pt,
                          "auroc_lo": lo, "auroc_hi": hi, "abs_auroc_minus_05": abs(pt - .5), "abs_lo": alo,
                          "abs_hi": ahi, "n_participants": int(np.isfinite(x).sum()), "caveat": caveat})
    folds_rec = None
    if site.name == "eyes_defy_conjunctiva":
        fmap = folds_of_record() if fold_map is None else fold_map
        keep = pd.Series(part).isin(fmap.index).to_numpy()
        rows, part = rows[keep], part[keep]
        folds_rec = fmap.loc[part].to_numpy()
    y_rows = y.loc[part].to_numpy(int)
    folds = outer_folds(part, y_rows, folds_rec, seed)
    fams = family_sets(site)
    if site.name == "eyes_defy_conjunctiva" or not _girija(site.name):
        fams["chromatic+structural"] = site.features
    cv, fam_rows = {}, []
    names = site.features
    Wp = None
    for k, fs in fams.items():
        cols = [names.index(f) for f in fs]
        res = nested_cv(site.X[CLEAN][rows][:, cols], y_rows, part, folds, seed)
        pp = _by_participant(res["oof"], part)[0]
        yy = y.loc[pp.index].to_numpy(int)
        if Wp is None:
            Wp = bootstrap_weights(len(yy), n_boot, np.random.default_rng(seed))
        (pt,), bt = auroc_w(pp.to_numpy(), yy), auroc_w(pp.to_numpy(), yy, Wp)
        lo, hi = _pct(bt)
        res |= {"participant_pred": pp, "y": yy, "boot": bt, "rows": rows, "cols": cols}
        cv[k] = res
        fam_rows.append({"site": site.name, "stratum": "all", "family": k, "n_features": len(cols),
                         "n_participants": len(yy), "n_events": int(yy.sum()), "cv_auroc": pt, "lo": lo, "hi": hi,
                         "C_per_fold": ";".join(f"{c:g}" for c in res["C"]),
                         "convergence_warnings": res["convergence_warnings"], "caveat": caveat})
    if site.stratum is not None:  # amendment v2.1 Italy strata, from the pooled out-of-fold predictions
        smap = dict(zip(site.participant, site.stratum))
        for k, res in cv.items():
            st = np.array([smap[p] for p in res["participant_pred"].index])
            for s in np.unique(st):
                m = st == s
                yy, pp = res["y"][m], res["participant_pred"].to_numpy()[m]
                row = {"site": site.name, "stratum": s, "family": k, "n_participants": int(m.sum()), "caveat": caveat}
                if yy.sum() < MIN_CELL or (1 - yy).sum() < MIN_CELL:
                    fam_rows.append(row | {"note": "not computable: fewer than 10 events or non-events"})
                    continue
                Ws = bootstrap_weights(int(m.sum()), n_boot, np.random.default_rng(seed))
                (pt,), (lo, hi) = auroc_w(pp, yy), _pct(auroc_w(pp, yy, Ws))
                fam_rows.append(row | {"n_events": int(yy.sum()), "cv_auroc": pt, "lo": lo, "hi": hi})
    return {"features": pd.DataFrame(feats), "families": pd.DataFrame(fam_rows), "cv": cv, "W": Wp, "y": y}


def family_sets(site: Site) -> dict:
    return {"chromatic": list(site.chrom), "structural": list(S.FEATURES),
            **{f"structural_tier{t}": [f for f in S.FEATURES if _tier(f) == t] for t in (1, 2, 3)}}


def matched_sets(r: Robustness, feats: pd.DataFrame, chrom: list) -> tuple[dict, dict]:
    """§6.4 (AC22): per member, the 10 most informative features of each family, drawn from that member's eligible,
    non-dropped set (white balance: the 18 luminance features); ties broken by name."""
    feats = feats[(feats.stratum == "all") & feats.feature.notna()]  # ranking at the site (§6.4)
    rank = feats.assign(key=-feats.abs_auroc_minus_05.fillna(-1)).sort_values(["key", "feature"]).feature.tolist()
    st, ch = default_sets(r, chrom)
    top = lambda pool: [f for f in rank if f in set(pool)][:TOP_K]  # noqa: E731
    return {m: top(st[m]) for m in MEMBERS}, {m: top(ch[m]) for m in MEMBERS}


def _strata_masks(site: Site, participants, y) -> list:
    """("all", mask) plus, for Eyes-Defy, one mask per Italy stratum (AC19); a stratum with < 10 events or non-events
    is returned with mask None (not computable, stated)."""
    out = [("all", np.ones(len(participants), bool))]
    if site.stratum is None:
        return out
    smap = dict(zip(site.participant, site.stratum))
    sp = np.array([smap[p] for p in participants])
    for s in np.unique(sp):
        m = sp == s
        out.append((s, m if y[m].sum() >= MIN_CELL and (1 - y[m]).sum() >= MIN_CELL else None))
    return out


NOT_COMPUTABLE = "not computable: fewer than 10 events or non-events"


def h3s(site: Site, info: dict, n_boot=N_BOOT, seed=RANDOM_SEED) -> pd.DataFrame:
    """§6.5 H3-S: CV AUROC of chromatic + structural minus chromatic, paired participant bootstrap (AC16)."""
    c, cs = info["cv"]["chromatic"], info["cv"]["chromatic+structural"]
    assert (c["participant_pred"].index == cs["participant_pred"].index).all()
    y, pc, pcs = c["y"], c["participant_pred"].to_numpy(), cs["participant_pred"].to_numpy()
    out = []
    for s, m in _strata_masks(site, c["participant_pred"].index, y):
        row = {"site": site.name, "stratum": s}
        if m is None:
            out.append(row | {"status": NOT_COMPUTABLE})
            continue
        W = bootstrap_weights(int(m.sum()), n_boot, np.random.default_rng(seed))
        a_c, a_cs = auroc_w(pc[m], y[m])[0], auroc_w(pcs[m], y[m])[0]
        lo, hi = _pct(auroc_w(pcs[m], y[m], W) - auroc_w(pc[m], y[m], W))
        status = "difference > 0" if lo > 0 else ("difference < 0" if hi < 0 else
                                                 f"INCONCLUSIVE (CI contains 0; width {hi - lo:.3f})")
        out.append(row | {"auroc_chromatic": a_c, "auroc_chromatic_structural": a_cs, "difference": a_cs - a_c,
                          "lo": lo, "hi": hi, "n_participants": int(m.sum()), "status": status})
    return pd.DataFrame(out)


def model_level(site: Site, info: dict, r: Robustness, n_boot=N_BOOT, seed=RANDOM_SEED) -> pd.DataFrame:
    """§6.5 secondary (Eyes-Defy): clean-trained out-of-fold family models applied to perturbed images without
    refitting; AUROC and joint (a, b) on clean and perturbed for the same participants, paired bootstrap (AC15)."""
    out = []
    for fam in ("chromatic", "structural"):
        res = info["cv"][fam]
        rows, cols, part = res["rows"], res["cols"], site.participant[res["rows"]]
        for k in SETTINGS:
            if not r.evaluated[k]:
                out.append({"site": site.name, "stratum": "all", "family": fam, "member": k[0], "level": k[1],
                            "status": "not evaluated (64 px floor)"})
                continue
            p_pert = np.full(len(rows), np.nan)
            for model, (_, te) in zip(res["models"], res["folds"]):
                okk = site.status[k][rows[te]] == "ok"
                if okk.any():
                    p_pert[te[okk]] = model.predict_proba(site.X[k][rows[te[okk]]][:, cols])[:, 1]
            keep = np.isfinite(p_pert)
            pc = _by_participant(res["oof"][keep], part[keep])[0]
            pk = _by_participant(p_pert[keep], part[keep])[0]
            y_all = info["y"].loc[pc.index].to_numpy(int)
            for s, m in _strata_masks(site, pc.index, y_all):
                row = {"site": site.name, "stratum": s, "family": fam, "member": k[0], "level": k[1]}
                if m is None:
                    out.append(row | {"status": NOT_COMPUTABLE})
                    continue
                yy = y_all[m]
                Wk = bootstrap_weights(len(yy), n_boot, np.random.default_rng(seed))
                row |= {"n_participants": len(yy), "n_events": int(yy.sum()), "status": "ok"}
                stats = {}
                for name, pp in (("clean", pc.to_numpy()[m]), ("perturbed", pk.to_numpy()[m])):
                    a, b = joint_ab(yy, pp)
                    ba, bb = joint_ab(yy, pp, Wk)
                    stats[name] = (auroc_w(pp, yy)[0], auroc_w(pp, yy, Wk), a[0], ba, b[0], bb)
                for i, metric in ((0, "auroc"), (2, "a"), (4, "b")):
                    c0, c1 = stats["clean"][i], stats["perturbed"][i]
                    lo, hi = _pct(stats["perturbed"][i + 1])
                    dlo, dhi = _pct(stats["perturbed"][i + 1] - stats["clean"][i + 1])
                    row |= {f"{metric}_clean": c0, f"{metric}_perturbed": c1, f"{metric}_perturbed_lo": lo,
                            f"{metric}_perturbed_hi": hi, f"d_{metric}": c1 - c0, f"d_{metric}_lo": dlo,
                            f"d_{metric}_hi": dhi}
                out.append(row)
    return pd.DataFrame(out)

def india_italy(site: Site, info: dict, n_boot=N_BOOT, seed=RANDOM_SEED, fold_map=None) -> tuple[pd.DataFrame,
                                                                                                pd.DataFrame]:
    """§9(a): within-WHO-class Hedges g (India - Italy) per feature, median |g| per family and tier; domain-classifier
    nested-CV AUROC (country as outcome, folds of record). Strata (Italy 1-31, 32-123) as sensitivity (AC17, AC19)."""
    y = info["y"]
    ok = site.status[CLEAN] == "ok"
    part = site.participant[ok]
    X = site.X[CLEAN][ok]
    country = np.array([p.split("-")[1] for p in part])
    stratum = site.stratum[ok]
    lab = pd.Series(part).isin(y.index).to_numpy()
    fam = {"chromatic": site.chrom, "structural": list(S.FEATURES),
           **{f"tier{t}": [f for f in S.FEATURES if _tier(f) == t] for t in (1, 2, 3)}}
    names = site.features
    smd = []
    for comp, italy in (("Italy (pooled)", country == "Italy"), ("Italy_1_31", stratum == "Italy_1_31"),
                        ("Italy_32_123", stratum == "Italy_32_123")):
        for cls in (0, 1):
            yy = np.array([y.get(p, -1) for p in part])
            g1, g2 = lab & (country == "India") & (yy == cls), lab & italy & (yy == cls)
            row = {"comparison": f"India vs {comp}", "who_class": cls}
            if g1.sum() < MIN_CELL or g2.sum() < MIN_CELL:
                smd.append(row | {"note": "suppressed: a group has fewer than 10 participants"})
                continue
            n1, n2 = g1.sum(), g2.sum()
            with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                m1, m2 = np.nanmean(X[g1], 0), np.nanmean(X[g2], 0)
                v1, v2 = np.nanvar(X[g1], 0, ddof=1), np.nanvar(X[g2], 0, ddof=1)
                sp = np.sqrt(((n1 - 1) * v1 + (n2 - 1) * v2) / (n1 + n2 - 2))
                g = np.where(sp > 0, (m1 - m2) / sp, np.nan) * (1 - 3 / (4 * (n1 + n2) - 9))
            for k, fs in fam.items():
                gg = np.abs(g[[names.index(f) for f in fs]])
                smd.append(row | {"family": k, "n_india": int(n1), "n_italy": int(n2),
                                  "median_abs_hedges_g": float(_nanmedian(gg)), "n_features": int(np.isfinite(gg).sum())})
    fmap = folds_of_record() if fold_map is None else fold_map
    keep = pd.Series(part).isin(fmap.index).to_numpy()
    pk, ck, sk = part[keep], (country[keep] == "Italy").astype(int), stratum[keep]
    folds = outer_folds(pk, ck, fmap.loc[pk].to_numpy(), seed)
    dom = []
    for k, fs in (("chromatic", site.chrom), ("structural", list(S.FEATURES))):
        res = nested_cv(X[keep][:, [names.index(f) for f in fs]], ck, pk, folds, seed)
        for comp, m in (("India vs Italy (pooled)", np.ones(len(ck), bool)),
                        ("India vs Italy_1_31", sk != "Italy_32_123"), ("India vs Italy_32_123", sk != "Italy_1_31")):
            Wd = bootstrap_weights(int(m.sum()), n_boot, np.random.default_rng(seed))
            (pt,), (lo, hi) = auroc_w(res["oof"][m], ck[m]), _pct(auroc_w(res["oof"][m], ck[m], Wd))
            dom.append({"family": k, "comparison": comp, "n_participants": int(m.sum()), "domain_auroc": pt,
                        "lo": lo, "hi": hi, "note": "confounded by population, recruitment, prevalence and the Italy "
                                                    "batch (R7); lower = more stable"})
    return pd.DataFrame(smd), pd.DataFrame(dom)


# ------------------------------------------------------------------------------------------------ driver
def _commit() -> str:
    r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=config.PROJECT_ROOT, capture_output=True, text=True)
    return r.stdout.strip()


def _jsonable(o):
    """Strict JSON: numpy scalars to Python, NaN / inf to null."""
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if hasattr(o, "item"):
        o = o.item()
    if isinstance(o, float) and not np.isfinite(o):
        return None
    return o


def _figure(delta: pd.DataFrame, sites: list):
    import matplotlib.pyplot as plt

    from pallorshift.utils.figures import save_figure

    d = delta[(delta.stratum == "all") & (delta.set == "primary")]
    fig, axes = plt.subplots(2, len(sites), figsize=(3.0 * len(sites), 4.6), sharey=True, squeeze=False)
    x = np.arange(len(LEVELS))
    for j, s in enumerate(sites):
        for i, arm in enumerate(ARMS):
            ax = axes[i, j]
            a = d[(d.site == s) & (d.arm == arm)].set_index("level").reindex(LEVELS)
            mem = d[(d.site == s) & d.member.isin(ARMS[arm])]
            for _, g in mem.groupby("member"):
                g = g.set_index("level").reindex(LEVELS)
                ax.plot(x + 0.15, g.delta, "o", ms=3, color="#9a9a9a", lw=0)
            ax.errorbar(x, a.delta, yerr=[a.delta - a.lo, a.hi - a.delta], fmt="o", ms=6, color="#2b2b2b", lw=1.5,
                        capsize=3)
            ax.axhline(0, color="#555555", lw=0.8)
            ax.set_xticks(x, LEVELS)
            ax.grid(axis="y", color="#e5e5e5", lw=0.6)
            ax.set_title(f"{s}\n{'photometric' if arm == 'photo' else 'resolution'} arm", fontsize=8)
            if j == 0:
                ax.set_ylabel("Δ = median ICC(A,1) struct − chrom", fontsize=8)
    fig.suptitle("Claim 3: Δ with 95% participant-bootstrap CI (black); members (grey)", fontsize=9)
    fig.tight_layout()
    save_figure(fig, "phase11_delta", contains_imagery=False)
    plt.close(fig)


def run_all(units, sites, out_dir=config.TABLES, n_boot=N_BOOT, labels=True, figures=True, primary=PRIMARY,
            seed=RANDOM_SEED, site_data=None, label_data=None, fold_map=None) -> dict:
    """Every registered analysis; writes results/tables/phase11_*.csv and phase11_verdict.json. `site_data` and
    `label_data` (dicts by site) and `fold_map` (Eyes-Defy folds) replace loading in tests."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    T = {k: [] for k in ("flow", "nan", "icc", "family_summary", "delta", "h3t1", "left_right",
                         "informativeness_features", "informativeness_families", "matched_information",
                         "model_level", "h3s", "india_italy_smd", "india_italy_domain")}
    rob, info_all, data = {}, {}, {}
    for s in sites:
        site = site_data[s] if site_data else load_site(units, s)
        data[s] = site
        r = rob[s] = robustness(site, n_boot, seed)
        T["flow"].append(flow(site, r))
        T["nan"].append(r.nan)
        T["icc"].append(r.icc)
        T["family_summary"].append(family_summary(r))
        st, ch = default_sets(r, site.chrom)
        T["delta"] += [deltas(r, st, ch), tier_deltas(r, site.chrom)]
        T["h3t1"].append(h3_t1(r))
        if site.side is not None and s == "girija_palm":
            T["left_right"].append(left_right(site, r.dropped, n_boot, seed))
        strata = {}
        if site.stratum is not None:  # amendment v2.1: every Eyes-Defy result in the Italy strata (AC19)
            for stv in np.unique(site.stratum):
                rs = strata[stv] = robustness(site, n_boot, seed, rows=site.stratum == stv, stratum=stv, base=r)
                T["delta"].append(deltas(rs, *default_sets(rs, site.chrom)))
                T["family_summary"].append(family_summary(rs))
                T["icc"].append(rs.icc)
                T["h3t1"].append(h3_t1(rs))
        if labels:
            info = info_all[s] = informativeness(site, (label_data or {}).get(s), n_boot, seed, fold_map)
            T["informativeness_features"].append(info["features"])
            T["informativeness_families"].append(info["families"])
            mst, mch = matched_sets(r, info["features"], site.chrom)
            md = pd.concat([deltas(x, mst, mch, "matched_top10") for x in [r, *strata.values()]], ignore_index=True)
            md["caveat"] = CAVEAT if _girija(s) else ""
            md["features_struct"] = md.member.map(lambda m: ";".join(mst.get(m, [])) if m else "")
            md["features_chrom"] = md.member.map(lambda m: ";".join(mch.get(m, [])) if m else "")
            T["matched_information"].append(md)
            if s == "eyes_defy_conjunctiva":
                T["model_level"].append(model_level(site, info, r, n_boot, seed))
                T["h3s"].append(h3s(site, info, n_boot, seed))
                smd, dom = india_italy(site, info, n_boot, seed, fold_map)
                T["india_italy_smd"].append(smd)
                T["india_italy_domain"].append(dom)
    tables = {k: pd.concat(v, ignore_index=True) if v else pd.DataFrame() for k, v in T.items()}
    for k, df in tables.items():
        df.to_csv(out_dir / f"phase11_{k}.csv", index=False)
    delta = tables["delta"]
    prim = [s for s in primary if s in sites]
    v = {"registration": "docs/claim3_registration_v2.md (tag claim3-v2-registration, ccca847)",
         "analysis_commit": _commit(), "date": str(date.today()), "units": str(units), "n_boot": n_boot, "seed": seed,
         "sites": list(sites), "primary_sites": prim, "mde_of_record_upper": {s: MDE.get(s) for s in sites},
         "verdict_strong": verdict(delta, prim, "strong"),
         "all_levels": {lv: verdict(delta, prim, lv) for lv in LEVELS},
         "secondary": {s: verdict(delta, (s,), "strong")["halves"][s] for s in sites if s not in prim},
         "h3_t1": {"pass": bool(tables["h3t1"]["pass"].all()) if len(tables["h3t1"]) else None,
                   "by_site": {s: bool(g["pass"].all()) for s, g in tables["h3t1"].groupby("site")}},
         "pre_run_notes": "D-119 (one-direction photometric shifts; exposure may push Δ_photo against the "
                          "prediction; Girija eye resolution arm effectively k = 2)"}
    if labels:
        md = tables["matched_information"]
        v["matched_information_strong"] = verdict(md.assign(set="primary"), prim, "strong")  # sensitivity, not the verdict
        v["informativeness"] = {s: {"families": info_all[s]["families"].query("stratum == 'all'")[
            ["family", "cv_auroc", "lo", "hi"]].to_dict("records"), "caveat": CAVEAT if _girija(s) else ""}
            for s in info_all}
    (out_dir / "phase11_verdict.json").write_text(json.dumps(_jsonable(v), indent=2, allow_nan=False))
    if figures:
        _figure(delta, list(sites))
    return {"tables": tables, "verdict": v, "robustness": rob, "info": info_all}
