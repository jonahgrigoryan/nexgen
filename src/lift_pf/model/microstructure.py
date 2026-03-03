from __future__ import annotations

from datetime import datetime, timezone

from lift_pf.core.types import MicrostructureObservation, OrderBookSnapshot, Side, TradePrint
from lift_pf.core.utils import clip


def book_to_observation(
    snapshot: OrderBookSnapshot,
    trades: list[TradePrint] | None = None,
    depth_levels: int = 3,
) -> MicrostructureObservation:
    trades = trades or []

    bid_depth = sum(level.size for level in snapshot.bids[:depth_levels])
    ask_depth = sum(level.size for level in snapshot.asks[:depth_levels])
    total_depth = bid_depth + ask_depth
    imbalance = bid_depth / total_depth if total_depth > 0 else 0.5

    signed_flow = 0.0
    volume = 0.0
    for trade in trades:
        sign = 1.0 if trade.side == Side.BUY else -1.0
        signed_flow += sign * trade.size
        volume += trade.size

    return MicrostructureObservation(
        asset_id=snapshot.asset_id,
        mid=clip(snapshot.mid, 0.001, 0.999),
        spread=max(snapshot.spread, 0.0),
        bid_depth=bid_depth,
        ask_depth=ask_depth,
        imbalance=clip(imbalance, 0.0, 1.0),
        signed_flow=signed_flow,
        volume=volume,
        ts=snapshot.ts if isinstance(snapshot.ts, datetime) else datetime.now(timezone.utc),
    )
