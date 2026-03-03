.PHONY: install test lint format paper live discover

install:
	pip install -e ".[dev]"

test:
	pytest -q

lint:
	ruff check src tests

paper:
	python scripts/run_paper_trader.py --config configs/base.yaml

live:
	python scripts/run_live_trader.py --config configs/base.yaml

discover:
	python scripts/backfill_markets.py --config configs/base.yaml
