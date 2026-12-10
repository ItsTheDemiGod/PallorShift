"""Synthetic data with KNOWN calibration ground truth, for verifying the calibration and shift framework (Phase 4).

Generative model (shared by every generator):
    L ~ Normal(mu, sigma)                 the model's evidence (a latent logit)
    z = L + Logistic(0, 1)                latent severity; the true label is y = 1[z > 0]
so P(y = 1 | L) = sigmoid(L) exactly, and a model that predicts sigmoid(L) is perfectly calibrated. (mu, sigma) are
solved numerically so that the population prevalence and the population AUROC equal the requested values.

Every generator is deterministic given `seed` and returns the injected ground-truth parameters with the data.

Sign conventions (used by the tests):
- inject_intercept_shift(p, delta): logit(p') = logit(p) + delta. delta > 0 means OVER-prediction. The calibration
  intercept (calibration-in-the-large) of p' against outcomes drawn from p is therefore exactly -delta.
- inject_slope_distortion(p, slope): logit(p') = logit(p) / slope, so the calibration slope of p' is exactly `slope`.
  slope < 1 means overconfident (too extreme); slope > 1 means underconfident.
"""
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
from scipy import optimize, special, stats

from pallorshift.config import RANDOM_SEED

_GRID = np.linspace(-12.0, 12.0, 6001)  # standard-normal grid for the (mu, sigma) solver


@dataclass
class SyntheticSet:
    p_true: np.ndarray  # true P(y=1 | evidence) for the label actually observed
    y: np.ndarray  # observed binary outcome, drawn from p_true
    p_pred: np.ndarray  # model's predicted probability
    params: dict = field(default_factory=dict)  # injected ground truth
    extras: dict = field(default_factory=dict)  # latent quantities (logit L, latent label, ...)

    @property
    def n(self) -> int:
        return len(self.y)


def _population(mu: float, sigma: float):
    """Population prevalence and AUROC of the score L when y ~ Bernoulli(sigmoid(L)), L ~ N(mu, sigma)."""
    l = mu + sigma * _GRID
    w = stats.norm.pdf(_GRID)
    s = special.expit(l)
    f1, f0 = w * s, w * (1 - s)
    prev = np.trapezoid(f1, _GRID)
    with np.errstate(invalid="ignore", divide="ignore"):  # extreme mu during root-finding: AUC unused there
        f1, f0 = f1 / f1.sum(), f0 / f0.sum()
    auc = np.sum(f1 * (np.cumsum(f0) - 0.5 * f0))  # P(L1 > L0) on the grid, ties counted half
    return prev, auc


def _mu_for(prevalence: float, sigma: float) -> float:
    return optimize.brentq(lambda m: _population(m, sigma)[0] - prevalence, -40, 40, xtol=1e-12)


@lru_cache(maxsize=256)
def solve_latent(prevalence: float, discrimination: float) -> tuple[float, float]:
    """(mu, sigma) such that the population prevalence and AUROC equal the targets."""
    if not 0 < prevalence < 1:
        raise ValueError(f"prevalence must be in (0, 1), got {prevalence}")
    hi = 15.0
    auc_max = _population(_mu_for(prevalence, hi), hi)[1]
    if not 0.5 < discrimination < auc_max:
        raise ValueError(f"discrimination must be in (0.5, {auc_max:.4f}) at prevalence {prevalence}")
    sigma = optimize.brentq(lambda s: _population(_mu_for(prevalence, s), s)[1] - discrimination, 1e-3, hi, xtol=1e-10)
    return _mu_for(prevalence, sigma), sigma


