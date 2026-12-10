"""Local JSON persistence and CSV export."""
import csv
import json
from pathlib import Path
from .models import Transaction


class Storage:
    def __init__(self, data_file=None):
        project_root = Path(__file__).resolve().parent.parent
        self.data_file = Path(data_file) if data_file else project_root / "data" / "transactions.json"
        self.data_file.parent.mkdir(parents=True, exist_ok=True)

    def load(self):
        if not self.data_file.exists():
            return []
        try:
            raw = json.loads(self.data_file.read_text(encoding="utf-8"))
            if not isinstance(raw, list):
                raise ValueError("The data file must contain a JSON list.")
            return [Transaction.from_dict(item) for item in raw]
        except (json.JSONDecodeError, TypeError, KeyError) as exc:
            raise ValueError(f"Could not read transaction data: {exc}") from exc

    def save(self, transactions):
        payload = [tx.to_dict() for tx in transactions]
        temporary = self.data_file.with_suffix(self.data_file.suffix + ".tmp")
        temporary.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        temporary.replace(self.data_file)

    def export_csv(self, transactions, destination):
        fields = ["transaction_id", "customer_id", "amount", "merchant", "category",
                  "timestamp", "status", "risk_score", "reasons"]
        with open(destination, "w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(tx.to_dict() for tx in transactions)
