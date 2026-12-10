"""Phase 10, DECLARED POST HOC DIAGNOSTIC after the §11 validation failure (synthetic only; not a registered check).
Does phantom noise drive the (a) gamma failure and the (c) Frangi-density failure? Noise SD 4 (registered) vs 1 vs 0."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pallorshift.evaluation.device_agreement import icc_two_condition_weighted  # noqa: E402
from pallorshift.evaluation.synthetic import vessel_phantom  # noqa: E402
from pallorshift.features import perturbations as P  # noqa: E402
from pallorshift.features import structural as S  # noqa: E402

T1 = [n for n in S.FEATURES if S.TIERS[n] == 1]


def one(seed, sd):
    img, R = vessel_phantom(seed, noise_sd=sd)
    out = {"clean": S.extract(img, R)}
    for name, m in (("gamma", -0.3262), ("gaussian_blur", 3.5), ("downsample", 8)):
        out[name] = S.extract(P.apply(name, img, m)[0], R)
    return out


rows = []
for sd in (4.0, 1.0, 0.0):
    res = Parallel(n_jobs=-1)(delayed(one)(s, sd) for s in range(42, 92))
    cl = np.array([[r["clean"][n] for n in T1] for r in res])
    ga = np.array([[r["gamma"][n] for n in T1] for r in res])
    ia, _ = icc_two_condition_weighted(cl, ga)
    row = {"noise_sd": sd, "a_gamma_strong_share_icc_ge_099": float((ia >= 0.99).mean()),
           "a_gamma_strong_min_icc": float(np.nanmin(ia))}
    for name in ("gaussian_blur", "downsample"):
        for f in ("st1_h1_npairs", "st3_frangi_density"):
            row[f"c_{name}_{f}_share_below"] = float(np.mean([r[name][f] < r["clean"][f] for r in res]))
    rows.append(row)
df = pd.DataFrame(rows)
df.to_csv(ROOT / "results" / "tables" / "phase10_posthoc_noise_diagnostic.csv", index=False)
print(df.T.to_string())
