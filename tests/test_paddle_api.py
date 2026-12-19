"""Unit tests for pure-httpx PaddleCloudClient and cross-platform config resolution."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

import httpx
import pytest

from paddle_pdf_ocr import config as cfg_mod
from paddle_pdf_ocr.core.ocr_client import _normalize_api_pages
from paddle_pdf_ocr.core.paddle_api import (
    AuthError,
    JobFailedError,
    PaddleCloudClient,
    RateLimitError,
    extract_pages_from_jsonl,
)


def test_paddle_cloud_client_submit_poll_and_presigned_jsonl(tmp_path: Path):
    chunk_pdf = tmp_path / "seg_0001.pdf"
    chunk_pdf.write_bytes(b"%PDF-1.4\n%mock\n")

    poll_calls = {"count": 0}
    seen_presigned_auth: list[str | None] = []

    jsonl_payload = (
        json.dumps(
            {
                "result": {
                    "dataInfo": {"pages": [{"width": 1200, "height": 1700}]},
                    "layoutParsingResults": [
                        {
                            "prunedResult": {
                                "parsing_res_list": [
                                    {"block_id": 0, "block_label": "text", "block_order": 0, "block_content": "测试段落"}
                                ]
                            }
                        }
                    ],
                }
            },
            ensure_ascii=False,
        )
        + "\n"
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "mock.paddle.local":
            assert request.headers.get("Authorization") == "Bearer tok_test_123"
            if request.method == "POST" and request.url.path == "/api/v2/ocr/jobs":
                return httpx.Response(200, json={"code": 0, "data": {"jobId": "job-42"}})
            if request.method == "GET" and request.url.path == "/api/v2/ocr/jobs/job-42":
                poll_calls["count"] += 1
                if poll_calls["count"] == 1:
                    return httpx.Response(200, json={"code": 0, "data": {"state": "running"}})
                return httpx.Response(
                    200,
                    json={
                        "code": 0,
                        "data": {
                            "state": "done",
                            "resultUrl": {"jsonUrl": "https://cdn.storage.local/result.jsonl?sig=abc"},
                        },
                    },
                )
        if request.url.host == "cdn.storage.local":
            # Pre-signed object storage URL must NOT receive the Bearer token header
            seen_presigned_auth.append(request.headers.get("Authorization"))
            return httpx.Response(200, text=jsonl_payload)
        return httpx.Response(404, json={"msg": "not found"})

    async def run() -> list[dict]:
        transport = httpx.MockTransport(handler)
        async with PaddleCloudClient(
            token="tok_test_123",
            base_url="https://mock.paddle.local",
            initial_poll_interval=0.01,
            max_poll_interval=0.02,
            transport=transport,
        ) as client:
            job_id = await client.submit_file("PP-StructureV3", str(chunk_pdf), {"visualize": False})
            assert job_id == "job-42"
            jsonl_data = await client.poll_until_done(job_id)
            raw_pages, data_info = extract_pages_from_jsonl(jsonl_data, "PP-StructureV3")
            return _normalize_api_pages(raw_pages, data_info, [5], "PP-StructureV3")

    pages = asyncio.run(run())
    assert poll_calls["count"] == 2
    assert seen_presigned_auth == [None]
    assert len(pages) == 1
    assert pages[0]["page_index"] == 5
    assert pages[0]["width"] == 1200.0
    assert pages[0]["height"] == 1700.0
    assert pages[0]["prunedResult"]["parsing_res_list"][0]["block_content"] == "测试段落"


def test_paddle_cloud_client_error_mapping():
    def make_client(status_code: int, body: dict) -> PaddleCloudClient:
        transport = httpx.MockTransport(lambda _req: httpx.Response(status_code, json=body))
        return PaddleCloudClient(
            token="tok_err",
            base_url="https://mock.paddle.local",
            initial_poll_interval=0.01,
            transport=transport,
        )

    async def check_auth():
        async with make_client(401, {"msg": "invalid token"}) as c:
            await c.get_job_status("0")

    async def check_rate_limit():
        async with make_client(429, {"msg": "daily quota exceeded"}) as c:
            await c.get_job_status("0")

    async def check_job_failed():
        async with make_client(200, {"code": 0, "data": {"state": "failed", "errorMsg": "bad pdf"}}) as c:
            await c.poll_until_done("job-99")

    with pytest.raises(AuthError):
        asyncio.run(check_auth())
    with pytest.raises(RateLimitError):
        asyncio.run(check_rate_limit())
    with pytest.raises(JobFailedError):
        asyncio.run(check_job_failed())


def test_cross_platform_config_paths(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.delenv("UNSCAN_HOME", raising=False)
    monkeypatch.delenv("PADDLE_PDF_OCR_HOME", raising=False)
    monkeypatch.delenv("UNSCAN_CACHE_DIR", raising=False)
    monkeypatch.delenv("PADDLE_PDF_OCR_CACHE_DIR", raising=False)

    # Custom env override
    monkeypatch.setenv("UNSCAN_HOME", str(tmp_path / "custom_home"))
    assert cfg_mod.default_user_data_dir() == (tmp_path / "custom_home").resolve()
    assert cfg_mod.default_config_path() == (tmp_path / "custom_home").resolve() / "config.json"
    assert cfg_mod.default_cache_dir() == (tmp_path / "custom_home").resolve() / "ocr_cache"

    # Frozen bundle resource root
    fake_bundle = tmp_path / "meipass_bundle"
    fake_bundle.mkdir()
    monkeypatch.setattr(cfg_mod.sys, "_MEIPASS", str(fake_bundle), raising=False)
    assert cfg_mod.resource_root() == fake_bundle.resolve()