def make_calibrated(n: int, prevalence: float, discrimination: float, seed: int = RANDOM_SEED) -> SyntheticSet:
    """Perfectly calibrated predictions: p_pred == p_true, and y ~ Bernoulli(p_true).

    `prevalence` and `discrimination` are POPULATION values. The realised base rate and AUROC vary by sampling noise
    (base rate SE = sqrt(prev(1-prev)/n)); both realised values are recorded in params.
    """
    mu, sigma = solve_latent(float(prevalence), float(discrimination))
    rng = np.random.default_rng(seed)
    L = rng.normal(mu, sigma, n)
    p = special.expit(L)
    if np.any((p <= 0) | (p >= 1)):
        raise ValueError("latent logits saturate to exactly 0/1; lower discrimination or raise prevalence")
    y = (rng.random(n) < p).astype(np.int8)
    params = {"generator": "make_calibrated", "n": n, "prevalence": prevalence, "discrimination": discrimination,
              "mu": mu, "sigma": sigma, "seed": seed, "realised_prevalence": float(y.mean())}
    return SyntheticSet(p_true=p, y=y, p_pred=p.copy(), params=params, extras={"logit": L})


def inject_intercept_shift(p, delta: float):
    """logit(p') = logit(p) + delta. Returns (p', params). Calibration intercept of p' is -delta."""
    p = np.asarray(p, dtype=float)
    return special.expit(special.logit(p) + delta), {"distortion": "intercept_shift", "delta": float(delta),
                                                     "expected_calibration_intercept": -float(delta)}


def inject_slope_distortion(p, slope: float):
    """logit(p') = logit(p) / slope. Returns (p', params). Calibration slope of p' is `slope` (<1 overconfident)."""
    if slope <= 0:
        raise ValueError("slope must be > 0 (a non-positive slope reverses or destroys the ordering)")
    p = np.asarray(p, dtype=float)
    return special.expit(special.logit(p) / slope), {"distortion": "slope", "slope": float(slope),
                                                     "expected_calibration_slope": float(slope)}


MONOTONE_KINDS = ("beta_cdf", "power", "logit_stretch")


def _check_order_preserved(p: np.ndarray, q: np.ndarray) -> None:
    order = np.argsort(p, kind="stable")
    dp, dq = np.diff(p[order]), np.diff(q[order])
    if np.any((dp > 0) & (dq <= 0)) or np.any((dp == 0) & (dq != 0)):
        raise ValueError("distortion did not strictly preserve order in floating point (ties or saturation created)")
    if np.any((q <= 0) | (q >= 1)):
        raise ValueError("distortion produced probabilities of exactly 0 or 1")


def inject_monotone_distortion(p, kind: str, strength: float):
    """Strictly increasing, non-linear distortion; strength 0 is the identity. Returns (p', params).

    kinds:
      beta_cdf       p' = BetaCDF(p; a, a), a = exp(strength). Symmetric S-curve: overconfident, non-linear in logit.
      power          p' = p ** exp(strength). Systematic under-prediction that is non-linear in logit.
      logit_stretch  logit' = x (1 + strength * tanh(|x| / 2)), x = logit(p). Identity near 0.5, increasingly
                     overconfident in the tails (strictly increasing because it is odd and has a positive derivative).
    Order preservation is VERIFIED numerically; floating-point ties or saturation raise ValueError rather than being
    silently accepted, since the whole point of this distortion is that ranking is exactly unchanged.
    """
    if strength < 0:
        raise ValueError("strength must be >= 0")
    p = np.asarray(p, dtype=float)
    if kind == "beta_cdf":
        a = np.exp(strength)
        q = special.betainc(a, a, p)
    elif kind == "power":
        q = p ** np.exp(strength)
    elif kind == "logit_stretch":
        x = special.logit(p)
        q = special.expit(x * (1 + strength * np.tanh(np.abs(x) / 2)))
    else:
        raise ValueError(f"kind must be one of {MONOTONE_KINDS}")
    _check_order_preserved(p, q)
    return q, {"distortion": "monotone", "kind": kind, "strength": float(strength)}


