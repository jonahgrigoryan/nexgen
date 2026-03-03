from __future__ import annotations

from dataclasses import dataclass

from lift_pf.settings import Settings


@dataclass(slots=True)
class LiveTrader:
    settings: Settings

    def describe(self) -> str:
        return (
            "LiveTrader skeleton ready: "
            f"mode={self.settings.app.mode}, "
            f"heartbeat={self.settings.execution.heartbeat_seconds}s, "
            f"chain_id={self.settings.polymarket.chain_id}. "
            "Wire WebSocket subscriptions, order gateway, and reconciliation next."
        )
