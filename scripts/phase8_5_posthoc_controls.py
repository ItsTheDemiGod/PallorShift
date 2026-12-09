"""Phase 8.5 POST HOC controls (declared in the phase report S5; not pre-specified).

1. Shared-pixel test negative control: the same test on pairs from DIFFERENT participants (same site, same pair kind).
2. Fill-free variant: patches containing any pixel <= 10 (crop-fill edges) are skipped, within and between participants.
3. Participant-cluster bootstrap 95% CIs for the descriptive class AUROCs of crop-shape properties.
4. Eye: mean tissue thickness (tissue pixels / tissue-box width), since the fill-free box overstates the tissue strip.
Read-only on data/raw. Aggregates -> results/tables/phase8_5_posthoc_*.csv.
"""
import json
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from PIL import Image

from pallorshift import config
from pallorshift.data import site_audit as sa
from pallorshift.data.repairs import crop_fill

GIRIJA = config.DATA_RAW / "girija"
N_NAIL_PAIRS = 20000


def load(rel):
    im = Image.open(GIRIJA / rel)
    rgb = np.asarray(im.convert("RGB"))
    return np.asarray(im.convert("L")), sa.tissue_bbox(~crop_fill(rgb))


def test_pair(rel_a, rel_b):
    ga, box = load(rel_a)
    gb, _ = load(rel_b)
    pre = sa.shared_pixel_hit(ga, box, gb)
    ff = sa.shared_pixel_hit(ga, box, gb, exclude_dark=10)
    return pre["n_patches"] > 0, pre["hit"], ff["n_patches"] > 0, ff["hit"]


def summarise(rows, site, kind, control):
    r = np.array(rows, bool)
    return {"site": site, "pair_kind": kind, "pairs": control, "n": len(r),
            "tested_prespec": int(r[:, 0].sum()), "hits_prespec": int(r[:, 1].sum()),
            "hit_rate_prespec": r[:, 1].sum() / max(r[:, 0].sum(), 1),
            "tested_fill_free": int(r[:, 2].sum()), "hits_fill_free": int(r[:, 3].sum()),
            "hit_rate_fill_free": r[:, 3].sum() / max(r[:, 2].sum(), 1)}


def main():
    rng = np.random.default_rng(config.RANDOM_SEED)
    img = pd.read_csv(config.DATA_PROCESSED / "phase8_5_girija_images.csv")
    img = img[img.readable.astype(bool)]
    out = []
    for site in ("eye", "palm"):
        d = img[img.site == site]
        L, R = d[d.side == "left"].set_index("participant").path, d[d.side == "right"].set_index("participant").path
        both = sorted(set(L.index) & set(R.index))
        perm = np.roll(rng.permutation(both), 1)  # derangement: every left paired with another participant's right
        within = Parallel(n_jobs=8)(delayed(test_pair)(L[p], R[p]) for p in both)
        between = Parallel(n_jobs=8)(delayed(test_pair)(L[p], R[q]) for p, q in zip(rng.permutation(both), perm))
        out += [summarise(within, site, "left_vs_right", "within_participant"),
                summarise(between, site, "left_vs_right", "between_participants")]
    d = img[img.site == "nail"]
    pids = d.participant.unique()
    by = {p: g for p, g in d.groupby("participant")}
    w_pairs, b_pairs = [], []
    while len(w_pairs) < N_NAIL_PAIRS:
        p = rng.choice(pids)
        g = by[p]
        if len(g) < 2:
            continue
        i, j = rng.choice(len(g), 2, replace=False)
        a, b = g.iloc[min(i, j)], g.iloc[max(i, j)]
        q = rng.choice(pids)
        if q == p:
            continue
        other = by[q][by[q].nail != a.nail]
        if not len(other):
            continue
        w_pairs.append((a.path, b.path))
        b_pairs.append((a.path, other.iloc[rng.integers(len(other))].path))
    within = Parallel(n_jobs=8)(delayed(test_pair)(*x) for x in w_pairs)
    between = Parallel(n_jobs=8)(delayed(test_pair)(*x) for x in b_pairs)
    out += [summarise(within, "nail", "finger_i_vs_j (random sample)", "within_participant"),
            summarise(between, "nail", "finger_i_vs_j (random sample)", "between_participants")]
    ctrl = pd.DataFrame(out)
    ctrl.to_csv(config.TABLES / "phase8_5_posthoc_shared_pixel_controls.csv", index=False)

    # 3. participant-cluster bootstrap CIs for descriptive class AUROCs
    from sklearn.metrics import roc_auc_score

    img["aspect"] = img.width / img.height
    rows = []
    for site in ("eye", "palm", "nail"):
        d = img[img.site == site].copy()
        d["y"] = (d.folder_class == "Anemia").astype(int)
        groups = {p: g.index.to_numpy() for p, g in d.groupby("participant")}
        keys = np.array(list(groups))
        for col in ("width", "height", "aspect", "tissue_short_side", "fill_frac", "bytes"):
            est = roc_auc_score(d.y, d[col])
            bs = []
            for _ in range(1000):
                idx = np.concatenate([groups[k] for k in rng.choice(keys, len(keys))])
                s = d.loc[idx]
                bs.append(roc_auc_score(s.y, s[col]))
            rows.append({"site": site, "property": col, "auroc": est, "ci_low": np.quantile(bs, 0.025),
                         "ci_high": np.quantile(bs, 0.975), "n_images": len(d), "n_participants": len(keys)})
    pd.DataFrame(rows).to_csv(config.TABLES / "phase8_5_posthoc_shape_auroc_ci.csv", index=False)

    # 4. eye tissue thickness (descriptive)
    e = img[img.site == "eye"]
    thick = (1 - e.fill_frac) * e.width * e.height / e.tissue_w
    th = {"n": len(e), "p10": thick.quantile(0.1), "median": thick.median(), "p90": thick.quantile(0.9),
          "share_lt_128": float((thick < 128).mean()), "classification_if_used": sa.gate_class(thick.median())}
    pd.DataFrame([th]).to_csv(config.TABLES / "phase8_5_posthoc_eye_thickness.csv", index=False)
    print(ctrl.to_string(), json.dumps(th, default=float), pd.DataFrame(rows).round(3).to_string(), sep="\n")


if __name__ == "__main__":
    main()
