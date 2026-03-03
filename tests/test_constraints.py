from lift_pf.core.types import ConstraintGroup
from lift_pf.model.constraints import GraphProjector, project_binary_pair, project_simplex


def test_project_binary_pair_sums_to_one() -> None:
    yes, no = project_binary_pair(0.62, 0.52)
    assert round(yes + no, 8) == 1.0
    assert 0.0 <= yes <= 1.0
    assert 0.0 <= no <= 1.0


def test_project_simplex_preserves_target_sum() -> None:
    projected = project_simplex([0.50, 0.40, 0.35], target_sum=1.0)
    assert abs(sum(projected) - 1.0) < 1e-9
    assert all(x >= 0.0 for x in projected)


def test_graph_projector_handles_mixed_groups() -> None:
    projector = GraphProjector(rounds=2)
    groups = [
        ConstraintGroup(kind="binary_pair", market_ids=["yes", "no"], name="pair"),
        ConstraintGroup(kind="simplex", market_ids=["a", "b", "c"], name="multi"),
    ]
    out = projector.project(
        {"yes": 0.7, "no": 0.55, "a": 0.5, "b": 0.35, "c": 0.3},
        groups,
    )
    assert abs(out["yes"] + out["no"] - 1.0) < 1e-9
    assert abs(out["a"] + out["b"] + out["c"] - 1.0) < 1e-9
