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
        n_neg = n_target - n_pos
        need = int(1.5 * max(n_pos / spec.prevalence_source, n_neg / (1 - spec.prevalence_source))) + 1000
        while True:
            Lp, zp = draw(need)
            pos, neg = np.flatnonzero(zp > 0), np.flatnonzero(zp <= 0)
            if len(pos) >= n_pos and len(neg) >= n_neg:
                break
            need *= 2
        idx = np.concatenate([rng.choice(pos, n_pos, replace=False), rng.choice(neg, n_neg, replace=False)])
        idx = rng.permutation(idx)
        Lt, zt = Lp[idx], zp[idx]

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
