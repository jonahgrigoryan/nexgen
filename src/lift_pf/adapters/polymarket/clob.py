from __future__ import annotations

from dataclasses import dataclass

import httpx

from lift_pf.adapters.polymarket.auth import PolymarketAuth
from lift_pf.core.types import QuoteIntent


@dataclass(slots=True)
class ClobConfig:
    host: str = "https://clob.polymarket.com"
    chain_id: int = 137


class ClobReadClient:
    def __init__(self, config: ClobConfig, timeout: float = 10.0):
        self.config = config
        self.timeout = timeout

    def get_order_book(self, token_id: str) -> dict:
        response = httpx.get(
            f"{self.config.host}/book",
            params={"token_id": token_id},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()


class ClobOrderGateway:
    """Adapter boundary for authenticated order creation and cancellation.

    Keep the vendor-specific client here. The rest of the repo should only speak
    in `QuoteIntent` and execution reports.
    """

    def __init__(self, config: ClobConfig, auth: PolymarketAuth):
        self.config = config
        self.auth = auth

    def place_quotes(self, quotes: list[QuoteIntent]) -> list[dict]:
        if not quotes:
            return []
        raise NotImplementedError(
            "Wire py-clob-client create/sign/post calls here. "
            "Keep order signing out of strategy code."
        )

    def cancel_all(self) -> dict:
        raise NotImplementedError("Wire authenticated cancel-all here.")
