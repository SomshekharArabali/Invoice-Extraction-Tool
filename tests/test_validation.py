from datetime import date

from src.schemas import Invoice
from src.validation import status, validate

TODAY = date(2027, 1, 1)


def make(**changes):
    data = {
        "vendor": "Northside Office Supplies Ltd", "invoice_number": "INV-1042",
        "invoice_date": "2026-12-15", "due_date": "2027-01-14", "currency": "GBP",
        "line_items": [
            {"description": "Paper", "quantity": "10", "unit_price": "4.50", "amount": "45.00"},
            {"description": "Pens", "quantity": "5", "unit_price": "2.00", "amount": "10.00"},
        ],
        "subtotal": "55.00", "tax": "11.00", "total": "66.00",
    }
    return Invoice(**(data | changes))


def result(invoice):
    return status(validate(invoice, TODAY), [])


def test_clean_invoice_passes():
    assert result(make()) == "Checks passed"


def test_wrong_total_fails():
    assert result(make(total="76.00")) == "Validation failed"


def test_wrong_subtotal_fails():
    assert result(make(subtotal="65.00", total="76.00")) == "Validation failed"


def test_missing_number_needs_review():
    assert result(make(invoice_number=None)) == "Needs review"


def test_discount_is_applied():
    assert result(make(discount="5.00", total="61.00")) == "Checks passed"


def test_due_before_invoice_date_fails():
    assert result(make(due_date="2026-12-01")) == "Validation failed"


def test_future_date_needs_review():
    assert result(make(invoice_date="2027-02-01", due_date=None)) == "Needs review"
