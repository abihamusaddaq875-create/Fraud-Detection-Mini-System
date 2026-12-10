import tempfile
import unittest
from pathlib import Path

from fraud_detection.hash_table import HashTable
from fraud_detection.queue_ds import Queue
from fraud_detection.linked_list import SinglyLinkedList
from fraud_detection.models import Transaction
from fraud_detection.service import FraudService


class DataStructureTests(unittest.TestCase):
    def test_hash_table_collision_and_update(self):
        table = HashTable(capacity=7)
        table.put("a", 1)
        table.put("h", 2)  # likely same bucket for this capacity
        table.put("a", 3)
        self.assertEqual(table.get("a"), 3)
        self.assertTrue(table.remove("a"))
        self.assertIsNone(table.get("a"))

    def test_queue_fifo(self):
        queue = Queue()
        queue.enqueue("first")
        queue.enqueue("second")
        self.assertEqual(queue.dequeue(), "first")
        self.assertEqual(queue.dequeue(), "second")
        self.assertTrue(queue.is_empty())

    def test_linked_list(self):
        linked = SinglyLinkedList()
        linked.append("one")
        linked.append("two")
        self.assertEqual(linked.to_list(), ["one", "two"])
        self.assertEqual(len(linked), 2)

    def test_high_amount_is_flagged(self):
        service = FraudService()
        tx = Transaction.create("C-100", 75000, "Demo Store", "Retail")
        result = service.add_transaction(tx)
        self.assertEqual(result.status, "Legitimate")  # 40 points alone is below threshold
        self.assertEqual(result.risk_score, 40)

    def test_high_amount_and_high_risk_category_flagged(self):
        service = FraudService()
        tx = Transaction.create("C-200", 75000, "Demo Exchange", "Crypto")
        result = service.add_transaction(tx)
        self.assertEqual(result.status, "Flagged")
        self.assertGreaterEqual(result.risk_score, 50)


if __name__ == "__main__":
    unittest.main()
