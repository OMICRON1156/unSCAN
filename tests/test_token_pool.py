"""Tests for sequential multi-key relay pool, 300s timeout failover, Beijing midnight reset, and chunk cache."""

from datetime import datetime, timezone
from pathlib import Path
import pytest
import pymupdf

from paddle_pdf_ocr.core.ocr_client import PaddleOcrRunner
from paddle_pdf_ocr.core.paddle_api import PollTimeoutError, RateLimitError
from paddle_pdf_ocr.core.token_pool import (
    BEIJING_TZ,
    AllTokensExhaustedError,
    TokenPool,
    TokensCoolingDownError,
    beijing_today_str,
    classify_api_error,
    is_past_midnight_resume_buffer,
)
from paddle_pdf_ocr.models import AppConfig, TokenItem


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

    idx, cur = pool.acquire(engine="PP-StructureV3")
    assert idx == 1 and cur.id == "1"

    # Sanitization hides raw tokens
    safe = pool.sanitize("Error using secret_token_alpha_1111 and secret_token_beta_2222")
    assert "secret_token_alpha_1111" not in safe
    assert "[Key#1]" in safe and "[Key#2]" in safe

    # Explicit daily quota error on key #1 -> relays to #2
    kind, has_next = pool.report_failure(
        t1.id, RuntimeError("HTTP 429 Daily quota exceeded"), engine="PP-StructureV3"
    )
    assert kind == "quota_daily" and has_next is True
    assert t1.status == "exhausted"

    idx2, cur2 = pool.acquire(engine="PP-StructureV3")
    assert idx2 == 2 and cur2.id == "2"

    # Explicit daily quota error on key #2 -> all exhausted for PP-StructureV3
    kind2, has_next2 = pool.report_failure(
        t2.id, RuntimeError("今日额度已尽"), engine="PP-StructureV3"
    )
    assert kind2 == "quota_daily" and has_next2 is False
    with pytest.raises(AllTokensExhaustedError):
        pool.acquire(engine="PP-StructureV3")


def test_per_engine_quota_isolation():
    t1 = TokenItem(id="1", token="tok_alpha_111111")
    pool = TokenPool([t1])

    pool.report_failure(
        t1.id, RuntimeError("Daily quota exceeded"), engine="PP-StructureV3", today="2026-12-31"
    )
    with pytest.raises(AllTokensExhaustedError):
        pool.acquire(engine="PP-StructureV3", today="2026-12-31")

    # Switching to PP-OCRv5 must still allow the same key!
    idx, cur = pool.acquire(engine="PP-OCRv5", today="2026-12-31")
    assert idx == 1 and cur.id == "1"


def test_error_classification_and_rate_limit_escalation():
    # Unrelated "limit" errors must NEVER ban a healthy key
    assert classify_api_error(RuntimeError("PDF exceeds file size limit of 50MB")) == "transient"
    assert classify_api_error(RuntimeError("Invalid page limit parameter")) == "transient"
    assert classify_api_error(RateLimitError("Too many requests")) == "rate_limit"
    assert classify_api_error(RuntimeError("HTTP 429 Daily quota exceeded")) == "quota_daily"
    assert classify_api_error(RuntimeError("HTTP 401 unauthorized")) == "auth"

    t1 = TokenItem(id="1", token="tok_11111111")
    t2 = TokenItem(id="2", token="tok_22222222")
    pool = TokenPool([t1, t2])
    now = 1000.0

    # First bare 429 puts Key #1 in 60s cooldown and immediately routes to Key #2
    kind, has_rec = pool.report_failure(
        t1.id, RateLimitError("Too many requests"), engine="PP-StructureV3", today="2026-12-31", now_ts=now, cooldown_sec=60.0
    )
    assert kind == "rate_limit" and has_rec is True
    idx, cur = pool.acquire(engine="PP-StructureV3", today="2026-12-31", now_ts=now + 5.0)
    assert idx == 2 and cur.id == "2"

    # If Key #2 also hits bare 429, acquire raises TokensCoolingDownError (not AllTokensExhaustedError!)
    pool.report_failure(
        t2.id, RateLimitError("Too many requests"), engine="PP-StructureV3", today="2026-12-31", now_ts=now + 10.0, cooldown_sec=60.0
    )
    with pytest.raises(TokensCoolingDownError) as exc_info:
        pool.acquire(engine="PP-StructureV3", today="2026-12-31", now_ts=now + 20.0)
    assert exc_info.value.wait_seconds >= 39.0

    # After cooldown expires, Key #1 becomes selectable again; a 2nd 429 escalates to daily exhaustion
    idx_after, cur_after = pool.acquire(engine="PP-StructureV3", today="2026-12-31", now_ts=now + 65.0)
    assert idx_after == 1 and cur_after.id == "1"
    kind_second, _ = pool.report_failure(
        t1.id, RateLimitError("Too many requests"), engine="PP-StructureV3", today="2026-12-31", now_ts=now + 66.0, cooldown_sec=60.0
    )
    assert kind_second == "quota_daily"
    assert t1.exhausted_dates.get("PP-StructureV3") == "2026-12-31"


