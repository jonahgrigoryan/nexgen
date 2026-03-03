from __future__ import annotations

from dataclasses import dataclass, field

from lift_pf.core.types import ConstraintGroup


@dataclass(slots=True)
class ConstraintGraph:
    groups: list[ConstraintGroup] = field(default_factory=list)

    def add_binary_pair(self, yes_id: str, no_id: str, name: str = "") -> None:
        self.groups.append(
            ConstraintGroup(kind="binary_pair", market_ids=[yes_id, no_id], target_sum=1.0, name=name)
        )

    def add_simplex(self, market_ids: list[str], name: str = "", target_sum: float = 1.0) -> None:
        self.groups.append(
            ConstraintGroup(kind="simplex", market_ids=market_ids, target_sum=target_sum, name=name)
        )

    def related_groups(self, market_id: str) -> list[ConstraintGroup]:
        return [group for group in self.groups if market_id in group.market_ids]
