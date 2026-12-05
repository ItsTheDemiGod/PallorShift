"""Recalibration methods with a common fit/apply interface (Phase 4).

They exist to make calibration TRANSFER measurable in Phase 5: calibrate on the source, apply to the target, and
compare with a calibrator fitted on the target itself.
- PlattScaling:        p' = sigmoid(a + b * logit(p)). Fixes intercept and linear-slope miscalibration; strictly
                       increasing when b > 0, so AUROC is unchanged.
- TemperatureScaling:  p' = sigmoid(logit(p) / T). One parameter; fixes slope only and CANNOT correct
                       calibration-in-the-large. Strictly increasing, so AUROC is unchanged.
- IsotonicCalibration: monotone non-decreasing step function. Fixes any monotone miscalibration, but it creates ties
                       (flat steps), so AUROC can change slightly, and it may output exactly 0 or 1.
fit() refuses predictions of exactly 0 or 1 for the logit-based methods (pass clip_eps to clip deliberately).
"""
from abc import ABC, abstractmethod

import numpy as np
from scipy import optimize, special

from pallorshift.config import MIN_CELL
from pallorshift.evaluation.calibration import validate


class Recalibrator(ABC):
    def __init__(self):
        self.params: dict = {}
        self.fitted = False

    def fit(self, y_true, y_pred_proba):
        y, p = validate(y_true, y_pred_proba)
        if len(y) < MIN_CELL or y.min() == y.max():
            raise ValueError(f"need n >= {MIN_CELL} and both classes to fit a recalibrator")
        self._fit(y, p)
        self.fitted = True
        return self

    def apply(self, y_pred_proba) -> np.ndarray:
        if not self.fitted:
            raise RuntimeError("fit() first")
        p = np.asarray(y_pred_proba, dtype=float)
        if not np.all(np.isfinite(p)) or np.any((p < 0) | (p > 1)):
            raise ValueError("y_pred_proba must be finite and in [0, 1]")
        return self._apply(p)

    @abstractmethod
    def _fit(self, y, p): ...

    @abstractmethod
    def _apply(self, p): ...


class _LogitBased(Recalibrator):
    def __init__(self, clip_eps: float | None = None):
        super().__init__()
        self.clip_eps = clip_eps

    def _logit(self, p, fitting):
        if np.any((p == 0) | (p == 1)):
            if self.clip_eps is None and fitting:
                raise ValueError("predictions of exactly 0 or 1 have infinite logit; pass clip_eps to clip deliberately")
            if self.clip_eps is not None:
                p = np.clip(p, self.clip_eps, 1 - self.clip_eps)
        return special.logit(p)  # at apply time without clipping, +/-inf maps back to 1/0


class PlattScaling(_LogitBased):
    def _fit(self, y, p):
        import statsmodels.api as sm

        lp = self._logit(p, True)
        fit = sm.GLM(y, np.column_stack([np.ones_like(lp), lp]), family=sm.families.Binomial()).fit()
        self.params = {"a": float(fit.params[0]), "b": float(fit.params[1])}

    def _apply(self, p):
        with np.errstate(invalid="ignore"):
            return special.expit(self.params["a"] + self.params["b"] * self._logit(p, False))


class TemperatureScaling(_LogitBased):
    def _fit(self, y, p):
        lp = self._logit(p, True)

        def nll(log_t):
            z = lp / np.exp(log_t)
            return float(np.sum(np.logaddexp(0, z) - y * z))  # binary cross-entropy in logit form

        res = optimize.minimize_scalar(nll, bounds=(-5, 5), method="bounded", options={"xatol": 1e-10})
        self.params = {"temperature": float(np.exp(res.x)), "converged": bool(res.success)}

    def _apply(self, p):
        return special.expit(self._logit(p, False) / self.params["temperature"])


class IsotonicCalibration(Recalibrator):
    def _fit(self, y, p):
        from sklearn.isotonic import IsotonicRegression

        self._iso = IsotonicRegression(y_min=0.0, y_max=1.0, increasing=True, out_of_bounds="clip").fit(p, y)
        self.params = {"n_steps": int(len(self._iso.X_thresholds_))}

    def _apply(self, p):
        return self._iso.predict(p)
