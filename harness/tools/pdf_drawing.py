"""PDF specification and drawing text extraction."""

from pathlib import Path


def extract_pdf_text(pdf_path: Path, max_pages: int = 30) -> str:
    """Extract text from a PDF specification or drawing sheet."""
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    chunks: list[str] = []
    for i, page in enumerate(reader.pages[:max_pages]):
        txt = page.extract_text() or ""
        chunks.append(f"--- Page {i + 1} ---\n{txt}")
    return "\n".join(chunks)
