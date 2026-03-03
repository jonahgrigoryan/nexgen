# LIFT-PF Polymarket Bot Skeleton

Opinionated Python repo scaffold for a **LIFT-PF** trading bot on Polymarket:

- **L**atent fair value
- **I**nformation-aware microstructure features
- **F**low topology constraints
- **T**rading execution via maker / taker / inventory modes
- **P**article **F**ilter inference

The repo is deliberately split into five planes:

1. **Adapters** — Gamma, CLOB, WebSocket, auth, compliance.
2. **Model** — microstructure feature extraction, latent-state filter, constraint projection.
3. **Strategy** — quoting and structural-arbitrage scanners.
4. **Execution / Risk** — order routing, paper/live engines, kill switches, exposure checks.
5. **Research / Backtest / Monitoring** — offline replay, metric tracking, parquet storage.

## What is implemented now

- A working **constraint projector** for binary-pair and simplex consistency.
- A simple but usable **bootstrap particle filter** over latent probabilities.
- A **quote engine** with inventory skew and uncertainty-aware spreads.
- A **structural arbitrage scanner** for basket sum violations.
- **Adapter boundaries** for Polymarket discovery, market data, WebSocket streams, and order routing.
- A minimal **paper broker** and **backtest runner**.

## What is intentionally left as TODO

Live trading is **not** fully wired. The Polymarket-specific order creation and authenticated user channel should stay behind adapter boundaries until you add your wallet mode, key handling, and deployment policy.

## Repo layout

```text
.
├── .env.example
├── .gitignore
├── Makefile
├── pyproject.toml
├── configs/
│   └── base.yaml
├── docs/
│   └── architecture.md
├── scripts/
│   ├── backfill_markets.py
│   ├── run_live_trader.py
│   └── run_paper_trader.py
├── src/
│   └── lift_pf/
│       ├── __init__.py
│       ├── cli.py
│       ├── settings.py
│       ├── adapters/
│       │   └── polymarket/
│       │       ├── auth.py
│       │       ├── clob.py
│       │       ├── gamma.py
│       │       ├── geoblock.py
│       │       ├── ws_market.py
│       │       └── ws_user.py
│       ├── backtest/
│       │   └── engine.py
│       ├── core/
│       │   ├── interfaces.py
│       │   ├── types.py
│       │   └── utils.py
│       ├── execution/
│       │   ├── live.py
│       │   ├── paper.py
│       │   └── router.py
│       ├── model/
│       │   ├── constraints.py
│       │   ├── microstructure.py
│       │   ├── particle_filter.py
│       │   └── topology.py
│       ├── monitoring/
│       │   └── metrics.py
│       ├── risk/
│       │   ├── kill_switch.py
│       │   └── limits.py
│       ├── storage/
│       │   └── parquet_store.py
│       └── strategy/
│           ├── quote_engine.py
│           └── structural_arb.py
└── tests/
    ├── conftest.py
    ├── test_constraints.py
    ├── test_particle_filter.py
    ├── test_quote_engine.py
    └── test_structural_arb.py
```

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
pytest
```

## Suggested first implementation passes

### Pass 1: structural edge
- Fill in `adapters/polymarket/gamma.py` and `clob.py` for discovery and read-only market data.
- Load related markets into `model/topology.py`.
- Trade only complementarity / simplex violations with post-only orders.

### Pass 2: fair value
- Replace the naive observation likelihood in `model/particle_filter.py`.
- Feed book imbalance, signed flow, spread, and catalyst features.
- Track calibration and Brier metrics in `monitoring/metrics.py`.

### Pass 3: live deployment
- Wire `ws_market.py`, `ws_user.py`, heartbeat, and authenticated order placement.
- Add GTD handling around scheduled catalysts.
- Add risk caps by event cluster and factor exposure.

## Notes

- The filter and strategy code is written to be transparent rather than magical.
- The entire repo is safe to run in **paper mode** without live keys.
- The clean place to add vendor-specific complexity is **adapters/**, not the strategy or model layers.
# nexgen
