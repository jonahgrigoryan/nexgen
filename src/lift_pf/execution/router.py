from __future__ import annotations

from lift_pf.core.types import QuoteIntent, RiskDecision


class OrderRouter:
    """Shrink or veto quote intents after risk checks."""

    def apply_risk(self, quotes: list[QuoteIntent], decision: RiskDecision) -> list[QuoteIntent]:
        if not decision.allow_quotes:
            return []

        out: list[QuoteIntent] = []
        for quote in quotes:
            resized = quote.size * decision.size_multiplier
            if resized <= 0.0:
                continue
            out.append(
                QuoteIntent(
                    asset_id=quote.asset_id,
                    side=quote.side,
                    price=quote.price,
                    size=resized,
                    order_type=quote.order_type,
                    post_only=quote.post_only,
                    expires_at=quote.expires_at,
                    reason=quote.reason,
                )
            )
        return out
