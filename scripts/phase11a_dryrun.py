"""Phase 11a dry run of the real loaders (run ONLY after the analysis-code commit was pushed, D-117).

3 Eyes-Defy, 3 Girija palm, 3 Girija eye participants chosen by seed 42 from the post-exclusion lists WITHOUT any label
(one image per Girija participant: the first kept path, so 9 images). The runner computes clean + all 18 perturbed
settings into data/processed/phase11_dryrun/ (git-ignored) while a monitor samples the runner's memory. Checks:
files, masks, feature counts, finiteness, constancy, plausible ranges, timing, memory and the 64 px floor. NO ICC, Δ,
AUROC or verdict is computed, and feature values are only tested against ranges; output is aggregate pass/fail counts.
For the PI's visual check (git-ignored results/figures_private/): one tissue-region overlay per image and one panel
per perturbation family at the strong level. Dry-run participants are NOT excluded from the full run.

Usage: python scripts/phase11a_dryrun.py [select|run|check|overlays|all]
"""
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from pallorshift import config  # noqa: E402

OUT = config.DATA_PROCESSED / "phase11_dryrun"
SITES = ("eyes_defy_conjunctiva", "girija_palm", "girija_eye")
WORKERS = {"eyes_defy_conjunctiva": 8, "girija_palm": 12, "girija_eye": 12}
PHASE10_S_PER_IMAGE = {"eyes_defy_conjunctiva": 172.0, "girija_palm": 97.0, "girija_eye": 5.5}  # synthetic estimate
N_IMAGES = {"eyes_defy_conjunctiva": 212, "girija_palm": 2680, "girija_eye": 2728}


def runner():
    import phase11_claim3_run as R
    return R


def select() -> dict:
    """Seeded choice of 3 participants per site from the runner's own lists; no label column is read."""
    R = runner()
    only = {}
    for site in SITES:
        ids = R.image_ids(site)
        if site == "eyes_defy_conjunctiva":
            pick = sorted(np.random.default_rng(config.RANDOM_SEED).choice(ids, 3, replace=False).tolist())
        else:
            man = pd.read_csv(config.DATA_INTERIM / f"phase8_6_exclusion_manifest_{site}.csv",
                              usecols=["path", "participant"]).set_index("path").loc[ids].reset_index()
            parts = sorted(man.participant.unique())
            chosen = np.random.default_rng(config.RANDOM_SEED).choice(parts, 3, replace=False)
            pick = sorted(man[man.participant.isin(chosen)].groupby("participant").path.min().tolist())
        only[site] = pick
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "only.json").write_text(json.dumps(only, indent=1))
    return only


def run(out=OUT, workers=WORKERS) -> dict:
    """Runner per site (default Eyes-Defy 8 workers, Girija 12) under a 0.25 s memory monitor of the runner and its
    workers. `out` / `workers` differ only for the timing re-run at lower worker counts (same images, same code)."""
    import psutil

    mem = {}
    for site in SITES:
        t0 = time.perf_counter()
        cmd = [sys.executable, str(ROOT / "scripts" / "phase11_claim3_run.py"), "--sites", site, "--workers",
               str(workers[site]), "--out", str(out), "--only", str(OUT / "only.json")]
        Path(out).mkdir(parents=True, exist_ok=True)
        log = open(Path(out) / f"runner_{site}.log", "w")
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
        peak_total = peak_worker = 0
        min_avail = psutil.virtual_memory().available
        while p.poll() is None:
            try:
                procs = [psutil.Process(p.pid)] + psutil.Process(p.pid).children(recursive=True)
                rss = [q.memory_info().rss for q in procs]
                peak_total, peak_worker = max(peak_total, sum(rss)), max([peak_worker] + rss[1:])
            except psutil.Error:
                pass
            min_avail = min(min_avail, psutil.virtual_memory().available)
            time.sleep(0.25)
        log.close()
        mem[site] = {"returncode": p.returncode, "wall_s": time.perf_counter() - t0, "workers": workers[site],
                     "peak_total_rss_gb": peak_total / 2**30, "peak_worker_rss_gb": peak_worker / 2**30,
                     "min_available_gb": min_avail / 2**30, "machine_total_gb": psutil.virtual_memory().total / 2**30}
    (Path(out) / "run_monitor.json").write_text(json.dumps(mem, indent=1))
    return mem


