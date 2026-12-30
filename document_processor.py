"""Extract plain text from PDF, DOCX and TXT documents."""

from pathlib import Path
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile
from zlib import error as ZlibError

import pymupdf


def extract_pdf_text(file_path: str | Path) -> str:
    """Return readable PDF text with page numbers for future references."""
    path = _validate_path(file_path, ".pdf")

    pages = []

    try:
        with pymupdf.open(path) as document:
            if not document.is_pdf:
                raise ValueError("This file is not a valid PDF.")

            if document.needs_pass:
                raise ValueError("Password-protected PDFs are not supported.")

            for page_number, page in enumerate(document, start=1):
                text = page.get_text(sort=True).strip()

                if text:
                    pages.append(f"[Page {page_number}]\n{text}")

    except (pymupdf.FileDataError, OSError) as error:
        raise ValueError(f"Could not read PDF: {path.name}") from error

    if not pages:
        raise ValueError("No readable text found. The PDF may need OCR.")

    return "\n\n".join(pages)


def _validate_path(file_path: str | Path, extension: str) -> Path:
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    if path.suffix.lower() != extension:
        raise ValueError(f"Expected a {extension} file.")
    return path


def extract_docx_text(file_path: str | Path) -> str:
    """Read Word body paragraphs, including paragraphs inside table cells."""
    path = _validate_path(file_path, ".docx")
    try:
        with ZipFile(path) as archive:
            root = ElementTree.fromstring(archive.read("word/document.xml"))
    except (BadZipFile, OSError, RuntimeError, ZlibError, EOFError,
            ElementTree.ParseError, LookupError, ValueError) as error:
        raise ValueError(f"Could not read DOCX: {path.name}") from error

    # Word uses a namespace for its XML tags. Formatting can split a word
    # across several text elements, so join them without adding spaces.
    word = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    body = root.find(word + "body")
    if body is None:
        raise ValueError(f"Missing DOCX document body: {path.name}")

    separators = {word + "tab": "\t", word + "br": "\n", word + "cr": "\n"}
    paragraphs = []
    for paragraph in body.iter(word + "p"):
        parts = []
        for node in paragraph.iter():
            if node.tag == word + "t":
                parts.append(node.text or "")
            elif node.tag in separators:
                parts.append(separators[node.tag])
        text = "".join(parts).strip()
        if text:
            paragraphs.append(text)

    if not paragraphs:
        raise ValueError("No readable text found in DOCX.")
    return "\n\n".join(paragraphs)


def extract_txt_text(file_path: str | Path) -> str:
    """Read UTF-8 text, removing an optional byte-order mark."""
    path = _validate_path(file_path, ".txt")
    try:
        text = path.read_text(encoding="utf-8-sig").strip()
    except UnicodeDecodeError as error:
        raise ValueError(f"Save {path.name} as UTF-8 text.") from error
    except OSError as error:
        raise ValueError(f"Could not read TXT: {path.name}") from error

    if not text:
        raise ValueError("No readable text found in TXT.")
    return text


def extract_document_text(file_path: str | Path) -> str:
    """Select a reader using the file extension."""
    path = Path(file_path)
    readers = {
        ".pdf": extract_pdf_text,
        ".docx": extract_docx_text,
        ".txt": extract_txt_text,
    }
    reader = readers.get(path.suffix.lower())
    if reader is None:
        raise ValueError("Expected a PDF, DOCX or TXT file.")
    return reader(path)
