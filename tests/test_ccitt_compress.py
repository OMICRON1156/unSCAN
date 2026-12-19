"""Tests for native-resolution 1-bit CCITT Group 4 compression."""

import io
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw

from paddle_pdf_ocr.core.ccitt_compress import (
    detect_page_native_resolution,
    render_page_to_ccitt_g4_pdf,
)


def test_ccitt_group4_preserves_native_resolution_and_uses_ccittfaxdecode(tmp_path: Path):
    # Create a 640x900 RGB scan image with a dark bar on light paper
    img = Image.new("RGB", (640, 900), color=(250, 248, 240))
    draw = ImageDraw.Draw(img)
    draw.rectangle([80, 100, 560, 160], fill=(20, 20, 20))
    buf = io.BytesIO()
    img.save(buf, format="PNG")

    src_pdf = tmp_path / "scan.pdf"
    doc = pymupdf.open()
    page = doc.new_page(width=320, height=450)
    page.insert_image(page.rect, stream=buf.getvalue())
    doc.save(str(src_pdf))
    doc.close()

    doc2 = pymupdf.open(str(src_pdf))
    try:
        native_w, native_h = detect_page_native_resolution(doc2[0])
        assert (native_w, native_h) == (640, 900)
        ccitt_pdf_bytes = render_page_to_ccitt_g4_pdf(doc2[0])
    finally:
        doc2.close()

    out_pdf = tmp_path / "ccitt.pdf"
    out_pdf.write_bytes(ccitt_pdf_bytes)

    out_doc = pymupdf.open(str(out_pdf))
    try:
        pg = out_doc[0]
        imgs = pg.get_images(full=True)
        assert len(imgs) == 1
        xref = imgs[0][0]
        assert imgs[0][2] == 640
        assert imgs[0][3] == 900
        assert imgs[0][4] == 1  # BitsPerComponent == 1
        obj_def = out_doc.xref_object(xref)
        assert "/CCITTFaxDecode" in obj_def

        # Verify polarity: paper background must stay bright white, drawn bar must stay dark black
        rendered = pg.get_pixmap(matrix=pymupdf.Matrix(2, 2), colorspace=pymupdf.csGRAY, alpha=False)
        paper_px = rendered.pixel(20, 20)[0]
        ink_px = rendered.pixel(200, 130)[0]
        assert paper_px > 240
        assert ink_px < 15
    finally:
        out_doc.close()
