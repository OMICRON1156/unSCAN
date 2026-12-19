"""Tests for sequential multi-token relay pool and 50-page chunk resume cache."""

from pathlib import Path
import pytest
import pymupdf

from paddle_pdf_ocr.core.ocr_client import PaddleOcrRunner
from paddle_pdf_ocr.core.token_pool import AllTokensExhaustedError, TokenPool
from paddle_pdf_ocr.models import TokenItem


def _make_dummy_pdf(path: Path, pages: int) -> None:
    doc = pymupdf.open()
    for i in range(pages):
        p = doc.new_page(width=400, height=600)
        p.insert_text((50, 100), f"Page {i + 1}")
    doc.save(str(path))
    doc.close()


def test_sequential_token_relay_and_sanitization():
    t1 = TokenItem(id="1", token="secret_token_alpha_1111")
    t2 = TokenItem(id="2", token="secret_token_beta_2222")
    pool = TokenPool([t1, t2])

    idx, cur = pool.acquire()
    assert idx == 1 and cur.id == "1"

    # Sanitization hides raw tokens
    safe = pool.sanitize("Error using secret_token_alpha_1111 and secret_token_beta_2222")
    assert "secret_token_alpha_1111" not in safe
    assert "[Token#1]" in safe and "[Token#2]" in safe

    # Quota error on token #1 -> relays to #2
    kind, has_next = pool.report_failure(t1.id, RuntimeError("HTTP 429 Daily quota exceeded"))
    assert kind == "quota" and has_next is True
    assert t1.status == "exhausted"

    idx2, cur2 = pool.acquire()
    assert idx2 == 2 and cur2.id == "2"

    # Quota error on token #2 -> all exhausted
    kind2, has_next2 = pool.report_failure(t2.id, RuntimeError("429 rate limit"))
    assert kind2 == "quota" and has_next2 is False
    with pytest.raises(AllTokensExhaustedError):
        pool.acquire()


async def test_chunk_resume_cache_and_token_failover(tmp_path: Path):
    pdf_path = tmp_path / "book.pdf"
    _make_dummy_pdf(pdf_path, pages=5)

    t1 = TokenItem(id="t1", token="tok_first_11111111")
    t2 = TokenItem(id="t2", token="tok_second_22222222")
    pool = TokenPool([t1, t2])

    calls: list[tuple[str, list[int]]] = []

    async def flaky_caller(token: str, chunk_path: str, indices: list[int], engine: str):
        calls.append((token, list(indices)))
        # First chunk succeeds on t1; second chunk hits 429 on t1 -> must seamlessly switch to t2!
        if indices[0] == 2 and token == t1.token:
            raise RuntimeError("HTTP 429 daily quota exceeded")
        return [
            {"page_index": idx, "engine": engine, "prunedResult": {"rec_texts": [f"P{idx}"]}, "width": 400, "height": 600}
            for idx in indices
        ]

    runner = PaddleOcrRunner(pool, cache_root=tmp_path / ".cache", api_caller=flaky_caller, retry_delay_sec=0.01)

    # First run with chunk_pages=2 (chunks: [0,1], [2,3], [4])
    res1 = await runner.recognize_pages(pdf_path, [0, 1, 2, 3, 4], engine="PP-StructureV3", chunk_pages=2)
    assert len(res1) == 5
    assert t1.status == "exhausted"
    assert t2.status == "active"

    # Verify cache is persisted (3 chunks, 5 pages)
    st = runner.inspect_cache(pdf_path, "PP-StructureV3")
    assert st.cached_chunks == 3 and st.cached_pages == 5

    # Second run MUST reuse all 3 cached chunks without calling API again
    calls.clear()
    res2 = await runner.recognize_pages(pdf_path, [0, 1, 2, 3, 4], engine="PP-StructureV3", chunk_pages=2)
    assert len(res2) == 5
    assert calls == []

    # Cleanup deletes cache
    runner.clear_cache(pdf_path, "PP-StructureV3")
    assert runner.inspect_cache(pdf_path, "PP-StructureV3").cached_chunks == 0
