"""Markdown builder (reused & thoroughly refactored from OMICRON1156/pdf-academic-translator).

Fixes applied over 重排Markdown.py:
1. CJK-aware line joining: no unwanted spaces inserted between Chinese/Japanese characters.
2. Preserves and outputs printed page numbers (`--- [第 X 页] ---` / `--- [PDF 第 Y 页] ---`).
3. Outputs Markdown tables cleanly without escaping leading '|'.
4. Unifies ALL figure/table/chart captions as italic barrier blocks.
5. Completely excludes footnotes (no end-of-chapter ## Notes).
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

from .md_cleaner import clean_structure_page, extract_skipped_page_for_md

CAPTION_LABELS: frozenset[str] = frozenset(
    {
        "figure_caption",
        "image_caption",
        "figure_title",
        "image_title",
        "table_caption",
        "table_title",
        "chart_caption",
        "chart_title",
    }
)

BARRIER_LABELS: frozenset[str] = frozenset(
    {
        "doc_title",
        "paragraph_title",
        "table",
        "reference_content",
        "references",
        "abstract",
        "toc",
        "table_of_contents",
        "contents",
        "content",
    }
) | CAPTION_LABELS

LEADING_MD_RE = re.compile(r"^([#>*+-]|(\d+\.)(\s|$))")


def _is_cjk_char(ch: str) -> bool:
    if not ch:
        return False
    cp = ord(ch)
    return (
        0x3000 <= cp <= 0x303F  # CJK symbols & punctuation
        or 0x3040 <= cp <= 0x30FF  # Hiragana & Katakana
        or 0x3400 <= cp <= 0x4DBF  # CJK Extension A
        or 0x4E00 <= cp <= 0x9FFF  # CJK Unified Ideographs
        or 0xF900 <= cp <= 0xFAFF  # CJK Compatibility Ideographs
        or 0xFF00 <= cp <= 0xFFEF  # Fullwidth ASCII & punctuation
    )


def join_cjk_aware(left: str, right: str) -> str:
    """Join two adjacent text lines without inserting spaces between CJK characters."""
    a = left.rstrip()
    b = right.lstrip()
    if not a:
        return b
    if not b:
        return a
    # Rejoin English hyphenated line breaks (e.g. "trans-\nlation" -> "translation")
    if a.endswith("-") and len(a) >= 2 and a[-2].isalpha() and re.match(r"^[a-z]", b):
        return a[:-1] + b
    # No space when either boundary is CJK/fullwidth punctuation
    if _is_cjk_char(a[-1]) or _is_cjk_char(b[0]):
        return a + b
    return a + " " + b


def fix_linebreaks_multilingual(text: str) -> str:
    """Merge soft line breaks within a text block with CJK-aware spacing and hyphen repair."""
    s = (text or "").replace("\u00ad", "")
    raw_lines = [ln.strip() for ln in s.splitlines()]
    out = ""
    for ln in raw_lines:
        if not ln:
            continue
        out = join_cjk_aware(out, ln) if out else ln
    # Collapse repeated ASCII spaces without disturbing CJK
    return re.sub(r"[ \t]{2,}", " ", out).strip()


def escape_leading_md(text: str) -> str:
    """Escape body lines that accidentally start with Markdown syntax (reused from 重排Markdown.py)."""
    m = LEADING_MD_RE.match(text)
    if not m:
        return text
    head = m.group(1)
    if head.startswith("#") or head in (">", "-", "*", "+"):
        return "\\" + text
    dot_pos = text.find(".")
    return text[: dot_pos + 1] + "\\" + text[dot_pos + 1 :]


def format_page_marker(page_index: int, printed_page: str | None) -> str:
    """Format the printed page header line preserved in the output Markdown."""
    if printed_page:
        return f"--- [第 {printed_page} 页] ---"
    return f"--- [PDF 第 {page_index + 1} 页] ---"


def render_cleaned_pages_to_markdown(
    cleaned_pages: list[dict[str, Any]],
    title: str = "",
) -> tuple[str, dict[str, int]]:
    """Render cleaned page entries into a clean Markdown document preserving printed page numbers."""
    lines: list[str] = []
    if title:
        lines.extend([f"# {title}", ""])

    stats = {
        "pages_with_content": 0,
        "printed_pages_found": 0,
        "headings": 0,
        "paragraphs": 0,
        "tables": 0,
        "captions": 0,
    }

    for page in cleaned_pages:
        page_index = int(page.get("page_index", 0))
        printed_page = page.get("printed_page")
        blocks = page.get("blocks") or []

        if printed_page:
            stats["printed_pages_found"] += 1
        if not blocks:
            continue

        stats["pages_with_content"] += 1

        if lines and lines[-1] != "":
            lines.append("")
        lines.append(format_page_marker(page_index, printed_page))
        lines.append("")

        for blk in blocks:
            label = str(blk.get("label") or "text").lower()
            raw_text = str(blk.get("text") or "")

            if label == "table":
                table_md = raw_text.strip()
                if not table_md:
                    continue
                if lines and lines[-1] != "":
                    lines.append("")
                lines.append(table_md)
                lines.append("")
                stats["tables"] += 1
                continue

            text = fix_linebreaks_multilingual(raw_text)
            if not text:
                continue

            if label == "doc_title":
                if lines and lines[-1] != "":
                    lines.append("")
                lines.append(f"# {text}")
                lines.append("")
                stats["headings"] += 1
            elif label == "paragraph_title":
                if lines and lines[-1] != "":
                    lines.append("")
                lines.append(f"## {text}")
                lines.append("")
                stats["headings"] += 1
            elif label in CAPTION_LABELS:
                if lines and lines[-1] != "":
                    lines.append("")
                lines.append(f"*{escape_leading_md(text)}*")
                lines.append("")
                stats["captions"] += 1
            else:
                if lines and lines[-1] != "":
                    lines.append("")
                lines.append(escape_leading_md(text))
                lines.append("")
                stats["paragraphs"] += 1

    output = "\n".join(lines).rstrip() + "\n"
    return output, stats


def build_markdown_file(
    src_pdf_path: str | Path,
    out_md_path: str | Path,
    total_pages: int,
    ocr_results_by_page: dict[int, dict[str, Any]],
    skipped_pages: set[int] | None = None,
    title: str = "",
) -> dict[str, int]:
    """Clean OCR results + skipped pages and write the final *_OCR.md atomically."""
    skipped_pages = skipped_pages or set()
    cleaned_pages: list[dict[str, Any]] = []

    for idx in range(total_pages):
        if idx in ocr_results_by_page:
            cleaned_pages.append(clean_structure_page(ocr_results_by_page[idx], idx))
        elif idx in skipped_pages:
            cleaned_pages.append(extract_skipped_page_for_md(src_pdf_path, idx))
        else:
            cleaned_pages.append({"page_index": idx, "printed_page": None, "blocks": []})

    md_text, stats = render_cleaned_pages_to_markdown(cleaned_pages, title=title)

    out_path = Path(out_md_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_suffix(".md.tmp")
    tmp_path.write_text(md_text, encoding="utf-8", newline="\n")
    os.replace(tmp_path, out_path)
    return stats
