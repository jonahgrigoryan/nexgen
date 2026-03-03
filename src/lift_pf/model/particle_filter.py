from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from lift_pf.core.types import MicrostructureObservation, PosteriorEstimate, Regime
from lift_pf.core.utils import clip, logit


@dataclass(slots=True)
class ParticleFilterConfig:
    particles: int = 256
    prior_mean_prob: float = 0.50
    prior_std_logit: float = 1.20
    diffusion_per_sqrt_sec: float = 0.008
    jump_prob_per_hour: float = 0.03
    jump_scale: float = 0.12
    resample_ess_ratio: float = 0.50
    seed: int | None = 7


class LiftParticleFilter:
    """Bootstrap particle filter over latent log-odds with simple regime noise.

    This is intentionally compact. Replace the emission model first, not the API.
    """

    _REGIME_VALUES = np.array(
        [Regime.INFORMED.value, Regime.NOISE.value, Regime.STRESS.value],
        dtype=object,
    )

    def __init__(self, config: ParticleFilterConfig | None = None):
        self.config = config or ParticleFilterConfig()
        self.rng = np.random.default_rng(self.config.seed)
        self.logits = self.rng.normal(
            loc=logit(self.config.prior_mean_prob),
            scale=self.config.prior_std_logit,
            size=self.config.particles,
        )
        self.regimes = self.rng.choice(3, size=self.config.particles, p=[0.20, 0.60, 0.20])
        self.weights = np.full(self.config.particles, 1.0 / self.config.particles, dtype=float)

    def _sigmoid(self, x: np.ndarray) -> np.ndarray:
        return 1.0 / (1.0 + np.exp(-x))

    def _transition_regimes(self) -> None:
        transition = np.array(
            [
                [0.85, 0.10, 0.05],  # informed
                [0.10, 0.85, 0.05],  # noise
                [0.15, 0.20, 0.65],  # stress
            ]
        )
        draws = self.rng.random(self.config.particles)
        next_regimes = np.zeros_like(self.regimes)
        for current in range(3):
            mask = self.regimes == current
            if not np.any(mask):
                continue
            cum = np.cumsum(transition[current])
            bins = np.searchsorted(cum, draws[mask], side="right")
            next_regimes[mask] = bins
        self.regimes = next_regimes

    def predict(self, dt_seconds: float) -> None:
        dt_seconds = max(float(dt_seconds), 1.0)
        self._transition_regimes()

        base_sigma = np.array([0.006, 0.012, 0.020], dtype=float)[self.regimes]
        sigma = base_sigma + self.config.diffusion_per_sqrt_sec
        self.logits += self.rng.normal(0.0, sigma * np.sqrt(dt_seconds), size=self.config.particles)

        jump_prob = self.config.jump_prob_per_hour * (dt_seconds / 3600.0)
        jump_mask = self.rng.random(self.config.particles) < jump_prob
        if np.any(jump_mask):
            self.logits[jump_mask] += self.rng.normal(
                0.0,
                self.config.jump_scale,
                size=int(jump_mask.sum()),
            )

    def update(self, observation: MicrostructureObservation) -> PosteriorEstimate:
        probs = self._sigmoid(self.logits)

        expected_mid = probs
        expected_imbalance = np.clip(0.5 + 0.8 * (probs - 0.5), 0.05, 0.95)

        price_sigma = np.array([0.02, 0.04, 0.07], dtype=float)[self.regimes]
        imb_sigma = np.array([0.12, 0.18, 0.30], dtype=float)[self.regimes]
        flow_sigma = np.array([20.0, 40.0, 80.0], dtype=float)[self.regimes]

        spread_floor = max(observation.spread, 0.005)
        mid_term = ((observation.mid - expected_mid) / (price_sigma + spread_floor)) ** 2
        imb_term = ((observation.imbalance - expected_imbalance) / imb_sigma) ** 2
        flow_term = (observation.signed_flow / flow_sigma) ** 2

        log_likelihood = -0.5 * (mid_term + 0.5 * imb_term + 0.1 * flow_term)
        log_likelihood -= np.max(log_likelihood)

        weights = self.weights * np.exp(log_likelihood)
        total = weights.sum()
        if total <= 0.0 or not np.isfinite(total):
            self.weights = np.full(self.config.particles, 1.0 / self.config.particles)
        else:
            self.weights = weights / total

        if self.effective_sample_size() < self.config.resample_ess_ratio * self.config.particles:
            self._systematic_resample()

        return self.posterior()

    def _systematic_resample(self) -> None:
        n = self.config.particles
        positions = (self.rng.random() + np.arange(n)) / n
        cumulative = np.cumsum(self.weights)
        indexes = np.searchsorted(cumulative, positions, side="right")
        self.logits = self.logits[indexes]
        self.regimes = self.regimes[indexes]
        self.weights = np.full(n, 1.0 / n)

    def effective_sample_size(self) -> float:
        return float(1.0 / np.sum(np.square(self.weights)))

    def posterior(self) -> PosteriorEstimate:
        probs = self._sigmoid(self.logits)
        mean_prob = float(np.average(probs, weights=self.weights))
        variance = float(np.average((probs - mean_prob) ** 2, weights=self.weights))
        regime_probs = {}
        for idx, regime in enumerate([Regime.INFORMED, Regime.NOISE, Regime.STRESS]):
            regime_probs[regime] = float(self.weights[self.regimes == idx].sum())

        return PosteriorEstimate(
            mean_prob=clip(mean_prob, 0.0, 1.0),
            std_prob=float(np.sqrt(max(variance, 0.0))),
            regime_probs=regime_probs,
            effective_sample_size=self.effective_sample_size(),
        )
