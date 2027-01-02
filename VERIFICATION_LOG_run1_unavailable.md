# Verification log

Run: 2027-01-02 13:36. Model: gemini-3.8-flash.

Method: made-up invoices with answers fixed in `make_tests.py` before the run; a script compares fields (descriptions and due dates are not compared).

| File | Expected status | Actual status | Wrong fields |
|---|---|---|---|
| 01_clean.pdf | Checks passed | Did not run | - |
| 02_wrong_total.pdf | Validation failed | Did not run | - |
| 03_no_number.pdf | Needs review | Did not run | - |
| 04_two_pages_discount.pdf | Checks passed | Did not run | - |
| 05_ambiguous_date.pdf | Checks passed | Did not run | - |
| 06_tilted_photo.jpg | Needs review | Did not run | - |
| 07_poor_scan.png | Needs review | Did not run | - |
| 08_duplicate.pdf | Duplicate suspected | Did not run | - |

## Details

### 01_clean.pdf
- Extraction failed: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'U

### 02_wrong_total.pdf
- Extraction failed: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'U

### 03_no_number.pdf
- Extraction failed: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'U

### 04_two_pages_discount.pdf
- Extraction failed: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'U

### 05_ambiguous_date.pdf
- Extraction failed: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'U

### 06_tilted_photo.jpg
- Extraction failed: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to:

### 07_poor_scan.png
- Extraction failed: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to:

### 08_duplicate.pdf
- Extraction failed: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to:

## Manual check

To be completed by hand: open each file and compare it on screen.
