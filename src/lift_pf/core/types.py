from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Literal


class Side(StrEnum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(StrEnum):
    GTC = "GTC"
    GTD = "GTD"
    FOK = "FOK"
    FAK = "FAK"


class Regime(StrEnum):
    INFORMED = "informed"
    NOISE = "noise"
    STRESS = "stress"


ConstraintKind = Literal["binary_pair", "simplex"]


@dataclass(slots=True)
class PriceLevel:
    price: float
    size: float


@dataclass(slots=True)
class TradePrint:
    price: float
    size: float
    side: Side
    ts: datetime


@dataclass(slots=True)
class OrderBookSnapshot:
    asset_id: str
    bids: list[PriceLevel]
    asks: list[PriceLevel]
    ts: datetime

    @property
    def best_bid(self) -> float:
        return self.bids[0].price if self.bids else 0.0

    @property
    def best_ask(self) -> float:
        return self.asks[0].price if self.asks else 1.0

    @property
    def mid(self) -> float:
        if self.bids and self.asks:
            return (self.best_bid + self.best_ask) / 2.0
        if self.bids:
            return self.best_bid
        if self.asks:
            return self.best_ask
        return 0.5

    @property
    def spread(self) -> float:
        return max(0.0, self.best_ask - self.best_bid)


@dataclass(slots=True)
class MicrostructureObservation:
    asset_id: str
    mid: float
    spread: float
    bid_depth: float
    ask_depth: float
    imbalance: float
    signed_flow: float
    volume: float
    ts: datetime


@dataclass(slots=True)
class PosteriorEstimate:
    mean_prob: float
    std_prob: float
    regime_probs: dict[Regime, float]
    effective_sample_size: float


@dataclass(slots=True)
class MarketState:
    asset_id: str
    posterior: PosteriorEstimate
    inventory: float = 0.0
    tick_size: float = 0.01
    neg_risk: bool = False
    last_update: datetime | None = None


@dataclass(slots=True)
class QuoteIntent:
    asset_id: str
    side: Side
    price: float
    size: float
    order_type: OrderType
    post_only: bool = False
    expires_at: datetime | None = None
    reason: str = "quote"


@dataclass(slots=True)
class ConstraintGroup:
    kind: ConstraintKind
    market_ids: list[str]
    target_sum: float = 1.0
    name: str = ""


@dataclass(slots=True)
class ArbOpportunity:
    group_name: str
    kind: ConstraintKind
    market_ids: list[str]
    observed_sum: float
    target_sum: float
    edge: float
    direction: str


@dataclass(slots=True)
class RiskDecision:
    allow_quotes: bool
    size_multiplier: float = 1.0
    reason: str = "ok"
    warnings: list[str] = field(default_factory=list)
