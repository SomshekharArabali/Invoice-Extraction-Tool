"""Checks done by ordinary code, independent of the AI."""
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from src.schemas import Invoice

PENNY = Decimal("0.01")
FAIL = "fail"      # the figures contradict each other
REVIEW = "review"  # something a person needs to look at


@dataclass(frozen=True)
class Issue:
    field: str
    severity: str
    message: str


def _money(value: Decimal) -> Decimal:
    return value.quantize(PENNY, rounding=ROUND_HALF_UP)


def _differs(a: Decimal, b: Decimal) -> bool:
    return abs(_money(a) - _money(b)) > PENNY


def validate(invoice: Invoice, today: date | None = None) -> list[Issue]:
    today = today or date.today()
    issues: list[Issue] = []

    def add(field: str, severity: str, message: str) -> None:
        issues.append(Issue(field, severity, message))

    for name in ("vendor", "invoice_number", "invoice_date", "currency",
                 "subtotal", "tax", "total"):
        value = getattr(invoice, name)
        if value is None or (isinstance(value, str) and not value.strip()):
            add(name, REVIEW, f"{name.replace('_', ' ').capitalize()} is missing.")

    if not invoice.line_items:
        add("line_items", REVIEW, "No line items found.")

    for n, item in enumerate(invoice.line_items, start=1):
        if item.quantity is None or item.unit_price is None or item.amount is None:
            add("line_items", REVIEW, f"Line {n} is incomplete.")
        elif _differs(item.quantity * item.unit_price, item.amount):
            add("line_items", FAIL,
                f"Line {n}: {item.quantity} x {item.unit_price} is not {item.amount}.")

    amounts = [item.amount for item in invoice.line_items]
    if amounts and None not in amounts and invoice.subtotal is not None:
        expected = sum(amounts, Decimal("0"))
        if _differs(expected, invoice.subtotal):
            add("subtotal", FAIL,
                f"Lines add up to {_money(expected)}, but subtotal is {invoice.subtotal}.")

    if None not in (invoice.subtotal, invoice.tax, invoice.total):
        discount = invoice.discount or Decimal("0")
        expected = invoice.subtotal - discount + invoice.tax
        if _differs(expected, invoice.total):
            add("total", FAIL,
                f"Subtotal - discount + tax is {_money(expected)}, "
                f"but total is {invoice.total}.")

    if invoice.total is not None and invoice.total <= 0:
        add("total", REVIEW, "Total is zero or negative (possible credit note).")

    if invoice.invoice_date:
        if invoice.invoice_date > today:
            add("invoice_date", REVIEW, "Invoice date is in the future.")
        if invoice.due_date and invoice.due_date < invoice.invoice_date:
            add("due_date", FAIL, "Due date is before the invoice date.")

    return issues


def status(issues: list[Issue], duplicates: list[str]) -> str:
    """Most serious result wins. None of these authorises payment."""
    if duplicates:
        return "Duplicate suspected"
    if any(i.severity == FAIL for i in issues):
        return "Validation failed"
    if issues:
        return "Needs review"
    return "Checks passed"
