"""Transparent educational fraud-risk rules."""
from datetime import datetime


HIGH_AMOUNT = 50000.0
VELOCITY_LIMIT = 3
VELOCITY_WINDOW_SECONDS = 300
HIGH_RISK_CATEGORIES = {"crypto", "gift cards", "wire transfer"}


def _parse_time(value):
    return datetime.fromisoformat(value)


def assess_transaction(transaction, previous_transactions):
    score = 0
    reasons = []

    if transaction.amount >= HIGH_AMOUNT:
        score += 40
        reasons.append("High transaction amount")

    if transaction.category.strip().lower() in HIGH_RISK_CATEGORIES:
        score += 35
        reasons.append("High-risk merchant category")

    current_time = _parse_time(transaction.timestamp)
    recent_customer_transactions = []
    for previous in previous_transactions:
        if previous.customer_id != transaction.customer_id:
            continue
        try:
            seconds = abs((current_time - _parse_time(previous.timestamp)).total_seconds())
        except (ValueError, TypeError):
            continue
        if seconds <= VELOCITY_WINDOW_SECONDS:
            recent_customer_transactions.append(previous)

    if len(recent_customer_transactions) + 1 >= VELOCITY_LIMIT:
        score += 30
        reasons.append("Unusual transaction frequency")

    score = min(score, 100)
    status = "Flagged" if score >= 50 else "Legitimate"
    return score, status, "; ".join(reasons) if reasons else "No rule triggered"
