from __future__ import annotations

from dataclasses import dataclass, field

from lift_pf.core.types import ArbOpportunity, ConstraintGroup


@dataclass(slots=True)
class StructuralArbScanner:
    min_edge: float = 0.02
    opportunities: list[ArbOpportunity] = field(default_factory=list)

    def scan(self, prob_map: dict[str, float], groups: list[ConstraintGroup]) -> list[ArbOpportunity]:
        found: list[ArbOpportunity] = []
        for group in groups:
            values = [prob_map[m] for m in group.market_ids if m in prob_map]
            if len(values) != len(group.market_ids):
                continue
            observed_sum = sum(values)
            edge = round(abs(group.target_sum - observed_sum), 10)
            if edge < self.min_edge:
                continue
            direction = "long_basket" if observed_sum < group.target_sum else "short_basket"
            found.append(
                ArbOpportunity(
                    group_name=group.name or ",".join(group.market_ids),
                    kind=group.kind,
                    market_ids=list(group.market_ids),
                    observed_sum=observed_sum,
                    target_sum=group.target_sum,
                    edge=edge,
                    direction=direction,
                )
            )
        self.opportunities = found
        return found
