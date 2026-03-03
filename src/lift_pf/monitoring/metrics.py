from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class StrategyMetrics:
    quoted_orders: int = 0
    fills: int = 0
    realized_pnl: float = 0.0
    brier_sum: float = 0.0
    brier_count: int = 0
    warnings: list[str] = field(default_factory=list)

    def note_quote(self, n: int = 1) -> None:
        self.quoted_orders += n

    def note_fill(self, pnl_delta: float = 0.0) -> None:
        self.fills += 1
        self.realized_pnl += pnl_delta

    def note_brier(self, forecast: float, outcome: float) -> None:
        self.brier_sum += (forecast - outcome) ** 2
        self.brier_count += 1

    @property
    def brier_score(self) -> float | None:
        if self.brier_count == 0:
            return None
        return self.brier_sum / self.brier_count
