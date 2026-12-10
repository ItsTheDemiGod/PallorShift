"""Phase 10: Claim 3 instrument validation on SYNTHETIC phantoms only (registration v2 §11; §14 K17, K18).

No real image, no label. Usage:
  python scripts/phase10_validation.py provisional            (a)-(d) + engineering checks at the Phase 4 fallback levels
  python scripts/phase10_validation.py final <levels.json>    (a) re-run at the anchored levels (§14 K17)
  python scripts/phase10_validation.py timing                 extraction time at real native sizes (Step 7)
Outputs: results/tables/phase10_validation_*.csv (aggregate, synthetic), logs/phase10_validation_<mode>.json.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pallorshift.config import RANDOM_SEED  # noqa: E402
from pallorshift.evaluation.device_agreement import icc, icc_two_condition_weighted  # noqa: E402
from pallorshift.evaluation.synthetic import vessel_phantom  # noqa: E402
from pallorshift.features import chromatic as C  # noqa: E402
from pallorshift.features import perturbations as P  # noqa: E402
from pallorshift.features import structural as S  # noqa: E402

TAB, LOG = ROOT / "results" / "tables", ROOT / "logs"
N_PH = 50
SEEDS = [RANDOM_SEED + i for i in range(N_PH)]
FALLBACK = {"white_balance": 1300.5, "exposure": 0.4413, "gamma": -0.3262}  # §5.1, phase4p table (K4)
RES_LEVELS = {"gaussian_blur": [0.5, 1.5, 3.5], "downsample": [2, 4, 8], "jpeg": [10, 25, 50]}  # jpeg m = 100 - q
T1 = [n for n in S.FEATURES if S.TIERS[n] == 1]
LEVEL_NAMES = ("mild", "moderate", "strong")


def photometric_levels(strong: dict) -> dict:
    return {m: P.claim3_levels(m, s) for m, s in strong.items()}


def feats(seed, settings, depth_factor=1.0, size=512):
    img, R = vessel_phantom(seed, size=size, depth_factor=depth_factor)
    rows = []
    for name, lvl, mag in settings:
        out = img if name == "clean" else P.apply(name, img, mag)[0]
        rows.append({"seed": seed, "perturbation": name, "level": lvl, "magnitude": mag, **S.extract(out, R)})
    return rows


def settings_for(levels: dict, res: bool = True):
    s = [("clean", "clean", 0.0)]
    for m, mags in levels.items():
        s += [(m, ln, v) for ln, v in zip(LEVEL_NAMES, mags)]
    if res:
        for m, mags in RES_LEVELS.items():
            s += [(m, ln, v) for ln, v in zip(LEVEL_NAMES, mags)]
    return s


def check_a(df: pd.DataFrame, tag: str) -> pd.DataFrame:
    clean = df[df.perturbation == "clean"].set_index("seed")[T1]
    rows = []
    for (m, lvl), g in df[df.perturbation.isin(P.PHOTOMETRIC_CLAIM3)].groupby(["perturbation", "level"]):
        pert = g.set_index("seed").loc[clean.index, T1]
        ia, ic = icc_two_condition_weighted(clean.values, pert.values)
        for f, a, c in zip(T1, ia, ic):
            rows.append({"run": tag, "perturbation": m, "level": lvl, "feature": f, "icc_a1": a, "icc_c1": c,
                         "shortfall": 1 - a, "max_abs_change": float(np.abs(pert[f] - clean[f]).max()),
                         "share_images_changed": float((pert[f] != clean[f]).mean())})
    out = pd.DataFrame(rows)
    out["pass_feature"] = out.icc_a1 >= 0.99
    return out


def summary_a(a: pd.DataFrame) -> pd.DataFrame:
    s = a.groupby(["run", "perturbation", "level"]).agg(n_features=("feature", "size"),
                                                         share_ge_099=("pass_feature", "mean"),
                                                         min_icc_a1=("icc_a1", "min")).reset_index()
    s["pass"] = s.share_ge_099 >= 0.95
    return s


def check_b():
    """§11(b): Spearman ρ(depth factor, st2_h0_life_mean) per phantom; share of phantoms with ρ >= 0.9."""
    factors = [0.5, 0.75, 1.0, 1.5, 2.0]
    brows = Parallel(n_jobs=-1)(delayed(feats)(s, [("clean", "clean", 0.0)], depth_factor=f) for s in SEEDS
                                for f in factors)
    b = pd.DataFrame([r[0] | {"factor": f} for r, (s, f) in zip(brows, [(s, f) for s in SEEDS for f in factors])])
    rho = b.groupby("seed").apply(lambda g: spearmanr(g.factor, g.st2_h0_life_mean).statistic)
    return rho, float((rho >= 0.9).mean())


def check_d() -> dict:
    """§11(d): Shrout & Fleiss (1979) ICC(2,1) 0.29 / ICC(3,1) 0.71, the Phase 9 hand example, generic formula."""
    SF = np.array([[9, 2, 5, 8], [6, 1, 3, 2], [8, 4, 6, 8], [7, 1, 2, 6], [10, 5, 6, 9], [6, 2, 4, 7]])
    sf = icc(SF)
    hand = icc([[1, 2], [3, 3], [5, 7]])
    rng = np.random.default_rng(0)
    x = rng.normal(size=(40, 5))
    y = x + rng.normal(0.4, 0.7, size=(40, 5))
    fa, fc = icc_two_condition_weighted(x, y)
    gen = max(max(abs(fa[j] - icc(np.c_[x[:, j], y[:, j]])["icc_a1"]),
                  abs(fc[j] - icc(np.c_[x[:, j], y[:, j]])["icc_c1"])) for j in range(5))
    d = {"shrout_fleiss_icc21": round(sf["icc_a1"], 4), "shrout_fleiss_icc31": round(sf["icc_c1"], 4),
         "sf_pass": round(sf["icc_a1"], 2) == 0.29 and round(sf["icc_c1"], 2) == 0.71,
         "hand_icc_c1": hand["icc_c1"], "hand_expected_c1": 10 / 11, "hand_icc_a1": hand["icc_a1"],
         "hand_expected_a1": 10 / (11 + 2 / 3),
         "hand_pass": bool(np.isclose(hand["icc_c1"], 10 / 11) and np.isclose(hand["icc_a1"], 10 / (11 + 2 / 3))),
         "generic_max_abs_diff": float(gen), "generic_pass": gen < 1e-10}
    d["pass"] = bool(d["sf_pass"] and d["hand_pass"] and d["generic_pass"])
    return d


def provisional():
    levels = photometric_levels(FALLBACK)
    sett = settings_for(levels)
    t0 = time.time()
    rows = Parallel(n_jobs=-1)(delayed(feats)(s, sett) for s in SEEDS)
    df = pd.DataFrame([r for rr in rows for r in rr])
    # engineering: determinism (second run of 3 phantoms) and finiteness
    again = pd.DataFrame([r for s in SEEDS[:3] for r in feats(s, sett)])
    first = df[df.seed.isin(SEEDS[:3])].reset_index(drop=True)
    determ = bool(np.array_equal(first[list(S.FEATURES)].values, again[list(S.FEATURES)].values, equal_nan=True))
    finite = df[list(S.FEATURES)].apply(np.isfinite)
    nonfinite = finite.groupby([df.perturbation, df.level]).apply(lambda x: int((~x).values.sum()))
    # (a)
    a = check_a(df, "provisional")
    sa = summary_a(a)
    # (b)
    rho, b_share = check_b()
    # (c)
    clean = df[df.perturbation == "clean"].set_index("seed")
    crows = []
    for name, mag in (("downsample", 8), ("gaussian_blur", 3.5)):
        p = df[(df.perturbation == name) & (df.magnitude == mag)].set_index("seed").loc[clean.index]
        for f in ("st1_h1_npairs", "st3_frangi_density"):
            below = p[f] < clean[f]
            crows.append({"perturbation": name, "magnitude": mag, "feature": f, "share_below_clean": float(below.mean()),
                          "median_ratio": float((p[f] / clean[f]).median()), "pass": bool(below.mean() >= 0.9)})
    c = pd.DataFrame(crows)
    # (d)
    d = check_d()
    res = {"a_pass": bool(sa["pass"].all()), "b_share_rho_ge_0_9": b_share, "b_pass": b_share >= 0.9,
           "c_pass": bool(c["pass"].all()), "d": d, "engineering_deterministic": determ,
           "engineering_nonfinite_values": int(sum(nonfinite.values)),
           "engineering_nonfinite_by_setting": {f"{k[0]}|{k[1]}": int(v) for k, v in nonfinite.items() if v},
           "levels": levels, "minutes": (time.time() - t0) / 60}
    res["verdict_pass"] = bool(res["a_pass"] and res["b_pass"] and res["c_pass"] and d["pass"])
    a.to_csv(TAB / "phase10_validation_a_features_provisional.csv", index=False)
    sa.to_csv(TAB / "phase10_validation_a_summary_provisional.csv", index=False)
    pd.DataFrame({"seed": rho.index, "spearman_rho": rho.values}).describe().to_csv(TAB / "phase10_validation_b.csv")
    c.to_csv(TAB / "phase10_validation_c.csv", index=False)
    pd.DataFrame([d]).to_csv(TAB / "phase10_validation_d.csv", index=False)
    (LOG / "phase10_validation_provisional.json").write_text(json.dumps(res, indent=2, default=float))
    print(json.dumps({k: v for k, v in res.items() if k != "levels"}, indent=1, default=float))
    print(sa.to_string())


def final(levels_path):
    cfg = json.loads(Path(levels_path).read_text())
    levels = {m: [cfg["levels"][m][ln] for ln in LEVEL_NAMES] for m in P.PHOTOMETRIC_CLAIM3}
    rows = Parallel(n_jobs=-1)(delayed(feats)(s, settings_for(levels, res=False)) for s in SEEDS)
    df = pd.DataFrame([r for rr in rows for r in rr])
    a = check_a(df, "final")
    sa = summary_a(a)
    nonfinite = int((~np.isfinite(df[list(S.FEATURES)].values)).sum())
    a.to_csv(TAB / "phase10_validation_a_features_final.csv", index=False)
    sa.to_csv(TAB / "phase10_validation_a_summary_final.csv", index=False)
    res = {"a_pass": bool(sa["pass"].all()), "levels": levels, "engineering_nonfinite_values": nonfinite}
    (LOG / "phase10_validation_final.json").write_text(json.dumps(res, indent=2, default=float))
    print(json.dumps(res, indent=1, default=float))
    print(sa.to_string())


def timing():
    """Structural + chromatic extraction time per image at real native tissue sizes (synthetic phantoms only)."""
    sett = settings_for(photometric_levels(FALLBACK))
    rows = []
    for label, size in (("eyes_defy_tissue_1329", 1329), ("girija_palm_1061", 1061), ("girija_eye_273", 273)):
        img, R = vessel_phantom(RANDOM_SEED, size=size)
        for name, lvl, mag in sett:
            t0 = time.perf_counter()
            out = img if name == "clean" else P.apply(name, img, mag)[0]
            t1 = time.perf_counter()
            S.extract(out, R)
            t2 = time.perf_counter()
            C.extract(out, R)
            t3 = time.perf_counter()
            rows.append({"phantom": label, "perturbation": name, "level": lvl, "perturb_s": t1 - t0,
                         "structural_s": t2 - t1, "chromatic_s": t3 - t2})
    # Eyes-Defy perturbations act on the whole 12 MP photograph (3024 x 4032), not on the tissue crop
    big = np.random.default_rng(RANDOM_SEED).integers(0, 256, (3024, 4032, 3), dtype=np.uint8)
    for name, lvl, mag in sett[1:]:
        t0 = time.perf_counter()
        P.apply(name, big, mag)
        rows.append({"phantom": "eyes_defy_full_photo_perturb_only", "perturbation": name, "level": lvl,
                     "perturb_s": time.perf_counter() - t0, "structural_s": 0.0, "chromatic_s": 0.0})
    df = pd.DataFrame(rows)
    df.to_csv(TAB / "phase10_timing_synthetic.csv", index=False)
    print(df.groupby("phantom")[["perturb_s", "structural_s", "chromatic_s"]].sum())


if __name__ == "__main__":
    {"provisional": provisional, "final": lambda: final(sys.argv[2]), "timing": timing}[sys.argv[1]]()
