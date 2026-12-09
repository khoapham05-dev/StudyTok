"""Document extractor for PDF (pypdfium2) and Markdown/TXT files."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c

_TEXT_EXTENSIONS = {".md", ".markdown", ".txt"}
_DEFAULT_DPI = 150
_DEFAULT_MIN_DRAWINGS = 5


@dataclass(frozen=True)
class ExtractedPageMeta:
    page_number: int
    char_count: int
    image_count: int
    drawing_count: int
    rendered_png: str | None


@dataclass(frozen=True)
class ExtractionResult:
    source_path: str
    source_type: str
    total_pages: int
    extracted_pages: int
    text_path: Path
    meta_path: Path
    rendered_images: list[Path]
    pages_meta: list[ExtractedPageMeta]


def parse_page_range(pages_spec: str | None, total_pages: int) -> list[int]:
    """Parse 1-indexed page ranges like '1-5,8,10-12' into sorted 0-indexed page numbers."""
    if total_pages <= 0:
        return []
    if not pages_spec or not pages_spec.strip():
        return list(range(total_pages))

    indices: set[int] = set()
    for token in pages_spec.split(","):
        part = token.strip()
        if not part:
            continue
        if "-" in part:
            start_s, end_s = part.split("-", maxsplit=1)
            start, end = int(start_s.strip()), int(end_s.strip())
            if start < 1 or end < start:
                raise ValueError(f"Invalid page range '{part}'")
            for page_num in range(start, min(end, total_pages) + 1):
                indices.add(page_num - 1)
        else:
            page_num = int(part)
            if page_num < 1:
                raise ValueError(f"Invalid page number '{part}'")
            if page_num <= total_pages:
                indices.add(page_num - 1)

    if not indices:
        raise ValueError(f"Page spec '{pages_spec}' matched no pages (total={total_pages})")
    return sorted(indices)


def _extract_text_file(source_path: Path, out_dir: Path) -> ExtractionResult:
    out_dir.mkdir(parents=True, exist_ok=True)
    content = source_path.read_text(encoding="utf-8")

    text_path = out_dir / "text.md"
    text_path.write_text(content, encoding="utf-8")

    page_meta = ExtractedPageMeta(
        page_number=1,
        char_count=len(content),
        image_count=0,
        drawing_count=0,
        rendered_png=None,
    )
    source_type = "markdown" if source_path.suffix.lower() in {".md", ".markdown"} else "text"
    meta_payload = {
        "source_path": str(source_path),
        "source_type": source_type,
        "total_pages": 1,
        "extracted_pages": 1,
        "pages": [asdict(page_meta)],
    }
    meta_path = out_dir / "slides_meta.json"
    meta_path.write_text(json.dumps(meta_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    return ExtractionResult(
        source_path=str(source_path),
        source_type=source_type,
        total_pages=1,
        extracted_pages=1,
        text_path=text_path,
        meta_path=meta_path,
        rendered_images=[],
        pages_meta=[page_meta],
    )


def _extract_pdf(
    source_path: Path,
    out_dir: Path,
    render_slides: bool,
    pages_spec: str | None,
    dpi: int,
    min_drawings: int,
) -> ExtractionResult:
    out_dir.mkdir(parents=True, exist_ok=True)
    pages_dir = out_dir / "pages"

    markdown_sections: list[str] = []
    pages_meta: list[ExtractedPageMeta] = []
    rendered_images: list[Path] = []

    doc = pdfium.PdfDocument(source_path)
    try:
        total_pages = len(doc)
        selected_indices = parse_page_range(pages_spec, total_pages)
        render_scale = dpi / 72.0

        for idx in selected_indices:
            page = doc[idx]
            try:
                page_num = idx + 1
                textpage = page.get_textpage()
                try:
                    text = textpage.get_text_bounded().strip()
                finally:
                    textpage.close()

                image_count = sum(
                    1 for _ in page.get_objects(filter=[pdfium_c.FPDF_PAGEOBJ_IMAGE])
                )
                drawing_count = sum(
                    1 for _ in page.get_objects(filter=[pdfium_c.FPDF_PAGEOBJ_PATH])
                )

                rendered_rel: str | None = None
                should_render = render_slides or image_count > 0 or drawing_count >= min_drawings
                if should_render:
                    pages_dir.mkdir(parents=True, exist_ok=True)
                    png_name = f"page_{page_num:03d}.png"
                    png_path = pages_dir / png_name
                    bitmap = page.render(scale=render_scale)
                    try:
                        pil_image = bitmap.to_pil()
                        pil_image.save(png_path, format="PNG")
                    finally:
                        bitmap.close()
                    rendered_images.append(png_path)
                    rendered_rel = f"pages/{png_name}"

                markdown_sections.append(f"## Page {page_num}\n\n{text}\n")
                pages_meta.append(
                    ExtractedPageMeta(
                        page_number=page_num,
                        char_count=len(text),
                        image_count=image_count,
                        drawing_count=drawing_count,
                        rendered_png=rendered_rel,
                    )
                )
            finally:
                page.close()
    finally:
        doc.close()

    text_path = out_dir / "text.md"
    text_path.write_text("\n".join(markdown_sections), encoding="utf-8")

    meta_payload = {
        "source_path": str(source_path),
        "source_type": "pdf",
        "total_pages": total_pages,
        "extracted_pages": len(pages_meta),
        "pages": [asdict(item) for item in pages_meta],
    }
    meta_path = out_dir / "slides_meta.json"
    meta_path.write_text(json.dumps(meta_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    return ExtractionResult(
        source_path=str(source_path),
        source_type="pdf",
        total_pages=total_pages,
        extracted_pages=len(pages_meta),
        text_path=text_path,
        meta_path=meta_path,
        rendered_images=rendered_images,
        pages_meta=pages_meta,
    )


def extract_document(
    source_path: Path,
    out_dir: Path,
    render_slides: bool = False,
    pages: str | None = None,
    dpi: int = _DEFAULT_DPI,
    min_drawings: int = _DEFAULT_MIN_DRAWINGS,
) -> ExtractionResult:
    """Extract text and visual slide PNGs from a PDF, Markdown, or TXT file."""
    if not source_path.is_file():
        raise FileNotFoundError(f"Source file not found: {source_path}")

    suffix = source_path.suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf(source_path, out_dir, render_slides, pages, dpi, min_drawings)
    if suffix in _TEXT_EXTENSIONS:
        return _extract_text_file(source_path, out_dir)

    raise ValueError(f"Unsupported file format '{suffix}'. Expected .pdf, .md, or .txt")
