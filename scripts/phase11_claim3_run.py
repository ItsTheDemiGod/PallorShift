"""Phase 11 Claim 3 feature run (registration v2 §4, §5; levels from config/claim3_perturbation_levels.json): a
resumable runner over (site, image, perturbation-setting) units. Written in Phase 10.1 and tested on SYNTHETIC
phantoms only; it computes features (structural 73 + chromatic 191) and nothing else: no label, ICC, Δ or AUROC.

- One JSON file per unit, written atomically (tmp file, then os.replace), under <out>/<site>/<image>/<setting>.json.
- Units whose file exists are skipped, so the run can be stopped at any point and restarted.
- A failing unit is logged to <out>/failures.jsonl (traceback) and the run continues; failed units are retried on
  the next start (they have no result file).
- N worker processes (default 12); a RAM guard holds new submissions while available memory < --ram-guard-gb.
- Each unit records the commit hash, library versions and seconds.
- Downsampling units below the 64 px floor (§5.2, K9) are written with status "blocked", never skipped silently.

Usage:
  python scripts/phase11_claim3_run.py --sites eyes_defy_conjunctiva girija_palm girija_eye [--workers 12]
  python scripts/phase11_claim3_run.py --sites synthetic --out <dir> [--synthetic-n 4]   (test path; phantoms only)
  --only <file.json>: {site: [image ids]} restricts the run to those images (Phase 11a dry run).
"""
import argparse
import json
import os
import subprocess
import sys
import time
import traceback
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pallorshift import config  # noqa: E402

LEVELS_FILE = ROOT / "config" / "claim3_perturbation_levels.json"
MEMBERS = ("white_balance", "exposure", "gamma", "gaussian_blur", "downsample", "jpeg")
LEVEL_NAMES = ("mild", "moderate", "strong")
SYNTHETIC_SEEDS = range(1000, 1004)  # never the §11 validation seeds (42-91)


# ------------------------------------------------------------------------------------------------ sites
def image_ids(site: str, n_synthetic: int = len(SYNTHETIC_SEEDS)) -> list[str]:
    import pandas as pd

    if site == "synthetic":
        return [str(1000 + i) for i in range(n_synthetic)]
    if site == "eyes_defy_conjunctiva":
        m = pd.read_csv(config.DATA_PROCESSED / "phase3_eyes_defy_masks.csv", usecols=["participant", "kind", "used"])
        return sorted(m[(m.kind == "forniceal_palpebral") & m.used.astype(bool)].participant.unique())
    if site in ("girija_palm", "girija_eye"):
        man = pd.read_csv(config.DATA_INTERIM / f"phase8_6_exclusion_manifest_{site}.csv",
                          usecols=["path", "readable", "exclusion_reason"])  # no class column is read
        return sorted(man[man.exclusion_reason.isna() & man.readable.astype(bool)].path)
    raise ValueError(site)


@lru_cache(maxsize=2)
def load(site: str, image_id: str):
    """(uint8 RGB image, boolean tissue region R, tissue short side in px) at native resolution (§4.2, K7, K9)."""
    from PIL import Image, ImageOps

    if site == "synthetic":
        from pallorshift.evaluation.synthetic import vessel_phantom

        img, R = vessel_phantom(int(image_id), size=256)
    elif site == "eyes_defy_conjunctiva":
        from pallorshift.data import repairs

        _, cohort, num = image_id.split("-")
        folder = config.DATA_RAW / "eyes_defy" / "dataset anemia" / cohort / num
        photo = next(p for p in folder.iterdir() if p.suffix.lower() == ".jpg" and not p.name.startswith("._"))
        im = ImageOps.exif_transpose(Image.open(photo)).convert("RGB")
        mask, _ = repairs.load_eyes_defy_mask(config.DATA_INTERIM / "phase3_masks_eyes_defy", image_id,
                                              "forniceal_palpebral")
        img, R = np.asarray(im), np.asarray(Image.fromarray(mask).resize(im.size, Image.NEAREST)).astype(bool)
    else:
        from pallorshift.data import repairs

        img = np.asarray(Image.open(config.DATA_RAW / "girija" / image_id).convert("RGB"))
        R = np.ones(img.shape[:2], bool) if site == "girija_palm" else repairs.girija_tissue_mask(img)
    ys, xs = np.nonzero(R)
    short = int(min(ys.max() - ys.min() + 1, xs.max() - xs.min() + 1))
    return img, R, short


def settings(levels: dict) -> list[tuple[str, str, float]]:
    return [("clean", "clean", 0.0)] + [(m, ln, float(levels[m][ln])) for m in MEMBERS for ln in LEVEL_NAMES]


