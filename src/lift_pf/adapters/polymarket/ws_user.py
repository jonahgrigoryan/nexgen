from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator

import websockets

from lift_pf.adapters.polymarket.auth import PolymarketAuth


class UserWebSocket:
    """Skeleton for Polymarket authenticated user-channel subscriptions."""

    def __init__(self, url: str, auth: PolymarketAuth):
        self.url = url
        self.auth = auth

    async def stream(self) -> AsyncIterator[dict]:
        if not self.auth.has_l2_credentials:
            raise RuntimeError("Missing POLY_* L2 credentials for user channel.")
        async with websockets.connect(self.url) as ws:
            await ws.send(
                json.dumps(
                    {
                        "auth": {
                            "apiKey": self.auth.api_key,
                            "secret": self.auth.api_secret,
                            "passphrase": self.auth.api_passphrase,
                        },
                        "type": "user",
                    }
                )
            )
            async for raw in ws:
                if isinstance(raw, str):
                    yield json.loads(raw) if raw.startswith("{") else {"event_type": raw}

    async def heartbeat_loop(self, ws: websockets.WebSocketClientProtocol, interval: int = 10) -> None:
        while True:
            await asyncio.sleep(interval)
            await ws.send("PING")