# ------------------------------------------------------------------------------------------------ shift pairs
@dataclass(frozen=True)
class ShiftSpec:
    """Target domain = source domain plus any combination of the three shift components.

    prevalence_target: label shift. Positives and negatives are resampled so p(L | y) is unchanged (classic prior
                       shift); the true posterior logit then moves by delta = logit(prev_t) - logit(prev_s).
    distortion_kind/strength: a monotone distortion of the MODEL'S scores in the target (what e.g. lighting or a
                       different camera does to colour-based scores). The true probabilities are unaffected.
    label_noise_sd / label_bias: measurement error on the label-defining threshold. The observed label is
                       1[z + m > 0], m ~ N(label_bias, label_noise_sd). label_bias > 0 means the instrument reads MORE
                       positive (as capillary HemoCue reading Hb lower produces more anaemia labels).
    """
    prevalence_source: float = 0.3
    discrimination: float = 0.8
    prevalence_target: float | None = None
    distortion_kind: str | None = None
    distortion_strength: float = 0.0
    label_noise_sd: float = 0.0
    label_bias: float = 0.0


@dataclass
class ShiftPair:
    source: SyntheticSet
    target: SyntheticSet
    params: dict


def _observed_label_prob(L, q_latent, sd, bias, chunk=4096):
    """P(y_obs = 1 | L) when y_lat ~ Bern(q_latent), z | L, y_lat is a truncated Logistic(L), y_obs = 1[z + m > 0]."""
    if sd == 0 and bias == 0:
        return q_latent.copy()
    u = np.linspace(-7, 7, 1401) if sd > 0 else np.zeros(1)
    w = stats.norm.pdf(u) if sd > 0 else np.ones(1)
    w = w / w.sum()
    m = bias + sd * u  # measurement error values
    s_L = special.expit(L)
    out = np.empty_like(L)
    for i in range(0, len(L), chunk):
        Lc, sc = L[i:i + chunk, None], s_L[i:i + chunk, None]
        # y_lat = 1 (z > 0): observed positive iff z > -m, i.e. z > max(0, -m)
        a = (special.expit(Lc - np.maximum(0.0, -m)) @ w) / sc[:, 0]
        # y_lat = 0 (z <= 0): observed positive iff -m < z <= 0, possible only when m > 0
        b = ((special.expit(Lc + np.maximum(m, 0.0)) - sc) @ w) / (1 - sc[:, 0])
        qc = q_latent[i:i + chunk]
        out[i:i + chunk] = qc * a + (1 - qc) * b
    return out


def _resample_by_class(rng, draw, n_pos, n_neg, base_prevalence):
    """Draw (L, z) pairs from `draw` and keep exactly n_pos with z > 0 and n_neg with z <= 0, in random order. Pure
    prior shift: p(L | class) is that of the base population whatever the class counts."""
    need = int(1.5 * max(n_pos / base_prevalence, n_neg / (1 - base_prevalence))) + 1000
    while True:
        L, z = draw(need)
        pos, neg = np.flatnonzero(z > 0), np.flatnonzero(z <= 0)
        if len(pos) >= n_pos and len(neg) >= n_neg:
            break
        need *= 2
    idx = np.concatenate([rng.choice(pos, n_pos, replace=False), rng.choice(neg, n_neg, replace=False)])
    idx = rng.permutation(idx)
    return L[idx], z[idx]