# ------------------------------------------------------------------------------------------------ one unit
def _env() -> dict:
    import gudhi
    import PIL
    import scipy
    import skimage

    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    return {"commit": head.stdout.strip(), "python": sys.version.split()[0], "numpy": np.__version__,
            "scipy": scipy.__version__, "skimage": skimage.__version__, "gudhi": gudhi.__version__,
            "pillow": PIL.__version__}


def run_unit(site, image_id, member, level, magnitude, path: str, env: dict) -> str:
    from pallorshift.features import chromatic as C
    from pallorshift.features import perturbations as P
    from pallorshift.features import structural as S

    t0 = time.perf_counter()
    img, R, short = load(site, image_id)
    rec = {"site": site, "image": image_id, "perturbation": member, "level": level, "magnitude": magnitude,
           "tissue_short_side": short, **env}
    if not P.floor_allowed(member, magnitude, short):
        rec["status"] = "blocked"
    else:
        out = img if member == "clean" else P.apply(member, img, magnitude)[0]
        feats = S.extract(out, R)
        feats.update({k: float(v) for k, v in C.extract(out, R).items()})
        rec |= {"status": "ok", "features": feats}
    rec["seconds"] = time.perf_counter() - t0
    tmp = Path(path + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(rec, default=float))
    os.replace(tmp, path)  # atomic on the same volume: a unit file is either complete or absent
    return path


def _exit_with_parent(parent_pid: int):
    """Worker initializer: a stopped or killed driver must not leave workers computing (they would hold RAM and the
    console). A daemon thread exits the worker within ~2 s of the parent's death; unit files stay atomic."""
    import threading

    import psutil

    def watch():
        while psutil.pid_exists(parent_pid):
            time.sleep(2)
        os._exit(0)

    threading.Thread(target=watch, daemon=True).start()


# ------------------------------------------------------------------------------------------------ driver
def main(argv=None):
    import psutil

    ap = argparse.ArgumentParser()
    ap.add_argument("--sites", nargs="+", required=True)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--ram-guard-gb", type=float, default=3.0)
    ap.add_argument("--out", default=str(config.DATA_PROCESSED / "phase11_claim3_units"))
    ap.add_argument("--levels", default=str(LEVELS_FILE))
    ap.add_argument("--stop-after", type=int, default=0, help="test only: hard-exit after this many units")
    ap.add_argument("--synthetic-n", type=int, default=len(SYNTHETIC_SEEDS), help="test only: number of phantoms")
    ap.add_argument("--only", default=None, help="JSON {site: [image ids]}: run only these images")
    a = ap.parse_args(argv)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for stale in out.rglob("*.tmp"):  # left by an interrupted run; never a result
        stale.unlink()
    levels = json.loads(Path(a.levels).read_text())["levels"]
    env = _env()
    only = json.loads(Path(a.only).read_text()) if a.only else None
    todo = []
    for site in a.sites:
        ids = image_ids(site, a.synthetic_n)
        if only is not None:
            missing = set(only.get(site, [])) - set(ids)
            if missing:
                raise ValueError(f"--only names images not in the {site} list: {sorted(missing)}")
            ids = [i for i in ids if i in set(only.get(site, []))]
        for iid in ids:
            d = out / site / iid.replace("/", "__")
            for member, level, mag in settings(levels):
                p = d / f"{member}_{level}.json"
                if not p.exists():
                    todo.append((site, iid, member, level, mag, str(p)))
    print(f"{len(todo)} units to run", flush=True)
    done = failed = 0
    with ProcessPoolExecutor(max_workers=a.workers, initializer=_exit_with_parent, initargs=(os.getpid(),)) as ex, \
             open(out / "failures.jsonl", "a") as flog:
        pending, it = {}, iter(todo)
        while True:
            while len(pending) < a.workers and psutil.virtual_memory().available / 2**30 >= a.ram_guard_gb:
                u = next(it, None)
                if u is None:
                    break
                Path(u[5]).parent.mkdir(parents=True, exist_ok=True)
                pending[ex.submit(run_unit, *u, env)] = u
            if not pending:
                break
            fin, _ = wait(pending, timeout=5, return_when=FIRST_COMPLETED)
            for f in fin:
                u = pending.pop(f)
                try:
                    f.result()
                    done += 1
                except Exception:
                    failed += 1
                    flog.write(json.dumps({"unit": u[:5], "error": traceback.format_exc()}) + "\n")
                    flog.flush()
                if a.stop_after and done >= a.stop_after:
                    print(f"simulated interruption after {done} units", flush=True)
                    os._exit(3)
    print(f"done {done}, failed {failed}", flush=True)
    return done, failed


if __name__ == "__main__":
    main()
