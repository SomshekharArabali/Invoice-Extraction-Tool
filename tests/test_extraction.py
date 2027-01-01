import pymupdf
import pytest

from src.document_reader import Document, DocumentError, read_document
from src.extraction import RawInvoice, extract

TEXT = "Northside Supplies\nInvoice INV-1042\nTotal 1,266.00"


def fake(**changes):
    data = dict(vendor="Northside Supplies", invoice_number="INV-1042",
                invoice_date="2026-12-15", due_date=None, currency="GBP",
                line_items=[], subtotal=None, discount=None, tax=None,
                total="1266.00", evidence=[], concerns=[])
    return lambda document: RawInvoice(**(data | changes))


def fields(text=TEXT, **changes):
    result = extract(Document(b"", "application/pdf", text), fake(**changes))
    return [issue.field for issue in result.issues]


def test_matching_values_raise_nothing():
    assert fields() == []


def test_misread_number_and_total_are_flagged():
    assert fields(invoice_number="INV-104", total="266.00") == ["invoice_number", "total"]


def test_unreadable_date_is_flagged_not_guessed():
    assert fields(invoice_date="03/??/2026") == ["invoice_date"]


def test_scan_always_needs_a_human():
    assert fields(text="") == ["document"]


def test_pdf_text_is_read():
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((72, 72), "INV-1042")
        data = pdf.tobytes()
    assert "INV-1042" in read_document(data).text


@pytest.mark.parametrize("data", [b"", b"hello", b"%PDF broken"])
def test_bad_files_are_rejected(data):
    with pytest.raises(DocumentError):
        read_document(data)
