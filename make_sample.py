"""Creates one made-up invoice for a first try."""
from pathlib import Path

import pymupdf

LINES = """Northside Office Supplies Ltd
Invoice number: INV-1042
Invoice date: 15/12/2026
Due date: 14/01/2027
Currency: GBP

Printer paper    10 x 4.50    45.00
Pens              5 x 2.00    10.00

Subtotal    55.00
VAT         11.00
Total       66.00"""

Path("samples").mkdir(exist_ok=True)
with pymupdf.open() as pdf:
    pdf.new_page().insert_text((72, 72), LINES, fontsize=12)
    pdf.save("samples/clean.pdf")
print("Created samples/clean.pdf")
