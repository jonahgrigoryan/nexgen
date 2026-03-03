from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator

import websockets


class MarketWebSocket:
    """Skeleton for Polymarket market-channel subscriptions."""

    def __init__(self, url: str):
        self.url = url

    async def stream(self, asset_ids: list[str]) -> AsyncIterator[dict]:
        async with websockets.connect(self.url) as ws:
            await ws.send(json.dumps({"assets_ids": asset_ids, "type": "market"}))
            async for raw in ws:
                if isinstance(raw, str):
                    yield json.loads(raw) if raw.startswith("{") else {"event_type": raw}

    async def heartbeat_loop(self, ws: websockets.WebSocketClientProtocol, interval: int = 10) -> None:
        while True:
            await asyncio.sleep(interval)
            await ws.send("PING")
