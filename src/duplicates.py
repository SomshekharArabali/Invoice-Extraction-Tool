"""Duplicate detection against invoices already recorded in SQLite."""
import re
import sqlite3
from contextlib import closing
from decimal import Decimal

from src.schemas import Invoice

COMPANY_SUFFIXES = {"ltd", "limited", "plc", "llp"}


def normalise_vendor(name: str | None) -> str:
    words = re.findall(r"[^\W_]+", (name or "").casefold())
    return "".join(w for w in words if w not in COMPANY_SUFFIXES)


def normalise_number(number: str | None) -> str:
    return "".join(re.findall(r"[^\W_]+", (number or "").casefold()))


def _total_key(total: Decimal | None) -> str:
    return "" if total is None else f"{total:.2f}"


def _keys(invoice: Invoice) -> tuple[str, str, str, str, str]:
    return (
        normalise_vendor(invoice.vendor),
        normalise_number(invoice.invoice_number),
        _total_key(invoice.total),
        invoice.invoice_date.isoformat() if invoice.invoice_date else "",
        (invoice.currency or "").strip().upper(),
    )


class InvoiceStore:
    def __init__(self, path: str = "invoices.db"):
        self.path = path
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS invoices ("
                "id INTEGER PRIMARY KEY, vendor TEXT, number TEXT, total TEXT, "
                "invoice_date TEXT, currency TEXT, data TEXT NOT NULL, "
                "note TEXT, approved_at TEXT DEFAULT CURRENT_TIMESTAMP)"
            )

    def find_duplicates(self, invoice: Invoice) -> list[str]:
        vendor, number, total, day, currency = _keys(invoice)
        if not vendor:
            return []
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute(
                "SELECT id, number, total, invoice_date, currency "
                "FROM invoices WHERE vendor = ?", (vendor,)
            ).fetchall()

        found = []
        for row_id, old_number, old_total, old_day, old_currency in rows:
            if number and number == old_number:
                found.append(f"Record {row_id}: same vendor and invoice number.")
            elif total and day and (total, day, currency) == (old_total, old_day, old_currency):
                found.append(f"Record {row_id}: same vendor, total and date.")
        return found

    def save(self, invoice: Invoice, note: str = "") -> None:
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(
                "INSERT INTO invoices (vendor, number, total, invoice_date, currency, data, note) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (*_keys(invoice), invoice.model_dump_json(), note),
            )

    def approved(self) -> list[tuple[Invoice, str, str]]:
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute("SELECT data, note, approved_at FROM invoices ORDER BY id").fetchall()
        return [(Invoice.model_validate_json(d), n or "", t) for d, n, t in rows]
