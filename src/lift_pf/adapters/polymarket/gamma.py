from __future__ import annotations

import httpx


class GammaClient:
    """Thin wrapper around the Gamma market-discovery API."""

    def __init__(self, base_url: str = "https://gamma-api.polymarket.com", timeout: float = 10.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def fetch_active_events(
        self,
        limit: int = 100,
        offset: int = 0,
        order: str = "volume_24hr",
        ascending: bool = False,
        tag_id: int | None = None,
    ) -> list[dict]:
        params: dict[str, object] = {
            "active": "true",
            "closed": "false",
            "limit": limit,
            "offset": offset,
            "order": order,
            "ascending": str(ascending).lower(),
        }
        if tag_id is not None:
            params["tag_id"] = tag_id

        response = httpx.get(f"{self.base_url}/events", params=params, timeout=self.timeout)
        response.raise_for_status()
        payload = response.json()
        return payload if isinstance(payload, list) else list(payload)

    def fetch_market_by_slug(self, slug: str) -> dict:
        response = httpx.get(f"{self.base_url}/markets/slug/{slug}", timeout=self.timeout)
        response.raise_for_status()
        return response.json()
