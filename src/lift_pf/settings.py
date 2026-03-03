from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass(slots=True)
class AppConfig:
    env: str = "dev"
    mode: str = "paper"
    strategy: str = "lift_pf"


@dataclass(slots=True)
class PolymarketConfig:
    clob_url: str = "https://clob.polymarket.com"
    gamma_url: str = "https://gamma-api.polymarket.com"
    ws_market_url: str = "wss://ws-subscriptions-clob.polymarket.com/ws/market"
    ws_user_url: str = "wss://ws-subscriptions-clob.polymarket.com/ws/user"
    chain_id: int = 137
    signature_type: int = 0

    def clob_or_gamma(self, which: str) -> str:
        if which == "clob":
            return self.clob_url
        if which == "gamma":
            return self.gamma_url
        raise KeyError(which)


@dataclass(slots=True)
class DiscoveryConfig:
    order: str = "volume_24hr"
    ascending: bool = False
    limit: int = 100
    offset: int = 0
    active_only: bool = True
    tags: list[int] = field(default_factory=list)


@dataclass(slots=True)
class ModelConfig:
    particles: int = 256
    prior_mean_prob: float = 0.50
    prior_std_logit: float = 1.20
    diffusion_per_sqrt_sec: float = 0.008
    jump_prob_per_hour: float = 0.03
    jump_scale: float = 0.12
    resample_ess_ratio: float = 0.50


@dataclass(slots=True)
class ConstraintConfig:
    enable_binary_pairs: bool = True
    enable_simplex_projection: bool = True


@dataclass(slots=True)
class MakerConfig:
    default_size: float = 25.0
    min_size: float = 5.0
    max_position: float = 250.0
    uncertainty_mult: float = 1.50
    inventory_penalty: float = 0.08
    min_half_spread: float = 0.01
    post_only: bool = True
    gtd_seconds_before_catalyst: int = 90


@dataclass(slots=True)
class TakerConfig:
    enabled: bool = False
    min_edge: float = 0.03


@dataclass(slots=True)
class ExecutionConfig:
    maker: MakerConfig = field(default_factory=MakerConfig)
    taker: TakerConfig = field(default_factory=TakerConfig)
    heartbeat_seconds: int = 10


@dataclass(slots=True)
class RiskConfig:
    max_gross_exposure: float = 1000.0
    max_per_market_notional: float = 200.0
    max_feed_age_ms: int = 2000
    max_consecutive_errors: int = 3
    kill_on_stale_feed: bool = True


@dataclass(slots=True)
class Settings:
    app: AppConfig = field(default_factory=AppConfig)
    polymarket: PolymarketConfig = field(default_factory=PolymarketConfig)
    discovery: DiscoveryConfig = field(default_factory=DiscoveryConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    constraints: ConstraintConfig = field(default_factory=ConstraintConfig)
    execution: ExecutionConfig = field(default_factory=ExecutionConfig)
    risk: RiskConfig = field(default_factory=RiskConfig)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Settings":
        return cls(
            app=AppConfig(**data.get("app", {})),
            polymarket=PolymarketConfig(**data.get("polymarket", {})),
            discovery=DiscoveryConfig(**data.get("discovery", {})),
            model=ModelConfig(**data.get("model", {})),
            constraints=ConstraintConfig(**data.get("constraints", {})),
            execution=ExecutionConfig(
                maker=MakerConfig(**data.get("execution", {}).get("maker", {})),
                taker=TakerConfig(**data.get("execution", {}).get("taker", {})),
                heartbeat_seconds=data.get("execution", {}).get("heartbeat_seconds", 10),
            ),
            risk=RiskConfig(**data.get("risk", {})),
        )

    @classmethod
    def from_path(cls, path: Path) -> "Settings":
        payload = yaml.safe_load(path.read_text()) if path.exists() else {}
        return cls.from_dict(payload or {})
