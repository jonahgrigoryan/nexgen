from datetime import datetime, timezone

from lift_pf.core.types import MarketState, PosteriorEstimate, Regime
from lift_pf.strategy.quote_engine import QuoteEngine, QuoteEngineConfig


def test_quote_engine_generates_two_sided_quotes() -> None:
    engine = QuoteEngine(QuoteEngineConfig(default_size=10.0, min_size=1.0, max_position=100.0))
    state = MarketState(
        asset_id="m1",
        posterior=PosteriorEstimate(
            mean_prob=0.60,
            std_prob=0.03,
            regime_probs={Regime.INFORMED: 0.2, Regime.NOISE: 0.6, Regime.STRESS: 0.2},
            effective_sample_size=128.0,
        ),
        inventory=10.0,
        tick_size=0.01,
        last_update=datetime.now(timezone.utc),
    )
    quotes = engine.make_quotes(state)
    assert len(quotes) == 2
    bid, ask = quotes
    assert bid.price < ask.price
    assert bid.size == ask.size
    assert bid.post_only is True
