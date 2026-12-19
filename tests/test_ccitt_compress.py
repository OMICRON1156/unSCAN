"""Tests for native-resolution 1-bit CCITT Group 4 compression."""

import io
from pathlib import Path
import pikepdf
import pymupdf
from PIL import Image, ImageDraw

from paddle_pdf_ocr.core.ccitt_compress import (
    detect_page_native_resolution,
    render_page_to_ccitt_g4_pdf,
)


def test_ccitt_group4_preserves_native_resolution_and_uses_ccittfaxdecode(tmp_path: Path):
    # Create a 640x900 RGB scan image and embed into a PDF page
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

    with pikepdf.open(str(out_pdf)) as pdf:
        pg = pdf.pages[0]
        imgs = list(pg.get_images().values())
        assert len(imgs) == 1
        raw_img = imgs[0]
        assert "/CCITTFaxDecode" in str(raw_img["/Filter"])
        assert int(raw_img["/BitsPerComponent"]) == 1
        assert int(raw_img["/Width"]) == 640
        assert int(raw_img["/Height"]) == 900
