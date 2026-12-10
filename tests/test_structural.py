"""Claim 3 structural extractor and resolution perturbations (registration v2 §4, §5.2). Synthetic inputs only."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pallorshift.evaluation.synthetic import vessel_phantom  # noqa: E402
from pallorshift.features import perturbations as P  # noqa: E402
from pallorshift.features import structural as S  # noqa: E402

REGISTERED_NAMES = (
    [f"st1_h{d}_{s}" for d in (0, 1) for s in ("npairs", "density", "birthq_med", "deathq_med", "rlife_med",
                                                "rlife_iqr", "rlife_max", "betti_q10", "betti_q25", "betti_q50",
                                                "betti_q75", "betti_q90")]
    + [f"st2_h{d}_{s}" for d in (0, 1) for s in ("life_mean", "life_med", "life_max", "totpers", "entropy",
                                                  "life_mean_iqr", "life_max_iqr", "totpers_area_iqr")]
    + [f"st2_lbp_g_r{r}_{s}" for r in (1, 3) for s in ("entropy", "energy")]
    + [f"st3_glcm_{c}_d{d}_{p}" for c in ("g", "y") for d in (1, 4)
       for p in ("contrast", "homogeneity", "energy", "correlation")]
    + [f"st3_lbp_y_r{r}_{s}" for r in (1, 3) for s in ("entropy", "energy")]
    + [f"st3_fo_y_{s}" for s in ("mean", "sd", "skew", "kurt", "p05", "p95")]
    + ["st3_frangi_density", "st3_frangi_width", "st3_frangi_branch"])


@pytest.fixture(scope="module")
def small():
    return vessel_phantom(1, size=160)


def test_feature_list_integrity():
    assert set(S.FEATURES) == set(REGISTERED_NAMES) and len(S.FEATURES) == 73
    assert [sum(S.TIERS[n] == k for n in S.FEATURES) for k in (1, 2, 3)] == [24, 20, 29]
    assert len(S.LUMINANCE) == 18 and len(S.eligible("white_balance")) == 18
    assert len(S.eligible("gamma")) == 49 and len(S.eligible("downsample")) == 73


def test_deterministic_finite_and_ordered(small):
    img, R = small
    a, b = S.extract(img, R), S.extract(img, R)
    assert list(a) == list(S.FEATURES) and a == b
    assert np.isfinite(list(a.values())).all()


def test_rejects_bad_region(small):
    img, R = small
    with pytest.raises(ValueError):
        S.extract(img, np.zeros_like(R))
    with pytest.raises(ValueError):
        S.extract(img, R.astype(np.uint8))


def test_tier1_exactly_invariant_under_injective_monotone_map(small):
    img, R = small
    img = img.copy()
    img[..., 1] //= 2  # occupied range 0-127, so v -> 2v + 1 is strictly increasing AND injective (no rounding)
    mapped = img.copy()
    mapped[..., 1] = 2 * img[..., 1] + 1  # strictly increasing and injective on the occupied range
    a, b = S.extract(img, R), S.extract(mapped, R)
    assert all(a[n] == b[n] for n in S.FEATURES if S.TIERS[n] == 1)


@pytest.mark.parametrize("name,mag", [("gaussian_blur", 1.5), ("downsample", 4), ("jpeg", 50)])
def test_resolution_members_basic(small, name, mag):
    img, R = small
    out, m, prm = P.apply(name, img, mag, mask=R)
    assert out.shape == img.shape and out.dtype == np.uint8 and m is R
    assert P.apply(name, img, mag)[0].tobytes() == out.tobytes()


def test_jpeg_quality_respected(small):
    img, _ = small
    errs = [np.abs(P.jpeg(img, 100 - q)[0].astype(int) - img).mean() for q in (90, 75, 50)]
    assert P.jpeg(img, 50)[2]["quality"] == 50 and errs[0] < errs[1] < errs[2]


def test_downsample_size_path():
    img = np.random.default_rng(0).integers(0, 256, (37, 50, 3), dtype=np.uint8)
    out, _, prm = P.downsample(img, 8)
    assert prm["small_size"] == [7, 5] and out.shape == img.shape
    with pytest.raises(ValueError):
        P.downsample(img, 2.5)


def test_monotone_photometric_maps_are_monotone():
    v = np.arange(256, dtype=np.uint8).reshape(16, 16, 1).repeat(3, axis=2)
    for name, m in (("exposure", 0.4), ("gamma", 0.7), ("gamma", -0.3)):
        g = P.apply(name, v, m)[0][..., 1].ravel()
        assert (np.diff(g.astype(int)) >= 0).all()
    assert np.array_equal(P.white_balance(v, -2000)[0][..., 1], v[..., 1])  # G gain 1: green unchanged


def test_floor_function():
    assert P.floor_allowed("downsample", 8, 512) and not P.floor_allowed("downsample", 8, 511)
    assert P.floor_allowed("gaussian_blur", 3.5, 10) and P.floor_allowed("jpeg", 50, 10)


def test_claim3_levels():
    assert P.claim3_levels("gamma", 0.9) == pytest.approx([0.3, 0.6, 0.9])
    lv = P.claim3_levels("white_balance", -3000)
    lg = lambda m: np.log(P.wb_gains(m)[0] / P.wb_gains(m)[2])
    assert lg(lv[0]) == pytest.approx(lg(-3000) / 3, rel=1e-6) and lg(lv[1]) == pytest.approx(2 * lg(-3000) / 3,
                                                                                               rel=1e-6)
