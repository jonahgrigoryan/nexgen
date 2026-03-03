from __future__ import annotations

import math


def clip(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def logit(p: float, eps: float = 1e-9) -> float:
    p = clip(p, eps, 1.0 - eps)
    return math.log(p / (1.0 - p))


def floor_to_tick(value: float, tick: float) -> float:
    return math.floor(value / tick) * tick


def ceil_to_tick(value: float, tick: float) -> float:
    return math.ceil(value / tick) * tick
