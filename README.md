# Invoice Checker: Somashekhar Arabali

## The problem, in my words

A city council's accounts team receives hundreds of supplier invoices every week. Manually entering invoice details is time-consuming and can lead to incorrect entries or duplicate payments.

The goal of this project is to build a small web application that extracts structured information from invoices, validates what it can, flags potential issues, and helps a clerk decide whether an invoice is ready for approval or requires further review.

The key design principle is that **AI extracts the information, deterministic code checks it, and a human makes the final decision.**

## Questions I asked (and the answers), and questions I'd still ask

I did not have access to the council's actual workflows or answers to my questions. I documented the questions that would need to be answered before using this system in a real payment process.

These include how invoices are currently processed, how previously paid invoices are identified, what makes an invoice acceptable, which document formats are common, and what data protection requirements apply.

See [QUESTIONS_AND_ASSUMPTIONS.md](QUESTIONS_AND_ASSUMPTIONS.md) for the full list and the assumptions used to build the prototype.

## Assumptions I made

To keep the prototype focused and testable, I made the following assumptions:

- Invoices follow UK conventions, use GBP, include VAT where applicable, and use day/month/year date formats.
- Invoices are printed in English and uploaded as PDFs or supported image formats.
- Only fictional invoice data is used for development and testing.
- Every invoice requires human review and approval; the application does not initiate payments.
- Duplicate detection is limited to records available within the application.
- The application is a prototype, not a production-ready financial system.

The full assumptions and their implications are documented in `QUESTIONS_AND_ASSUMPTIONS.md`.

## What I built and how to run it

Invoice Checker is a Streamlit web application that combines AI-based invoice extraction with deterministic validation and human-controlled approval.

### How it works

1. **Upload:** The clerk uploads an invoice as a PDF or supported image.
2. **Extract:** Gemini extracts the vendor, invoice number, dates, line items, amounts, VAT and total.
3. **Cross-check:** For digital PDFs, selected extracted fields are compared against text read directly from the PDF.
4. **Validate:** Ordinary Python code checks required fields, arithmetic, date consistency and other validation rules.
5. **Check duplicates:** The application compares invoices against its available records to identify potential duplicates.
6. **Review and approve:** The clerk sees the extracted information, warnings and validation status. Approval is controlled by explicit rules rather than the AI's confidence alone.

### Invoice statuses

| Status | Meaning | Approval behaviour |
|---|---|---|
| Checks passed | No configured validation checks failed | Clerk can approve |
| Needs review | Information is missing, unclear or requires human verification | Clerk must confirm the warnings were reviewed |
| Validation failed | Figures or dates contradict configured validation rules | Approval is blocked |
| Duplicate suspected | A matching invoice or a combination of identifying fields suggests a duplicate | A documented reason is required |

### Key design decisions

- **Separate extraction from validation:** AI is used to interpret documents; deterministic code performs arithmetic and rule-based checks.
- **Use decimal arithmetic:** Monetary calculations use decimal values rather than binary floating-point arithmetic.
- **Cross-check digital PDFs:** Selected fields are compared with the PDF's extracted text to catch potential AI extraction errors.
- **Treat scanned documents more cautiously:** Gemini reads supported scans and images directly. Since there is no independent text extraction source for cross-checking, these invoices require human review.
- **Provide a manual fallback:** If AI extraction is unavailable, the clerk can enter the details manually.
- **Require human oversight:** The application does not treat successful extraction as proof that an invoice is genuine or unpaid.

### Run locally

Requirements: Python 3.12.

```bash
git clone https://github.com/SomshekharArabali/Invoice-Extraction-Tool
cd Invoice-Extraction-Tool

pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your-api-key
```

Optionally configure the model:

```env
GEMINI_MODEL=your-supported-model-name
```

Start the application:

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal.

Never commit `.env` or expose API keys in the repository. Keep real supplier invoices out of this prototype.

### Known limits

