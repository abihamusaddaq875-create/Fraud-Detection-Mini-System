from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Dict, Any
import uuid


@dataclass
class Transaction:
    transaction_id: str
    customer_id: str
    amount: float
    merchant: str
    category: str
    timestamp: str
    status: str = "Legitimate"
    risk_score: int = 0
    reasons: str = ""

    @classmethod
    def create(cls, customer_id: str, amount: float, merchant: str,
               category: str, timestamp: str = None):
        stamp = timestamp or datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
        return cls(
            transaction_id="TX-" + uuid.uuid4().hex[:10].upper(),
            customer_id=customer_id.strip(),
            amount=float(amount),
            merchant=merchant.strip(),
            category=category.strip(),
            timestamp=stamp,
        )

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        return cls(**data)
