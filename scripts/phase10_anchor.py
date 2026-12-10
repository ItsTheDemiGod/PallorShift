"""Phase 10 Step 6: photometric anchor calibration (registration v2 §5.1; §14 K4, K5, K9) and the 64 px floor check.

Runs ONLY after the §11 synthetic validation passed. Reads clean Eyes-Defy photographs inside the combined mask and
computes one statistic, the frozen chromatic extractor's `chr_idx_erythema` (mean over valid pixels of log10 R -
log10 G). No label is loaded, no structural feature and no ICC is computed. White balance and gamma are pixelwise
operations, so they are applied to the (N, 1, 3) array of masked pixels, which is exactly equivalent to perturbing the
whole image and then masking. The floor check uses image dimensions and existing masks only.
Outputs: config/claim3_perturbation_levels.json (frozen levels), results/tables/phase10_anchor_*.csv,
results/tables/phase10_floor_check.csv, logs/phase10_anchor.json.
"""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pallorshift import config  # noqa: E402
from pallorshift.data import repairs as R  # noqa: E402
from pallorshift.features import chromatic as C  # noqa: E402
from pallorshift.features import perturbations as P  # noqa: E402

ED_ROOT = config.DATA_RAW / "eyes_defy" / "dataset anemia"
MASK_DIR = config.DATA_INTERIM / "phase3_masks_eyes_defy"
PROC, TAB, LOGS = config.DATA_PROCESSED, config.TABLES, config.LOGS
OUT = ROOT / "config" / "claim3_perturbation_levels.json"
RANGES = {"white_balance": (1667 - P.REF_K, 0.0), "gamma": (0.0, 3.0), "exposure": (-3.0, 3.0)}  # §5.1
FALLBACK = {"white_balance": 1300.5, "exposure": 0.4413, "gamma": -0.3262}
TOL = 0.005
LEVELS = ("mild", "moderate", "strong")


def ei(px_n13: np.ndarray) -> float:
    """chr_idx_erythema exactly as `chromatic.extract` computes it (valid pixels, then R, G > 0)."""
    f = C.valid_pixels(px_n13, np.ones(px_n13.shape[:2], bool)).astype(np.float64)
    rg = (f[:, 0] > 0) & (f[:, 1] > 0)
    return float(np.mean(np.log10(f[rg, 0]) - np.log10(f[rg, 1])))


def load(pid: str):
    _, cohort, num = pid.split("-")
    folder = ED_ROOT / cohort / num
    photo = next(p for p in folder.iterdir() if p.suffix.lower() == ".jpg" and not p.name.startswith("._"))
    img = ImageOps.exif_transpose(Image.open(photo)).convert("RGB")
    mask, _ = R.load_eyes_defy_mask(MASK_DIR, pid, "forniceal_palpebral")
    m = np.asarray(Image.fromarray(mask).resize(img.size, Image.NEAREST)).astype(bool)
    ys, xs = np.nonzero(m)
    box_short = int(min(ys.max() - ys.min() + 1, xs.max() - xs.min() + 1))
    return np.asarray(img)[m][:, None, :].copy(), box_short


