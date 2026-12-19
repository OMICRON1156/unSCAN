"""Tests for 80% trimmed integer mean page size normalization and landscape geometry."""

from paddle_pdf_ocr.core.page_geometry import (
    build_page_placement,
    compute_centered_fit_rect,
    compute_trimmed_mean_size,
    is_landscape,
)


def test_trimmed_mean_drops_outer_10_percent_and_rounds_int():
    # 10 pages: 1 tiny outlier, 8 standard ~595x842, 1 giant outlier
    sizes = [
        (200.0, 300.0),
        (594.2, 841.4),
        (595.1, 842.0),
        (595.4, 842.3),
        (594.8, 841.9),
        (595.2, 842.1),
        (595.0, 841.8),
        (595.6, 842.4),
        (594.9, 842.2),
        (1600.0, 2200.0),
    ]
    tw, th = compute_trimmed_mean_size(sizes)
    assert isinstance(tw, int) and isinstance(th, int)
    assert (tw, th) == (595, 842)


def test_landscape_pages_counted_as_rotated_portrait():
    # Mix of portrait 600x800 and landscape 800x600 pages
    sizes = [(600.0, 800.0)] * 8 + [(800.0, 600.0)] * 2
    assert is_landscape(800.0, 600.0) is True
    assert is_landscape(600.0, 800.0) is False
    assert compute_trimmed_mean_size(sizes) == (600, 800)


def test_small_book_under_5_pages():
    sizes = [(500.4, 700.6), (502.4, 702.6)]
    assert compute_trimmed_mean_size(sizes) == (501, 702)


def test_centered_fit_rect_preserves_aspect_ratio_and_rotates():
    # Landscape 800x400 rotated 90 deg CW -> effective 400x800 inside 600x800 canvas
    x0, y0, x1, y1 = compute_centered_fit_rect(800, 400, 600, 800, rotate_cw_90=True)
    assert round(x1 - x0, 2) == 400.0
    assert round(y1 - y0, 2) == 800.0
    assert round(x0, 2) == 100.0
    assert round(y0, 2) == 0.0

    placement = build_page_placement(800, 400, (600, 800), normalize_size=True)
    assert placement.rotate_cw_90 is True
    assert (placement.target_width, placement.target_height) == (600, 800)