- Passing validation checks does not establish that an invoice is genuine, authorised or unpaid.
- Arithmetic checks cannot detect every extraction error.
- Duplicate detection only covers records available to this application. Differences in supplier names or invoice formatting can cause missed matches.
- SQLite records may not persist reliably across restarts on hosting platforms with ephemeral storage.
- The prototype has no authentication, user roles or comprehensive audit trail.
- AI availability, rate limits and API quotas can affect extraction.
- The privacy and data-use terms of the selected AI service must be reviewed before processing confidential invoices. Do not upload real invoices to this prototype.

## How I checked it works

I used two complementary approaches: automated tests for application logic and end-to-end checks using the actual AI model.

### Automated tests

- Created 25 automated tests covering validation, duplicate detection, file reading, cross-checking and approval rules.
- Replaced the AI component with a controlled stand-in in these tests so that application logic could be tested without depending on API availability.
- Used these tests to check expected behaviour, including validation failures and approval restrictions.

### AI extraction verification

- Tested eight fictional invoices using the actual Gemini model configured for the project.
- All eight returned the expected status, with no incorrect fields among the fields compared by the verification script.
- Descriptions and due dates were not compared automatically, so these results do not establish their accuracy.
- The test documents were computer-generated and cleaner than many real-world invoices.

### Handling service failures

The first verification run did not produce usable results: five requests failed with HTTP 503 service-busy errors, and three failed with HTTP 429 quota errors.

I recorded this separately in `VERIFICATION_LOG_run1_unavailable.md` rather than presenting failed requests as successful tests.

The successful run is documented in `VERIFICATION_LOG.md`.

These results demonstrate that the tested cases worked under the conditions described. They do not establish production-level accuracy or reliability.

## How I used AI tools

I used ChatGPT and Claude at different stages of development, with a specification-driven workflow.

### 1. Planning and problem analysis — ChatGPT

I used ChatGPT to break down the challenge, identify the core requirements, explore design choices, consider edge cases and plan the application architecture.

This helped me define the expected workflow, validation rules, approval behaviour, testing strategy and project deliverables before implementation.

### 2. Specification — ChatGPT

I consolidated the planned behaviour into a specification file that described what the application should do, its constraints, expected behaviour and acceptance criteria.

The specification served as the reference for implementation and helped keep the project focused on the actual requirements rather than adding unnecessary features.

### 3. Implementation — Claude

I provided the specification to Claude and used it to assist with implementation, test creation, fictional test invoices, debugging and documentation.

Rather than treating generated code as automatically correct, I checked the implementation against the specification throughout development.

### 4. Step-by-step verification — my responsibility

At each stage, I checked whether the relevant part of the workflow behaved as expected before moving on. This included document upload and reading, AI extraction, validation, duplicate detection, approval rules and error handling.

I also ran the automated tests, performed extraction checks using the actual model, recorded service failures and verified the application during deployment.

### 5. Limitations and lessons learned

The initial implementation had an issue loading the `.env` configuration. The first full AI verification run was also affected by model availability and quota errors. These issues reinforced the importance of checking configuration, testing failure paths and distinguishing application bugs from external service failures.

AI tools accelerated planning, implementation and debugging, but the output still required verification. The final submission includes the observed test results and known limitations rather than claiming that the system is error-free.

## What I'd do next with more time

- Use a persistent production-grade database and add authentication, role-based access and an audit trail.
- Test against a larger, diverse collection of invoices, including low-quality scans, unusual layouts, handwritten fields and multi-page documents.
- Compare invoices against purchase orders, supplier records and payment history.
- Add checks for changed supplier bank details and other high-risk payment scenarios.
- Introduce confidence indicators tied to evidence and field-level verification, rather than relying on a single overall AI confidence score.
- Add batch processing, structured monitoring, retry controls and more robust handling of API failures.
- Review data protection, retention, access control and deployment requirements before using real financial data.

## Demo

https://drive.google.com/file/d/19hfpUPAJtf77uc2hLExuvQrYyrHCpq5Z/view?usp=sharing

