from __future__ import annotations

from dataclasses import dataclass

from lift_pf.core.types import MarketState, RiskDecision


@dataclass(slots=True)
class LimitConfig:
    max_gross_exposure: float = 1000.0
    max_per_market_notional: float = 200.0
    max_feed_age_ms: int = 2000
    kill_on_stale_feed: bool = True


class LimitChecker:
    def __init__(self, config: LimitConfig | None = None):
        self.config = config or LimitConfig()

    def assess(self, market_state: MarketState, feed_age_ms: int) -> RiskDecision:
        warnings: list[str] = []
        if self.config.kill_on_stale_feed and feed_age_ms > self.config.max_feed_age_ms:
            return RiskDecision(
                allow_quotes=False,
                size_multiplier=0.0,
                reason="stale_feed",
                warnings=["Market data too old"],
            )

        market_notional = abs(market_state.inventory) * market_state.posterior.mean_prob
        if market_notional > self.config.max_per_market_notional:
            warnings.append("per_market_cap_near_or_exceeded")
            multiplier = max(0.0, self.config.max_per_market_notional / max(market_notional, 1e-9))
            return RiskDecision(
                allow_quotes=True,
                size_multiplier=min(1.0, multiplier),
                reason="market_cap",
                warnings=warnings,
            )

        return RiskDecision(allow_quotes=True, size_multiplier=1.0, reason="ok", warnings=warnings)
