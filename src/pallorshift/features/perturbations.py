"""Controlled image perturbations for the Claim 1 perturbation experiment.

Every perturbation is a pure function f(img, magnitude, mask=None, seed=RANDOM_SEED) -> (img, mask, params):
- img: HxWx3 uint8 sRGB (8-bit, no ICC; as everywhere in this project). It is never modified in place.
- magnitude 0 is the identity and returns a pixel-identical copy (short-circuit, so no colour round trip runs).
- deterministic given (magnitude, seed); `params` records everything that was applied.
- colour perturbations leave the mask unchanged (returned as is); geometric controls transform the mask with
  exactly the same geometry (nearest neighbour), so features stay restricted to the same tissue.
Colour operations act in LINEAR sRGB (IEC 61966-2-1 transfer function) and re-encode to 8 bits with rounding and
clipping to [0, 255]; clipped pixels are then excluded by the chromatic extractor, as saturation would be in a camera.

Physical / device interpretation (and limits) of each:
1 white_balance(m = kelvin shift):    the camera assumes D65-like light (6504 K) while the scene is lit by a
  Planckian source at 6504 + m K, uncorrected. Von Kries gains in linear sRGB = white(6504 + m) / white(6504), with
  the Planckian chromaticity from the Kim et al. (2002) cubic approximation, normalised to G = 1. m < 0 = warmer
  (amber cast), m > 0 = cooler (blue cast). Limit: diagonal in camera RGB; real cameras white-balance in their own
  raw space.
2 illuminant_change(m = fraction t):  the scene light moves from D65 toward CIE F11 (narrow-band tri-phosphor
  fluorescent, xy 0.3805/0.3769, the off-Planckian green-tinted case) by fraction t of the xy distance (t > 1
  extrapolates). Implemented as a Bradford chromatic adaptation D65 -> W(t) in XYZ, i.e. NOT diagonal in RGB, and on a
  different axis from (1). Limit: a 3-channel adaptation cannot represent the spectral spikes of a real fluorescent
  tube (metamerism is not simulated).
3 exposure(m = EV):                   linear radiance x 2^m (shutter/ISO/auto-exposure error).
4 gamma(m = log2 of the exponent):    encoded value v -> v^(2^m): a different tone-response curve (device rendering).
5 melanin(m = optical density added at the red channel): transmittance 10^(-m * eps_c) per channel with
  eps proportional to the eumelanin absorption power law mu_a ~ lambda^-3.46 (Jacques 1998) evaluated at nominal
  channel wavelengths R 610, G 545, B 465 nm: eps = (1, 1.477, 2.561). This is an APPROXIMATION: a broadband filter
  weighted toward short wavelengths, applied to the whole image. It is NOT a simulation of skin optics (no layered
  scattering, no haemoglobin-melanin interaction, no spectral sensor model), and the palpebral conjunctiva is
  mucosa, not epidermis: pigmentation reaches it only partly. It stands in for "darker, yellower surrounding tissue
  and lower reflectance", nothing more.
6 jpeg(m = 100 - quality):            re-encode as JPEG at quality 100 - m, 4:2:0 subsampling (the Girija setting).
  m = 0 means NOT re-encoded (quality 100 is still lossy, so it is not the identity).
7 rotation(m = degrees):              control. Rotation about the centre by m degrees; sign drawn from the seed;
  bilinear for the image, nearest for the mask, outside filled black / False. Colour unchanged except interpolation.
8 translation(m = pixels):            control. Integer shift of length m in a direction drawn from the seed; vacated
  area black / False. Colour exactly unchanged.
9 gaussian_blur(m = sigma px):        Claim 3 resolution family (registration v2 §5.2): skimage Gaussian per channel.
10 downsample(m = factor k):          Claim 3: BOX down by k (sensor-binning-like), BICUBIC back up; floor_allowed()
  enforces the 64 px tissue floor.
"""
from __future__ import annotations

import io

import numpy as np
from PIL import Image

from pallorshift.config import RANDOM_SEED

COLOUR = ("white_balance", "illuminant_change", "exposure", "gamma", "melanin")
ENCODING = ("jpeg",)
CONTROLS = ("rotation", "translation")
MELANIN_EPS = np.array([(610 / 610) ** -3.46, (545 / 610) ** -3.46, (465 / 610) ** -3.46])
REF_K = 6504.0
XY_D65 = np.array([0.31271, 0.32902])
XY_F11 = np.array([0.38052, 0.37713])
M_RGB2XYZ = np.array([[0.4124564, 0.3575761, 0.1804375],
                      [0.2126729, 0.7151522, 0.0721750],
                      [0.0193339, 0.1191920, 0.9503041]])
