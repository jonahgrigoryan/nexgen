from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from lift_pf.core.types import ConstraintGroup
from lift_pf.core.utils import clip


def project_binary_pair(p_yes: float, p_no: float) -> tuple[float, float]:
    q_yes = clip((1.0 + p_yes - p_no) / 2.0, 0.0, 1.0)
    q_no = 1.0 - q_yes
    return q_yes, q_no


def project_simplex(values: list[float], target_sum: float = 1.0) -> list[float]:
    if not values:
        return []
    x = np.asarray(values, dtype=float)
    if np.allclose(x.sum(), target_sum) and np.all(x >= 0.0):
        return x.tolist()

    u = np.sort(x)[::-1]
    cssv = np.cumsum(u) - target_sum
    rho_candidates = np.where(u - cssv / (np.arange(len(u)) + 1) > 0)[0]
    rho = int(rho_candidates[-1]) if len(rho_candidates) else 0
    theta = cssv[rho] / float(rho + 1)
    w = np.maximum(x - theta, 0.0)
    return w.tolist()


@dataclass(slots=True)
class GraphProjector:
    rounds: int = 2

    def project(self, prob_map: dict[str, float], groups: list[ConstraintGroup]) -> dict[str, float]:
        out = {market_id: clip(prob, 0.0, 1.0) for market_id, prob in prob_map.items()}
        for _ in range(self.rounds):
            for group in groups:
                ids = group.market_ids
                if not ids:
                    continue
                if group.kind == "binary_pair" and len(ids) == 2:
                    out[ids[0]], out[ids[1]] = project_binary_pair(out[ids[0]], out[ids[1]])
                elif group.kind == "simplex":
                    projected = project_simplex([out[m] for m in ids], target_sum=group.target_sum)
                    for market_id, prob in zip(ids, projected, strict=True):
                        out[market_id] = clip(prob, 0.0, 1.0)
        return out