def make_shift_pair(n_source: int, n_target: int, shift_spec: ShiftSpec = ShiftSpec(), seed: int = RANDOM_SEED) -> ShiftPair:
    """Source domain (model perfectly calibrated) and target domain with exactly specified shift components."""
    spec = shift_spec
    rng = np.random.default_rng(seed)
    mu, sigma = solve_latent(spec.prevalence_source, spec.discrimination)

    def draw(n):
        L = rng.normal(mu, sigma, n)
        z = L + rng.logistic(0.0, 1.0, n)
        return L, z

    Ls, zs = draw(n_source)
    source = SyntheticSet(p_true=special.expit(Ls), y=(zs > 0).astype(np.int8), p_pred=special.expit(Ls),
                          extras={"logit": Ls})
    source.params = {"domain": "source", "realised_prevalence": float(source.y.mean())}

    prev_t = spec.prevalence_source if spec.prevalence_target is None else spec.prevalence_target
    delta = float(special.logit(prev_t) - special.logit(spec.prevalence_source))
    if spec.prevalence_target is None:
        Lt, zt = draw(n_target)
    else:  # prior shift: resample by latent class from a large iid source pool, so p(L | y) is exactly preserved
        n_pos = int(rng.binomial(n_target, prev_t))
        Lt, zt = _resample_by_class(rng, draw, n_pos, n_target - n_pos, spec.prevalence_source)

    q_lat = special.expit(Lt + delta)  # true P(latent label | L) in the target
    y_lat = (zt > 0).astype(np.int8)
    if spec.label_noise_sd > 0 or spec.label_bias != 0:
        m = rng.normal(spec.label_bias, spec.label_noise_sd, n_target) if spec.label_noise_sd > 0 else spec.label_bias
        y_obs = ((zt + m) > 0).astype(np.int8)
    else:
        y_obs = y_lat.copy()
    p_true_t = _observed_label_prob(Lt, q_lat, spec.label_noise_sd, spec.label_bias)

    p_model = special.expit(Lt)  # the source-trained model, unchanged
    distortion = {}
    if spec.distortion_kind is not None and spec.distortion_strength > 0:
        p_model, distortion = inject_monotone_distortion(p_model, spec.distortion_kind, spec.distortion_strength)
    target = SyntheticSet(p_true=p_true_t, y=y_obs, p_pred=p_model,
                          extras={"logit": Lt, "y_latent": y_lat, "p_true_latent": q_lat})
    target.params = {"domain": "target", "realised_prevalence_observed": float(y_obs.mean()),
                     "realised_prevalence_latent": float(y_lat.mean())}
    params = {"generator": "make_shift_pair", "seed": seed, "n_source": n_source, "n_target": n_target,
              "mu": mu, "sigma": sigma, "prevalence_source": spec.prevalence_source, "prevalence_target": prev_t,
              "discrimination": spec.discrimination, "prior_log_odds_shift": delta,
              "distortion_kind": spec.distortion_kind, "distortion_strength": spec.distortion_strength,
              "label_noise_sd": spec.label_noise_sd, "label_bias": spec.label_bias, "distortion": distortion}
    return ShiftPair(source=source, target=target, params=params)


# ------------------------------------------------------------------------------------------------ Phase 5 cohorts
@dataclass
class StratumSpec:
    """One stratum of a synthetic cohort (Phase 5).

    prevalence:  GOLD-label prevalence, hit exactly (round(n * prevalence) cases) by class resampling, so this is pure
                 prior shift: p(features | gold class) is the same in every stratum.
    Fragile-block distortion, applied to every fragile feature x, strictly increasing:
        x -> sinh(c x) / c  if c > 0 (expansive), asinh(-c x) / (-c) if c < 0 (compressive); c = curvature
          -> shift + scale * x               (scale > 0)
    shift/scale act linearly on the model's logit (intercept and slope error); curvature is NOT linear on the logit
    scale and is the stand-in for miscalibration that no linear recalibration removes.
    The robust block is never distorted (unless distort_robust=True, which applies the SAME transform to it: used only
    to build an 'equally fragile' null for testing block comparisons; robust_scale multiplies it by its own factor, for
    the 'equal magnitude, opposite direction' null). Defaults are the identity.
    label_bias / label_sd: stratum-level measurement error on the latent severity, ADDED to the instrument's own error.
    instrument_mix: {instrument name: probability}; each row's instrument is drawn from it.
    """
    n: int
    prevalence: float = 0.3
    shift: float = 0.0
    scale: float = 1.0
    curvature: float = 0.0
    label_bias: float = 0.0
    label_sd: float = 0.0
    instrument_mix: dict = field(default_factory=lambda: {"lab": 1.0})
    name: str | None = None
    distort_robust: bool = False
    robust_scale: float | None = None


