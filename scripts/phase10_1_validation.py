"""Phase 10.1: the post-failure amended §11 instrument validation (registration v2 §14, "Post-failure amendment to §11
(before real data; consumes the one allowed fix; one-shot)"; D-106, D-112). SYNTHETIC phantoms only: no real image,
no label. Committed BEFORE it is executed; nothing here may change after that commit.

Usage:
  python scripts/phase10_1_validation.py run                       (a′) (a″) (a‴) (b) (c)-H1 (c′) (d) + engineering
  python scripts/phase10_1_validation.py anchored <levels.json>    (a′) at the anchored §5.1 levels (K17); (a″), (a‴)
                                                                   reported beside it
Outputs: results/tables/phase10_1_*.csv (aggregate or per synthetic phantom), figure phase10_1_validation (svg/pdf),
logs/phase10_1_validation_<mode>.json.

Checks (thresholds exactly as amended):
  (a′) unquantised float64 phantoms (registered generator, seeds, noise SD 4/255, final rounding removed); strictly
       increasing maps WITHOUT clipping or rounding; PASS iff every Tier 1 value on every phantom under every map
       equals the unmapped value within 1e-9.
  (a″) registered 8-bit phantoms and 8-bit maps; H0 and H1 diagrams of clean and mapped green filtrations; PASS iff
       bottleneck <= sup over R of |f - g| + 1e-9 in every case (Cohen-Steiner, Edelsbrunner & Harer 2007).
  (a‴) REPORTED only: the original (a) on 8-bit phantoms (per-feature ICC(A,1), share of Tier 1 >= 0.99) and, per map,
       the rounding change δ and the number of pairs with persistence <= δ against the change in Tier 1 pair counts.
  (b), (c)-H1, (d): unchanged registered code (`phase10_validation.check_b`, `feats`, `check_d`).
  (c′) 50 known-answer phantoms (true vessel-area fraction 0.05-0.40); PASS iff Spearman ρ(measured
       `st3_frangi_density`, true fraction) >= 0.90; MAE and bias reported; Frangi change under blur and downsampling
       reported descriptively (the earlier directional expectation is withdrawn, not replaced).
"""
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import phase10_validation as V  # noqa: E402
from pallorshift.evaluation.synthetic import known_area_phantom, vessel_phantom  # noqa: E402
from pallorshift.features import perturbations as P  # noqa: E402
from pallorshift.features import structural as S  # noqa: E402

TAB, LOG = ROOT / "results" / "tables", ROOT / "logs"
N_JOBS = 8  # first run with all 32 workers died (WinError 1450, exact bottleneck memory); results do not depend on it
T1 = V.T1
SEEDS = V.SEEDS                                        # 42-91, as registered
TOL_A1, TOL_A2, RHO_C1 = 1e-9, 1e-9, 0.90              # (a′), (a″), (c′) thresholds of the amendment
GAMMA_EXPONENTS = (0.5, 0.625, 0.75, 0.875, 1.25, 1.5, 1.75, 2.0)   # grid covering 0.5-2.0
EXPOSURE_EV = (-1.0, -0.5, 0.5, 1.0)
WB_SHIFT_K = (-3000.0, -1500.0)                        # warmer (the anchored direction); fallback levels are cooler
KNOWN_TARGETS = np.linspace(0.05, 0.40, len(SEEDS))    # (c′) target area fractions, one per seed in order
RES_DESCRIPTIVE = [("gaussian_blur", ln, v) for ln, v in zip(V.LEVEL_NAMES, V.RES_LEVELS["gaussian_blur"])] + \
                  [("downsample", ln, v) for ln, v in zip(V.LEVEL_NAMES, V.RES_LEVELS["downsample"])]


# ------------------------------------------------------------------------------------------------ maps
def _decode(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _encode(lin):
    # shortcut: the sRGB pieces meet with a ~5e-8 step at 0.04045 (about 10 grey levels); phantom G never goes that low
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)


def float_map(name: str, x: np.ndarray, m: float) -> np.ndarray:
    """The registered §5.1 member on a float image in [0, 1], with NO clipping and NO rounding (strictly increasing on
    each channel). Same formulas as `perturbations.white_balance / exposure / gamma`."""
    if name == "gamma":
        return x ** (2.0 ** m)
    if name == "exposure":
        return _encode(_decode(x) * 2.0 ** m)
    if name == "white_balance":
        return _encode(_decode(x) * P.wb_gains(m))
    raise ValueError(name)


