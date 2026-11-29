from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

import pymupdf
import pymupdf4llm

try:
    import tiktoken
except ImportError:
    tiktoken = None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def estimate_tokens(text: str) -> dict:
    estimates = {}
    if tiktoken is not None:
        for encoding_name in ("cl100k_base", "o200k_base"):
            try:
                enc = tiktoken.get_encoding(encoding_name)
                estimates[encoding_name] = len(enc.encode(text))
            except Exception:
                pass
    if not estimates:
        # Explicitly approximate; never present this fallback as an exact count.
        estimates["rough_estimate"] = max(1, round(len(text) / 4)) if text else 0
    return estimates


def _normalise_page_chunks(chunks, page_count: int) -> list[dict]:
    pages = []
    if isinstance(chunks, str):
        return [{"page_number": 1, "text": chunks}]
    for index, chunk in enumerate(chunks or []):
        if isinstance(chunk, dict):
            metadata = chunk.get("metadata") or {}
            page_number = metadata.get("page") or metadata.get("page_number") or index + 1
            try:
                page_number = int(page_number)
            except (TypeError, ValueError):
                page_number = index + 1
            pages.append({
                "page_number": page_number,
                "text": str(chunk.get("text") or ""),
                "metadata": metadata,
            })
        else:
            pages.append({"page_number": index + 1, "text": str(chunk)})
    return pages


def extract_pdf(pdf_path: Path) -> dict:
    pdf_path = Path(pdf_path).resolve()
    if not pdf_path.exists():
        raise FileNotFoundError(pdf_path)
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    with pymupdf.open(pdf_path) as doc:
        page_count = len(doc)
        if page_count == 0:
            raise ValueError("The PDF contains no pages.")
        page_chunks = pymupdf4llm.to_markdown(str(pdf_path), page_chunks=True)

    pages = _normalise_page_chunks(page_chunks, page_count)
    for page in pages:
        page["text"] = page["text"].strip()

    markdown_parts = []
    for page in pages:
        if page["text"]:
            markdown_parts.append(f"<!-- Page {page['page_number']} -->\n\n{page['text']}")
    markdown = "\n\n---\n\n".join(markdown_parts).strip()
    plain_text = re.sub(r"(?m)^#{1,6}\s*", "", markdown)
    plain_text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", plain_text)
    plain_text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", plain_text)
    plain_text = re.sub(r"(?m)^<!-- Page (\d+) -->$", r"[Page \1]", plain_text)
    plain_text = re.sub(r"\n{3,}", "\n\n", plain_text).strip()

    word_count = len(re.findall(r"\b[\w'-]+\b", plain_text, flags=re.UNICODE))
    token_estimates = estimate_tokens(plain_text)
    nonempty_pages = sum(bool(p["text"]) for p in pages)

    return {
        "schema_version": "1.0",
        "metadata": {
            "filename": pdf_path.name,
            "source_path": str(pdf_path),
            "sha256": sha256_file(pdf_path),
            "page_count": page_count,
            "pages_with_extracted_text": nonempty_pages,
            "pages_with_no_extracted_text": page_count - nonempty_pages,
            "file_size_bytes": pdf_path.stat().st_size,
            "processed_at_utc": datetime.now(timezone.utc).isoformat(),
            "extraction_engine": f"PyMuPDF4LLM {getattr(pymupdf4llm, '__version__', 'version unknown')}",
            "ocr_note": (
                "PyMuPDF4LLM extraction completed. Scanned or image-only pages may require "
                "OCR; inspect pages with no extracted text."
            ),
        },
        "statistics": {
            "character_count": len(plain_text),
            "word_count": word_count,
            "estimated_tokens": token_estimates,
        },
        "pages": pages,
        "content": {
            "markdown": markdown,
            "text": plain_text,
        },
    }
