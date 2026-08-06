import pytest

from app.risk import calculate_risk, risk_level


@pytest.mark.parametrize(
    "score,expected",
    [
        (0.0, "LOW"),
        (0.399, "LOW"),
        (0.40, "MEDIUM"),
        (0.699, "MEDIUM"),
        (0.70, "HIGH"),
        (0.99, "HIGH"),
    ],
)
def test_risk_level_boundaries(score, expected):
    assert risk_level(score) == expected


def test_calculate_risk_is_deterministic():
    assert calculate_risk("C-1001", 1250.0) == calculate_risk("C-1001", 1250.0)


def test_calculate_risk_increases_with_amount():
    assert calculate_risk("C-1001", 12000) > calculate_risk("C-1001", 500)


def test_calculate_risk_is_capped():
    assert calculate_risk("C-1001", 10_000_000) <= 0.99


def test_different_customers_score_differently():
    assert calculate_risk("C-1001", 1000) != calculate_risk("C-9999", 1000)