def fragile_transform(x, spec: StratumSpec) -> np.ndarray:
    """The stratum's strictly increasing distortion of a fragile feature (see StratumSpec)."""
    if spec.scale <= 0:
        raise ValueError("need scale > 0 for a strictly increasing distortion")
    x = np.asarray(x, dtype=float)
    c = spec.curvature
    if c > 0:
        x = np.sinh(c * x) / c
    elif c < 0:
        x = np.arcsinh(-c * x) / -c
    return spec.shift + spec.scale * x


def make_stratified_cohort(strata: list[StratumSpec], n_fragile: int = 4, n_robust: int = 4,
                           fragile_noise: float = 0.8, robust_noise: float = 0.8, reference_prevalence: float = 0.3,
                           discrimination: float = 0.85, instrument_noise: dict | None = None,
                           seed: int = RANDOM_SEED):
    """Multi-stratum cohort with two feature blocks whose robustness is KNOWN BY CONSTRUCTION.

    Latent model (as in Phase 4): L = mu + sigma * u with u ~ N(0, 1) in the reference population (prevalence
    `reference_prevalence`, population AUROC of sigmoid(L) = `discrimination`); latent severity z = L + Logistic(0, 1).
    z is the haemoglobin analogue with the sign flipped (higher z = lower Hb = more anaemic); the GOLD label is 1[z > 0].
    Features are noisy readouts of the physiology u:
        robust_j  = u + N(0, robust_noise)                       identical relationship in every stratum
        fragile_j = fragile_transform(u + N(0, fragile_noise))   relationship distorted per stratum
    Measurement: measured_z = z + m with m ~ N(bias, sd), (bias, sd) = instrument error + stratum error (variances
    add); y_noisy = 1[measured_z > 0]. bias > 0 reads MORE anaemic (capillary HemoCue reading Hb low).

    instrument_noise: {instrument: (bias, sd)}; default {"lab": (0.0, 0.0)}.
    Returns (df, params). df columns: stratum (str), instrument (str), y_gold, y_noisy (int8), latent_z, measured_z,
    latent_logit (the true L), fragile_0.., robust_0.. . params records every injected value, and
    params["blocks"] = {"fragile": [...], "robust": [...]} with params["robust_block"] = "robust".
    """
    import pandas as pd

    instrument_noise = {"lab": (0.0, 0.0)} if instrument_noise is None else instrument_noise
    rng = np.random.default_rng(seed)
    mu, sigma = solve_latent(reference_prevalence, discrimination)

    def draw(n):
        L = rng.normal(mu, sigma, n)
        return L, L + rng.logistic(0.0, 1.0, n)

    frames, recorded = [], []
    for i, spec in enumerate(strata):
        name = spec.name or f"S{i}"
        if spec.n < 1 or not 0 < spec.prevalence < 1:
            raise ValueError(f"stratum {name}: need n >= 1 and 0 < prevalence < 1")
        n_pos = int(round(spec.n * spec.prevalence))
        L, z = _resample_by_class(rng, draw, n_pos, spec.n - n_pos, reference_prevalence)
        u = (L - mu) / sigma
        robust = u[:, None] + rng.normal(0.0, robust_noise, (spec.n, n_robust))
        if spec.distort_robust:
            robust = fragile_transform(robust, spec)
        if spec.robust_scale is not None:  # independent robust-block scale: the 'equal magnitude, opposite sign' null
            robust = spec.robust_scale * robust
        fragile = fragile_transform(u[:, None] + rng.normal(0.0, fragile_noise, (spec.n, n_fragile)), spec)
        names, probs = list(spec.instrument_mix), np.array(list(spec.instrument_mix.values()), dtype=float)
        if set(names) - set(instrument_noise):
            raise ValueError(f"stratum {name}: instrument without noise parameters: {set(names) - set(instrument_noise)}")
        inst = np.asarray(names, dtype=object)[rng.choice(len(names), spec.n, p=probs / probs.sum())]
        bias = np.array([instrument_noise[k][0] for k in inst]) + spec.label_bias
        sd = np.sqrt(np.array([instrument_noise[k][1] for k in inst]) ** 2 + spec.label_sd ** 2)
        measured = z + bias + sd * rng.standard_normal(spec.n)
        frame = {"stratum": name, "instrument": inst, "y_gold": (z > 0).astype(np.int8),
                 "y_noisy": (measured > 0).astype(np.int8), "latent_z": z, "measured_z": measured, "latent_logit": L}
        frame.update({f"fragile_{j}": fragile[:, j] for j in range(n_fragile)})
        frame.update({f"robust_{j}": robust[:, j] for j in range(n_robust)})
        frames.append(pd.DataFrame(frame))
        recorded.append({**{k: v for k, v in spec.__dict__.items() if k != "name"}, "name": name,
                         "n_cases_gold": n_pos, "realised_prevalence_noisy": float((measured > 0).mean())})
    df = pd.concat(frames, ignore_index=True)
    df["stratum"] = df["stratum"].astype("str")
    df["instrument"] = df["instrument"].astype("str")
    params = {"generator": "make_stratified_cohort", "seed": seed, "mu": mu, "sigma": sigma,
              "reference_prevalence": reference_prevalence, "discrimination": discrimination,
              "fragile_noise": fragile_noise, "robust_noise": robust_noise, "instrument_noise": instrument_noise,
              "blocks": {"fragile": [f"fragile_{j}" for j in range(n_fragile)],
                         "robust": [f"robust_{j}" for j in range(n_robust)]},
              "robust_block": "robust", "fragile_block": "fragile", "strata": recorded}
    return df, params


