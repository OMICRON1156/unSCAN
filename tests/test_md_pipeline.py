"""Tests for reused & refactored JSON -> Markdown cleaning and rendering pipeline."""

from paddle_pdf_ocr.core.md_builder import (
    fix_linebreaks_multilingual,
    render_cleaned_pages_to_markdown,
)
from paddle_pdf_ocr.core.md_cleaner import (
    clean_pure_ocr_page,
    clean_structure_page,
    html_table_to_markdown,
    normalize_page_number,
)


def test_normalize_page_number_arabic_and_roman():
    assert normalize_page_number("012") == "12"
    assert normalize_page_number(" - 45 - ") == "45"
    assert normalize_page_number("IV") == "iv"
    assert normalize_page_number("[xii]") == "xii"
    assert normalize_page_number("Chapter 1") is None


def test_cjk_aware_linebreaks_no_spurious_spaces():
    zh = "近代中国史纲的\n核心观点是\n多维度的。"
    assert fix_linebreaks_multilingual(zh) == "近代中国史纲的核心观点是多维度的。"

    en = "Economic trans-\nformation occurred\nin Europe."
    assert fix_linebreaks_multilingual(en) == "Economic transformation occurred in Europe."

    mixed = "研究显示GDP\n增长了5%"
    assert fix_linebreaks_multilingual(mixed) == "研究显示GDP增长了5%"


def test_html_table_to_markdown_with_colspan_and_pipe_escape():
    html = """
    <table>
      <tr><th>年份</th><th colspan="2">统计值</th></tr>
      <tr><td>1930</td><td>A|B</td><td>100</td></tr>
    </table>
    """
    md = html_table_to_markdown(html)
    lines = md.splitlines()
    assert lines[0] == "| 年份 | 统计值 |  |"
    assert lines[1] == "| --- | --- | --- |"
    assert lines[2] == "| 1930 | A\\|B | 100 |"


def test_structure_clean_and_markdown_drops_footnotes_keeps_tables_captions_and_printed_pages():
    page0 = clean_structure_page(
        {
            "prunedResult": {
                "parsing_res_list": [
                    {"block_id": 0, "block_label": "header", "block_order": 0, "block_content": "页眉标题"},
                    {"block_id": 1, "block_label": "number", "block_order": 1, "block_content": "12"},
                    {"block_id": 2, "block_label": "doc_title", "block_order": 2, "block_content": "## 第一章 导论"},
                    {"block_id": 3, "block_label": "text", "block_order": 3, "block_content": "这是第一段\n正文内容。"},
                    {"block_id": 4, "block_label": "table_caption", "block_order": 4, "block_content": "表1 历史数据汇总"},
                    {
                        "block_id": 5,
                        "block_label": "table",
                        "block_order": 5,
                        "block_content": "<table><tr><th>项目</th><th>数值</th></tr><tr><td>产量</td><td>42</td></tr></table>",
                    },
                    {"block_id": 6, "block_label": "footnote", "block_order": 6, "block_content": "1. 这是需要彻底去掉的脚注。"},
                    {"block_id": 7, "block_label": "footer", "block_order": 7, "block_content": "页脚内容"},
                ]
            }
        },
        page_index=0,
    )
    page1 = clean_structure_page(
        {
            "prunedResult": {
                "parsing_res_list": [
                    {"block_id": 0, "block_label": "paragraph_title", "block_order": 0, "block_content": "第一节 背景"},
                    {"block_id": 1, "block_label": "figure_caption", "block_order": 1, "block_content": "图1 示意图"},
                ]
            }
        },
        page_index=1,
    )

    md, stats = render_cleaned_pages_to_markdown([page0, page1], title="测试书名")
    assert "--- [第 12 页] ---" in md
    assert "--- [PDF 第 2 页] ---" in md
    assert "# 第一章 导论" in md
    assert "## 第一节 背景" in md
    assert "这是第一段正文内容。" in md
    assert "*表1 历史数据汇总*" in md
    assert "*图1 示意图*" in md
    assert "| 项目 | 数值 |" in md
    assert "脚注" not in md
    assert "页眉标题" not in md
    assert "页脚内容" not in md
    assert "## Notes" not in md
    assert stats["tables"] == 1
    assert stats["captions"] == 2
    assert stats["printed_pages_found"] == 1


def test_pure_ppocrv5_fallback_cleaner():
    page = clean_pure_ocr_page(
        {
            "width": 1000,
            "height": 1400,
            "prunedResult": {
                "rec_texts": ["15", "第二章 概述", "这是正文行。"],
                "rec_polys": [
                    [[480, 1340], [520, 1340], [520, 1370], [480, 1370]],
                    [[100, 120], [500, 120], [500, 180], [100, 180]],
                    [[100, 220], [800, 220], [800, 250], [100, 250]],
                ],
            },
        },
        page_index=0,
    )
    assert page["printed_page"] == "15"
    assert any(b["label"] == "paragraph_title" and b["text"] == "第二章 概述" for b in page["blocks"])
    assert any(b["text"] == "这是正文行。" for b in page["blocks"])
