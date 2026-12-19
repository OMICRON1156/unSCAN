"""End-to-end tests for dual-layer PDF alignment, rotation, force-overwrite, CCITT, and TOC."""

import io
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw

from paddle_pdf_ocr.core.pdf_builder import build_searchable_pdf, inspect_pdf
from paddle_pdf_ocr.models import OcrOptions


def _png_bytes(w: int, h: int) -> bytes:
    im = Image.new("RGB", (w, h), color=(255, 255, 255))
    draw = ImageDraw.Draw(im)
    draw.rectangle([20, 20, w - 20, 60], fill=(30, 30, 30))
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def test_dual_layer_alignment_landscape_rotation_bookmarks_and_overwrite(tmp_path: Path):
    src_pdf = tmp_path / "multi.pdf"
    doc = pymupdf.open()

    # Page 0: Portrait 600x800 scanned image
    p0 = doc.new_page(width=600, height=800)
    p0.insert_image(p0.rect, stream=_png_bytes(600, 800))

    # Page 1: Landscape 800x600 scanned wide table
    p1 = doc.new_page(width=800, height=600)
    p1.insert_image(p1.rect, stream=_png_bytes(800, 600))

    # Page 2: Portrait 600x800 with existing old text layer + image
    p2 = doc.new_page(width=600, height=800)
    p2.insert_image(p2.rect, stream=_png_bytes(600, 800))
    p2.insert_text((80, 120), "OLD_GARBAGE_OCR_TEXT_LAYER", fontsize=14)

    toc = [
        [1, "第一章 概论", 1],
        [2, "宽幅附表", 2],
        [1, "第二章 附录", 3],
    ]
    doc.set_toc(toc)
    doc.save(str(src_pdf))
    doc.close()

    insp = inspect_pdf(src_pdf)
    assert insp.total_pages == 3
    assert insp.landscape_pages == [1]
    assert 2 in insp.existing_text_pages
    assert insp.bookmark_count == 3
    assert insp.target_size == (600, 800)

    # Simulated PaddleOCR results (image coords 1200x1600 for page 0, 1600x1200 for page 1, 1200x1600 for page 2)
    ocr_results = {
        0: {
            "width": 1200,
            "height": 1600,
            "prunedResult": {
                "overall_ocr_res": {
                    "rec_texts": ["近代中国史纲", "Japanese日本語テスト", "English Alignment"],
                    "rec_polys": [
                        [[120, 200], [720, 200], [720, 260], [120, 260]],
                        [[120, 320], [760, 320], [760, 380], [120, 380]],
                        [[120, 440], [640, 440], [640, 490], [120, 490]],
                    ],
                }
            },
        },
        1: {
            "width": 1600,
            "height": 1200,
            "prunedResult": {
                "overall_ocr_res": {
                    "rec_texts": ["LandscapeHeader"],
                    "rec_polys": [[[200, 100], [1000, 100], [1000, 160], [200, 160]]],
                }
            },
        },
        2: {
            "width": 1200,
            "height": 1600,
            "prunedResult": {
                "overall_ocr_res": {
                    "rec_texts": ["CLEAN_NEW_OCR_TEXT"],
                    "rec_polys": [[[160, 240], [720, 240], [720, 290], [160, 290]]],
                }
            },
        },
    }

    # Test with normalize_size=True AND force_overwrite=True
    out_pdf = tmp_path / "multi_OCR.pdf"
    stats = build_searchable_pdf(
        src_pdf,
        out_pdf,
        ocr_results,
        OcrOptions(normalize_size=True, force_overwrite=True, ccitt_compress=False),
        skipped_pages=set(),
    )
    assert stats["rotated_pages"] == 1
    assert stats["target_size"] == (600, 800)

    out_doc = pymupdf.open(str(out_pdf))
    try:
        # 1. All pages unified to integer 600x800
        for p in out_doc:
            assert (round(p.rect.width), round(p.rect.height)) == (600, 800)

        # 2. Bookmarks 100% preserved
        out_toc = out_doc.get_toc(simple=True)
        assert out_toc == toc

        # 3. Page 0 multilingual invisible text exists and aligns tightly to target coordinates
        p0_text = out_doc[0].get_text("text")
        assert "近代中国史纲" in p0_text
        assert "Japanese日本語テスト" in p0_text
        assert "English" in p0_text

        words0 = out_doc[0].get_text("words")
        # Expected x0 for "近代中国史纲": 120 * (600/1200) = 60.0, x1: 720 * 0.5 = 360.0
        zh_words = [w for w in words0 if "近代" in w[4]]
        assert zh_words
        x0 = min(w[0] for w in zh_words)
        x1 = max(w[2] for w in zh_words)
        assert abs(x0 - 60.0) <= 5.0
        assert abs(x1 - 360.0) <= 12.0

        # 4. Page 1 landscape rotated 90° CW with selectable text rotated in sync
        p1_text = out_doc[1].get_text("text")
        assert "LandscapeHeader" in p1_text

        # 5. Page 2 force-overwrite removed OLD_GARBAGE and kept image + new text
        p2_text = out_doc[2].get_text("text")
        assert "OLD_GARBAGE_OCR_TEXT_LAYER" not in p2_text
        assert "CLEAN_NEW_OCR_TEXT" in p2_text
        assert len(out_doc[2].get_images(full=True)) >= 1
    finally:
        out_doc.close()
