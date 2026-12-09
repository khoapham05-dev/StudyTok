"""Unit tests for PDF (pypdfium2) and Markdown document extractor."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from studytok.adapters.extractor_pdf import extract_document, parse_page_range


def _build_minimal_pdf(page_streams: list[bytes]) -> bytes:
    """Build a valid multi-page PDF 1.4 byte payload without external PDF writers."""
    # Object layout:
    # 1: Catalog, 2: Pages, 3: Helvetica Font
    # For each page i: (4 + 2*i) = Page, (5 + 2*i) = Content stream
    objects: list[bytes] = []
    kids_refs = " ".join(f"{4 + 2 * i} 0 R" for i in range(len(page_streams)))
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(
        f"<< /Type /Pages /Kids [ {kids_refs} ] /Count {len(page_streams)} >>".encode("ascii")
    )
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    for i, stream in enumerate(page_streams):
        content_obj_num = 5 + 2 * i
        page_dict = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 3 0 R >> >> "
            f"/Contents {content_obj_num} 0 R >>"
        ).encode("ascii")
        stream_obj = (
            f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream"
        )
        objects.append(page_dict)
        objects.append(stream_obj)

    out = bytearray(b"%PDF-1.4\n")
    offsets: list[int] = [0]
    for obj_num, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out.extend(f"{obj_num} 0 obj\n".encode("ascii"))
        out.extend(body)
        out.extend(b"\nendobj\n")

    xref_offset = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    out.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))

    out.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n"
        .encode("ascii")
    )
    return bytes(out)


def _create_sample_pdf(pdf_path: Path) -> None:
    # Page 1: text only (no images, no drawings).
    page1 = b"BT /F1 14 Tf 72 720 Td (Distributed Systems - Lecture 1) Tj ET"

    # Page 2: text + 6 separate vector rectangles (triggers automatic slide PNG render).
    rects = "\n".join(f"{72 + idx * 30} 600 23 30 re S" for idx in range(6))
    page2 = f"BT /F1 14 Tf 72 720 Td (Two-Phase Commit Diagram) Tj ET\n0 0 1 RG\n{rects}".encode(
        "ascii"
    )

    pdf_path.write_bytes(_build_minimal_pdf([page1, page2]))


def test_parse_page_range_valid_and_invalid() -> None:
    assert parse_page_range(None, 4) == [0, 1, 2, 3]
    assert parse_page_range("1,3-4", 5) == [0, 2, 3]
    assert parse_page_range("2-10", 3) == [1, 2]

    with pytest.raises(ValueError):
        parse_page_range("5-2", 10)
    with pytest.raises(ValueError):
        parse_page_range("0", 5)


def test_extract_markdown_file(tmp_path: Path) -> None:
    md_file = tmp_path / "notes.md"
    md_file.write_text("# Raft Consensus\n\nLeader election basics.\n", encoding="utf-8")

    out_dir = tmp_path / "extracted"
    result = extract_document(md_file, out_dir)

    assert result.source_type == "markdown"
    assert result.total_pages == 1
    assert result.rendered_images == []
    assert "Raft Consensus" in result.text_path.read_text(encoding="utf-8")

    meta = json.loads(result.meta_path.read_text(encoding="utf-8"))
    assert meta["source_type"] == "markdown"
    assert meta["extracted_pages"] == 1


def test_extract_pdf_auto_renders_diagram_pages_and_supports_render_slides(tmp_path: Path) -> None:
    pdf_path = tmp_path / "slides.pdf"
    _create_sample_pdf(pdf_path)

    auto_out = tmp_path / "auto"
    auto_res = extract_document(pdf_path, auto_out, render_slides=False)
    assert auto_res.total_pages == 2
    assert auto_res.extracted_pages == 2
    assert len(auto_res.rendered_images) == 1
    assert auto_res.rendered_images[0].name == "page_002.png"
    assert auto_res.rendered_images[0].is_file()
    extracted_text = auto_res.text_path.read_text(encoding="utf-8")
    assert "Distributed Systems - Lecture 1" in extracted_text
    assert "Two-Phase Commit Diagram" in extracted_text

    all_out = tmp_path / "all"
    all_res = extract_document(pdf_path, all_out, render_slides=True)
    assert len(all_res.rendered_images) == 2
    assert [p.name for p in all_res.rendered_images] == ["page_001.png", "page_002.png"]
