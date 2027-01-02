"""Clerk's review screen. Run with: streamlit run app.py"""
import hashlib
import os
import pandas as pd
import pymupdf
import streamlit as st
from dotenv import load_dotenv

from src.document_reader import DocumentError, read_document
from src.duplicates import InvoiceStore
from src.extraction import ExtractionError, cross_check, extract
from src.review import (HEADER_FIELDS, LINE_FIELDS, approval_block, build_invoice,
                        to_csv)
from src.schemas import Invoice
from src.validation import REVIEW, Issue, status, validate

load_dotenv(override=True)
st.set_page_config(page_title="Invoice checker", layout="wide")
try:
    for name in ("GEMINI_API_KEY", "GEMINI_MODEL"):
        if name in st.secrets:
            os.environ[name] = st.secrets[name]
except FileNotFoundError:
    pass  # no secrets file locally, so .env is used
store = InvoiceStore()

st.title("Invoice checker")
st.warning("Demo only: use made-up invoices. 'Read with AI' sends the file to Google.")

records = store.approved()
st.sidebar.write(f"Approved invoices: {len(records)}")
if records:
    st.sidebar.download_button("Download approved as CSV", to_csv(records), "approved.csv")

upload = st.file_uploader("Upload an invoice", type=["pdf", "png", "jpg", "jpeg"])
if not upload:
    st.stop()
try:
    document = read_document(upload.getvalue())
except DocumentError as error:
    st.error(str(error))
    st.stop()

key = hashlib.sha256(document.data).hexdigest()[:16]
if st.session_state.get("file") != key:
    st.session_state.file = key
    st.session_state.pop("draft", None)
    st.session_state.pop("done", None)

left, right = st.columns(2)
with left:
    if document.mime_type == "application/pdf":
        with pymupdf.open(stream=document.data, filetype="pdf") as pdf:
            for page in pdf:
                st.image(page.get_pixmap(dpi=110).tobytes("png"))
    else:
        st.image(document.data)

with right:
    if "draft" not in st.session_state:
        read = st.button("Read with AI", type="primary")
        manual = st.button("Enter details by hand")
        if read:
            try:
                with st.spinner("Reading the invoice"):
                    result = extract(document)
                automatic = cross_check(result.invoice, document.text)
                st.session_state.draft = (
                    result.invoice,
                    [i for i in result.issues if i not in automatic],
                    result.evidence)
                st.rerun()
            except ExtractionError as error:
                st.error("The AI could not read this file. You can enter the details by hand.")
                with st.expander("Technical details"):
                    st.code(str(error))
        if manual:
            note = Issue("document", REVIEW, "Entered by hand. Check against the original.")
            st.session_state.draft = (Invoice(), [note], [])
            st.rerun()
        st.stop()

    if st.session_state.get("done"):
        st.success("Approved and recorded. This does not make a payment.")
        st.stop()

    original, extra_issues, evidence = st.session_state.draft
    header = {}
    for field in HEADER_FIELDS:
        value = getattr(original, field)
        label = field.replace("_", " ").capitalize()
        if field.endswith("date"):
            label += " (YYYY-MM-DD)"
        header[field] = st.text_input(label, "" if value is None else str(value),
                                      key=f"{key}-{field}")
        for item in evidence:
            if item.field == field:
                st.caption(f"AI quoted page {item.page}: {item.quote}")

    rows = [{f: None if getattr(i, f) is None else str(getattr(i, f)) for f in LINE_FIELDS}
            for i in original.line_items]
    edited = st.data_editor(
        pd.DataFrame(rows, columns=list(LINE_FIELDS), dtype="object"),
        num_rows="dynamic", key=f"{key}-lines",
        column_config={f: st.column_config.TextColumn(f.replace("_", " ").capitalize())
                       for f in LINE_FIELDS})

    invoice, errors = build_invoice(header, edited.to_dict("records"))
    # Checks run again on every edit.
    issues = validate(invoice) + extra_issues + cross_check(invoice, document.text)
    duplicates = store.find_duplicates(invoice)
    result = status(issues, duplicates)
    if errors:
        result = "Needs review"

    show = {"Checks passed": st.success, "Needs review": st.warning}.get(result, st.error)
    show(f"Status: {result}")
    for message in duplicates + errors:
        st.error(message)
    for issue in issues:
        st.write(f"- **{issue.field.replace('_', ' ').capitalize()}:** {issue.message}")

    confirmed = st.checkbox("I compared the warnings with the original",
                            key=f"{key}-ok") if issues else False
    reason = st.text_input("Why this is not a duplicate",
                           key=f"{key}-reason") if duplicates else ""
    block = approval_block(invoice, errors, issues, duplicates, confirmed, reason)
    if block:
        st.info(block)
    if st.button("Approve", disabled=bool(block)):
        changed = [f for f in (*HEADER_FIELDS, "line_items")
                   if getattr(invoice, f) != getattr(original, f)]
        notes = []
        if changed:
            notes.append("Edited by clerk: " + ", ".join(changed))
        if duplicates:
            notes.append("Duplicate override: " + reason.strip())
        store.save(invoice, "; ".join(notes))
        st.session_state.done = True
        st.rerun()
    st.caption("Passing checks does not prove an invoice is genuine or unpaid.")