def main():
    masks = pd.read_csv(PROC / "phase3_eyes_defy_masks.csv")
    pids = sorted(masks[(masks.kind == "forniceal_palpebral") & masks.used.astype(bool)].participant.unique())
    data = Parallel(n_jobs=8)(delayed(load)(p) for p in pids)
    pix = [d[0] for d in data]
    # formula check against the frozen extractor on the same pixels (first 3 participants)
    for px in pix[:3]:
        full = C.extract(px, np.ones(px.shape[:2], bool))["chr_idx_erythema"]
        assert abs(full - ei(px)) < 1e-12
    r = float(pd.read_csv(TAB / "phase9_collings_agreement.csv").query("statistic == 'ratio_iph_over_lx5'")
              .estimate.iloc[0])

    def ei_or_nan(px):
        try:
            return ei(px)
        except ValueError:  # < 50 valid (non-black, non-clipped) pixels: the frozen EI is undefined
            return np.nan

    def mean_ei(member, m):
        if m == 0:
            return float(np.mean([ei(px) for px in pix]))
        v = Parallel(n_jobs=8, prefer="threads")(delayed(lambda px: ei_or_nan(P.apply(member, px, m)[0]))(px)
                                                 for px in pix)
        return float(np.mean(v)) if np.isfinite(v).all() else np.nan  # never a mean over a reduced set

    def defined_end(member, end):
        """§14 (Phase 10.1): the outermost magnitude between 0 and `end` at which the anchored statistic is defined
        for EVERY participant (bisection, 30 steps); `end` itself if it is defined."""
        if np.isfinite(mean_ei(member, end)):
            return end, False
        ok, bad = 0.0, end
        for _ in range(30):
            mid = (ok + bad) / 2
            ok, bad = (mid, bad) if np.isfinite(mean_ei(member, mid)) else (ok, mid)
        return ok, True

    ei0 = mean_ei("gamma", 0.0)
    target = r * ei0
    trace, strong, status = [], {}, {}
    shrunk = {}
    for member, (lo, hi) in RANGES.items():
        (lo, s_lo), (hi, s_hi) = defined_end(member, lo), defined_end(member, hi)
        shrunk[member] = {"lo": lo, "lo_shrunk": s_lo, "hi": hi, "hi_shrunk": s_hi}
        f = lambda m: mean_ei(member, m) / target - 1
        flo, fhi = f(lo), f(hi)
        trace += [{"member": member, "magnitude": lo, "rel_error": flo}, {"member": member, "magnitude": hi,
                                                                          "rel_error": fhi}]
        if flo * fhi > 0:
            strong[member], status[member] = FALLBACK[member], "fallback: r not reachable inside the range"
            continue
        for _ in range(60):
            mid = (lo + hi) / 2
            fm = f(mid)
            trace.append({"member": member, "magnitude": mid, "rel_error": fm})
            if abs(fm) <= TOL:
                break
            lo, hi, flo = (mid, hi, fm) if fm * flo > 0 else (lo, mid, flo)
        strong[member], status[member] = (mid, "anchored") if abs(fm) <= TOL else (FALLBACK[member],
                                                                                  "fallback: bisection did not converge")
    levels = {m: dict(zip(LEVELS, P.claim3_levels(m, strong[m]))) for m in RANGES}
    achieved = {m: {lv: mean_ei(m, v) / ei0 for lv, v in levels[m].items()} for m in RANGES}
    levels |= {"gaussian_blur": {"mild": 0.5, "moderate": 1.5, "strong": 3.5},
               "downsample": {"mild": 2, "moderate": 4, "strong": 8},
               "jpeg": {"mild": 10, "moderate": 25, "strong": 50}}
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    cfg = {"registration": "docs/claim3_registration_v2.md", "registration_tag": "claim3-v2-registration",
           "registration_commit": "ccca847", "calibrated_at_commit": head, "date": str(date.today()),
           "anchor_r": r, "anchor_source": "results/tables/phase9_collings_agreement.csv ratio_iph_over_lx5",
           "clean_mean_erythema": ei0, "n_participants": len(pix), "tolerance": TOL,
           "units": {"white_balance": "kelvin shift from 6504 K", "exposure": "EV", "gamma": "log2 exponent",
                     "gaussian_blur": "sigma px", "downsample": "factor k", "jpeg": "100 - quality"},
           "status": status, "defined_range": shrunk, "achieved_ratio_of_mean_erythema": achieved, "levels": levels}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(cfg, indent=2))
    pd.DataFrame(trace).to_csv(TAB / "phase10_anchor_bisection.csv", index=False)
    # 64 px floor (downsampling member only, §14 K9)
    gi = pd.read_csv(PROC / "phase8_5_girija_images.csv", usecols=["path", "tissue_short_side"])  # no class column
    sides = {"eyes_defy_conjunctiva": pd.Series([d[1] for d in data])}
    for site in ("palm", "eye"):
        man = pd.read_csv(config.DATA_INTERIM / f"phase8_6_exclusion_manifest_girija_{site}.csv",
                          usecols=["path", "readable", "exclusion_reason"])  # no csv_class
        keep = man[man.exclusion_reason.isna() & man.readable.astype(bool)].path
        sides[f"girija_{site}"] = gi.set_index("path").loc[keep, "tissue_short_side"].reset_index(drop=True)
    rows = []
    for site, s in sides.items():
        for k in (2, 4, 8):
            blocked = int(sum(not P.floor_allowed("downsample", k, v) for v in s))
            rows.append({"site": site, "n_images": len(s), "factor": k, "n_blocked": blocked,
                         "share_blocked": blocked / len(s), "level_evaluated": blocked / len(s) <= 0.10,
                         "median_short_side": float(s.median()), "p10_short_side": float(s.quantile(0.1))})
    floor = pd.DataFrame(rows)
    floor.to_csv(TAB / "phase10_floor_check.csv", index=False)
    (LOGS / "phase10_anchor.json").write_text(json.dumps({"config": cfg, "floor": rows}, indent=2))
    print(json.dumps(cfg, indent=1))
    print(floor.to_string())


if __name__ == "__main__":
    main()
