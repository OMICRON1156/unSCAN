"""Tests for multi-column reading order sorting."""

from paddle_pdf_ocr.core.reading_order import OcrLine, order_lines_for_page, sort_lines_xy_cut


def _line(text: str, x0: float, y0: float, x1: float, y1: float) -> OcrLine:
    return OcrLine(text=text, poly=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]])


def test_xy_cut_academic_title_over_two_columns():
    lines = [
        _line("Right Col 1", 540, 150, 920, 175),
        _line("Left Col 2", 60, 195, 440, 220),
        _line("Full Width Paper Title Spanning Both Columns", 60, 40, 920, 80),
        _line("Right Col 2", 540, 195, 920, 220),
        _line("Left Col 1", 60, 150, 440, 175),
    ]
    ordered = sort_lines_xy_cut(lines, page_width=1000)
    texts = [ln.text for ln in ordered]
    assert texts == [
        "Full Width Paper Title Spanning Both Columns",
        "Left Col 1",
        "Left Col 2",
        "Right Col 1",
        "Right Col 2",
    ]


def test_block_guided_ordering_respects_block_order():
    lines = [
        _line("Col2 Line1", 520, 100, 900, 130),
        _line("Col1 Line1", 50, 100, 430, 130),
        _line("Col1 Line2", 50, 140, 430, 170),
    ]
    blocks = [
        {"block_order": 2, "block_bbox": [510, 90, 910, 200]},
        {"block_order": 1, "block_bbox": [40, 90, 440, 200]},
    ]
    ordered = order_lines_for_page(lines, parsing_res_list=blocks, page_width=1000)
    assert [ln.text for ln in ordered] == ["Col1 Line1", "Col1 Line2", "Col2 Line1"]
