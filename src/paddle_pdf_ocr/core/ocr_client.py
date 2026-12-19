"""50-page chunked PaddleOCR API client with sequential token relay and resume cache."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import shutil
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Awaitable, Callable

import pymupdf

from ..config import default_cache_dir
from ..models import EngineType
from .token_pool import AllTokensExhaustedError, TokenPool

MAX_TRANSIENT_ATTEMPTS = 3


def book_stem(pdf_path: str | Path) -> str:
    """Extract clean file stem (reused from OMICRON1156/pdf-academic-translator).

    Strips accidental double '.pdf.pdf' extensions and illegal Windows path characters.
    """
    stem = os.path.basename(str(pdf_path))
    while stem.lower().endswith(".pdf"):
        stem = stem[:-4]
    for ch in '<>:"/\\|?*':
        stem = stem.replace(ch, "_")
    return stem.strip().rstrip(". ") or "document"


def file_fingerprint(pdf_path: str | Path, engine: EngineType) -> str:
    """Compute a deterministic cache key based on path, size, mtime, and engine."""
    p = Path(pdf_path).resolve()
    stat = p.stat()
    raw = f"{str(p).lower()}|{stat.st_size}|{stat.st_mtime_ns}|{engine}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def extract_pages_to_pdf(pdf_path: str | Path, page_indices: list[int], out_path: str | Path) -> None:
    """Extract specific 0-based page indices into a temporary chunk PDF (upright as-is)."""
    src = pymupdf.open(str(pdf_path))
    out = pymupdf.open()
    try:
        for idx in page_indices:
            out.insert_pdf(src, from_page=idx, to_page=idx)
        out.save(str(out_path))
    finally:
        out.close()
        src.close()


def _page_size_from_data_info(data_info: dict[str, Any] | None, local_idx: int) -> tuple[float | None, float | None]:
    if not isinstance(data_info, dict):
        return (None, None)
    pages = data_info.get("pages")
    if isinstance(pages, list) and local_idx < len(pages) and isinstance(pages[local_idx], dict):
        w = pages[local_idx].get("width")
        h = pages[local_idx].get("height")
        if w and h:
            return (float(w), float(h))
    w = data_info.get("width")
    h = data_info.get("height")
    if w and h:
        return (float(w), float(h))
    return (None, None)


def _normalize_api_pages(
    raw_pages: list[dict[str, Any]],
    data_info: dict[str, Any],
    page_indices: list[int],
    engine: EngineType,
) -> list[dict[str, Any]]:
    """Convert raw PaddleOCR cloud API page items into unified cacheable dicts."""
    pages_out: list[dict[str, Any]] = []

    for local_idx, orig_page_idx in enumerate(page_indices):
        if local_idx >= len(raw_pages):
            pages_out.append(
                {
                    "page_index": orig_page_idx,
                    "engine": engine,
                    "prunedResult": {},
                    "width": None,
                    "height": None,
                }
            )
            continue

        raw = raw_pages[local_idx]
        pruned = raw.get("prunedResult") if isinstance(raw, dict) else {}
        if not isinstance(pruned, dict):
            pruned = {}

        w, h = _page_size_from_data_info(data_info, local_idx)
        if not (w and h):
            w = pruned.get("width") or raw.get("width")
            h = pruned.get("height") or raw.get("height")
        if not (w and h):
            doc_pre = pruned.get("doc_preprocessor_res")
            if isinstance(doc_pre, dict):
                w = doc_pre.get("width")
                h = doc_pre.get("height")

        pages_out.append(
            {
                "page_index": orig_page_idx,
                "engine": engine,
                "prunedResult": pruned,
                "width": float(w) if w else None,
                "height": float(h) if h else None,
            }
        )
    return pages_out


async def _default_sdk_call(
    token: str,
    chunk_path: str,
    page_indices: list[int],
    engine: EngineType,
) -> list[dict[str, Any]]:
    """Invoke the official PaddleOCR cloud API via lightweight httpx client for one chunk PDF."""
    from .paddle_api import PaddleCloudClient, extract_pages_from_jsonl

    if engine == "PP-StructureV3":
        payload = {
            "useDocOrientationClassify": False,
            "useDocUnwarping": False,
            "useTextlineOrientation": True,
            "useTableRecognition": True,
            "useSealRecognition": False,
            "useChartRecognition": False,
            "returnMarkdownImages": False,
            "visualize": False,
        }
    else:
        payload = {
            "useDocOrientationClassify": False,
            "useDocUnwarping": False,
            "useTextlineOrientation": True,
            "visualize": False,
        }

    async with PaddleCloudClient(token=token, request_timeout=180.0, poll_timeout=900.0) as client:
        job_id = await client.submit_file(engine, chunk_path, payload)
        jsonl_data = await client.poll_until_done(job_id)

    raw_pages, data_info = extract_pages_from_jsonl(jsonl_data, engine)
    return _normalize_api_pages(raw_pages, data_info, page_indices, engine)


async def test_token_connection(token: str) -> tuple[bool, str, str]:
    """Zero-quota connectivity & auth probe for an AI Studio token.

    Returns (ok, status_code_label, human_message).
    status_code_label is one of: 'ready', 'invalid', 'exhausted', 'network'.
    """
    clean = (token or "").strip()
    if not clean:
        return (False, "invalid", "令牌为空")

    from .paddle_api import (
        APIError,
        AuthError,
        InvalidRequestError,
        JobFailedError,
        NetworkError,
        PaddleCloudClient,
        RateLimitError,
        RequestTimeoutError,
    )

    try:
        async with PaddleCloudClient(token=clean, request_timeout=20.0, poll_timeout=20.0) as client:
            await client.get_job_status("0")
        return (True, "ready", "连接测试通过")
    except AuthError:
        return (False, "invalid", "令牌无效或已过期（401/403）")
    except RateLimitError:
        return (False, "exhausted", "该令牌今日额度已耗尽（429）")
    except (InvalidRequestError, JobFailedError):
        return (True, "ready", "连接测试通过（鉴权有效）")
    except APIError as e:
        if getattr(e, "status_code", None) in (400, 404):
            return (True, "ready", "连接测试通过（鉴权有效）")
        if getattr(e, "status_code", None) in (401, 403):
            return (False, "invalid", "令牌无效或已过期")
        if getattr(e, "status_code", None) == 429:
            return (False, "exhausted", "该令牌今日额度已耗尽")
        return (False, "network", f"接口返回异常：{e}")
    except (NetworkError, RequestTimeoutError) as e:
        return (False, "network", f"无法连接 PaddleOCR 接口：{e}")
    except Exception as e:
        return (False, "network", f"测试连接失败：{type(e).__name__}: {e}")


ApiCaller = Callable[[str, str, list[int], EngineType], Awaitable[list[dict[str, Any]]]]
LogCallback = Callable[[str, str], None]
ProgressCallback = Callable[[int, int, int, int, int | None], None]
PauseCheck = Callable[[], Awaitable[bool]]


@dataclass
class ChunkCacheStatus:
    cached_chunks: int
    cached_pages: int


class PaddleOcrRunner:
    """Executes 50-page chunked OCR with sequential multi-token relay and disk resume cache."""

    def __init__(
        self,
        token_pool: TokenPool,
        cache_root: Path | None = None,
        api_caller: ApiCaller | None = None,
        retry_delay_sec: float = 3.0,
    ) -> None:
        self.token_pool = token_pool
        self.cache_root = Path(cache_root) if cache_root else default_cache_dir()
        self.api_caller = api_caller or _default_sdk_call
        self.retry_delay_sec = retry_delay_sec

    def cache_dir_for(self, pdf_path: str | Path, engine: EngineType) -> Path:
        return self.cache_root / file_fingerprint(pdf_path, engine)

    def inspect_cache(self, pdf_path: str | Path, engine: EngineType) -> ChunkCacheStatus:
        cdir = self.cache_dir_for(pdf_path, engine)
        if not cdir.exists():
            return ChunkCacheStatus(cached_chunks=0, cached_pages=0)
        chunks = 0
        pages = 0
        for p in sorted(cdir.glob("chunk_*.json")):
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                pg_list = data.get("pages", [])
                if isinstance(pg_list, list) and pg_list:
                    chunks += 1
                    pages += len(pg_list)
            except Exception:
                continue
        return ChunkCacheStatus(cached_chunks=chunks, cached_pages=pages)

    def clear_cache(self, pdf_path: str | Path, engine: EngineType) -> None:
        cdir = self.cache_dir_for(pdf_path, engine)
        if not cdir.exists():
            return
        shutil.rmtree(cdir, ignore_errors=True)

    def cache_stats(self) -> dict[str, Any]:
        """Return size & entry counts for the OCR cache directory."""
        root = self.cache_root
        total_bytes = 0
        file_count = 0
        book_dirs = 0
        chunk_count = 0

        if root.exists():
            try:
                for entry in root.iterdir():
                    if entry.is_dir():
                        book_dirs += 1
                for dirpath, _dirnames, filenames in os.walk(root):
                    for fname in filenames:
                        fpath = Path(dirpath) / fname
                        file_count += 1
                        if fname.startswith("chunk_") and fname.endswith(".json"):
                            chunk_count += 1
                        try:
                            total_bytes += fpath.stat().st_size
                        except OSError:
                            pass
            except OSError:
                pass

        return {
            "cache_dir": str(root),
            "total_bytes": total_bytes,
            "total_mb": round(total_bytes / (1024 * 1024), 2),
            "file_count": file_count,
            "book_dirs": book_dirs,
            "chunk_count": chunk_count,
        }

    def clear_all_cache(self) -> dict[str, Any]:
        """Remove all cached chunk JSONs and leftover temporary folders under cache_root."""
        before = self.cache_stats()
        root = self.cache_root
        deleted_entries = 0
        if root.exists():
            for entry in list(root.iterdir()):
                try:
                    if entry.is_dir():
                        shutil.rmtree(entry, ignore_errors=True)
                    else:
                        entry.unlink(missing_ok=True)
                    deleted_entries += 1
                except OSError:
                    pass
        root.mkdir(parents=True, exist_ok=True)
        after = self.cache_stats()
        freed_bytes = max(0, before["total_bytes"] - after["total_bytes"])
        return {
            "deleted_entries": deleted_entries,
            "freed_bytes": freed_bytes,
            "freed_mb": round(freed_bytes / (1024 * 1024), 2),
            "cache_info": after,
        }

    async def recognize_pages(
        self,
        pdf_path: str | Path,
        page_indices: list[int],
        engine: EngineType = "PP-StructureV3",
        chunk_pages: int = 50,
        log_cb: LogCallback | None = None,
        progress_cb: ProgressCallback | None = None,
        pause_check: PauseCheck | None = None,
    ) -> dict[int, dict[str, Any]]:
        """Recognize the specified 0-based pages in chunks of `chunk_pages` (default 50).

        Returns a mapping {orig_page_index: normalized_page_dict}.
        Completed chunks are persisted immediately for resume-after-interruption.
        """
        if not page_indices:
            return {}

        cdir = self.cache_dir_for(pdf_path, engine)
        cdir.mkdir(parents=True, exist_ok=True)

        chunks: list[list[int]] = [
            page_indices[i : i + chunk_pages] for i in range(0, len(page_indices), chunk_pages)
        ]
        total_chunks = len(chunks)
        results_by_page: dict[int, dict[str, Any]] = {}
        done_chunks = 0
        done_pages = 0

        for chunk_idx, indices in enumerate(chunks, start=1):
            if pause_check is not None:
                should_stop = await pause_check()
                if should_stop:
                    raise asyncio.CancelledError("Task paused or cancelled by user")

            chunk_key = f"chunk_{indices[0] + 1:05d}_{indices[-1] + 1:05d}.json"
            chunk_cache_path = cdir / chunk_key

            # 1. Reuse existing valid resume cache (never delete on startup!)
            cached = self._load_valid_chunk_cache(chunk_cache_path, indices)
            if cached is not None:
                for pg in cached:
                    results_by_page[int(pg["page_index"])] = pg
                done_chunks += 1
                done_pages += len(indices)
                if log_cb:
                    log_cb(
                        "INFO",
                        f"[{os.path.basename(str(pdf_path))}] 复用断点缓存：第 {chunk_idx}/{total_chunks} 包（第 {indices[0]+1}-{indices[-1]+1} 页）",
                    )
                if progress_cb:
                    progress_cb(done_chunks, total_chunks, done_pages, len(page_indices), None)
                continue

            # 2. Extract 50-page temporary PDF chunk and submit via sequential TokenPool relay
            with tempfile.TemporaryDirectory(dir=str(cdir)) as tmp_dir:
                tmp_pdf = os.path.join(tmp_dir, f"seg_{chunk_idx:04d}.pdf")
                extract_pages_to_pdf(pdf_path, indices, tmp_pdf)

                chunk_pages_res, used_token_idx = await self._call_chunk_with_relay(
                    pdf_name=os.path.basename(str(pdf_path)),
                    tmp_pdf=tmp_pdf,
                    indices=indices,
                    chunk_idx=chunk_idx,
                    total_chunks=total_chunks,
                    engine=engine,
                    log_cb=log_cb,
                )

            # 3. Persist chunk result atomically
            tmp_json = chunk_cache_path.with_suffix(".json.tmp")
            tmp_json.write_text(
                json.dumps({"indices": indices, "pages": chunk_pages_res}, ensure_ascii=False),
                encoding="utf-8",
            )
            os.replace(tmp_json, chunk_cache_path)

            for pg in chunk_pages_res:
                results_by_page[int(pg["page_index"])] = pg

            done_chunks += 1
            done_pages += len(indices)
            if progress_cb:
                progress_cb(done_chunks, total_chunks, done_pages, len(page_indices), used_token_idx)

        return results_by_page

    def _load_valid_chunk_cache(
        self, cache_path: Path, expected_indices: list[int]
    ) -> list[dict[str, Any]] | None:
        if not cache_path.exists():
            return None
        try:
            data = json.loads(cache_path.read_text(encoding="utf-8"))
            if data.get("indices") != expected_indices:
                return None
            pages = data.get("pages")
            if isinstance(pages, list) and len(pages) == len(expected_indices):
                return pages
        except Exception:
            return None
        return None

    async def _call_chunk_with_relay(
        self,
        pdf_name: str,
        tmp_pdf: str,
        indices: list[int],
        chunk_idx: int,
        total_chunks: int,
        engine: EngineType,
        log_cb: LogCallback | None,
    ) -> tuple[list[dict[str, Any]], int]:
        transient_attempts = 0

        while True:
            token_idx, token_item = self.token_pool.acquire()
            t0 = time.monotonic()
            if log_cb:
                log_cb(
                    "INFO",
                    f"[{pdf_name}] [Token#{token_idx}] 第 {chunk_idx}/{total_chunks} 包（第 {indices[0]+1}-{indices[-1]+1} 页）正在调用 {engine}...",
                )
            try:
                pages_res = await self.api_caller(token_item.token, tmp_pdf, indices, engine)
                cost = round(time.monotonic() - t0, 1)
                if log_cb:
                    log_cb(
                        "OK",
                        f"[{pdf_name}] [Token#{token_idx}] 第 {chunk_idx}/{total_chunks} 包识别完成（{len(pages_res)} 页，耗时 {cost}s）",
                    )
                return pages_res, token_idx
            except Exception as exc:
                safe_err = self.token_pool.sanitize(exc)
                kind, has_next = self.token_pool.report_failure(token_item.id, exc)
                if kind in ("quota", "auth"):
                    reason = "今日额度已尽" if kind == "quota" else "鉴权无效"
                    if log_cb:
                        log_cb(
                            "WARN",
                            f"[{pdf_name}] [Token#{token_idx}] {reason}（{safe_err}），{'自动切换至下一个令牌' if has_next else '已无可用令牌'}",
                        )
                    if not has_next:
                        raise AllTokensExhaustedError(
                            "所有已配置的 AI Studio 令牌今日额度均已用尽或无效，任务队列已安全暂停。"
                        ) from exc
                    # Immediately relay to the next token without consuming transient retries
                    continue

                # Transient network / timeout / 5xx error: retry up to 3 attempts
                transient_attempts += 1
                if log_cb:
                    log_cb(
                        "WARN",
                        f"[{pdf_name}] 第 {chunk_idx}/{total_chunks} 包第 {transient_attempts}/{MAX_TRANSIENT_ATTEMPTS} 次调用失败：{safe_err}",
                    )
                if transient_attempts >= MAX_TRANSIENT_ATTEMPTS:
                    raise RuntimeError(
                        f"第 {chunk_idx}/{total_chunks} 包连续重试 {MAX_TRANSIENT_ATTEMPTS} 次仍失败：{safe_err}"
                    ) from exc
                await asyncio.sleep(self.retry_delay_sec * transient_attempts)