def grid(levels: dict, tag: str, with_grid: bool) -> list:
    """(member, label, magnitude): the three levels of each member (fallback or anchored), plus the fixed grid."""
    out = [(m, f"{tag}_{ln}", float(v)) for m, mags in levels.items() for ln, v in zip(V.LEVEL_NAMES, mags)]
    if with_grid:
        out += [("gamma", f"grid_exp{e:g}", float(np.log2(e))) for e in GAMMA_EXPONENTS]
        out += [("exposure", f"grid_ev{e:+g}", e) for e in EXPOSURE_EV]
        out += [("white_balance", f"grid_k{k:+g}", k) for k in WB_SHIFT_K]
    return out


# ------------------------------------------------------------------------------------------------ persistence
def tier1(g: np.ndarray, region: np.ndarray) -> dict:
    """The 24 Tier 1 features of the frozen extractor, on any real-valued single channel (float allowed)."""
    return {k: v for k, v in S._persistence_features(g, region).items() if k in T1}


def diagrams(g: np.ndarray, region: np.ndarray) -> list:
    """H0, H1 persistence diagrams (finite birth; off-diagonal, essential classes kept) of the registered filtration."""
    import gudhi

    cc = gudhi.CubicalComplex(top_dimensional_cells=np.where(region, g.astype(np.float64), np.inf))
    cc.compute_persistence(homology_coeff_field=2, min_persistence=-1)
    out = []
    for d in (0, 1):
        iv = np.asarray(cc.persistence_intervals_in_dimension(d), dtype=np.float64).reshape(-1, 2)
        out.append(iv[np.isfinite(iv[:, 0]) & (iv[:, 1] > iv[:, 0])])
    return out


def bottleneck_rows(f: np.ndarray, g: np.ndarray, region: np.ndarray) -> list:
    """(a″) for one pair of filtrations: per dimension, bottleneck distance (gudhi default e = smallest positive double;
    e = 0 needs > 15 GB on H1 diagrams of ~26k points) and sup over R of |f - g|."""
    import gudhi

    sup = float(np.abs(f[region].astype(np.float64) - g[region].astype(np.float64)).max())
    return [{"dim": d, "bottleneck": float(gudhi.bottleneck_distance(a, b)), "sup_norm": sup}
            for d, (a, b) in enumerate(zip(diagrams(f, region), diagrams(g, region)))]


def quantisation_row(x8: np.ndarray, g8: np.ndarray, region: np.ndarray, name: str, m: float) -> dict:
    """(a‴) mechanism: δ = max over R of |8-bit mapped G - exact mapped G| (grey levels: the change rounding makes);
    pairs of the exact mapped filtration with persistence <= δ and <= 2δ (stability: only these can vanish)."""
    exact = float_map(name, x8 / 255.0, m)[..., 1] * 255.0
    delta = float(np.abs(g8[..., 1][region] - exact[region]).max())
    out = {"delta": delta}
    for d, iv in enumerate(diagrams(exact, region)):
        pers = np.diff(iv[np.isfinite(iv[:, 1])], axis=1).ravel()
        out[f"h{d}_pairs"] = int(len(pers))
        out[f"h{d}_pairs_le_delta"] = int((pers <= delta).sum())
        out[f"h{d}_pairs_le_2delta"] = int((pers <= 2 * delta).sum())
    return out


def _absdiff(a: float, b: float) -> float:
    if np.isnan(a) and np.isnan(b):
        return 0.0
    return float(abs(a - b)) if np.isfinite(a) and np.isfinite(b) else np.inf


