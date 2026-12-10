"""Tkinter graphical user interface."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timezone

from .models import Transaction
from .service import FraudService
from .storage import Storage


class FraudDetectionApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Fraud Detection Mini System")
        self.geometry("1120x740")
        self.minsize(900, 620)
        self.configure(bg="#f3f6fb")

        self.storage = Storage()
        try:
            transactions = self.storage.load()
        except ValueError as exc:
            messagebox.showerror("Data file error", str(exc))
            transactions = []
        self.service = FraudService(transactions)

        self._build_ui()
        self.refresh_all()

    def _build_ui(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=27, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("TButton", font=("Segoe UI", 9), padding=7)
        style.configure("TLabel", font=("Segoe UI", 9))

        header = tk.Frame(self, bg="#172b4d", height=76)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="FRAUD DETECTION MINI SYSTEM",
                 bg="#172b4d", fg="white", font=("Segoe UI", 19, "bold")).pack(
                     anchor="w", padx=24, pady=(13, 0))
        tk.Label(header, text="Transaction monitoring • Risk scoring • DSA implementation",
                 bg="#172b4d", fg="#c8d6e5", font=("Segoe UI", 9)).pack(
                     anchor="w", padx=26)

        body = ttk.Frame(self, padding=16)
        body.pack(fill="both", expand=True)

        cards = ttk.Frame(body)
        cards.pack(fill="x", pady=(0, 12))
        self.stat_vars = {
            "total": tk.StringVar(value="0"),
            "flagged": tk.StringVar(value="0"),
            "legitimate": tk.StringVar(value="0"),
            "amount": tk.StringVar(value="0.00"),
        }
        for title, key in [("TOTAL TRANSACTIONS", "total"), ("FLAGGED", "flagged"),
                           ("LEGITIMATE", "legitimate"), ("TOTAL VALUE", "amount")]:
            card = tk.Frame(cards, bg="white", highlightbackground="#dce3ed",
                            highlightthickness=1, padx=15, pady=10)
            card.pack(side="left", fill="x", expand=True, padx=(0, 9))
            tk.Label(card, text=title, bg="white", fg="#68778d",
                     font=("Segoe UI", 8, "bold")).pack(anchor="w")
            tk.Label(card, textvariable=self.stat_vars[key], bg="white", fg="#172b4d",
                     font=("Segoe UI", 18, "bold")).pack(anchor="w", pady=(4, 0))

        toolbar = ttk.Frame(body)
        toolbar.pack(fill="x", pady=(0, 9))
        ttk.Button(toolbar, text="Add Transaction", command=self.open_add_dialog).pack(side="left")
        ttk.Button(toolbar, text="Export CSV", command=self.export_csv).pack(side="left", padx=7)
        ttk.Button(toolbar, text="Refresh", command=self.refresh_all).pack(side="left")
        ttk.Label(toolbar, text="Search by transaction ID or customer ID:").pack(side="left", padx=(18, 5))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=24)
        search_entry.pack(side="left")
        search_entry.bind("<Return>", lambda _event: self.search_records())
        ttk.Button(toolbar, text="Search", command=self.search_records).pack(side="left", padx=5)
        ttk.Button(toolbar, text="Show All", command=self.refresh_transactions).pack(side="left")

        content = ttk.Frame(body)
        content.pack(fill="both", expand=True)
        left = ttk.Frame(content)
        left.pack(side="left", fill="both", expand=True)
        right = ttk.Frame(content, width=290)
        right.pack(side="right", fill="y", padx=(12, 0))
        right.pack_propagate(False)

        ttk.Label(left, text="TRANSACTION REGISTER", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 6))
        columns = ("id", "customer", "amount", "merchant", "category", "status", "risk")
        self.tree = ttk.Treeview(left, columns=columns, show="headings", height=16)
        headings = {"id": "Transaction ID", "customer": "Customer", "amount": "Amount",
                    "merchant": "Merchant", "category": "Category", "status": "Status", "risk": "Risk"}
        widths = {"id": 125, "customer": 90, "amount": 85, "merchant": 110,
                  "category": 95, "status": 85, "risk": 55}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="w")
        self.tree.tag_configure("flagged", foreground="#b42318")
        self.tree.tag_configure("legitimate", foreground="#18794e")
        scrollbar = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self.show_selected_details)

        ttk.Label(right, text="SELECTED TRANSACTION", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.details = tk.Text(right, height=13, wrap="word", font=("Segoe UI", 9),
                               bg="white", relief="solid", bd=1, padx=9, pady=8)
        self.details.pack(fill="x", pady=(6, 14))
        self.details.insert("1.0", "Select a transaction to view its risk assessment.")
        self.details.configure(state="disabled")

        ttk.Label(right, text="FRAUD ALERT QUEUE (FIFO)", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.alert_list = tk.Listbox(right, height=8, font=("Segoe UI", 9),
                                     bg="white", relief="solid", bd=1)
        self.alert_list.pack(fill="x", pady=(6, 14))
        ttk.Label(right, text="RECENT AUDIT EVENTS", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.audit_list = tk.Listbox(right, height=7, font=("Segoe UI", 8),
                                     bg="white", relief="solid", bd=1)
        self.audit_list.pack(fill="both", expand=True, pady=(6, 0))

        footer = tk.Label(self, text="Educational prototype • A flagged transaction requires human review",
                          bg="#e8eef6", fg="#52637a", font=("Segoe UI", 8), anchor="w", padx=18, pady=6)
        footer.pack(fill="x")

    def refresh_all(self):
        self.refresh_stats()
        self.refresh_transactions()
        self.refresh_side_panels()

    def refresh_stats(self):
        stats = self.service.stats()
        self.stat_vars["total"].set(str(stats["total"]))
        self.stat_vars["flagged"].set(str(stats["flagged"]))
        self.stat_vars["legitimate"].set(str(stats["legitimate"]))
        self.stat_vars["amount"].set(f"{stats['amount']:,.2f}")

    def refresh_transactions(self, records=None):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for tx in records if records is not None else reversed(self.service.transactions):
            tag = "flagged" if tx.status == "Flagged" else "legitimate"
            self.tree.insert("", "end", iid=tx.transaction_id, values=(
                tx.transaction_id, tx.customer_id, f"{tx.amount:,.2f}",
                tx.merchant, tx.category, tx.status, f"{tx.risk_score}/100"
            ), tags=(tag,))

    def refresh_side_panels(self):
        self.alert_list.delete(0, "end")
        for tx in self.service.alert_queue.to_list():
            self.alert_list.insert("end", f"{tx.transaction_id} | {tx.customer_id} | {tx.risk_score}/100")
        self.audit_list.delete(0, "end")
        for event in reversed(self.service.audit_log.to_list()[-12:]):
            self.audit_list.insert("end", event)

    def search_records(self):
        query = self.search_var.get().strip()
        if not query:
            self.refresh_transactions()
            return
        tx = self.service.find_transaction(query)
        if tx:
            records = [tx]
        else:
            records = self.service.find_customer_transactions(query)
        self.refresh_transactions(records)
        if not records:
            messagebox.showinfo("Search", "No matching transaction or customer was found.")

    def show_selected_details(self, _event=None):
        selected = self.tree.selection()
        if not selected:
            return
        tx = self.service.find_transaction(selected[0])
        if tx is None:
            return
        text = (
            f"Transaction: {tx.transaction_id}\n"
            f"Customer: {tx.customer_id}\n"
            f"Amount: {tx.amount:,.2f}\n"
            f"Merchant: {tx.merchant}\n"
            f"Category: {tx.category}\n"
            f"Time: {tx.timestamp}\n\n"
            f"Status: {tx.status}\n"
            f"Risk score: {tx.risk_score}/100\n\n"
            f"Assessment:\n{tx.reasons}"
        )
        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("1.0", text)
        self.details.configure(state="disabled")

    def open_add_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title("Add New Transaction")
        dialog.geometry("410x370")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        frame = ttk.Frame(dialog, padding=18)
        frame.pack(fill="both", expand=True)

        fields = [
            ("Customer ID", "customer"),
            ("Amount", "amount"),
            ("Merchant", "merchant"),
            ("Category", "category"),
        ]
        entries = {}
        for row, (label, key) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=8)
            entry = ttk.Entry(frame, width=29)
            entry.grid(row=row, column=1, sticky="ew", pady=8)
            entries[key] = entry
        entries["category"].insert(0, "Retail")
        ttk.Label(frame, text="Examples: Retail, Crypto, Gift Cards, Wire Transfer",
                  foreground="#68778d").grid(row=4, column=0, columnspan=2, sticky="w", pady=(2, 10))

        def submit():
            customer = entries["customer"].get().strip()
            merchant = entries["merchant"].get().strip()
            category = entries["category"].get().strip()
            try:
                amount = float(entries["amount"].get().strip())
                if not customer or not merchant or not category:
                    raise ValueError("All fields are required.")
                if amount <= 0:
                    raise ValueError("Amount must be greater than zero.")
                if amount > 1_000_000_000:
                    raise ValueError("Amount is too large for this demo.")
                tx = Transaction.create(customer, amount, merchant, category)
                self.service.add_transaction(tx)
                self.storage.save(self.service.transactions)
                self.refresh_all()
                dialog.destroy()
                messagebox.showinfo("Transaction assessed",
                                    f"{tx.transaction_id}\nStatus: {tx.status}\n"
                                    f"Risk score: {tx.risk_score}/100\n\n{tx.reasons}")
            except ValueError as exc:
                messagebox.showerror("Invalid transaction", str(exc), parent=dialog)

        ttk.Button(frame, text="Assess & Save Transaction", command=submit).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(14, 0))
        frame.columnconfigure(1, weight=1)
        entries["customer"].focus_set()

    def export_csv(self):
        if not self.service.transactions:
            messagebox.showinfo("Export", "There are no transactions to export.")
            return
        destination = filedialog.asksaveasfilename(
            title="Export transaction register", defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")], initialfile="fraud_transactions.csv"
        )
        if not destination:
            return
        try:
            self.storage.export_csv(self.service.transactions, destination)
            messagebox.showinfo("Export complete", f"CSV saved to:\n{destination}")
        except OSError as exc:
            messagebox.showerror("Export failed", str(exc))


if __name__ == "__main__":
    FraudDetectionApp().mainloop()
