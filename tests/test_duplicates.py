import pytest

from src.duplicates import InvoiceStore
from src.schemas import Invoice

BASE = {"vendor": "Northside Supplies Ltd", "invoice_number": "INV-1042",
        "invoice_date": "2026-12-15", "currency": "GBP", "total": "66.00"}


@pytest.fixture
def store(tmp_path):
    s = InvoiceStore(str(tmp_path / "test.db"))
    s.save(Invoice(**BASE))
    return s


def check(store, **changes):
    return store.find_duplicates(Invoice(**(BASE | changes)))


def test_reformatted_number_is_caught(store):
    assert check(store, vendor="NORTHSIDE SUPPLIES LIMITED", invoice_number="inv 1042")


def test_same_total_and_date_is_caught(store):
    assert check(store, invoice_number="INV-9999")


def test_same_number_other_vendor_is_not_duplicate(store):
    assert not check(store, vendor="Southside Supplies")


def test_different_invoice_is_not_duplicate(store):
    assert not check(store, invoice_number="INV-1043", total="70.00")