def phantom_a(seed: int, settings: list):
    """(a′), (a″), (a‴) for one phantom over every map in `settings`."""
    xf, R = vessel_phantom(seed, quantise=False)
    x8, _ = vessel_phantom(seed)
    c_f, c_8 = tier1(xf[..., 1], R), tier1(x8[..., 1].astype(np.float64), R)
    a1, a2, q = [], [], []
    a3 = [{"seed": seed, "perturbation": "clean", "level": "clean", "magnitude": 0.0, **c_8}]
    for name, label, m in settings:
        key = {"seed": seed, "perturbation": name, "level": label, "magnitude": m}
        t = tier1(float_map(name, xf, m)[..., 1], R)
        diffs = [_absdiff(t[k], c_f[k]) for k in T1]
        a1.append(key | {"max_abs_diff": max(diffs), "n_values_over_tol": int(sum(d > TOL_A1 for d in diffs))})
        g8 = P.apply(name, x8, m)[0]
        t8 = tier1(g8[..., 1].astype(np.float64), R)
        a3.append(key | t8)
        a2 += [key | r for r in bottleneck_rows(x8[..., 1], g8[..., 1], R)]
        q.append(key | quantisation_row(x8, g8, R, name, m)
                 | {f"d_npairs_h{d}": t8[f"st1_h{d}_npairs"] - c_8[f"st1_h{d}_npairs"] for d in (0, 1)})
    return a1, a2, a3, q


def known_answer(seed: int, target: float) -> dict:
    img, R, true = known_area_phantom(seed, target)
    return {"seed": seed, "target": target, "true_fraction": true,
            "measured_density": S.extract(img, R)["st3_frangi_density"]}


# ------------------------------------------------------------------------------------------------ summaries
def summarise_a(a1, a2, a3, q, tag):
    a1, a2, q = pd.DataFrame(a1), pd.DataFrame(a2), pd.DataFrame(q)
    s1 = a1.groupby(["perturbation", "level", "magnitude"]).agg(
        n_phantoms=("seed", "size"), max_abs_diff=("max_abs_diff", "max"),
        n_values_over_tol=("n_values_over_tol", "sum")).reset_index()
    a2["slack"] = a2.bottleneck - a2.sup_norm
    a2["violation"] = a2.bottleneck > a2.sup_norm + TOL_A2
    s2 = a2.groupby(["perturbation", "level", "magnitude", "dim"]).agg(
        n_cases=("seed", "size"), n_violations=("violation", "sum"), max_slack=("slack", "max"),
        median_bottleneck=("bottleneck", "median"), median_sup_norm=("sup_norm", "median")).reset_index()
    a3f = V.check_a(pd.DataFrame(a3), tag)
    s3 = V.summary_a(a3f).rename(columns={"pass": "would_pass_original_a"})   # reported only, not a criterion
    sq = q.groupby(["perturbation", "level", "magnitude"]).median(numeric_only=True).drop(columns="seed").reset_index()
    return s1, s2, a3f, s3, sq


def git_head():
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def figure(s3, c_prime):
    import matplotlib.pyplot as plt

    from pallorshift.utils.figures import save_figure

    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    s = s3.sort_values(["perturbation", "level"])
    ax[0].barh(range(len(s)), s.share_ge_099, color="#4c72b0")
    ax[0].set_yticks(range(len(s)), [f"{p} {lv}" for p, lv in zip(s.perturbation, s.level)], fontsize=6)
    ax[0].axvline(0.95, color="grey", ls="--", lw=0.8)
    ax[0].set_xlabel("share of Tier 1 features with ICC(A,1) ≥ 0.99 (8-bit)")
    ax[0].set_title("(a‴) 8-bit shortfall by map (reported)", fontsize=9)
    ax[1].scatter(c_prime.true_fraction, c_prime.measured_density, s=12, color="#4c72b0")
    lim = [0, max(c_prime.true_fraction.max(), c_prime.measured_density.max()) * 1.05]
    ax[1].plot(lim, lim, color="grey", ls="--", lw=0.8)
    ax[1].set_xlabel("true vessel-area fraction")
    ax[1].set_ylabel("measured Frangi density")
    ax[1].set_title("(c′) Frangi known answer", fontsize=9)
    fig.tight_layout()
    save_figure(fig, "phase10_1_validation", contains_imagery=False)


