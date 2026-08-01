from hashlib import sha256


def calculate_risk(customer_id: str, amount: float) -> float:
    """Deterministic demo score. Replace with a governed model in production."""
    amount_factor = min(max(amount, 0.0) / 10_000.0, 0.80)
    customer_factor = int(sha256(customer_id.encode()).hexdigest()[:2], 16) / 2550.0
    return round(min(amount_factor + customer_factor, 0.99), 3)


def risk_level(score: float) -> str:
    if score >= 0.70:
        return "HIGH"
    if score >= 0.40:
        return "MEDIUM"
    return "LOW"
