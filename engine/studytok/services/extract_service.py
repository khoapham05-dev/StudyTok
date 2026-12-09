"""Document extraction use case."""

from __future__ import annotations

from pathlib import Path

from studytok.adapters.extractor_pdf import ExtractionResult, extract_document


def run_extract(
    source_path: Path,
    out_dir: Path,
    render_slides: bool = False,
    pages: str | None = None,
) -> ExtractionResult:
    """Extract text and visual slide PNGs from a PDF, Markdown, or TXT source."""
    return extract_document(
        source_path=source_path,
        out_dir=out_dir,
        render_slides=render_slides,
        pages=pages,
    )