RANGES = {  # plausible ranges only (prefix -> (low, high)); NaN handled separately
    "chr_rgb_": (0, 255), "chr_hist_": (0, 1), "chr_idx_r_chroma": (0, 1), "chr_idx_g_chroma": (0, 1),
    "chr_idx_b_chroma": (0, 1), "chr_idx_red_frac": (0, 1), "chr_hsv_": (-1e-9, 1 + 1e-9), "chr_ent_": (0, 4),
    "chr_lab_L_": (0, 100), "st1_h0_birthq": (0, 1), "st1_h0_deathq": (0, 1), "st1_h1_birthq": (0, 1),
    "st1_h1_deathq": (0, 1), "st1_h0_rlife": (0, 1), "st1_h1_rlife": (0, 1), "st1_": (0, np.inf), "st2_": (0, np.inf),
    "st3_frangi_density": (0, 1), "st3_frangi_": (0, np.inf), "st3_fo_y_mean": (0, 255), "st3_fo_y_p0": (0, 255),
    "st3_fo_y_p9": (0, 255), "st3_fo_y_sd": (0, 255), "st3_glcm_g_d1_homogeneity": (0, 1),
    "st3_glcm_g_d4_homogeneity": (0, 1), "st3_glcm_y_d1_homogeneity": (0, 1), "st3_glcm_y_d4_homogeneity": (0, 1),
    "st3_glcm_g_d1_energy": (0, 1), "st3_glcm_g_d4_energy": (0, 1), "st3_glcm_y_d1_energy": (0, 1),
    "st3_glcm_y_d4_energy": (0, 1), "st3_glcm_g_d1_correlation": (-1, 1), "st3_glcm_g_d4_correlation": (-1, 1),
    "st3_glcm_y_d1_correlation": (-1, 1), "st3_glcm_y_d4_correlation": (-1, 1), "st3_glcm_": (0, np.inf),
    "st3_lbp_": (0, np.inf)}


def _range(name):
    if name.endswith(("_skew", "_kurt")):  # unbounded (negative allowed): finiteness only
        return None
    for pre, r in RANGES.items():  # first (most specific) match
        if name.startswith(pre):
            return r
    return None


