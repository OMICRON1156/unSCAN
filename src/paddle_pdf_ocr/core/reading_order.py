"""Multi-column reading order sorting (block-guided + recursive XY-Cut fallback)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class OcrLine:
    """Normalized OCR line with 4-point polygon in source image pixel coordinates."""

    text: str
    poly: list[list[float]]  # [[x0,y0], [x1,y1], [x2,y2], [x3,y3]]
    score: float = 1.0

    @property
    def bbox(self) -> tuple[float, float, float, float]:
        xs = [p[0] for p in self.poly]
        ys = [p[1] for p in self.poly]
        return (min(xs), min(ys), max(xs), max(ys))

    @property
    def width(self) -> float:
        x0, _, x1, _ = self.bbox
        return max(0.0, x1 - x0)

    @property
    def height(self) -> float:
        _, y0, _, y1 = self.bbox
        return max(0.0, y1 - y0)

    @property
    def center(self) -> tuple[float, float]:
        x0, y0, x1, y1 = self.bbox
        return ((x0 + x1) / 2.0, (y0 + y1) / 2.0)


def _overlap_ratio(line_box: tuple[float, float, float, float], block_box: list[float] | tuple[float, ...]) -> float:
    lx0, ly0, lx1, ly1 = line_box
    bx0, by0, bx1, by1 = float(block_box[0]), float(block_box[1]), float(block_box[2]), float(block_box[3])
    ix0 = max(lx0, bx0)
    iy0 = max(ly0, by0)
    ix1 = min(lx1, bx1)
    iy1 = min(ly1, by1)
    if ix1 <= ix0 or iy1 <= iy0:
        return 0.0
    inter = (ix1 - ix0) * (iy1 - iy0)
    l_area = max(1e-6, (lx1 - lx0) * (ly1 - ly0))
    return inter / l_area


def _sort_top_to_bottom(lines: list[OcrLine]) -> list[OcrLine]:
    """Sort lines primarily top-to-bottom, grouping same-baseline lines left-to-right."""
    if len(lines) <= 1:
        return list(lines)
    heights = sorted(ln.height for ln in lines if ln.height > 0)
    med_h = heights[len(heights) // 2] if heights else 12.0
    row_tol = max(4.0, med_h * 0.45)

    ordered = sorted(lines, key=lambda ln: (ln.bbox[1], ln.bbox[0]))
    rows: list[list[OcrLine]] = []
    for ln in ordered:
        cy = ln.center[1]
        if rows and abs(cy - rows[-1][0].center[1]) <= row_tol:
            rows[-1].append(ln)
        else:
            rows.append([ln])

    result: list[OcrLine] = []
    for row in rows:
        row.sort(key=lambda ln: ln.bbox[0])
        result.extend(row)
    return result


def _find_vertical_gutter(lines: list[OcrLine], min_gap: float) -> float | None:
    """Find the widest clean vertical whitespace gap splitting lines into left/right columns."""
    if len(lines) < 2:
        return None
    intervals = sorted((ln.bbox[0], ln.bbox[2]) for ln in lines)
    merged: list[list[float]] = []
    for x0, x1 in intervals:
        if not merged or x0 > merged[-1][1]:
            merged.append([x0, x1])
        else:
            merged[-1][1] = max(merged[-1][1], x1)

    if len(merged) < 2:
        return None

    best_gap = 0.0
    best_split: float | None = None
    for i in range(len(merged) - 1):
        gap = merged[i + 1][0] - merged[i][1]
        if gap >= min_gap and gap > best_gap:
            best_gap = gap
            best_split = (merged[i][1] + merged[i + 1][0]) / 2.0
    return best_split


def _find_horizontal_cut(lines: list[OcrLine], min_gap: float) -> float | None:
    """Find a horizontal whitespace cut separating top/bottom bands."""
    if len(lines) < 2:
        return None
    intervals = sorted((ln.bbox[1], ln.bbox[3]) for ln in lines)
    merged: list[list[float]] = []
    for y0, y1 in intervals:
        if not merged or y0 > merged[-1][1]:
            merged.append([y0, y1])
        else:
            merged[-1][1] = max(merged[-1][1], y1)

    if len(merged) < 2:
        return None

    # Prefer the first clear horizontal band cut that separates spanning elements from columns
    best_gap = 0.0
    best_split: float | None = None
    for i in range(len(merged) - 1):
        gap = merged[i + 1][0] - merged[i][1]
        if gap >= min_gap and gap > best_gap:
            best_gap = gap
            best_split = (merged[i][1] + merged[i + 1][0]) / 2.0
    return best_split


def sort_lines_xy_cut(
    lines: list[OcrLine],
    page_width: float = 0.0,
    depth: int = 0,
) -> list[OcrLine]:
    """Recursively sort OCR lines into natural multi-column reading order.

    Handles full-width titles/abstracts above multi-column academic layouts cleanly:
    1. If a clean vertical column gutter exists across the whole group, split Left -> Right.
    2. Otherwise, check if full-width spanning lines prevent a vertical cut; if so,
       cut horizontally into bands first, then recurse to detect columns inside each band.
    3. Base case: sort lines top-to-bottom, left-to-right.
    """
    if len(lines) <= 1 or depth > 12:
        return _sort_top_to_bottom(lines)

    xs = [p for ln in lines for p in (ln.bbox[0], ln.bbox[2])]
    region_w = max(xs) - min(xs) if xs else page_width
    heights = sorted(ln.height for ln in lines if ln.height > 0)
    med_h = heights[len(heights) // 2] if heights else 14.0

    # 1. Try direct vertical column split (left column -> right column)
    min_v_gap = max(med_h * 0.9, region_w * 0.025)
    v_split = _find_vertical_gutter(lines, min_gap=min_v_gap)
    if v_split is not None:
        left = [ln for ln in lines if ln.center[0] < v_split]
        right = [ln for ln in lines if ln.center[0] >= v_split]
        if left and right:
            return sort_lines_xy_cut(left, page_width, depth + 1) + sort_lines_xy_cut(
                right, page_width, depth + 1
            )

    # 2. Check if there are full-width spanning lines (e.g. paper title) blocking a column cut
    wide_thresh = region_w * 0.58
    narrow_lines = [ln for ln in lines if ln.width < wide_thresh]
    wide_lines = [ln for ln in lines if ln.width >= wide_thresh]
    if wide_lines and len(narrow_lines) >= 2 and _find_vertical_gutter(narrow_lines, min_gap=min_v_gap) is not None:
        # Partition vertically around wide spanning elements
        wide_sorted = _sort_top_to_bottom(wide_lines)
        result: list[OcrLine] = []
        y_cursor = -1e9
        for wln in wide_sorted:
            wy0, wy1 = wln.bbox[1], wln.bbox[3]
            band = [ln for ln in narrow_lines if y_cursor <= ln.center[1] < wy0]
            if band:
                result.extend(sort_lines_xy_cut(band, page_width, depth + 1))
            result.append(wln)
            y_cursor = wy1
        tail = [ln for ln in narrow_lines if ln.center[1] >= y_cursor]
        if tail:
            result.extend(sort_lines_xy_cut(tail, page_width, depth + 1))
        return result

    # 3. Try horizontal band split if significant vertical gap exists (helps mixed layouts)
    h_split = _find_horizontal_cut(lines, min_gap=max(med_h * 1.4, 18.0))
    if h_split is not None:
        top = [ln for ln in lines if ln.center[1] < h_split]
        bottom = [ln for ln in lines if ln.center[1] >= h_split]
        if top and bottom:
            return sort_lines_xy_cut(top, page_width, depth + 1) + sort_lines_xy_cut(
                bottom, page_width, depth + 1
            )

    return _sort_top_to_bottom(lines)


def order_lines_for_page(
    lines: list[OcrLine],
    parsing_res_list: list[dict[str, Any]] | None = None,
    page_width: float = 0.0,
) -> list[OcrLine]:
    """Order OCR lines using PP-StructureV3 block_order when available, else XY-Cut."""
    if not lines:
        return []
    if not parsing_res_list:
        return sort_lines_xy_cut(lines, page_width=page_width)

    valid_blocks = [
        b for b in parsing_res_list if isinstance(b, dict) and b.get("block_bbox") and len(b["block_bbox"]) >= 4
    ]
    if not valid_blocks:
        return sort_lines_xy_cut(lines, page_width=page_width)

    valid_blocks.sort(
        key=lambda b: (
            b.get("block_order") is None,
            b.get("block_order") if b.get("block_order") is not None else 0,
            float(b["block_bbox"][1]),
            float(b["block_bbox"][0]),
        )
    )

    buckets: list[list[OcrLine]] = [[] for _ in valid_blocks]
    unmatched: list[OcrLine] = []

    for ln in lines:
        lbox = ln.bbox
        best_idx = -1
        best_ratio = 0.25  # minimum overlap threshold
        for idx, blk in enumerate(valid_blocks):
            ratio = _overlap_ratio(lbox, blk["block_bbox"])
            if ratio > best_ratio:
                best_ratio = ratio
                best_idx = idx
        if best_idx >= 0:
            buckets[best_idx].append(ln)
        else:
            unmatched.append(ln)

    ordered: list[OcrLine] = []
    for bucket in buckets:
        if bucket:
            ordered.extend(_sort_top_to_bottom(bucket))
    if unmatched:
        ordered.extend(sort_lines_xy_cut(unmatched, page_width=page_width))
    return ordered
