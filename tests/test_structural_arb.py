from lift_pf.core.types import ConstraintGroup
from lift_pf.strategy.structural_arb import StructuralArbScanner


def test_structural_arb_detects_basket_gap() -> None:
    scanner = StructuralArbScanner(min_edge=0.01)
    groups = [
        ConstraintGroup(kind="binary_pair", market_ids=["yes", "no"], target_sum=1.0, name="pair")
    ]
    found = scanner.scan({"yes": 0.45, "no": 0.48}, groups)
    assert len(found) == 1
    assert found[0].direction == "long_basket"
    assert found[0].edge == 0.07
