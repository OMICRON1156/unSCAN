"""PaddleOCR JSON cleaner (reused & refactored from OMICRON1156/pdf-academic-translator).

Fixes applied over the original script:
1. Keeps 'table' blocks and converts HTML <table> markup to clean GFM Markdown tables.
2. Drops 'footnote' completely (only keeps titles, body, tables, captions, and printed page numbers).
3. Unifies all figure/table/chart caption labels consistently.
4. Supports pure PP-OCRv5 fallback pages and locally extracted skipped PDF pages seamlessly.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pymupdf
from bs4 import BeautifulSoup

from .reading_order import OcrLine, sort_lines_xy_cut

# Labels retained for Markdown output (explicitly excludes footnote, header, footer, seal, image)
KEEP_LABELS: frozenset[str] = frozenset(
    {
        "text",
        "paragraph_title",
        "doc_title",
        "abstract",
        "reference_content",
        "references",
        "toc",
        "table_of_contents",
        "contents",
        "content",
        "table",
        "figure_caption",
        "image_caption",
        "figure_title",
        "image_title",
        "table_caption",
        "table_title",
        "chart_caption",
        "chart_title",
        "vertical_text",
    }
)

PAGE_NUMBER_LABELS: frozenset[str] = frozenset({"number"})
DROPPED_LABELS: frozenset[str] = frozenset(
    {
        "footnote",
        "header",
        "footer",
        "header_image",
        "footer_image",
        "seal",
        "image",
        "figure",
    }
)


def normalize_page_number(raw: str | None) -> str | None:
    """Extract and normalize Arabic or Roman printed page numbers (reused from 清理JSON.py)."""
    s = (raw or "").strip()
    if not s:
        return None
    # Strip common ornamental dashes/brackets around printed page numbers (e.g. "- 12 -", "[iv]")
    s = re.sub(r"^[\-\—\–\[\(（\s]+|[\-\—\–\]\)）\s]+$", "", s).strip()
    if not s:
        return None
    if re.fullmatch(r"[0-9]+", s):
        return str(int(s))
    m = re.fullmatch(r"[ivxlcdm]+", s, re.IGNORECASE)
    if m and len(s) <= 8:
        return m.group(0).lower()
    return None


def clean_block_text(text: str | None) -> str:
    """Strip stray leading markdown heading hashes from OCR block content."""
    s = (text or "").strip()
    s = re.sub(r"^#{1,6}\s*", "", s)
    return s.strip()


def _escape_md_cell(text: str) -> str:
    cleaned = " ".join((text or "").split())
    return cleaned.replace("|", "\\|")


def html_table_to_markdown(raw_content: str) -> str:
    """Convert PaddleOCR HTML <table> content to a clean GitHub-Flavored Markdown table."""
    content = (raw_content or "").strip()
    if not content:
        return ""
    if "<table" not in content.lower() and "<tr" not in content.lower():
        return content

    soup = BeautifulSoup(content, "html.parser")
    rows_raw = soup.find_all("tr")
    if not rows_raw:
        return soup.get_text(" ", strip=True)

    # Build grid handling colspan and simple rowspan
    grid: list[list[str]] = []
    pending_spans: dict[int, tuple[int, str]] = {}

    for tr in rows_raw:
        row_cells: list[str] = []
        col_idx = 0
        cells = tr.find_all(["th", "td"])

        def flush_pending() -> None:
            nonlocal col_idx
            while col_idx in pending_spans:
                rem, val = pending_spans[col_idx]
                row_cells.append(val)
                if rem <= 1:
                    del pending_spans[col_idx]
                else:
                    pending_spans[col_idx] = (rem - 1, val)
                col_idx += 1

        for cell in cells:
            flush_pending()
            text = _escape_md_cell(cell.get_text(" ", strip=True))
            try:
                colspan = max(1, int(cell.get("colspan", 1)))
            except (TypeError, ValueError):
                colspan = 1
            try:
                rowspan = max(1, int(cell.get("rowspan", 1)))
            except (TypeError, ValueError):
                rowspan = 1

            for c_offset in range(colspan):
                val = text if c_offset == 0 else ""
                row_cells.append(val)
                if rowspan > 1:
                    pending_spans[col_idx] = (rowspan - 1, "")
                col_idx += 1

        flush_pending()
        if any(cell != "" for cell in row_cells):
            grid.append(row_cells)

    if not grid:
        return ""

    max_cols = max(len(r) for r in grid)
    if max_cols == 0:
        return ""
    for r in grid:
        while len(r) < max_cols:
            r.append("")

    header = grid[0]
    sep = ["---"] * max_cols
    md_lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(sep) + " |",
    ]
    for r in grid[1:]:
        md_lines.append("| " + " | ".join(r) + " |")
    return "\n".join(md_lines)


def clean_structure_page(page_result: dict[str, Any], page_index: int) -> dict[str, Any]:
    """Clean one PP-StructureV3 page into a standardized page entry with printed_page & blocks."""
    pruned = page_result.get("prunedResult") or {}
    parsing_list = pruned.get("parsing_res_list") or []

    if not isinstance(parsing_list, list) or not parsing_list:
        return clean_pure_ocr_page(page_result, page_index)

    blocks: list[dict[str, Any]] = []
    printed: str | None = None

    for blk in parsing_list:
        if not isinstance(blk, dict):
            continue
        label = str(blk.get("block_label") or "").strip().lower()
        raw_content = str(blk.get("block_content") or "")

        if label in PAGE_NUMBER_LABELS:
            if printed is None:
                printed = normalize_page_number(raw_content)
            continue

        if label in DROPPED_LABELS or label not in KEEP_LABELS:
            continue

        if label == "table":
            text = html_table_to_markdown(raw_content)
        else:
            text = clean_block_text(raw_content)

        if not text:
            continue

        blocks.append(
            {
                "id": blk.get("block_id") if blk.get("block_id") is not None else f"auto_{len(blocks)}",
                "label": label,
                "order": blk.get("block_order"),
                "bbox": blk.get("block_bbox"),
                "text": text,
            }
        )

    blocks.sort(
        key=lambda b: (
            b["order"] is None,
            b["order"] if b["order"] is not None else 0,
            float(b["bbox"][1]) if b.get("bbox") and len(b["bbox"]) >= 4 else 0.0,
        )
    )
    return {
        "page_index": page_index,
        "printed_page": printed,
        "blocks": blocks,
    }


def clean_pure_ocr_page(page_result: dict[str, Any], page_index: int) -> dict[str, Any]:
    """Fallback cleaner for pure PP-OCRv5 pages without layout block labels."""
    pruned = page_result.get("prunedResult") or {}
    ocr_src = pruned.get("overall_ocr_res") if isinstance(pruned.get("overall_ocr_res"), dict) else pruned
    texts = ocr_src.get("rec_texts") or []
    polys = ocr_src.get("rec_polys") or ocr_src.get("dt_polys") or []
    boxes = ocr_src.get("rec_boxes") or []

    lines: list[OcrLine] = []
    for i, t in enumerate(texts):
        s = str(t or "").strip()
        if not s:
            continue
        poly = None
        if i < len(polys) and polys[i] is not None and len(polys[i]) >= 4:
            poly = [[float(pt[0]), float(pt[1])] for pt in polys[i][:4]]
        elif i < len(boxes) and boxes[i] is not None and len(boxes[i]) >= 4:
            x0, y0, x1, y1 = [float(v) for v in boxes[i][:4]]
            poly = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
        if poly is not None:
            lines.append(OcrLine(text=s, poly=poly))

    if not lines:
        return {"page_index": page_index, "printed_page": None, "blocks": []}

    img_w = float(page_result.get("width") or pruned.get("width") or max(ln.bbox[2] for ln in lines) or 1.0)
    img_h = float(page_result.get("height") or pruned.get("height") or max(ln.bbox[3] for ln in lines) or 1.0)

    heights = sorted(ln.height for ln in lines if ln.height > 0)
    med_h = heights[len(heights) // 2] if heights else 16.0

    printed: str | None = None
    body_lines: list[OcrLine] = []

    for ln in lines:
        cy = ln.center[1]
        in_margin_band = (cy <= img_h * 0.065) or (cy >= img_h * 0.935)
        if in_margin_band:
            pn = normalize_page_number(ln.text)
            if pn is not None and printed is None:
                printed = pn
                continue
            # Drop short running headers/footers in extreme top/bottom 5.5% bands
            if (cy <= img_h * 0.055 or cy >= img_h * 0.945) and len(ln.text) <= 40:
                continue
        body_lines.append(ln)

    ordered = sort_lines_xy_cut(body_lines, page_width=img_w)
    blocks: list[dict[str, Any]] = []
    for idx, ln in enumerate(ordered):
        label = "paragraph_title" if (ln.height >= med_h * 1.38 and len(ln.text) <= 80) else "text"
        blocks.append(
            {
                "id": f"ocr_{idx}",
                "label": label,
                "order": idx,
                "bbox": list(ln.bbox),
                "text": clean_block_text(ln.text),
            }
        )

    return {
        "page_index": page_index,
        "printed_page": printed,
        "blocks": blocks,
    }


def extract_skipped_page_for_md(pdf_path: str | Path, page_index: int) -> dict[str, Any]:
    """Extract text from a skipped page (already has selectable text) for Markdown continuity."""
    doc = pymupdf.open(str(pdf_path))
    try:
        page = doc[page_index]
        page_h = max(1.0, float(page.rect.height))
        raw_blocks = page.get_text("blocks") or []
        # Sort top-to-bottom, left-to-right
        text_blocks = [b for b in raw_blocks if len(b) >= 5 and (b[6] == 0 if len(b) >= 7 else True)]
        text_blocks.sort(key=lambda b: (round(float(b[1]), 1), float(b[0])))

        printed: str | None = None
        blocks: list[dict[str, Any]] = []
        for idx, b in enumerate(text_blocks):
            x0, y0, x1, y1, raw_txt = float(b[0]), float(b[1]), float(b[2]), float(b[3]), str(b[4] or "")
            txt = clean_block_text(raw_txt)
            if not txt:
                continue
            cy = (y0 + y1) / 2.0
            if cy <= page_h * 0.065 or cy >= page_h * 0.935:
                pn = normalize_page_number(txt)
                if pn is not None and printed is None:
                    printed = pn
                    continue
            blocks.append(
                {
                    "id": f"skip_{idx}",
                    "label": "text",
                    "order": idx,
                    "bbox": [x0, y0, x1, y1],
                    "text": txt,
                }
            )
        return {
            "page_index": page_index,
            "printed_page": printed,
            "blocks": blocks,
        }
    finally:
        doc.close()