def check() -> dict:
    """Aggregate pass/fail checks on the dry-run units; no outcome statistic is computed."""
    from PIL import Image, ImageOps

    from pallorshift.features import perturbations as P
    from pallorshift.features import structural as S

    R = runner()
    only = json.loads((OUT / "only.json").read_text())
    levels = json.loads((ROOT / "config" / "claim3_perturbation_levels.json").read_text())["levels"]
    settings = R.settings(levels)
    out = {"per_site": {}, "participants": {}}
    p85 = pd.read_csv(config.DATA_PROCESSED / "phase8_5_girija_images.csv", usecols=["path", "tissue_short_side"])
    p85 = p85.set_index("path").tissue_short_side
    masks = pd.read_csv(config.DATA_PROCESSED / "phase3_eyes_defy_masks.csv",
                        usecols=["participant", "kind", "used", "align_r", "mask_w", "mask_h"])
    clean_rows = []
    for site, ids in only.items():
        s = {"images": len(ids), "units_expected": len(ids) * len(settings), "units_present": 0, "status": {},
             "nonfinite_values": 0, "nonfinite_features": [], "n_features": set(), "range_violations": {},
             "unit_seconds": [], "per_image_seconds": [], "short_side": [], "floor": [], "file_checks": [],
             "mask_checks": [], "record_mismatch": 0}
        man = None
        if site != "eyes_defy_conjunctiva":
            man = pd.read_csv(config.DATA_INTERIM / f"phase8_6_exclusion_manifest_{site}.csv",
                              usecols=["path", "participant", "side"]).set_index("path")
            out["participants"][site] = sorted(man.loc[ids].participant.tolist(), key=lambda p: int(p[1:]))
        else:
            out["participants"][site] = ids
        for iid in ids:
            secs = 0.0
            for member, level, mag in settings:
                p = R_unit(site, iid, member, level)
                if not p.exists():
                    s["status"]["missing"] = s["status"].get("missing", 0) + 1
                    continue
                s["units_present"] += 1
                r = json.loads(p.read_text())
                s["record_mismatch"] += int(r["site"] != site or r["image"] != iid or r["perturbation"] != member
                                            or r["level"] != level or not np.isclose(r["magnitude"], mag))
                s["status"][r["status"]] = s["status"].get(r["status"], 0) + 1
                secs += r["seconds"]
                s["unit_seconds"].append(r["seconds"])
                if member == "downsample":
                    s["floor"].append({"k": mag, "short": r["tissue_short_side"], "blocked": r["status"] == "blocked",
                                       "expected_blocked": not P.floor_allowed("downsample", mag,
                                                                               r["tissue_short_side"])})
                if r["status"] != "ok":
                    continue
                f = r["features"]
                s["n_features"].add((sum(k.startswith("chr_") and k != "chr_n_pixels" for k in f),
                                     sum(k in S.TIERS for k in f), "chr_n_pixels" in f, len(f)))
                for k, v in f.items():
                    if v is None or not np.isfinite(v):
                        s["nonfinite_values"] += 1
                        s["nonfinite_features"].append(f"{member}/{level}:{k}")
                        continue
                    rg = _range(k)
                    if rg and not (rg[0] - 1e-9 <= v <= rg[1] + 1e-9):
                        s["range_violations"][k] = s["range_violations"].get(k, 0) + 1
                for ch in ("r", "g", "b", "L", "a", "bb"):
                    tot = sum(v for k, v in f.items() if k.startswith(f"chr_hist_{ch}_b"))
                    if abs(tot - 1) > 1e-6:
                        s["range_violations"][f"chr_hist_{ch} sum"] = s["range_violations"].get(f"chr_hist_{ch} sum",
                                                                                                 0) + 1
                if member == "clean":
                    clean_rows.append({"site": site, **f})
                    s["short_side"].append(r["tissue_short_side"])
            s["per_image_seconds"].append(secs)
            # files and masks (names and geometry only)
            if site == "eyes_defy_conjunctiva":
                _, cohort, num = iid.split("-")
                folder = config.DATA_RAW / "eyes_defy" / "dataset anemia" / cohort / num
                photo = next(q for q in folder.iterdir() if q.suffix.lower() == ".jpg" and not q.name.startswith("._"))
                im = ImageOps.exif_transpose(Image.open(photo))
                mrow = masks[(masks.participant == iid) & (masks.kind == "forniceal_palpebral")].iloc[0]
                s["file_checks"].append({"folder_matches_id": folder.name == num and folder.parent.name == cohort,
                                         "n_jpg_in_folder": sum(q.suffix.lower() == ".jpg" and not q.name.startswith(
                                             "._") for q in folder.iterdir())})
                s["mask_checks"].append({"aspect_photo": im.size[0] / im.size[1],
                                         "aspect_mask": mrow.mask_w / mrow.mask_h, "phase3_align_r": mrow.align_r,
                                         "used": bool(mrow.used)})
            else:
                stem = Path(iid).stem
                s["file_checks"].append({"exists": (config.DATA_RAW / "girija" / iid).exists(),
                                         "filename_matches_participant": int(stem[1:]) == int(man.loc[iid].participant[1:]),
                                         "side_folder_matches": man.loc[iid].side in iid.lower(),
                                         "phase8_5_short_side": float(p85.get(iid, np.nan))})
        s["n_features"] = sorted(s["n_features"])
        s["mean_unit_s"] = float(np.mean(s["unit_seconds"]))
        s["mean_image_s"] = float(np.mean(s["per_image_seconds"]))
        s["phase10_estimate_image_s"] = PHASE10_S_PER_IMAGE[site]
        s["floor_mismatch"] = sum(x["blocked"] != x["expected_blocked"] for x in s["floor"])
        if site != "eyes_defy_conjunctiva":
            s["short_side_vs_phase8_5"] = [(a, c["phase8_5_short_side"]) for a, c in zip(s["short_side"], s["file_checks"])]
        del s["unit_seconds"]
        out["per_site"][site] = s
    C = pd.DataFrame(clean_rows).drop(columns="site")
    out["constant_across_9_clean"] = [c for c in C.columns if C[c].nunique() == 1]
    out["n_clean_rows"] = len(C)
    failures = (OUT / "failures.jsonl").read_text().splitlines() if (OUT / "failures.jsonl").exists() else []
    out["failures"] = [json.loads(x)["unit"] for x in failures]
    out["monitor"] = json.loads((OUT / "run_monitor.json").read_text())
    (OUT / "checks.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def R_unit(site, iid, member, level) -> Path:
    return OUT / site / iid.replace("/", "__") / f"{member}_{level}.json"


def overlays():
    """Private figures (git-ignored): clean tissue region per image; one panel per perturbation family (strong)."""
    import matplotlib.pyplot as plt
    from scipy.ndimage import binary_erosion

    from pallorshift.features import perturbations as P
    from pallorshift.utils.figures import save_figure

    R = runner()
    only = json.loads((OUT / "only.json").read_text())
    levels = json.loads((ROOT / "config" / "claim3_perturbation_levels.json").read_text())["levels"]
    paths, index = [], {}
    for site, ids in only.items():
        for n, iid in enumerate(ids, 1):
            img, Rg, _ = R.load(site, iid)
            edge = Rg & ~binary_erosion(Rg, iterations=max(2, min(img.shape[:2]) // 300))
            ov = img.copy()
            ov[edge] = (0, 255, 0)
            fig, ax = plt.subplots(1, 2, figsize=(10, 5))
            ax[0].imshow(ov)
            ax[0].set_title(f"{site} #{n}: tissue region R outline")
            tint = img.copy()
            tint[~Rg] = (tint[~Rg] * 0.25).astype(np.uint8)
            ax[1].imshow(tint)
            ax[1].set_title("outside R darkened")
            for a in ax:
                a.axis("off")
            name = f"phase11a_dryrun_overlay_{site}_{n}"
            paths += save_figure(fig, name, contains_imagery=True)
            plt.close(fig)
            index[name] = iid
    site, iid = "eyes_defy_conjunctiva", only["eyes_defy_conjunctiva"][0]
    img, Rg, _ = R.load(site, iid)
    ys, xs = np.nonzero(Rg)
    pad = 100
    sl = (slice(max(ys.min() - pad, 0), ys.max() + pad), slice(max(xs.min() - pad, 0), xs.max() + pad))
    for fam, members in (("photometric", ("white_balance", "exposure", "gamma")),
                         ("resolution", ("gaussian_blur", "downsample", "jpeg"))):
        fig, ax = plt.subplots(1, 4, figsize=(16, 4.5))
        ax[0].imshow(img[sl])
        ax[0].set_title("clean")
        for a, m in zip(ax[1:], members):
            a.imshow(P.apply(m, img, levels[m]["strong"])[0][sl])
            a.set_title(f"{m} strong ({levels[m]['strong']:.4g})")
        for a in ax:
            a.axis("off")
        name = f"phase11a_dryrun_{fam}_strong_{site}_1"
        paths += save_figure(fig, name, contains_imagery=True)
        plt.close(fig)
    (OUT / "overlay_index.json").write_text(json.dumps(index, indent=1))
    return [str(p) for p in paths]


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in ("select", "all"):
        print("selected images per site:", {k: len(v) for k, v in select().items()})  # Girija paths name the class folder: never printed
    if step in ("run", "all"):
        print(json.dumps(run(), indent=1))
    if step in ("check", "all"):
        c = check()
        print(json.dumps({k: v for k, v in c.items() if k not in ("per_site", "failures")}, indent=1, default=float))
        print("failed units:", len(c["failures"]))
    if step == "timing":  # python scripts/phase11a_dryrun.py timing <ed> <palm> <eye>: lower worker counts
        w = dict(zip(SITES, map(int, sys.argv[2:5])))
        print(json.dumps(run(OUT / ("timing_w" + "_".join(sys.argv[2:5])), w), indent=1))
    if step in ("overlays", "all"):
        print("\n".join(overlays()))
