from datetime import datetime, timezone

from lift_pf.core.types import MicrostructureObservation
from lift_pf.model.particle_filter import LiftParticleFilter, ParticleFilterConfig


def test_particle_filter_returns_valid_posterior() -> None:
    pf = LiftParticleFilter(ParticleFilterConfig(particles=256, seed=1))
    pf.predict(5.0)
    posterior = pf.update(
        MicrostructureObservation(
            asset_id="m1",
            mid=0.58,
            spread=0.02,
            bid_depth=120.0,
            ask_depth=100.0,
            imbalance=0.55,
            signed_flow=18.0,
            volume=35.0,
            ts=datetime.now(timezone.utc),
        )
    )
    assert 0.0 <= posterior.mean_prob <= 1.0
    assert posterior.std_prob >= 0.0
    assert 1.0 <= posterior.effective_sample_size <= 256.0
    assert abs(sum(posterior.regime_probs.values()) - 1.0) < 1e-9