def test_beijing_midnight_reset_and_non_destructive_probe():
    # 2026-12-31 16:00:30 UTC == 2027-01-01 00:00:30 Beijing (inside 00:01 grace buffer)
    t_inside = datetime(2026, 12, 31, 16, 0, 30, tzinfo=timezone.utc)
    assert beijing_today_str(t_inside) == "2027-01-01"
    assert is_past_midnight_resume_buffer(t_inside) is False

    # 2026-12-31 16:01:05 UTC == 2027-01-01 00:01:05 Beijing (past buffer -> safe to resume)
    t_ready = datetime(2026, 12, 31, 16, 1, 5, tzinfo=timezone.utc)
    assert is_past_midnight_resume_buffer(t_ready) is True
    assert datetime(2027, 1, 1, 0, 1, 5, tzinfo=BEIJING_TZ).strftime("%Y-%m-%d") == "2027-01-01"

    t_ok = TokenItem(id="1", token="tok_ok_111111")
    t_bad = TokenItem(id="2", token="tok_bad_222222", auth_status="invalid", status="invalid")
    pool = TokenPool([t_ok, t_bad])

    pool.record_usage(t_ok.id, "PP-StructureV3", 150, today="2026-12-31")
    pool.report_failure(t_ok.id, RuntimeError("daily quota exceeded"), engine="PP-StructureV3", today="2026-12-31")

    # Zero-quota connection probe returning "ready" MUST NOT wipe today's exhausted_dates
    pool.apply_probe_result(t_ok.id, True, "ready", "鉴权有效", engine="PP-StructureV3", today="2026-12-31")
    pub = pool.public_list(engine="PP-StructureV3", today="2026-12-31")
    assert pub[0]["status"] == "exhausted"
    assert pub[0]["today_pages"] == 150

    # Midnight rollover to 2027-01-01 clears exhausted_dates & today_pages, but keeps invalid auth intact
    reset_cnt = pool.reset_if_new_day(today="2027-01-01")
    assert reset_cnt == 1
    pub_next = pool.public_list(engine="PP-StructureV3", today="2027-01-01")
    assert pub_next[0]["status"] == "ready"
    assert pub_next[0]["today_pages"] == 0
    assert pub_next[1]["status"] == "invalid"


def test_legacy_config_migration_and_new_fields():
    legacy = {
        "tokens": [
            {"id": "a", "token": "legacy_tok_1111", "status": "exhausted", "exhausted_date": "2026-12-31"},
            {"id": "b", "token": "legacy_tok_2222", "status": "invalid"},
        ],
        "theme": "dark",
    }
    cfg = AppConfig.from_dict(legacy)
    assert cfg.accent_color == "blue"
    assert cfg.auto_check_updates is True
    assert cfg.window.close_action == "ask"
    assert cfg.appearance.bloom_opacity == 1.0
    assert cfg.tokens[0].exhausted_dates["PP-StructureV3"] == "2026-12-31"
    assert cfg.tokens[1].auth_status == "invalid"


async def test_chunk_resume_cache_and_token_failover(tmp_path: Path):
    pdf_path = tmp_path / "book.pdf"
    _make_dummy_pdf(pdf_path, pages=5)

    t1 = TokenItem(id="t1", token="tok_first_11111111")
    t2 = TokenItem(id="t2", token="tok_second_22222222")
    pool = TokenPool([t1, t2])
    pool_changes = 0

    def on_change() -> None:
        nonlocal pool_changes
        pool_changes += 1

    calls: list[tuple[str, list[int]]] = []

    async def flaky_caller(token: str, chunk_path: str, indices: list[int], engine: str):
        calls.append((token, list(indices)))
        if indices[0] == 2 and token == t1.token:
            raise RuntimeError("HTTP 429 daily quota exceeded")
        return [
            {"page_index": idx, "engine": engine, "prunedResult": {"rec_texts": [f"P{idx}"]}, "width": 400, "height": 600}
            for idx in indices
        ]

    runner = PaddleOcrRunner(
        pool,
        cache_root=tmp_path / ".cache",
        api_caller=flaky_caller,
        retry_delay_sec=0.01,
        on_pool_change=on_change,
    )

    res1 = await runner.recognize_pages(pdf_path, [0, 1, 2, 3, 4], engine="PP-StructureV3", chunk_pages=2)
    assert len(res1) == 5
    assert t1.status == "exhausted"
    assert t2.status == "active"
    assert t1.pages_today_for("PP-StructureV3") == 2
    assert t2.pages_today_for("PP-StructureV3") == 3
    assert pool_changes >= 4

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


async def test_300s_timeout_immediately_rotates_to_next_key(tmp_path: Path):
    pdf_path = tmp_path / "slow.pdf"
    _make_dummy_pdf(pdf_path, pages=2)

    t1 = TokenItem(id="t1", token="tok_slow_11111111")
    t2 = TokenItem(id="t2", token="tok_fast_22222222")
    pool = TokenPool([t1, t2])
    called_tokens: list[str] = []

    async def timeout_then_ok(token: str, chunk_path: str, indices: list[int], engine: str):
        called_tokens.append(token)
        if token == t1.token:
            raise PollTimeoutError("job-slow", 300.0)
        return [
            {"page_index": idx, "engine": engine, "prunedResult": {"rec_texts": [f"P{idx}"]}, "width": 400, "height": 600}
            for idx in indices
        ]

    runner = PaddleOcrRunner(
        pool,
        cache_root=tmp_path / ".cache",
        api_caller=timeout_then_ok,
        retry_delay_sec=0.01,
        cooldown_sec=60.0,
    )
    res = await runner.recognize_pages(pdf_path, [0, 1], engine="PP-StructureV3", chunk_pages=50)
    assert len(res) == 2
    assert called_tokens == [t1.token, t2.token]
    # Key #1 is cooled down (NOT permanently daily-exhausted)
    assert "PP-StructureV3" not in t1.exhausted_dates
    assert t1.cooldown_until > 0
    assert t2.pages_today_for("PP-StructureV3") == 2
