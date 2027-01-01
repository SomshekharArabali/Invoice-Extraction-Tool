# Questions & Assumptions

| # | Question for the council | My assumption |
|---|---|---|
| 1 | Which country, currency and tax rules apply? | UK: GBP, VAT, dates written day/month/year. |
| 2 | Which payment system is used, and can it import files? | No integration. Approved invoices are exported as CSV. |
| 3 | What counts as a duplicate? | Same vendor and invoice number (ignoring spaces, punctuation and case), or same vendor, total and date. |
| 4 | May invoice data be sent to an external AI service? | Not with real data. This prototype uses made-up invoices only. |
| 5 | Who can approve, and is a second approver needed? | One clerk approves. No logins in this prototype. |
| 6 | Can anything be approved automatically? | No. A person approves every invoice. |
| 7 | Do invoices have to match a purchase order? | No purchase order matching. |
| 8 | How are credit notes handled? | Flagged for human review. |
| 9 | Are there handwritten or non-English invoices? | Printed English only. Anything unreadable is flagged. |
| 10 | How long must records and originals be kept? | Extracted data is stored. Original files are not. |
| 11 | How are changes to supplier bank details checked? | Out of scope, but a serious fraud risk to address next. |