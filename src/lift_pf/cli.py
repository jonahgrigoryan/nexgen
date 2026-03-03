from __future__ import annotations

import argparse
from pathlib import Path

from lift_pf.adapters.polymarket.gamma import GammaClient
from lift_pf.execution.live import LiveTrader
from lift_pf.execution.paper import PaperBroker
from lift_pf.settings import Settings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LIFT-PF bot skeleton")
    parser.add_argument("--config", default="configs/base.yaml", help="Path to YAML config")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("discover", help="Fetch active events from Gamma")
    sub.add_parser("paper", help="Run a tiny paper-mode smoke test")
    sub.add_parser("live", help="Run the live trader skeleton")

    return parser


def cmd_discover(settings: Settings) -> None:
    client = GammaClient(base_url=settings.polymarket.clob_or_gamma("gamma"))
    events = client.fetch_active_events(limit=settings.discovery.limit)
    print(f"Fetched {len(events)} active events")


def cmd_paper(settings: Settings) -> None:
    broker = PaperBroker()
    print(
        "Paper broker ready. "
        f"Default order size={settings.execution.maker.default_size:.2f}, "
        f"max position={settings.execution.maker.max_position:.2f}"
    )
    print(f"Open orders: {len(broker.open_orders)}")


def cmd_live(settings: Settings) -> None:
    trader = LiveTrader(settings=settings)
    print(trader.describe())


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    settings = Settings.from_path(Path(args.config))

    if args.command == "discover":
        cmd_discover(settings)
    elif args.command == "paper":
        cmd_paper(settings)
    elif args.command == "live":
        cmd_live(settings)
    else:
        raise SystemExit(f"Unknown command: {args.command}")


if __name__ == "__main__":
    main()
