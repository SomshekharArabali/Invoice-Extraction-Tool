from src.review import approval_block, build_invoice, to_csv
from src.validation import FAIL, Issue

HEADER = {"vendor": "Northside", "invoice_number": "INV-1", "total": "10.00"}


def block(issues=(), duplicates=(), confirmed=False, reason="", header=HEADER):
    invoice, errors = build_invoice(header, [])
    return approval_block(invoice, errors, list(issues), list(duplicates), confirmed, reason)


def test_clean_invoice_can_be_approved():
    assert block() is None


def test_bad_number_blocks():
    assert block(header=HEADER | {"total": "1,000.00"})


def test_contradiction_blocks_even_if_confirmed():
    assert block(issues=[Issue("total", FAIL, "x")], confirmed=True)


def test_duplicate_needs_a_reason():
    assert block(duplicates=["d"])
    assert block(duplicates=["d"], reason="Second delivery, checked") is None


def test_blank_table_rows_are_ignored():
    invoice, errors = build_invoice(HEADER, [{"description": None, "amount": float("nan")}])
    assert invoice.line_items == [] and errors == []


def test_csv_neutralises_formulas():
    invoice, _ = build_invoice(HEADER | {"vendor": "=HYPERLINK(1)"}, [])
    assert "'=HYPERLINK" in to_csv([(invoice, "", "2027-01-01")])
