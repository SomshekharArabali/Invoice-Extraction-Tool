"""Usage: python try_extract.py path/to/invoice.pdf"""
import sys
from pathlib import Path

from src.document_reader import read_document
from src.extraction import extract
from src.validation import status, validate

result = extract(read_document(Path(sys.argv[1]).read_bytes()))
issues = validate(result.invoice) + result.issues
print(result.invoice.model_dump_json(indent=2))
print("\nStatus (duplicates not checked):", status(issues, []))
for issue in issues:
    print("-", issue.field, ":", issue.message)
