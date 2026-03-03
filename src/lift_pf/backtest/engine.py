from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from lift_pf.core.types import MarketState
from lift_pf.model.constraints import GraphProjector
from lift_pf.model.particle_filter import LiftParticleFilter
from lift_pf.monitoring.metrics import StrategyMetrics


@dataclass(slots=True)
class BacktestResult:
    metrics: StrategyMetrics
    frame: pd.DataFrame


class ReplayBacktester:
    def __init__(self, model: LiftParticleFilter, projector: GraphProjector | None = None):
        self.model = model
        self.projector = projector or GraphProjector()

    def run(self, frame: pd.DataFrame, market_id: str) -> BacktestResult:
        metrics = StrategyMetrics()
        rows = []

        previous_ts = None
        for row in frame.itertuples(index=False):
            current_ts = pd.Timestamp(row.ts).to_pydatetime()
            if previous_ts is not None:
                dt_seconds = max((current_ts - previous_ts).total_seconds(), 1.0)
                self.model.predict(dt_seconds)
            previous_ts = current_ts

            observation = row.observation
            posterior = self.model.update(observation)
            state = MarketState(asset_id=market_id, posterior=posterior)
            rows.append(
                {
                    "ts": current_ts,
                    "mean_prob": state.posterior.mean_prob,
                    "std_prob": state.posterior.std_prob,
                    "ess": state.posterior.effective_sample_size,
                }
            )

        return BacktestResult(metrics=metrics, frame=pd.DataFrame(rows))
