from __future__ import annotations

from dataclasses import dataclass, field

from lift_pf.core.types import QuoteIntent, Side


@dataclass(slots=True)
class Fill:
    asset_id: str
    side: Side
    price: float
    size: float
    reason: str


@dataclass(slots=True)
class PaperBroker:
    open_orders: list[QuoteIntent] = field(default_factory=list)
    fills: list[Fill] = field(default_factory=list)

    def place(self, quotes: list[QuoteIntent]) -> None:
        self.open_orders.extend(quotes)

    def simulate_mid_cross(self, asset_id: str, mid: float) -> list[Fill]:
        remaining: list[QuoteIntent] = []
        fills: list[Fill] = []
        for order in self.open_orders:
            if order.asset_id != asset_id:
                remaining.append(order)
                continue
            match = (order.side == Side.BUY and order.price >= mid) or (
                order.side == Side.SELL and order.price <= mid
            )
            if match:
                fill = Fill(
                    asset_id=order.asset_id,
                    side=order.side,
                    price=order.price,
                    size=order.size,
                    reason="mid_cross",
                )
                fills.append(fill)
            else:
                remaining.append(order)
        self.open_orders = remaining
        self.fills.extend(fills)
        return fills
