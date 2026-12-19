"""Page size normalization (80% trimmed integer mean) and landscape rotation geometry."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PagePlacement:
    """Target canvas size and centered proportional destination rectangle."""

    target_width: int
    target_height: int
    rotate_cw_90: bool
    dest_rect: tuple[float, float, float, float]


def is_landscape(width: float, height: float) -> bool:
    """Return True if the page's visual width exceeds its height."""
    return float(width) > float(height) + 1e-3


def effective_portrait_size(width: float, height: float) -> tuple[float, float]:
    """Return (w, h) after rotating landscape pages 90 degrees clockwise."""
    w, h = float(width), float(height)
    if is_landscape(w, h):
        return (h, w)
    return (w, h)


def compute_trimmed_mean_size(
    page_sizes: list[tuple[float, float]],
    trim_ratio: float = 0.10,
) -> tuple[int, int]:
    """Compute integer (width, height) using the middle 80% trimmed mean.

    1. Landscape pages (w > h) are counted using their post-90°-CW portrait dimensions (h, w).
    2. Widths and heights are each sorted ascending.
    3. Smallest 10% and largest 10% are dropped (when total pages >= 5).
    4. Arithmetic mean of the remaining middle 80% is rounded to integers.
    """
    if not page_sizes:
        return (595, 842)

    portrait_sizes = [effective_portrait_size(w, h) for w, h in page_sizes]
    widths = sorted(w for w, _ in portrait_sizes)
    heights = sorted(h for _, h in portrait_sizes)

    n = len(portrait_sizes)
    trim = int(n * trim_ratio) if n >= 5 else 0
    if trim * 2 >= n:
        trim = 0

    mid_w = widths[trim : n - trim]
    mid_h = heights[trim : n - trim]

    avg_w = max(1, int(round(sum(mid_w) / len(mid_w))))
    avg_h = max(1, int(round(sum(mid_h) / len(mid_h))))
    return (avg_w, avg_h)


def compute_centered_fit_rect(
    src_width: float,
    src_height: float,
    target_width: float,
    target_height: float,
    rotate_cw_90: bool = False,
) -> tuple[float, float, float, float]:
    """Compute a centered proportional (x0, y0, x1, y1) box inside target canvas."""
    eff_w = float(src_height if rotate_cw_90 else src_width)
    eff_h = float(src_width if rotate_cw_90 else src_height)

    if eff_w <= 0 or eff_h <= 0:
        return (0.0, 0.0, float(target_width), float(target_height))

    scale = min(float(target_width) / eff_w, float(target_height) / eff_h)
    draw_w = eff_w * scale
    draw_h = eff_h * scale
    x0 = (float(target_width) - draw_w) / 2.0
    y0 = (float(target_height) - draw_h) / 2.0
    return (x0, y0, x0 + draw_w, y0 + draw_h)


def build_page_placement(
    src_width: float,
    src_height: float,
    target_size: tuple[int, int] | None,
    normalize_size: bool,
) -> PagePlacement:
    """Calculate final placement for a page given normalization settings."""
    if not normalize_size or target_size is None:
        w = max(1, int(round(src_width)))
        h = max(1, int(round(src_height)))
        return PagePlacement(
            target_width=w,
            target_height=h,
            rotate_cw_90=False,
            dest_rect=(0.0, 0.0, float(src_width), float(src_height)),
        )

    rot = is_landscape(src_width, src_height)
    tw, th = target_size
    rect = compute_centered_fit_rect(src_width, src_height, tw, th, rotate_cw_90=rot)
    return PagePlacement(
        target_width=tw,
        target_height=th,
        rotate_cw_90=rot,
        dest_rect=rect,
    )
