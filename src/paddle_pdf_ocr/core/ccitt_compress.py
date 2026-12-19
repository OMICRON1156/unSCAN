"""Native-resolution 1-bit CCITT Group 4 monochrome compression for scanned PDF pages."""

from __future__ import annotations

import io
import pymupdf
from PIL import Image

_TIFF_TAG_PHOTOMETRIC = 262
_TIFF_TAG_STRIP_OFFSETS = 273
_TIFF_TAG_ROWS_PER_STRIP = 278
_TIFF_TAG_STRIP_BYTE_COUNTS = 279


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


def _wrap_ccitt_g4_in_pdf(
    g4_stream: bytes,
    width_px: int,
    height_px: int,
    page_w_pt: float,
    page_h_pt: float,
    *,
    black_is_1: bool,
) -> bytes:
    """Wrap a raw CCITT Group 4 fax stream in a minimal single-page PDF (/CCITTFaxDecode)."""
    decode_parms = (
        f"<< /K -1 /Columns {width_px} /Rows {height_px} "
        f"/BlackIs1 {'true' if black_is_1 else 'false'} >>"
    )
    img_dict = (
        f"<< /Type /XObject /Subtype /Image /Width {width_px} /Height {height_px} "
        f"/ColorSpace /DeviceGray /BitsPerComponent 1 "
        f"/Filter /CCITTFaxDecode /DecodeParms {decode_parms} "
        f"/Length {len(g4_stream)} >>\nstream\n"
    ).encode("ascii") + g4_stream + b"\nendstream"

    content = f"q {page_w_pt:.4f} 0 0 {page_h_pt:.4f} 0 0 cm /Im0 Do Q\n".encode("ascii")
    content_obj = (
        f"<< /Length {len(content)} >>\nstream\n".encode("ascii") + content + b"endstream"
    )

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_w_pt:.4f} {page_h_pt:.4f}] "
            f"/Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>"
        ).encode("ascii"),
        img_dict,
        content_obj,
    ]

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: list[int] = [0]
    for obj_num, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out.extend(f"{obj_num} 0 obj\n".encode("ascii"))
        out.extend(body)
        out.extend(b"\nendobj\n")

    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    out.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(out)


def render_page_to_ccitt_g4_pdf(page: pymupdf.Page, threshold: int = 128) -> bytes:
    """Convert a PDF page directly to a native-resolution 1-bit CCITT Group 4 PDF page.

    - Preserves original image resolution (no resampling).
    - Uses direct 1-bit monochrome thresholding without dithering for sharp text
      and optimal Group 4 compression.
    - Embeds the raw Group 4 stream losslessly as a PDF /CCITTFaxDecode image XObject.
    """
    rect = page.rect
    page_w_pt = max(1.0, float(rect.width))
    page_h_pt = max(1.0, float(rect.height))

    target_px_w, target_px_h = detect_page_native_resolution(page)
    zoom_x = target_px_w / page_w_pt
    zoom_y = target_px_h / page_h_pt

    # Render page background (images + graphics) at exact native pixel size
    mat = pymupdf.Matrix(zoom_x, zoom_y)
    pix = page.get_pixmap(matrix=mat, colorspace=pymupdf.csGRAY, alpha=False)
    px_w, px_h = pix.width, pix.height

    gray = Image.frombytes("L", (px_w, px_h), pix.samples)
    # Direct 1-bit conversion without dithering (preserves native sharpness & Group 4 ratio)
    mono = gray.point(lambda p: 255 if p >= threshold else 0, mode="1")

    tiff_buf = io.BytesIO()
    mono.save(
        tiff_buf,
        format="TIFF",
        compression="group4",
        tiffinfo={_TIFF_TAG_ROWS_PER_STRIP: px_h},
    )
    tiff_bytes = tiff_buf.getvalue()
    tiff_buf.close()
    del pix, gray, mono

    with Image.open(io.BytesIO(tiff_bytes)) as tiff_img:
        tags = tiff_img.tag_v2
        photometric = int(tags.get(_TIFF_TAG_PHOTOMETRIC, 0))
        offsets = tags[_TIFF_TAG_STRIP_OFFSETS]
        counts = tags[_TIFF_TAG_STRIP_BYTE_COUNTS]
        if isinstance(offsets, int):
            offsets = (offsets,)
        if isinstance(counts, int):
            counts = (counts,)
        g4_stream = b"".join(
            tiff_bytes[off : off + cnt] for off, cnt in zip(offsets, counts)
        )

    # TIFF PhotometricInterpretation: 0 = MinIsWhite (standard fax), 1 = MinIsBlack
    return _wrap_ccitt_g4_in_pdf(
        g4_stream,
        px_w,
        px_h,
        page_w_pt,
        page_h_pt,
        black_is_1=(photometric == 1),
    )
