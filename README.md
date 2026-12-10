# Fraud Detection Mini System (Python GUI + DSA)

A desktop-based educational fraud-monitoring application built with **Python and Tkinter**.
It is a local demonstration system, not a production banking or payment security product.
Project Developers: Abiha & Hamd
## Features
- Graphical dashboard with transaction totals and flagged-transaction count.
- Add transactions through a form (no console interaction required).
- Rule-based risk scoring with readable reasons.
- Search transactions by transaction ID or customer ID.
- Fraud alert queue and chronological audit history.
- Export the transaction register to CSV.
- Persistent local data in `data/transactions.json`.

## Data structures demonstrated
| Data structure | Where it is used | Purpose |
|---|---|---|
| Hash table (separate chaining) | `fraud_detection/hash_table.py` | Fast average-case lookup by transaction ID and customer ID |
| Queue | `fraud_detection/queue_ds.py` | First-in, first-out processing of fraud alerts |
| Singly linked list | `fraud_detection/linked_list.py` | Maintains the audit-event history |
| List + sorting | GUI transaction register | Displays and sorts transaction records |

## Requirements
- Python 3.9 or newer
- Tkinter (normally included with standard Python installations)
- No third-party packages required

## Run the application
1. Extract the ZIP file.
2. Open the extracted `Fraud_Detection_Mini_System` folder in PyCharm or VS Code.
3. Open `app.py`.
4. Run `app.py`.

Alternatively, from a terminal opened in the project folder:
```bash
python app.py
```
The application opens a desktop window. It does not require a terminal for normal use.

## Project structure
```text
Fraud_Detection_Mini_System/
├── app.py                         # GUI entry point
├── fraud_detection/
│   ├── __init__.py
│   ├── models.py                  # Transaction model
│   ├── hash_table.py              # Custom hash table
│   ├── queue_ds.py                # Custom FIFO queue
│   ├── linked_list.py             # Custom singly linked list
│   ├── detector.py                # Fraud scoring rules
│   ├── storage.py                 # JSON persistence and CSV export
│   └── service.py                 # Connects DSA structures and business logic
├── data/
│   └── transactions.json          # Local transaction data (auto-created if absent)
├── docs/
│   └── DESIGN.md                  # Design and algorithm explanation
└── tests/
    └── test_core.py               # Core logic tests
```

## Demo scenario
Try adding several transactions for the same customer, including:
- a transaction above the high-amount threshold,
- three transactions for one customer in a short period,
- a transaction using a high-risk merchant category.

The system flags transactions when its configurable educational rules produce a risk score of 50 or more.

## Important limitations
- The rules are intentionally simple and transparent for a DSA course project.
- It uses synthetic/local data and does not connect to banks, cards, payment gateways, or real customer records.
- A flagged result is an alert for review, not proof that fraud occurred.
