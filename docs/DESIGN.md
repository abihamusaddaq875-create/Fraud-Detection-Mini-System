# System Design and DSA Explanation

## High-level workflow

```text
             +----------------------+
             | Tkinter GUI           |
             | Add / Search / View   |
             +-----------+----------+
                         |
                         v
             +----------------------+
             | FraudService          |
             +---+--------+---------+
                 |        |
        +--------+        +----------------+
        v                                  v
+---------------+                  +------------------+
| Fraud Detector|                  | Data Structures  |
| Rules + Score |                  | Hash / Queue /   |
+-------+-------+                  | Linked List      |
        |                          +------------------+
        v                                  |
+---------------+                          v
| Transaction   |                 +------------------+
| status/result |                 | JSON Persistence |
+---------------+                 | and CSV Export   |
                                  +------------------+
```

## Detection rules
1. Amount at or above 50,000: add 40 points.
2. Category is Crypto, Gift Cards, or Wire Transfer: add 35 points.
3. At least three transactions for the same customer within five minutes: add 30 points.
4. Risk score is capped at 100. A score of 50 or more is marked **Flagged**.

The rules are deliberately simple so they can be explained and tested in a DSA presentation. A flagged transaction is not automatically confirmed fraud.

## Data structure operations and complexity
- **Hash table:** average `O(1)` insert/search, worst case `O(n)` when many keys collide. Separate chaining handles collisions.
- **Queue:** enqueue is amortized `O(1)`; dequeue is `O(1)` with a front pointer. Alerts retain first-in, first-out order.
- **Singly linked list:** append is `O(1)` because a tail pointer is maintained; traversal is `O(n)`.
- **Transaction table:** displaying all records is `O(n)`; sorting/filtering can be added as a further extension.

## Persistence
`data/transactions.json` stores transaction records. The application loads it on startup and saves each new transaction. CSV export is available from the GUI.
