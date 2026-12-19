"""High-precision dual-layer searchable PDF synthesizer.

Features:
- Invisible text overlay (render_mode=3) with exact horizontal scaling & rotation alignment.
- Multi-language CJK/Traditional/Japanese/Latin font embedding with automatic subsetting.
- Multi-column reading order (block-guided + XY-Cut).
- Force-overwrite mode that losslessly strips old text layers while preserving images.
- Landscape pages OCR'd upright, then image + text rotated 90° CW atomically via show_pdf_page.
- 80% trimmed integer mean page size normalization (proportional centered fit).
- Optional native-resolution 1-bit CCITT Group 4 monochrome compression.
- Full bookmark (TOC) preservation.
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pymupdf

from ..models import OcrOptions
from .ccitt_compress import render_page_to_ccitt_g4_pdf
from .page_geometry import build_page_placement, compute_trimmed_mean_size, is_landscape
from .reading_order import OcrLine, order_lines_for_page

# Silence noisy C-level MuPDF warnings for legacy ABBYY/Acrobat hidden OCR fonts
try:
    pymupdf.TOOLS.mupdf_display_errors(False)
    pymupdf.TOOLS.mupdf_display_warnings(False)
except Exception:
    pass

MIN_EXISTING_TEXT_CHARS = 10

# Preferred Windows / macOS / Linux CJK + Japanese + Latin TrueType/OpenType fonts
_FONT_CANDIDATES = (
    # Windows
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msgothic.ttc",
    r"C:\Windows\Fonts\YuGothR.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\malgun.ttf",
    # macOS
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/Library/Fonts/Arial Unicode.ttf",
    # Linux
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
)


class _FontPool:
    """Multi-language font resolver guaranteeing glyph coverage for SC/TC/JP/EN."""

    def __init__(self, primary_font_path: str | None = None) -> None:
        self._entries: list[tuple[str, str | None, pymupdf.Font]] = []
        seen_paths: set[str] = set()

        candidates: list[str] = []
        if primary_font_path and os.path.isfile(primary_font_path):
            candidates.append(primary_font_path)
        env_font = os.environ.get("PADDLE_PDF_OCR_FONT")
        if env_font and os.path.isfile(env_font):
            candidates.append(env_font)
        for cand in _FONT_CANDIDATES:
            if os.path.isfile(cand):
                candidates.append(cand)

        for idx, path in enumerate(candidates):
            norm = os.path.normcase(path)
            if norm in seen_paths:
                continue
            seen_paths.add(norm)
            try:
                fobj = pymupdf.Font(fontfile=path)
                self._entries.append((f"F_SYS_{idx}", path, fobj))
            except Exception:
                continue

        # Always append PyMuPDF's built-in pan-CJK font as universal fallback
        try:
            self._entries.append(("F_BUILTIN_CJK", None, pymupdf.Font("cjk")))
        except Exception:
            self._entries.append(("china-s", None, pymupdf.Font("china-s")))

    def pick_for_text(self, text: str) -> tuple[str, str | None, pymupdf.Font]:
        """Pick the first font that covers all non-whitespace characters in text."""
        chars = [ch for ch in text if not ch.isspace()]
        best_entry = self._entries[0]
        best_missing = len(chars) + 1

        for entry in self._entries:
            fobj = entry[2]
            missing = sum(1 for ch in chars if not fobj.has_glyph(ord(ch)))
            if missing == 0:
                return entry
            if missing < best_missing:
                best_missing = missing
                best_entry = entry
        return best_entry


@dataclass
class PdfInspection:
    total_pages: int
    page_sizes: list[tuple[float, float]]
    landscape_pages: list[int]
    existing_text_pages: set[int]
    bookmark_count: int
    target_size: tuple[int, int]


def find_cjk_font_path() -> str | None:
    """Locate a reliable CJK+Latin system font file for subset embedding."""
    env_font = os.environ.get("PADDLE_PDF_OCR_FONT")
    if env_font and os.path.isfile(env_font):
        return env_font
    for cand in _FONT_CANDIDATES:
        if os.path.isfile(cand):
            return cand
    return None


def quick_inspect_pdf(pdf_path: str | Path) -> PdfInspection:
    """Fast metadata-only inspection (no per-page text extraction) for snappy batch queueing."""
    doc = pymupdf.open(str(pdf_path))
    try:
        page_sizes: list[tuple[float, float]] = []
        landscape_pages: list[int] = []
        for idx, page in enumerate(doc):
            w, h = float(page.rect.width), float(page.rect.height)
            page_sizes.append((w, h))
            if is_landscape(w, h):
                landscape_pages.append(idx)
        toc = doc.get_toc(simple=True) or []
        target_size = compute_trimmed_mean_size(page_sizes)
        return PdfInspection(
            total_pages=doc.page_count,
            page_sizes=page_sizes,
            landscape_pages=landscape_pages,
            existing_text_pages=set(),
            bookmark_count=len(toc),
            target_size=target_size,
        )
    finally:
        doc.close()


def inspect_pdf(pdf_path: str | Path) -> PdfInspection:
    """Inspect a PDF for page count, page dimensions, landscape pages, bookmarks, and text layers."""
    doc = pymupdf.open(str(pdf_path))
    try:
        page_sizes: list[tuple[float, float]] = []
        landscape_pages: list[int] = []
        existing_text_pages: set[int] = set()

        for idx, page in enumerate(doc):
            w, h = float(page.rect.width), float(page.rect.height)
            page_sizes.append((w, h))
            if is_landscape(w, h):
                landscape_pages.append(idx)
            non_ws = "".join((page.get_text("text") or "").split())
            if len(non_ws) >= MIN_EXISTING_TEXT_CHARS:
                existing_text_pages.add(idx)

        toc = doc.get_toc(simple=True) or []
        target_size = compute_trimmed_mean_size(page_sizes)
        return PdfInspection(
            total_pages=doc.page_count,
            page_sizes=page_sizes,
            landscape_pages=landscape_pages,
            existing_text_pages=existing_text_pages,
            bookmark_count=len(toc),
            target_size=target_size,
        )
    finally:
        doc.close()


def extract_ocr_lines_from_page_result(
    page_result: dict[str, Any],
) -> tuple[list[OcrLine], list[dict[str, Any]], float | None, float | None]:
    """Extract unified line-level polygons, layout blocks, and image dimensions from API JSON."""
    pruned = page_result.get("prunedResult") or {}
    if not isinstance(pruned, dict):
        return ([], [], None, None)

    img_w = page_result.get("width") or pruned.get("width")
    img_h = page_result.get("height") or pruned.get("height")

    parsing_blocks = pruned.get("parsing_res_list") or []
    if not isinstance(parsing_blocks, list):
        parsing_blocks = []

    # PP-StructureV3 embeds line-level PP-OCRv5 results in overall_ocr_res;
    # PP-OCRv5 places rec_texts / rec_polys / dt_polys directly on prunedResult.
    ocr_src = pruned.get("overall_ocr_res") if isinstance(pruned.get("overall_ocr_res"), dict) else pruned

    texts = ocr_src.get("rec_texts") or []
    polys = ocr_src.get("rec_polys") or ocr_src.get("dt_polys") or []
    boxes = ocr_src.get("rec_boxes") or []
    scores = ocr_src.get("rec_scores") or []

    lines: list[OcrLine] = []
    for i, text in enumerate(texts):
        s = str(text or "").strip()
        if not s:
            continue
        poly = None
        if i < len(polys) and polys[i] is not None and len(polys[i]) >= 4:
            raw_poly = polys[i]
            poly = [[float(pt[0]), float(pt[1])] for pt in raw_poly[:4]]
        elif i < len(boxes) and boxes[i] is not None and len(boxes[i]) >= 4:
            x0, y0, x1, y1 = [float(v) for v in boxes[i][:4]]
            poly = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
        if poly is None:
            continue
        sc = float(scores[i]) if i < len(scores) and scores[i] is not None else 1.0
        lines.append(OcrLine(text=s, poly=poly, score=sc))

    # Fallback if an endpoint only returned parsing_res_list without overall_ocr_res
    if not lines and parsing_blocks:
        for blk in parsing_blocks:
            if not isinstance(blk, dict):
                continue
            txt = str(blk.get("block_content") or "").strip()
            bbox = blk.get("block_bbox")
            if not txt or not bbox or len(bbox) < 4:
                continue
            x0, y0, x1, y1 = [float(v) for v in bbox[:4]]
            # Split multi-line block evenly across height so highlights stay reasonably aligned
            sub_lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
            n = max(1, len(sub_lines))
            step = (y1 - y0) / n
            for j, sub in enumerate(sub_lines):
                sy0 = y0 + j * step
                sy1 = sy0 + step
                lines.append(OcrLine(text=sub, poly=[[x0, sy0], [x1, sy0], [x1, sy1], [x0, sy1]]))

    return (
        lines,
        parsing_blocks,
        float(img_w) if img_w else None,
        float(img_h) if img_h else None,
    )


def _infer_image_dimensions(
    lines: list[OcrLine],
    parsing_blocks: list[dict[str, Any]],
    pdf_w: float,
    pdf_h: float,
    reported_w: float | None,
    reported_h: float | None,
) -> tuple[float, float]:
    """Resolve pixel (width, height) corresponding to OCR coordinates."""
    if reported_w and reported_h and reported_w > 0 and reported_h > 0:
        return (reported_w, reported_h)

    # Infer from max coordinate against common PaddleOCR PDF render DPIs (150, 200, 300)
    max_x = 0.0
    max_y = 0.0
    for ln in lines:
        _, _, x1, y1 = ln.bbox
        max_x = max(max_x, x1)
        max_y = max(max_y, y1)
    for blk in parsing_blocks:
        bbox = blk.get("block_bbox") if isinstance(blk, dict) else None
        if bbox and len(bbox) >= 4:
            max_x = max(max_x, float(bbox[2]))
            max_y = max(max_y, float(bbox[3]))

    if max_x <= pdf_w * 1.05 and max_y <= pdf_h * 1.05:
        return (pdf_w, pdf_h)

    for dpi in (150.0, 200.0, 300.0):
        cand_w = pdf_w * dpi / 72.0
        cand_h = pdf_h * dpi / 72.0
        if max_x <= cand_w * 1.05 and max_y <= cand_h * 1.05:
            return (cand_w, cand_h)

    scale = max(max_x / max(1.0, pdf_w), max_y / max(1.0, pdf_h))
    return (pdf_w * scale, pdf_h * scale)


def overlay_invisible_text_on_page(
    page: pymupdf.Page,
    lines: list[OcrLine],
    img_w: float,
    img_h: float,
    font_path: str | None = None,
    font_pool: _FontPool | None = None,
    dest_rect: tuple[float, float, float, float] | None = None,
    rotate_cw_90: bool = False,
) -> int:
    """Overlay aligned invisible (render_mode=3) text lines directly onto a target PDF page.

    Supports both upright mapping and 90° CW rotated placement into `dest_rect` so the
    output document shares a single embedded font xref across all pages (saving gigabytes
    of peak RAM on large books).
    """
    if not lines:
        return 0

    if dest_rect is not None:
        dx0, dy0, dx1, dy1 = dest_rect
        dw = max(1.0, dx1 - dx0)
        dh = max(1.0, dy1 - dy0)
    else:
        dx0, dy0 = 0.0, 0.0
        dw = max(1.0, float(page.rect.width))
        dh = max(1.0, float(page.rect.height))

    safe_img_w = max(1.0, img_w)
    safe_img_h = max(1.0, img_h)

    def _map_pt(ix: float, iy: float) -> tuple[float, float]:
        u = ix / safe_img_w
        v = iy / safe_img_h
        if rotate_cw_90:
            return (dx0 + (1.0 - v) * dw, dy0 + u * dh)
        return (dx0 + u * dw, dy0 + v * dh)

    pool = font_pool or _FontPool(font_path)
    registered_fonts: set[str] = set()

    inserted = 0
    for ln in lines:
        text = ln.text.strip()
        if not text:
            continue

        pts = [_map_pt(p[0], p[1]) for p in ln.poly[:4]]
        p0, p1, p2, p3 = pts[0], pts[1], pts[2], pts[3]

        box_w = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        box_h = math.hypot(p3[0] - p0[0], p3[1] - p0[1])
        if box_w < 1.0 or box_h < 1.0:
            continue

        font_name, fpath, font_obj = pool.pick_for_text(text)
        if font_name not in registered_fonts:
            if fpath:
                page.insert_font(fontname=font_name, fontfile=fpath)
            else:
                page.insert_font(fontname=font_name, fontbuffer=font_obj.buffer)
            registered_fonts.add(font_name)

        # Angle of top edge in screen coords (y downward); PyMuPDF Matrix(angle) rotates CCW in PDF y-up
        angle_deg = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))

        fontsize = max(3.5, box_h * 0.86)
        nat_w = font_obj.text_length(text, fontsize=fontsize)
        if nat_w <= 0.1:
            continue

        h_scale = max(0.25, min(4.0, box_w / nat_w))

        # Place baseline ~85% down from top edge along the left edge vector (p0 -> p3)
        ox = p0[0] + (p3[0] - p0[0]) * 0.85
        oy = p0[1] + (p3[1] - p0[1]) * 0.85
        origin = pymupdf.Point(ox, oy)

        # First scale horizontally along local text baseline, then rotate to match scanned line angle
        mat = pymupdf.Matrix(h_scale, 1.0) * pymupdf.Matrix(-angle_deg)

        page.insert_text(
            origin,
            text,
            fontsize=fontsize,
            fontname=font_name,
            render_mode=3,  # Invisible, selectable & searchable
            morph=(origin, mat),
            overlay=True,
        )
        inserted += 1

    return inserted


def strip_existing_text_layer(page: pymupdf.Page) -> None:
    """Losslessly remove existing text layer from a page while preserving images & graphics."""
    page.add_redact_annot(page.rect, fill=False)
    page.apply_redactions(
        images=pymupdf.PDF_REDACT_IMAGE_NONE,
        graphics=getattr(pymupdf, "PDF_REDACT_LINE_ART_NONE", 0),
    )


def build_searchable_pdf(
    src_pdf_path: str | Path,
    out_pdf_path: str | Path,
    ocr_results_by_page: dict[int, dict[str, Any]],
    options: OcrOptions,
    skipped_pages: set[int] | None = None,
    font_path: str | None = None,
) -> dict[str, Any]:
    """Assemble the final dual-layer PDF with alignment, rotation, normalization, CCITT, and TOC."""
    skipped_pages = skipped_pages or set()
    resolved_font = font_path if font_path is not None else find_cjk_font_path()
    font_pool = _FontPool(resolved_font)

    src_doc = pymupdf.open(str(src_pdf_path))
    out_doc = pymupdf.open()
    try:
        src_toc = src_doc.get_toc(simple=False) or []
        page_sizes = [(float(p.rect.width), float(p.rect.height)) for p in src_doc]
        target_size = compute_trimmed_mean_size(page_sizes) if options.normalize_size else None

        rotated_count = 0
        overlaid_lines_total = 0

        for idx in range(src_doc.page_count):
            src_page = src_doc[idx]
            src_w, src_h = page_sizes[idx]
            is_skipped = (idx in skipped_pages) and (not options.force_overwrite)

            # Step 1: Build upright working stage page (native image or native-res CCITT G4)
            if options.ccitt_compress:
                # If force_overwrite is ON, strip old text from a temp copy before rasterizing
                if options.force_overwrite:
                    clean_tmp = pymupdf.open()
                    clean_tmp.insert_pdf(src_doc, from_page=idx, to_page=idx)
                    strip_existing_text_layer(clean_tmp[0])
                    ccitt_bytes = render_page_to_ccitt_g4_pdf(clean_tmp[0])
                    clean_tmp.close()
                else:
                    ccitt_bytes = render_page_to_ccitt_g4_pdf(src_page)
                stage_doc = pymupdf.open(stream=ccitt_bytes, filetype="pdf")
            else:
                stage_doc = pymupdf.open()
                stage_doc.insert_pdf(src_doc, from_page=idx, to_page=idx)
                if options.force_overwrite:
                    strip_existing_text_layer(stage_doc[0])

            try:
                # Step 2: Place clean background page into out_doc FIRST (handles normalization & 90° CW rotation)
                placement = build_page_placement(src_w, src_h, target_size, options.normalize_size)
                if placement.rotate_cw_90:
                    rotated_count += 1

                if not options.normalize_size:
                    out_doc.insert_pdf(stage_doc)
                    out_page = out_doc[-1]
                    text_rect = (0.0, 0.0, float(out_page.rect.width), float(out_page.rect.height))
                else:
                    out_page = out_doc.new_page(
                        width=placement.target_width,
                        height=placement.target_height,
                    )
                    out_page.show_pdf_page(
                        pymupdf.Rect(*placement.dest_rect),
                        stage_doc,
                        0,
                        rotate=90 if placement.rotate_cw_90 else 0,
                        keep_proportion=True,
                    )
                    text_rect = placement.dest_rect
            finally:
                stage_doc.close()

            # Step 3: Overlay invisible text directly onto out_page so the entire book shares 1 font xref
            if is_skipped and options.ccitt_compress:
                _copy_existing_text_spans(
                    src_page,
                    out_page,
                    resolved_font,
                    font_pool,
                    dest_rect=text_rect,
                    rotate_cw_90=placement.rotate_cw_90,
                )
            elif (not is_skipped) and (idx in ocr_results_by_page):
                page_res = ocr_results_by_page[idx]
                raw_lines, parsing_blocks, rep_w, rep_h = extract_ocr_lines_from_page_result(page_res)
                if raw_lines:
                    img_w, img_h = _infer_image_dimensions(
                        raw_lines, parsing_blocks, src_w, src_h, rep_w, rep_h
                    )
                    ordered_lines = order_lines_for_page(
                        raw_lines, parsing_blocks, page_width=img_w
                    )
                    overlaid_lines_total += overlay_invisible_text_on_page(
                        out_page,
                        ordered_lines,
                        img_w,
                        img_h,
                        font_path=resolved_font,
                        font_pool=font_pool,
                        dest_rect=text_rect,
                        rotate_cw_90=placement.rotate_cw_90,
                    )

            # Periodically shrink Fitz C-level image/glyph cache to keep peak RAM low on huge books
            if (idx + 1) % 25 == 0:
                try:
                    pymupdf.TOOLS.store_shrink(100)
                except Exception:
                    pass

        # Subset embedded CJK fonts so output PDF stays compact across all readers
        try:
            out_doc.subset_fonts()
        except Exception:
            pass

        # Preserve original bookmarks (TOC)
        if src_toc:
            try:
                out_doc.set_toc(src_toc)
            except Exception:
                # Fallback to simple 3-tuple TOC if extended link dicts reference removed objects
                simple_toc = [[item[0], item[1], item[2]] for item in src_toc if len(item) >= 3]
                if simple_toc:
                    out_doc.set_toc(simple_toc)

        out_path = Path(out_pdf_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_out = out_path.with_suffix(".pdf.tmp")
        out_doc.save(str(tmp_out), garbage=3, deflate=True)
        out_doc.close()
        os.replace(tmp_out, out_path)

        return {
            "page_count": len(page_sizes),
            "target_size": target_size,
            "rotated_pages": rotated_count,
            "bookmark_count": len(src_toc),
            "overlaid_lines": overlaid_lines_total,
        }
    finally:
        src_doc.close()
        if not out_doc.is_closed:
            out_doc.close()
        try:
            pymupdf.TOOLS.store_shrink(100)
        except Exception:
            pass


def _copy_existing_text_spans(
    src_page: pymupdf.Page,
    dst_page: pymupdf.Page,
    font_path: str | None,
    font_pool: _FontPool | None = None,
    dest_rect: tuple[float, float, float, float] | None = None,
    rotate_cw_90: bool = False,
) -> None:
    """Preserve selectable text on skipped pages when CCITT rasterizes the page image."""
    d = src_page.get_text("dict") or {}
    lines: list[OcrLine] = []
    for blk in d.get("blocks", []):
        if blk.get("type") != 0:
            continue
        for ln in blk.get("lines", []):
            txt = "".join(sp.get("text", "") for sp in ln.get("spans", [])).strip()
            bbox = ln.get("bbox")
            if txt and bbox and len(bbox) == 4:
                x0, y0, x1, y1 = [float(v) for v in bbox]
                lines.append(OcrLine(text=txt, poly=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]))
    if lines:
        overlay_invisible_text_on_page(
            dst_page,
            lines,
            float(src_page.rect.width),
            float(src_page.rect.height),
            font_path=font_path,
            font_pool=font_pool,
            dest_rect=dest_rect,
            rotate_cw_90=rotate_cw_90,
        )
