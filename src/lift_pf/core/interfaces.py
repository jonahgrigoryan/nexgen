from __future__ import annotations

from typing import Protocol

from lift_pf.core.types import (
    ConstraintGroup,
    MarketState,
    MicrostructureObservation,
    PosteriorEstimate,
    QuoteIntent,
    RiskDecision,
)


class DiscoveryClient(Protocol):
    def fetch_active_events(self, limit: int = 100, offset: int = 0) -> list[dict]:
        ...


class FairValueModel(Protocol):
    def predict(self, dt_seconds: float) -> None:
        ...

    def update(self, observation: MicrostructureObservation) -> PosteriorEstimate:
        ...

    def posterior(self) -> PosteriorEstimate:
        ...


class ConstraintProjector(Protocol):
    def project(
        self,
        prob_map: dict[str, float],
        groups: list[ConstraintGroup],
    ) -> dict[str, float]:
        ...


class Strategy(Protocol):
    def make_quotes(self, market_state: MarketState) -> list[QuoteIntent]:
        ...


class RiskManager(Protocol):
    def assess(self, market_state: MarketState, feed_age_ms: int) -> RiskDecision:
        ...
