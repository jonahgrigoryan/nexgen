from __future__ import annotations


class GeoblockChecker:
    """Deployment hook for pre-trade geographic/compliance checks.

    This is a policy boundary, not a prediction or execution concern.
    Wire it to your hosting environment before enabling live trading.
    """

    def assert_allowed(self) -> None:
        return