# ------------------------------------------------------------------------------------------------ modes
def run():
    t0 = time.time()
    sett = grid(V.photometric_levels(V.FALLBACK), "fallback", with_grid=True)
    res = Parallel(n_jobs=N_JOBS)(delayed(phantom_a)(s, sett) for s in SEEDS)
    a1, a2, a3, q = ([r for part in res for r in part[i]] for i in range(4))
    s1, s2, a3f, s3, sq = summarise_a(a1, a2, a3, q, "phase10_1_8bit")
    # (b) unchanged
    rho, b_share = V.check_b()
    # (c)-H1 unchanged, plus the descriptive Frangi change at every blur / downsampling level
    csett = [("clean", "clean", 0.0)] + RES_DESCRIPTIVE
    cdf = pd.DataFrame([r for rr in Parallel(n_jobs=N_JOBS)(delayed(V.feats)(s, csett) for s in SEEDS) for r in rr])
    clean = cdf[cdf.perturbation == "clean"].set_index("seed")
    crows = []
    for name, lvl, mag in RES_DESCRIPTIVE:
        p = cdf[(cdf.perturbation == name) & (cdf.level == lvl)].set_index("seed").loc[clean.index]
        for f in ("st1_h1_npairs", "st3_frangi_density"):
            ratio = p[f] / clean[f]
            crows.append({"perturbation": name, "level": lvl, "magnitude": mag, "feature": f,
                          "share_below_clean": float((p[f] < clean[f]).mean()),
                          "share_above_clean": float((p[f] > clean[f]).mean()),
                          "median_ratio": float(ratio.median()), "iqr_ratio_lo": float(ratio.quantile(0.25)),
                          "iqr_ratio_hi": float(ratio.quantile(0.75))})
    c = pd.DataFrame(crows)
    c_h1 = c[(c.feature == "st1_h1_npairs") & (c.level == "strong")].copy()
    c_h1["pass"] = c_h1.share_below_clean >= 0.9
    # (c′)
    cp = pd.DataFrame(Parallel(n_jobs=N_JOBS)(delayed(known_answer)(s, t) for s, t in zip(SEEDS, KNOWN_TARGETS)))
    rho_c = float(spearmanr(cp.measured_density, cp.true_fraction).statistic)
    err = cp.measured_density - cp.true_fraction
    # (d) unchanged
    d = V.check_d()
    # engineering (not criteria): determinism and finiteness
    again = phantom_a(SEEDS[0], sett)
    determ = bool(again[0] == res[0][0] and again[2] == res[0][2]
                  and pd.DataFrame(again[1]).equals(pd.DataFrame(res[0][1])))
    determ = determ and float(known_answer(SEEDS[0], KNOWN_TARGETS[0])["measured_density"]) == float(
        cp.measured_density.iloc[0])
    vals = np.r_[cdf[list(S.FEATURES)].values.ravel(), pd.DataFrame(a3)[T1].values.ravel(), cp.measured_density]
    nonfinite = int((~np.isfinite(vals)).sum())

    verdict = {
        "a_prime": {"pass": bool((s1.max_abs_diff <= TOL_A1).all()), "max_abs_diff": float(s1.max_abs_diff.max()),
                    "n_values_over_tol": int(s1.n_values_over_tol.sum()), "n_maps": len(s1),
                    "n_comparisons": int(s1.n_phantoms.sum()) * len(T1)},
        "a_double_prime": {"pass": bool(s2.n_violations.sum() == 0), "n_cases": int(s2.n_cases.sum()),
                           "n_violations": int(s2.n_violations.sum()), "max_slack": float(s2.max_slack.max())},
        "b": {"pass": b_share >= 0.9, "share_rho_ge_0_9": b_share, "min_rho": float(rho.min())},
        "c_h1": {"pass": bool(c_h1["pass"].all()),
                 "share_below": dict(zip(c_h1.perturbation, c_h1.share_below_clean.astype(float)))},
        "c_prime": {"pass": rho_c >= RHO_C1, "spearman_rho": rho_c, "mae": float(err.abs().mean()),
                    "bias": float(err.mean()), "true_min": float(cp.true_fraction.min()),
                    "true_max": float(cp.true_fraction.max())},
        "d": d,
        "engineering": {"deterministic": determ, "nonfinite_values": nonfinite},
    }
    verdict["VALIDATED"] = bool(all(verdict[k]["pass"] for k in ("a_prime", "a_double_prime", "b", "c_h1",
                                                                 "c_prime", "d")))
    summary = pd.DataFrame([
        ("a_prime", "Tier 1 unchanged under strictly increasing unclipped maps, float phantoms", "max |Δ| <= 1e-9 in 100%",
         verdict["a_prime"]["max_abs_diff"], verdict["a_prime"]["pass"]),
        ("a_double_prime", "bottleneck <= sup|f - g| + 1e-9 (8-bit)", "0 violations",
         verdict["a_double_prime"]["n_violations"], verdict["a_double_prime"]["pass"]),
        ("b", "Spearman ρ(depth, st2_h0_life_mean) >= 0.9", ">= 90% of phantoms", b_share, verdict["b"]["pass"]),
        ("c_h1_downsample", "st1_h1_npairs below clean at k = 8", ">= 90% of phantoms",
         verdict["c_h1"]["share_below"]["downsample"], bool(c_h1.set_index("perturbation").loc["downsample", "pass"])),
        ("c_h1_blur", "st1_h1_npairs below clean at σ = 3.5", ">= 90% of phantoms",
         verdict["c_h1"]["share_below"]["gaussian_blur"],
         bool(c_h1.set_index("perturbation").loc["gaussian_blur", "pass"])),
        ("c_prime", "Spearman ρ(Frangi density, true area fraction)", ">= 0.90", rho_c, verdict["c_prime"]["pass"]),
        ("d", "Shrout & Fleiss 0.29 / 0.71, hand example, generic formula", "exact", float(d["pass"]), d["pass"]),
    ], columns=["check", "criterion", "threshold", "result", "pass"])
    summary.loc[len(summary)] = ("VERDICT", "VALIDATED iff all of the above pass", "all", float(verdict["VALIDATED"]),
                                 verdict["VALIDATED"])

    summary.to_csv(TAB / "phase10_1_validation.csv", index=False)
    s1.to_csv(TAB / "phase10_1_a_prime.csv", index=False)
    s2.to_csv(TAB / "phase10_1_a_double_prime.csv", index=False)
    a3f.to_csv(TAB / "phase10_1_a_triple_prime_features.csv", index=False)
    s3.to_csv(TAB / "phase10_1_a_triple_prime_summary.csv", index=False)
    sq.to_csv(TAB / "phase10_1_a_triple_prime_quantisation.csv", index=False)
    pd.DataFrame({"spearman_rho": rho.values}).describe().to_csv(TAB / "phase10_1_b.csv")
    c.to_csv(TAB / "phase10_1_c_resolution.csv", index=False)
    cp.to_csv(TAB / "phase10_1_c_prime_known_answer.csv", index=False)
    pd.DataFrame([d]).to_csv(TAB / "phase10_1_d.csv", index=False)
    figure(s3, cp)
    verdict |= {"commit": git_head(), "minutes": (time.time() - t0) / 60, "maps": sett}
    (LOG / "phase10_1_validation_run.json").write_text(json.dumps(verdict, indent=2, default=float))
    print(summary.to_string())
    print(json.dumps({k: verdict[k] for k in ("a_prime", "a_double_prime", "c_prime", "engineering")}, indent=1,
                     default=float))


