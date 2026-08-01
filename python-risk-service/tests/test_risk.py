from app.risk import calculate_risk, risk_level


def test_score_is_deterministic_and_bounded():
    first = calculate_risk("C-1001", 1250)
    second = calculate_risk("C-1001", 1250)
    assert first == second
    assert 0 <= first <= 1


def test_high_score_maps_to_high():
    assert risk_level(0.80) == "HIGH"
