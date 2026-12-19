"""Native-resolution 1-bit CCITT Group 4 monochrome compression for scanned PDF pages."""

from __future__ import annotations

import io
import img2pdf
import pymupdf
from PIL import Image


def detect_page_native_resolution(page: pymupdf.Page) -> tuple[int, int]:
    """Determine the page's native pixel (width, height) without upscaling or downscaling.

    - If the page contains a single dominant raster image covering the page, use its exact
      native pixel width/height (accounting for image rotation on the page).
    - Otherwise infer effective DPI from the largest embedded image's pixel density,
      falling back to 200 DPI for purely vector pages.
    """
    rect = page.rect
    page_w_pt = max(1.0, float(rect.width))
    page_h_pt = max(1.0, float(rect.height))

    images = page.get_images(full=True)
    if not images:
        return (max(1, int(round(page_w_pt * 200.0 / 72.0))), max(1, int(round(page_h_pt * 200.0 / 72.0))))

    best_area = 0.0
    best_native: tuple[int, int] | None = None
    best_dpi: float | None = None

    for info in images:
        xref = info[0]
        pix_w = int(info[2] or 0)
        pix_h = int(info[3] or 0)
        if pix_w <= 0 or pix_h <= 0:
            continue

        rects = page.get_image_rects(xref)
        if rects:
            img_rect = rects[0]
            rw = max(1.0, float(img_rect.width))
            rh = max(1.0, float(img_rect.height))
            coverage = (rw * rh) / (page_w_pt * page_h_pt)
            if coverage >= 0.85 and (rw * rh) >= best_area:
                best_area = rw * rh
                # Align pixel orientation with rendered page orientation
                page_is_wide = page_w_pt > page_h_pt
                pix_is_wide = pix_w > pix_h
                if page_is_wide != pix_is_wide:
                    best_native = (pix_h, pix_w)
                else:
                    best_native = (pix_w, pix_h)
            elif (rw * rh) > best_area:
                best_area = rw * rh
                dpi_x = pix_w * 72.0 / rw
                dpi_y = pix_h * 72.0 / rh
                best_dpi = max(72.0, min(600.0, (dpi_x + dpi_y) / 2.0))
        else:
            if (pix_w * pix_h) > best_area:
                best_area = float(pix_w * pix_h)
                best_native = (pix_w, pix_h)

    if best_native is not None:
        return best_native

    dpi = best_dpi or 200.0
    return (
        max(1, int(round(page_w_pt * dpi / 72.0))),
        max(1, int(round(page_h_pt * dpi / 72.0))),
    )


def render_page_to_ccitt_g4_pdf(page: pymupdf.Page, threshold: int = 128) -> bytes:
    """Convert a PDF page directly to a native-resolution 1-bit CCITT Group 4 PDF page.

    - Preserves original image resolution (no resampling).
    - No extra background removal / adaptive filtering; uses direct 1-bit monochrome
      thresholding without dithering for sharp text and optimal Group 4 compression.
    - Embeds the raw Group 4 stream losslessly via img2pdf (/CCITTFaxDecode).
    """
    rect = page.rect
    page_w_pt = max(1.0, float(rect.width))
    page_h_pt = max(1.0, float(rect.height))

    target_px_w, target_px_h = detect_page_native_resolution(page)
    zoom_x = target_px_w / page_w_pt
    zoom_y = target_px_h / page_h_pt

    # Render page background (images + graphics, without adding new text) at exact native pixel size
    mat = pymupdf.Matrix(zoom_x, zoom_y)
    pix = page.get_pixmap(matrix=mat, colorspace=pymupdf.csGRAY, alpha=False)

    gray = Image.frombytes("L", (pix.width, pix.height), pix.samples)
    # Direct 1-bit conversion without dithering (preserves native sharpness & Group 4 ratio)
    mono = gray.point(lambda p: 255 if p >= threshold else 0, mode="1")

    tiff_buf = io.BytesIO()
    mono.save(tiff_buf, format="TIFF", compression="group4")
    tiff_bytes = tiff_buf.getvalue()
    tiff_buf.close()
    del pix, gray, mono

    layout_fun = img2pdf.get_layout_fun((page_w_pt, page_h_pt))
    return img2pdf.convert(tiff_bytes, layout_fun=layout_fun)