M_BRADFORD = np.array([[0.8951, 0.2664, -0.1614], [-0.7502, 1.7135, 0.0367], [0.0389, -0.0685, 1.0296]])


# ------------------------------------------------------------------------------------------------ helpers
def srgb_to_linear(u8: np.ndarray) -> np.ndarray:
    c = u8.astype(np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(lin: np.ndarray) -> np.ndarray:
    lin = np.clip(lin, 0.0, 1.0)
    c = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    return np.clip(np.rint(c * 255.0), 0, 255).astype(np.uint8)


def _check(img):
    img = np.asarray(img)
    if img.ndim != 3 or img.shape[2] != 3 or img.dtype != np.uint8:
        raise ValueError(f"img must be HxWx3 uint8, got {img.shape} {img.dtype}")
    return img


def planck_xy(T: float) -> np.ndarray:
    """Planckian locus chromaticity, Kim et al. (2002) cubic approximation, valid 1667-25000 K."""
    if not 1667 <= T <= 25000:
        raise ValueError(f"colour temperature {T} K outside 1667-25000 K")
    if T <= 4000:
        x = -0.2661239e9 / T ** 3 - 0.2343589e6 / T ** 2 + 0.8776956e3 / T + 0.179910
    else:
        x = -3.0258469e9 / T ** 3 + 2.1070379e6 / T ** 2 + 0.2226347e3 / T + 0.240390
    if T <= 2222:
        y = -1.1063814 * x ** 3 - 1.34811020 * x ** 2 + 2.18555832 * x - 0.20219683
    elif T <= 4000:
        y = -0.9549476 * x ** 3 - 1.37418593 * x ** 2 + 2.09137015 * x - 0.16748867
    else:
        y = 3.0817580 * x ** 3 - 5.87338670 * x ** 2 + 3.75112997 * x - 0.37001483
    return np.array([x, y])


def _xy_to_lin_rgb_white(xy) -> np.ndarray:
    x, y = xy
    XYZ = np.array([x / y, 1.0, (1 - x - y) / y])
    rgb = np.linalg.solve(M_RGB2XYZ, XYZ)
    return rgb / rgb[1]


def wb_gains(kelvin_shift: float) -> np.ndarray:
    """Per-channel linear gains (G = 1) for a Planckian source at REF_K + shift, camera balanced for REF_K."""
    return _xy_to_lin_rgb_white(planck_xy(REF_K + kelvin_shift)) / _xy_to_lin_rgb_white(planck_xy(REF_K))


def bradford_matrix(xy_src, xy_dst) -> np.ndarray:
    """Linear-sRGB -> linear-sRGB matrix adapting white xy_src to xy_dst (Bradford)."""
    def XYZ(xy):
        return np.array([xy[0] / xy[1], 1.0, (1 - xy[0] - xy[1]) / xy[1]])
    s, d = M_BRADFORD @ XYZ(xy_src), M_BRADFORD @ XYZ(xy_dst)
    A = np.linalg.inv(M_BRADFORD) @ np.diag(d / s) @ M_BRADFORD
    return np.linalg.inv(M_RGB2XYZ) @ A @ M_RGB2XYZ


def _identity(img, mask, name, m):
    return img.copy(), (None if mask is None else np.asarray(mask).copy()), {"perturbation": name, "magnitude": m,
                                                                            "identity": True}


# ------------------------------------------------------------------------------------------------ colour
def white_balance(img, magnitude: float, mask=None, seed: int = RANDOM_SEED):
    img = _check(img)
    if magnitude == 0:
        return _identity(img, mask, "white_balance", 0.0)
    g = wb_gains(magnitude)
    out = linear_to_srgb(srgb_to_linear(img) * g)
    return out, mask, {"perturbation": "white_balance", "magnitude": magnitude, "kelvin": REF_K + magnitude,
                       "gains_rgb": g.round(6).tolist()}


def illuminant_change(img, magnitude: float, mask=None, seed: int = RANDOM_SEED):
    img = _check(img)
    if magnitude == 0:
        return _identity(img, mask, "illuminant_change", 0.0)
    xy = XY_D65 + magnitude * (XY_F11 - XY_D65)
    M = bradford_matrix(XY_D65, xy)
    out = linear_to_srgb(srgb_to_linear(img) @ M.T)
    return out, mask, {"perturbation": "illuminant_change", "magnitude": magnitude, "target_xy": xy.round(5).tolist(),
                       "matrix": M.round(6).tolist()}


def exposure(img, magnitude: float, mask=None, seed: int = RANDOM_SEED):
    img = _check(img)
    if magnitude == 0:
        return _identity(img, mask, "exposure", 0.0)
    out = linear_to_srgb(srgb_to_linear(img) * 2.0 ** magnitude)
    return out, mask, {"perturbation": "exposure", "magnitude": magnitude, "linear_gain": 2.0 ** magnitude}


def gamma(img, magnitude: float, mask=None, seed: int = RANDOM_SEED):
    img = _check(img)
    if magnitude == 0:
        return _identity(img, mask, "gamma", 0.0)
    e = 2.0 ** magnitude
    out = np.clip(np.rint((img.astype(np.float64) / 255.0) ** e * 255.0), 0, 255).astype(np.uint8)
    return out, mask, {"perturbation": "gamma", "magnitude": magnitude, "exponent": e}


def melanin(img, magnitude: float, mask=None, seed: int = RANDOM_SEED):
    if magnitude < 0:
        raise ValueError("melanin magnitude is an added optical density and must be >= 0")
    img = _check(img)
    if magnitude == 0:
        return _identity(img, mask, "melanin", 0.0)
    t = 10.0 ** (-magnitude * MELANIN_EPS)
    out = linear_to_srgb(srgb_to_linear(img) * t)
    return out, mask, {"perturbation": "melanin", "magnitude": magnitude, "transmittance_rgb": t.round(6).tolist()}


# ------------------------------------------------------------------------------------------------ encoding
def jpeg(img, magnitude: float, mask=None, seed: int = RANDOM_SEED):
    img = _check(img)
    if magnitude == 0:
        return _identity(img, mask, "jpeg", 0.0)
    q = int(round(100 - magnitude))
    if not 1 <= q <= 100:
        raise ValueError("jpeg magnitude must give a quality in 1-100")
    b = io.BytesIO()
    Image.fromarray(img).save(b, "JPEG", quality=q, subsampling=2)
    out = np.asarray(Image.open(io.BytesIO(b.getvalue())).convert("RGB")).copy()
    return out, mask, {"perturbation": "jpeg", "magnitude": magnitude, "quality": q, "subsampling": "4:2:0"}


# ------------------------------------------------------------------------------------------------ geometric controls
def rotation(img, magnitude: float, mask=None, seed: int = RANDOM_SEED):
    img = _check(img)
    if magnitude == 0:
        return _identity(img, mask, "rotation", 0.0)
    sign = 1 if np.random.default_rng(seed).random() < 0.5 else -1
    ang = sign * float(magnitude)
    out = np.asarray(Image.fromarray(img).rotate(ang, resample=Image.BILINEAR, expand=False))
    m = None if mask is None else np.asarray(
        Image.fromarray(np.asarray(mask, bool)).rotate(ang, resample=Image.NEAREST, expand=False)).astype(bool)
    return out, m, {"perturbation": "rotation", "magnitude": magnitude, "degrees": ang}


def _shift(a, dy, dx, fill):
    out = np.full_like(a, fill)
    H, W = a.shape[:2]
    ys, yd = (slice(0, H - dy), slice(dy, H)) if dy >= 0 else (slice(-dy, H), slice(0, H + dy))
    xs, xd = (slice(0, W - dx), slice(dx, W)) if dx >= 0 else (slice(-dx, W), slice(0, W + dx))
    out[yd, xd] = a[ys, xs]
    return out


def translation(img, magnitude: float, mask=None, seed: int = RANDOM_SEED):
    img = _check(img)
    if magnitude == 0:
        return _identity(img, mask, "translation", 0.0)
    th = np.random.default_rng(seed).uniform(0, 2 * np.pi)
    dy, dx = int(round(magnitude * np.sin(th))), int(round(magnitude * np.cos(th)))
    out = _shift(img, dy, dx, 0)
    m = None if mask is None else _shift(np.asarray(mask, bool), dy, dx, False)
    return out, m, {"perturbation": "translation", "magnitude": magnitude, "dy": dy, "dx": dx}


# ------------------------------------------------------------------------------------------------ resolution (Claim 3)
# Claim 3 registration v2 §5.2 (tag claim3-v2-registration; §14 K16). Deterministic; the seed is unused.
def gaussian_blur(img, magnitude: float, mask=None, seed: int = RANDOM_SEED):
    """m = sigma in px: skimage gaussian per channel (mode "nearest", truncate 4), rounded and clipped to uint8."""
    from skimage.filters import gaussian as _gaussian

    img = _check(img)
    if magnitude == 0:
        return _identity(img, mask, "gaussian_blur", 0.0)
    out = _gaussian(img.astype(np.float64), sigma=float(magnitude), channel_axis=-1, preserve_range=True)
    out = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    return out, mask, {"perturbation": "gaussian_blur", "magnitude": magnitude, "sigma": float(magnitude)}


def downsample(img, magnitude: float, mask=None, seed: int = RANDOM_SEED):
    """m = integer factor k: PIL BOX down to (ceil(W/k), ceil(H/k)), then BICUBIC back up to (W, H)."""
    img = _check(img)
    if magnitude == 0 or magnitude == 1:
        return _identity(img, mask, "downsample", float(magnitude))
    k = int(magnitude)
    if k != magnitude or k < 1:
        raise ValueError("downsample magnitude must be an integer factor >= 1")
    h, w = img.shape[:2]
    small = Image.fromarray(img).resize((-(-w // k), -(-h // k)), Image.BOX)
    out = np.asarray(small.resize((w, h), Image.BICUBIC)).copy()
    return out, mask, {"perturbation": "downsample", "magnitude": magnitude, "factor": k,
                       "small_size": list(small.size)}


def claim3_levels(member: str, strong: float) -> list[float]:
    """Mild, moderate, strong (registration §5.1): 1/3 and 2/3 of the strong log-gain. Exposure (EV) and gamma (log2
    exponent) are log-gains already; for white balance, the kelvin shift whose ln(g_R / g_B) is 1/3 and 2/3 of the
    strong one's (bisection between 0 and the strong shift; ln(g_R/g_B) is monotone in the temperature)."""
    if member in ("exposure", "gamma"):
        return [strong / 3, 2 * strong / 3, strong]
    if member != "white_balance":
        raise ValueError(member)
    lg = lambda m: float(np.log(wb_gains(m)[0] / wb_gains(m)[2]))
    out = []
    for f in (1 / 3, 2 / 3):
        lo, hi, target = 0.0, float(strong), f * lg(strong)
        for _ in range(200):
            mid = (lo + hi) / 2
            if (lg(mid) - target) * (lg(lo) - target) <= 0:
                hi = mid
            else:
                lo = mid
        out.append((lo + hi) / 2)
    return out + [float(strong)]


TISSUE_FLOOR_PX = 64


def floor_allowed(name: str, magnitude: float, tissue_short_side: float) -> bool:
    """Registration §5.2 floor (§14 K9): only downsampling changes the pixel scale; it is blocked for an image whose
    tissue short side / k < 64 px. Callers count and report blocked images; nothing is skipped silently."""
    if name != "downsample" or magnitude in (0, 1):
        return True
    return tissue_short_side / magnitude >= TISSUE_FLOOR_PX


PERTURBATIONS = {f.__name__: f for f in (white_balance, illuminant_change, exposure, gamma, melanin, jpeg, rotation,
                                         translation, gaussian_blur, downsample)}
RESOLUTION = ("gaussian_blur", "downsample", "jpeg")
PHOTOMETRIC_CLAIM3 = ("white_balance", "exposure", "gamma")


def apply(name: str, img, magnitude: float, mask=None, seed: int = RANDOM_SEED):
    return PERTURBATIONS[name](img, magnitude, mask=mask, seed=seed)


# ------------------------------------------------------------------------------------------------ calibration statistics
def colour_statistics(pixels_u8: np.ndarray) -> dict:
    """Image-level statistics that the magnitudes are calibrated against, from (k, 3) uint8 tissue pixels (black and
    clipped pixels excluded, as in the chromatic extractor): log(B/R) and log(G/sqrt(RB)) of the channel means, and
    mean CIELAB L*. (ITA was tried for melanin and dropped: conjunctival L* sits near 50, where ITA is unstable.)
    NaN when no pixel survives."""
    from skimage.color import rgb2lab

    px = np.asarray(pixels_u8).reshape(-1, 3)
    px = px[~((px == 0).all(1) | (px == 255).any(1))]
    if not len(px):
        return {"log_b_over_r": np.nan, "log_g_over_rb": np.nan, "L_mean": np.nan}
    m = px.astype(np.float64).mean(0)
    with np.errstate(divide="ignore", invalid="ignore"):
        return {"log_b_over_r": float(np.log(m[2] / m[0])), "log_g_over_rb": float(np.log(m[1] / np.sqrt(m[0] * m[2]))),
                "L_mean": float(rgb2lab(px[None].astype(np.float64) / 255.0)[0][:, 0].mean())}


CAL_STAT = {"white_balance": "log_b_over_r", "illuminant_change": "log_g_over_rb", "exposure": "L_mean",
            "gamma": "L_mean", "melanin": "L_mean"}