def make_confounded_cohort(n_per_stratum: int = 1000, n_strata: int = 4, strength: float = 1.0,
                           seed: int = RANDOM_SEED, **kwargs):
    """Cohort in which the label INSTRUMENT is correlated with the stratum (the SEWA risk R3), for testing confounding
    detection. Instruments: "venous_lab" (no error) and "capillary" (bias +0.4, sd 0.8 on the latent scale).
    The capillary share runs linearly from 0.5 - 0.45*strength in the first stratum to 0.5 + 0.45*strength in the
    last, so strength=0 is the known NEGATIVE (same mix everywhere) and strength=1 a strong positive. The strata
    differ in nothing else (no feature distortion, equal prevalence), so any apparent stratum effect on noisy-label
    metrics is pure instrument confounding."""
    shares = 0.5 + 0.45 * strength * np.linspace(-1, 1, n_strata)
    strata = [StratumSpec(n_per_stratum, instrument_mix={"capillary": float(c), "venous_lab": float(1 - c)})
              for c in shares]
    noise = {"venous_lab": (0.0, 0.0), "capillary": (0.4, 0.8)}
    df, params = make_stratified_cohort(strata, instrument_noise=noise, seed=seed, **kwargs)
    params["confounding_strength"] = strength
    params["capillary_share_by_stratum"] = [float(c) for c in shares]
    return df, params


