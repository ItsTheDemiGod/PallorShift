"""Phase 10.1 amended §11 validation code, on tiny synthetic arrays only (the full check is run by the script)."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pallorshift.evaluation.synthetic import known_area_phantom, vessel_phantom  # noqa: E402

spec = importlib.util.spec_from_file_location("phase10_1_validation", ROOT / "scripts" / "phase10_1_validation.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

MAPS = [("gamma", -0.3262), ("gamma", 1.0), ("exposure", 0.4413), ("exposure", 1.0), ("white_balance", 1300.5),
        ("white_balance", -3000.0)]


def _disc(n):
    yy, xx = np.mgrid[:n, :n]
    return (yy - (n - 1) / 2) ** 2 + (xx - (n - 1) / 2) ** 2 <= (0.45 * n) ** 2


@pytest.mark.parametrize("name,m", MAPS)
def test_float_maps_strictly_increasing_and_unclipped(name, m):
    v = np.sort(np.random.default_rng(0).uniform(0.05, 1.0, 5000))
    x = np.repeat(v[:, None], 3, axis=1)
    y = M.float_map(name, x, m)
    assert (np.diff(y, axis=0) > 0).all()
    if (name, m) == ("exposure", 1.0):
        assert y.max() > 1.0  # no clipping


def test_white_balance_leaves_green_order():
    x = np.random.default_rng(1).uniform(0.2, 0.8, (30, 30, 3))
    y = M.float_map("white_balance", x, 1300.5)
    assert np.allclose(y[..., 1], x[..., 1], atol=1e-12)


@pytest.mark.parametrize("name,m", MAPS)
def test_tier1_identical_on_float_image(name, m):
    rng = np.random.default_rng(2)
    x = np.clip(0.55 + rng.normal(0, 0.03, (48, 48, 3)), 0, 1)
    R = _disc(48)
    a, b = M.tier1(x[..., 1], R), M.tier1(M.float_map(name, x, m)[..., 1], R)
    assert max(M._absdiff(a[k], b[k]) for k in M.T1) <= M.TOL_A1


def test_unquantised_phantom_matches_registered():
    xf, R = vessel_phantom(42, size=64, quantise=False)
    x8, R8 = vessel_phantom(42, size=64)
    assert xf.dtype == np.float64 and 0 <= xf.min() and xf.max() <= 1 and (R == R8).all()
    assert np.array_equal(np.rint(xf * 255).astype(np.uint8), x8)


def test_bottleneck_within_sup_norm():
    rng = np.random.default_rng(3)
    f = np.rint(rng.normal(150, 4, (40, 40)))
    g = np.rint(255 * (f / 255) ** 0.8)
    R = _disc(40)
    assert all(r["bottleneck"] <= 1e-300 for r in M.bottleneck_rows(f, f, R))  # default e: ~1e-308
    for r in M.bottleneck_rows(f, g, R):
        assert r["bottleneck"] <= r["sup_norm"] + M.TOL_A2


def test_quantisation_row_rounding_change_at_most_half_level():
    from pallorshift.features import perturbations as P

    x8, R = vessel_phantom(43, size=48)
    g8 = P.apply("gamma", x8, -0.3262)[0]
    q = M.quantisation_row(x8, g8, R, "gamma", -0.3262)
    assert q["delta"] <= 0.5 + 1e-9
    assert q["h0_pairs_le_delta"] <= q["h0_pairs_le_2delta"] <= q["h0_pairs"]


def test_known_area_phantom_exact_and_deterministic():
    img, R, true = known_area_phantom(42, 0.15, size=128)
    img2, _, true2 = known_area_phantom(42, 0.15, size=128)
    assert img.dtype == np.uint8 and np.array_equal(img, img2) and true == true2
    assert 0.15 <= true < 0.25


def test_grid_contains_fallback_levels_and_range():
    g = M.grid(M.V.photometric_levels(M.V.FALLBACK), "fallback", with_grid=True)
    exps = sorted(2 ** m for n, _, m in g if n == "gamma")
    assert exps[0] == pytest.approx(0.5) and exps[-1] == pytest.approx(2.0)
    assert ("gamma", "fallback_strong", -0.3262) in g and ("exposure", "fallback_strong", 0.4413) in g
    assert ("white_balance", "fallback_strong", 1300.5) in g
