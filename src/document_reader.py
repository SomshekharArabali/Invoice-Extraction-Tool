"""Checks an uploaded file and reads its embedded text, if it has any."""
from dataclasses import dataclass

import pymupdf

MAX_BYTES = 10 * 1024 * 1024
MAX_PAGES = 10


class DocumentError(ValueError):
    """A message that is safe to show to the clerk."""


@dataclass(frozen=True)
class Document:
    data: bytes
    mime_type: str
    text: str  # empty for images and scanned PDFs


def read_document(data: bytes) -> Document:
    if not data:
        raise DocumentError("The file is empty.")
    if len(data) > MAX_BYTES:
        raise DocumentError("The file is larger than 10 MB.")
    # Trust the file's contents, not its name.
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return Document(data, "image/png", "")
    if data.startswith(b"\xff\xd8\xff"):
        return Document(data, "image/jpeg", "")
    if not data.startswith(b"%PDF"):
        raise DocumentError("Only PDF, JPG and PNG files are supported.")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            if pdf.needs_pass:
                raise DocumentError("The PDF is password protected.")
            if not 0 < pdf.page_count <= MAX_PAGES:
                raise DocumentError(f"The PDF must have 1 to {MAX_PAGES} pages.")
            text = "\n".join(page.get_text() for page in pdf).strip()
    except DocumentError:
        raise
    except Exception as error:
        raise DocumentError("The PDF is damaged or cannot be read.") from error
    return Document(data, "application/pdf", text)
