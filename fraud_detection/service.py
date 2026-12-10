"""Application service layer: detection, indexing, alerts, and audit history."""
from .hash_table import HashTable
from .queue_ds import Queue
from .linked_list import SinglyLinkedList
from .detector import assess_transaction


class FraudService:
    def __init__(self, transactions=None):
        self.transactions = list(transactions or [])
        self.transaction_index = HashTable()
        self.customer_index = HashTable()
        self.alert_queue = Queue()
        self.audit_log = SinglyLinkedList()
        self._rebuild_indexes()

    def _rebuild_indexes(self):
        for tx in self.transactions:
            self.transaction_index.put(tx.transaction_id, tx)
            customer_records = self.customer_index.get(tx.customer_id, [])
            customer_records.append(tx)
            self.customer_index.put(tx.customer_id, customer_records)
            if tx.status == "Flagged":
                self.alert_queue.enqueue(tx)
            self.audit_log.append(
                f"{tx.timestamp} | Loaded {tx.transaction_id} | {tx.status}"
            )

    def add_transaction(self, transaction):
        if self.transaction_index.get(transaction.transaction_id) is not None:
            raise ValueError("Transaction ID already exists.")
        score, status, reasons = assess_transaction(transaction, self.transactions)
        transaction.risk_score = score
        transaction.status = status
        transaction.reasons = reasons
        self.transactions.append(transaction)
        self.transaction_index.put(transaction.transaction_id, transaction)
        records = self.customer_index.get(transaction.customer_id, [])
        records.append(transaction)
        self.customer_index.put(transaction.customer_id, records)
        if status == "Flagged":
            self.alert_queue.enqueue(transaction)
        self.audit_log.append(
            f"{transaction.timestamp} | Added {transaction.transaction_id} | {status} ({score}/100)"
        )
        return transaction

    def find_transaction(self, transaction_id):
        return self.transaction_index.get(transaction_id.strip())

    def find_customer_transactions(self, customer_id):
        return list(self.customer_index.get(customer_id.strip(), []))

    def flagged_transactions(self):
        return [tx for tx in self.transactions if tx.status == "Flagged"]

    def stats(self):
        return {
            "total": len(self.transactions),
            "flagged": len(self.flagged_transactions()),
            "legitimate": sum(tx.status == "Legitimate" for tx in self.transactions),
            "amount": sum(tx.amount for tx in self.transactions),
        }
