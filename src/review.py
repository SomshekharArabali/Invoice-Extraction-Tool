"""Review rules used by the screen, kept apart so they can be tested."""
import csv
import io
from datetime import date
from decimal import Decimal, InvalidOperation

from src.schemas import Invoice, LineItem
from src.validation import FAIL, Issue

HEADER_FIELDS = ("vendor", "invoice_number", "invoice_date", "due_date",
                 "currency", "subtotal", "discount", "tax", "total")
LINE_FIELDS = ("description", "quantity", "unit_price", "amount")


def _clean(value) -> str:
    # Empty table cells can arrive as None or NaN (NaN is not equal to itself).
    return "" if value is None or value != value else str(value).strip()


def build_invoice(header: dict, lines: list[dict]) -> tuple[Invoice, list[str]]:
    """Turn what is typed on screen into an Invoice, listing anything unusable."""
    errors: list[str] = []

    def convert(label, value, converter):
        text = _clean(value)
        if not text:
            return None
        try:
            result = converter(text)
            if isinstance(result, Decimal) and not result.is_finite():
                raise ValueError
            return result
        except (ValueError, InvalidOperation):
            errors.append(f"{label}: '{text}' is not valid.")
            return None

    values = {f: _clean(header.get(f)) or None for f in ("vendor", "invoice_number", "currency")}
    for f in ("invoice_date", "due_date"):
        values[f] = convert(f, header.get(f), date.fromisoformat)
    for f in ("subtotal", "discount", "tax", "total"):
        values[f] = convert(f, header.get(f), Decimal)

    items = []
    for n, row in enumerate(lines, start=1):
        if not any(_clean(row.get(f)) for f in LINE_FIELDS):
            continue
        items.append(LineItem(
            description=_clean(row.get("description")) or None,
            **{f: convert(f"Line {n} {f}", row.get(f), Decimal) for f in LINE_FIELDS[1:]},
        ))
    return Invoice(**values, line_items=items), errors


def approval_block(invoice: Invoice, errors: list[str], issues: list[Issue],
                   duplicates: list[str], confirmed: bool, reason: str) -> str | None:
    """Why approval is not allowed yet, or None if it is."""
    if errors:
        return "Correct the invalid values."
    if not (invoice.vendor and invoice.invoice_number and invoice.total is not None):
        return "Vendor, invoice number and total are required."
    if any(i.severity == FAIL for i in issues):
        return "The figures contradict each other. Correct any misread value, or query the supplier."
    if issues and not confirmed:
        return "Tick the box to confirm you checked the warnings."
    if duplicates and len(reason.strip()) < 10:
        return "Possible duplicate. Give a reason of at least 10 characters to override."
    return None


def to_csv(records: list[tuple[Invoice, str, str]]) -> str:
    def safe(value):
        text = "" if value is None else str(value)
        # Stop spreadsheet programs running supplier text as a formula.
        return "'" + text if text.startswith(("=", "+", "@", "\t", "\r")) else text

    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow([*HEADER_FIELDS, "approved_at_utc", "note"])
    for invoice, note, approved_at in records:
        writer.writerow([safe(getattr(invoice, f)) for f in HEADER_FIELDS]
                        + [approved_at, safe(note)])
    return out.getvalue()
