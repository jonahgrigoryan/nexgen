from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from lift_pf.core.types import MarketState, OrderType, QuoteIntent, Side
from lift_pf.core.utils import ceil_to_tick, clip, floor_to_tick


@dataclass(slots=True)
class QuoteEngineConfig:
    default_size: float = 25.0
    min_size: float = 5.0
    max_position: float = 250.0
    uncertainty_mult: float = 1.50
    inventory_penalty: float = 0.08
    min_half_spread: float = 0.01
    post_only: bool = True
    gtd_seconds_before_catalyst: int = 90


class QuoteEngine:
    def __init__(self, config: QuoteEngineConfig | None = None):
        self.config = config or QuoteEngineConfig()

    def make_quotes(
        self,
        market_state: MarketState,
        catalyst_eta_seconds: int | None = None,
    ) -> list[QuoteIntent]:
        inv_ratio = market_state.inventory / max(self.config.max_position, 1.0)
        inv_ratio = clip(inv_ratio, -1.0, 1.0)

        center = clip(
            market_state.posterior.mean_prob - self.config.inventory_penalty * inv_ratio,
            0.001,
            0.999,
        )
        half_spread = max(
            self.config.min_half_spread,
            self.config.uncertainty_mult * market_state.posterior.std_prob,
        )

        bid_price = floor_to_tick(max(0.001, center - half_spread), market_state.tick_size)
        ask_price = ceil_to_tick(min(0.999, center + half_spread), market_state.tick_size)
        if bid_price >= ask_price:
            ask_price = min(0.999, bid_price + market_state.tick_size)

        size = max(
            self.config.min_size,
            self.config.default_size * max(0.0, 1.0 - abs(inv_ratio)),
        )

        order_type = OrderType.GTC
        expires_at = None
        if catalyst_eta_seconds is not None and catalyst_eta_seconds > self.config.gtd_seconds_before_catalyst:
            order_type = OrderType.GTD
            ttl = catalyst_eta_seconds - self.config.gtd_seconds_before_catalyst
            expires_at = datetime.now(timezone.utc) + timedelta(seconds=max(ttl, 1))

        return [
            QuoteIntent(
                asset_id=market_state.asset_id,
                side=Side.BUY,
                price=bid_price,
                size=size,
                order_type=order_type,
                post_only=self.config.post_only,
                expires_at=expires_at,
                reason="maker_bid",
            ),
            QuoteIntent(
                asset_id=market_state.asset_id,
                side=Side.SELL,
                price=ask_price,
                size=size,
                order_type=order_type,
                post_only=self.config.post_only,
                expires_at=expires_at,
                reason="maker_ask",
            ),
        ]