# ================================================================================================ Claim 3 phantoms
def vessel_phantom(seed: int = RANDOM_SEED, size: int = 512, radius: int | None = None,
                   depth_factor: float = 1.0, noise_sd: float = 4.0,
                   quantise: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """Synthetic uint8 RGB vessel phantom of registration v2 §11 (details fixed in its §14 K18): background
    (190, 150, 140) + i.i.d. Gaussian noise SD 4; 20-40 dark cubic-Bezier vessels, depth U(10, 40) in G (0.25 x in R,
    0.5 x in B), width U(1, 3) px with Gaussian cross-section SD width/2, overlaps combine by the maximum; tissue region
    = disc of `radius` (default 230 at size 512, scaled with size). `depth_factor` rescales every depth while geometry
    and noise stay fixed (§11(b)). `quantise=False` (Phase 10.1 amendment, check (a′)) returns the same image as
    float64 in [0, 1] without the final 8-bit rounding (same seeds and noise). Returns (rgb, region)."""
    from scipy.ndimage import distance_transform_edt

    rng = np.random.default_rng(seed)
    radius = radius if radius is not None else int(round(230 * size / 512))
    c = (size - 1) / 2.0
    yy, xx = np.mgrid[:size, :size]
    region = (yy - c) ** 2 + (xx - c) ** 2 <= radius ** 2
    noise = rng.normal(0.0, noise_sd, (size, size, 3))
    depth = np.zeros((size, size))
    t = np.linspace(0, 1, int(8 * size))[:, None]
    for _ in range(int(rng.integers(20, 41))):
        r = radius * np.sqrt(rng.random(4))
        a = 2 * np.pi * rng.random(4)
        P = np.c_[c + r * np.sin(a), c + r * np.cos(a)]
        curve = ((1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3])
        line = np.ones((size, size), bool)
        iy, ix = np.clip(np.rint(curve).astype(int), 0, size - 1).T
        line[iy, ix] = False
        dist = distance_transform_edt(line)
        d, w = rng.uniform(10, 40), rng.uniform(1, 3)
        depth = np.maximum(depth, d * np.exp(-dist ** 2 / (2 * (w / 2) ** 2)))
    depth *= depth_factor
    rgb = np.array([190.0, 150.0, 140.0]) - depth[..., None] * np.array([0.25, 1.0, 0.5]) + noise
    if not quantise:
        return np.clip(rgb, 0, 255) / 255.0, region
    return np.clip(np.rint(rgb), 0, 255).astype(np.uint8), region


def known_area_phantom(seed: int, target: float, size: int = 512, noise_sd: float = 4.0):
    """Known-answer Frangi phantom (Phase 10.1 amendment, check (c′)): the registered background, noise and vessel
    model of `vessel_phantom`, but vessels are RASTERISED (pixel is vessel iff its distance to the centre-line is
    <= width/2, constant depth across the cross-section), so the true vessel-area fraction inside R is known exactly.
    Vessels are added until that fraction reaches `target`. Returns (uint8 rgb, region, true_fraction)."""
    from scipy.ndimage import distance_transform_edt

    rng = np.random.default_rng(seed)
    radius = int(round(230 * size / 512))
    c = (size - 1) / 2.0
    yy, xx = np.mgrid[:size, :size]
    region = (yy - c) ** 2 + (xx - c) ** 2 <= radius ** 2
    noise = rng.normal(0.0, noise_sd, (size, size, 3))
    depth = np.zeros((size, size))
    vessel = np.zeros((size, size), bool)
    t = np.linspace(0, 1, int(8 * size))[:, None]
    while vessel[region].mean() < target:
        r = radius * np.sqrt(rng.random(4))
        a = 2 * np.pi * rng.random(4)
        P = np.c_[c + r * np.sin(a), c + r * np.cos(a)]
        curve = ((1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3])
        line = np.ones((size, size), bool)
        iy, ix = np.clip(np.rint(curve).astype(int), 0, size - 1).T
        line[iy, ix] = False
        d, w = rng.uniform(10, 40), rng.uniform(1, 3)
        v = distance_transform_edt(line) <= w / 2
        depth = np.maximum(depth, np.where(v, d, 0.0))
        vessel |= v
    rgb = np.array([190.0, 150.0, 140.0]) - depth[..., None] * np.array([0.25, 1.0, 0.5]) + noise
    return np.clip(np.rint(rgb), 0, 255).astype(np.uint8), region, float(vessel[region].mean())