def anchored(levels_path):
    cfg = json.loads(Path(levels_path).read_text())
    levels = {m: [cfg["levels"][m][ln] for ln in V.LEVEL_NAMES] for m in P.PHOTOMETRIC_CLAIM3}
    sett = grid(levels, "anchored", with_grid=False)
    res = Parallel(n_jobs=N_JOBS)(delayed(phantom_a)(s, sett) for s in SEEDS)
    a1, a2, a3, q = ([r for part in res for r in part[i]] for i in range(4))
    s1, s2, a3f, s3, sq = summarise_a(a1, a2, a3, q, "phase10_1_anchored_8bit")
    out = {"a_prime_pass": bool((s1.max_abs_diff <= TOL_A1).all()), "a_prime_max_abs_diff": float(s1.max_abs_diff.max()),
           "a_double_prime_violations": int(s2.n_violations.sum()), "levels": levels, "commit": git_head()}
    s1.to_csv(TAB / "phase10_1_a_prime_anchored.csv", index=False)
    s2.to_csv(TAB / "phase10_1_a_double_prime_anchored.csv", index=False)
    s3.to_csv(TAB / "phase10_1_a_triple_prime_summary_anchored.csv", index=False)
    sq.to_csv(TAB / "phase10_1_a_triple_prime_quantisation_anchored.csv", index=False)
    (LOG / "phase10_1_validation_anchored.json").write_text(json.dumps(out, indent=2, default=float))
    print(json.dumps(out, indent=1, default=float))
    print(s1.to_string())
    print(s3.to_string())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # the summary prints Δ, ρ, σ
    {"run": run, "anchored": lambda: anchored(sys.argv[2])}[sys.argv[1]]()
