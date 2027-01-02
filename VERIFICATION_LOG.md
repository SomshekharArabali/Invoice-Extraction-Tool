# Verification log

Run: 2027-01-02 13:53. Model: gemini-3.8-flash.

Method: made-up invoices with answers fixed in `make_tests.py` before the run; a script compares fields (descriptions and due dates are not compared).

| File | Expected status | Actual status | Wrong fields |
|---|---|---|---|
| 01_clean.pdf | Checks passed | Checks passed | 0 |
| 02_wrong_total.pdf | Validation failed | Validation failed | 0 |
| 03_no_number.pdf | Needs review | Needs review | 0 |
| 04_two_pages_discount.pdf | Checks passed | Checks passed | 0 |
| 05_ambiguous_date.pdf | Checks passed | Checks passed | 0 |
| 06_tilted_photo.jpg | Needs review | Needs review | 0 |
| 07_poor_scan.png | Needs review | Needs review | 0 |
| 08_duplicate.pdf | Duplicate suspected | Duplicate suspected | 0 |

## Details

### 01_clean.pdf
- No errors or flags.

### 02_wrong_total.pdf
- Flag: Subtotal - discount + tax is 384.00, but total is 438.00.
- Flag: Total (438.00) does not match subtotal (320.00) plus VAT (64.00).

### 03_no_number.pdf
- Flag: Invoice number is missing.

### 04_two_pages_discount.pdf
- No errors or flags.

### 05_ambiguous_date.pdf
- No errors or flags.

### 06_tilted_photo.jpg
- Flag: Scan or image: compare every field with the original.

### 07_poor_scan.png
- Flag: Scan or image: compare every field with the original.

### 08_duplicate.pdf
- No errors or flags.

## Manual check

To be completed by hand: open each file and compare it on screen.
