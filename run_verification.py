"""Runs every test invoice through the real AI and writes VERIFICATION_LOG.md."""
import json
import os
import sys
import tempfile
import time
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from dotenv import load_dotenv

from src.document_reader import read_document
from src.duplicates import InvoiceStore
from src.extraction import DEFAULT_MODEL, ExtractionError, extract
from src.validation import status, validate

LOG = Path("VERIFICATION_LOG.md")


def norm(value):
    return None if value in (None, "") else Decimal(str(value))


def differences(invoice, truth):
    got = invoice.model_dump(mode="json")
    wrong = []
    for field, want in truth.items():
        have = got[field]
        if field == "line_items":
            have = [[norm(i[k]) for k in ("quantity", "unit_price", "amount")] for i in have]
            want = [[norm(v) for v in row] for row in want]
        elif field in ("subtotal", "discount", "tax", "total"):
            have, want = norm(have), norm(want)
        elif field == "vendor":
            have, want = (have or "").casefold(), want.casefold()
        if have != want:
            wrong.append(f"{field}: expected {truth[field]}, got {got[field]}")
    return wrong


def main(call=None):
    if LOG.exists():
        sys.exit("VERIFICATION_LOG.md exists. Rename it first so no notes are lost.")
    load_dotenv(override=True)
    rows, details = [], []
    with tempfile.TemporaryDirectory() as folder:
        store = InvoiceStore(os.path.join(folder, "test.db"))
        for c in json.loads(Path("samples/expected.json").read_text()):
            print("Testing", c["file"])
            try:
                document = read_document((Path("samples") / c["file"]).read_bytes())
                result = extract(document, call) if call else extract(document)
            except ExtractionError as error:
                rows.append(f"| {c['file']} | {c['expect']} | Did not run | - |")
                details.append(f"### {c['file']}\n- {str(error)[:200]}")
                continue
            issues = validate(result.invoice) + result.issues
            actual = status(issues, store.find_duplicates(result.invoice))
            wrong = differences(result.invoice, c["truth"])
            store.save(result.invoice)
            rows.append(f"| {c['file']} | {c['expect']} | {actual} | {len(wrong)} |")
            notes = [f"Wrong: {w}" for w in wrong] + [f"Flag: {i.message}" for i in issues]
            details.append(f"### {c['file']}\n" + "\n".join(f"- {n}" for n in notes or ["No errors or flags."]))
            if not call:
                time.sleep(10)  # stay within free-tier rate limits

    LOG.write_text("\n".join([
        "# Verification log", "",
        f"Run: {datetime.now():%Y-%m-%d %H:%M}. Model: {os.environ.get('GEMINI_MODEL', DEFAULT_MODEL)}.", "",
        "Method: made-up invoices with answers fixed in `make_tests.py` before the run; "
        "a script compares fields (descriptions and due dates are not compared).", "",
        "| File | Expected status | Actual status | Wrong fields |", "|---|---|---|---|", *rows,
        "", "## Details", "", "\n\n".join(details),
        "", "## Manual check", "", "To be completed by hand: open each file and compare it on screen.",
    ]) + "\n", encoding="utf-8")
    print("Wrote", LOG)


if __name__ == "__main__":
    main()
