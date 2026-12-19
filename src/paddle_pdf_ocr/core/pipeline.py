"""End-to-end PDF OCR + Markdown pipeline, persistent logs, session recovery, and queue manager."""

from __future__ import annotations

import asyncio
import gc
import json
import math
import os
import sys
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import pymupdf

from ..config import ConfigStore, default_cache_dir, default_logs_dir
from ..models import AppConfig, OcrOptions, TaskItem
from .md_builder import build_markdown_file
from .ocr_client import ApiCaller, PaddleOcrRunner, book_stem
from .pdf_builder import build_searchable_pdf, inspect_pdf, quick_inspect_pdf
from .token_pool import AllTokensExhaustedError, NoTokensConfiguredError, TokenPool

MAX_LOG_FILES = 30
UNFINISHED_STATUSES = frozenset({"waiting", "running", "paused", "resume", "error"})


def collect_pdf_paths(inputs: list[str]) -> tuple[list[Path], int]:
    """Resolve file/folder paths recursively into deduplicated PDFs, skipping *_OCR.pdf."""
    found: list[Path] = []
    seen: set[str] = set()
    ignored_ocr = 0

    for raw in inputs:
        cleaned = (raw or "").strip().strip('"').strip("'")
        if not cleaned:
            continue
        p = Path(cleaned)
        if not p.exists():
            continue
        if p.is_file():
            if p.suffix.lower() != ".pdf":
                continue
            if p.stem.lower().endswith("_ocr"):
                ignored_ocr += 1
                continue
            key = str(p.resolve()).lower()
            if key not in seen:
                seen.add(key)
                found.append(p.resolve())
        elif p.is_dir():
            for child in sorted(p.rglob("*.pdf")):
                if not child.is_file():
                    continue
                if child.stem.lower().endswith("_ocr"):
                    ignored_ocr += 1
                    continue
                key = str(child.resolve()).lower()
                if key not in seen:
                    seen.add(key)
                    found.append(child.resolve())

    return found, ignored_ocr


def _quick_pdf_page_count(pdf: Path) -> tuple[int, bool]:
    """Read page count quickly without full text extraction."""
    try:
        doc = pymupdf.open(str(pdf))
        try:
            return doc.page_count, False
        finally:
            doc.close()
    except Exception:
        return 0, True


class QueueManager:
    """Manages configuration, sequential token pool, persistent logs, recovery, and PDF queue."""

    def __init__(
        self,
        config_store: ConfigStore | None = None,
        cache_root: Path | None = None,
        logs_dir: Path | None = None,
        api_caller: ApiCaller | None = None,
        is_desktop: bool = False,
    ) -> None:
        self.config_store = config_store or ConfigStore()
        self.config: AppConfig = self.config_store.load()
        self.token_pool = TokenPool(self.config.tokens)
        if cache_root is not None:
            self.cache_root = Path(cache_root)
        elif self.config.cache_dir:
            self.cache_root = Path(self.config.cache_dir)
        else:
            self.cache_root = default_cache_dir()
        self.logs_dir = Path(logs_dir) if logs_dir else default_logs_dir()
        self.is_desktop = is_desktop

        self.runner = PaddleOcrRunner(
            token_pool=self.token_pool,
            cache_root=self.cache_root,
            api_caller=api_caller,
        )

        self.tasks: list[TaskItem] = []
        self.logs: list[str] = []
        self.queue_running: bool = False
        self.queue_started: bool = False
        self.pause_requested: bool = False
        self.paused_by_quota: bool = False
        self.tokens_exhausted_alert: bool = False
        self.exhausted_message: str = ""

        # Persistent session log & previous unfinished batch recovery
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self._prune_old_logs()
        ts_name = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file_path: Path = self.logs_dir / f"run_{ts_name}.log"
        self.session_file_path: Path = self.logs_dir / "last_session.json"
        self.recoverable_tasks: list[dict[str, Any]] = []

        self._worker_task: asyncio.Task[None] | None = None
        self._subscribers: set[asyncio.Queue[dict[str, Any]]] = set()

        self.add_log("INFO", "本机服务已就绪（仅限本机 127.0.0.1 访问）")
        self.check_daily_quota_refresh()
        self._load_recoverable_session()

    # ---------------- Persistent Run Logs & Session Recovery ----------------

    def _prune_old_logs(self) -> None:
        try:
            existing = sorted(self.logs_dir.glob("run_*.log"))
            if len(existing) >= MAX_LOG_FILES:
                for old in existing[: len(existing) - MAX_LOG_FILES + 1]:
                    try:
                        old.unlink()
                    except OSError:
                        pass
        except OSError:
            pass

    def _append_log_file(self, line: str) -> None:
        try:
            self.logs_dir.mkdir(parents=True, exist_ok=True)
            with open(self.log_file_path, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        except OSError:
            pass

    def _save_session_snapshot(self) -> None:
        """Persist current batch queue so unfinished tasks can be restored next launch."""
        payload = {
            "updated_at": datetime.now().isoformat(timespec="seconds"),
            "log_file": str(self.log_file_path),
            "tasks": [
                {
                    "pdf_path": t.pdf_path,
                    "display_name": t.display_name,
                    "status": t.status,
                    "done_pages": t.done_pages,
                    "total_pages": t.total_pages,
                }
                for t in self.tasks
            ],
        }
        try:
            self.logs_dir.mkdir(parents=True, exist_ok=True)
            tmp = self.session_file_path.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(tmp, self.session_file_path)
        except OSError:
            pass

    def _load_recoverable_session(self) -> None:
        """Inspect previous session snapshot for unfinished tasks whose files still exist."""
        if not self.session_file_path.exists():
            return
        try:
            data = json.loads(self.session_file_path.read_text(encoding="utf-8"))
        except Exception:
            return
        raw_tasks = data.get("tasks") or []
        if not isinstance(raw_tasks, list):
            return

        recoverable: list[dict[str, Any]] = []
        missing_count = 0
        seen: set[str] = set()

        for entry in raw_tasks:
            if not isinstance(entry, dict):
                continue
            status = str(entry.get("status") or "")
            if status not in UNFINISHED_STATUSES:
                continue
            pdf_path = str(entry.get("pdf_path") or "").strip()
            if not pdf_path:
                continue
            norm = os.path.normcase(pdf_path)
            if norm in seen:
                continue
            seen.add(norm)
            if not Path(pdf_path).is_file():
                missing_count += 1
                continue
            recoverable.append(
                {
                    "pdf_path": pdf_path,
                    "display_name": entry.get("display_name") or os.path.basename(pdf_path),
                    "prev_status": status,
                }
            )

        self.recoverable_tasks = recoverable
        if recoverable:
            note = f"（已跳过 {missing_count} 个已删除或移动的文件）" if missing_count else ""
            self.add_log(
                "INFO",
                f"检测到上一批还有 {len(recoverable)} 本未完工文件，可在顶部点击一键恢复{note}",
            )
        elif missing_count > 0:
            self.add_log("INFO", f"上一批未完工记录中的 {missing_count} 个文件已不存在，已自动跳过")

    def restore_previous_session(self) -> int:
        """Restore all unfinished files from the previous run into the active queue."""
        if not self.recoverable_tasks:
            return 0
        paths = [item["pdf_path"] for item in self.recoverable_tasks if Path(item["pdf_path"]).is_file()]
        self.recoverable_tasks = []
        added, _ = self.add_paths(paths)
        self._save_session_snapshot()
        self.broadcast_state()
        return added

    def dismiss_recoverable_session(self) -> None:
        self.recoverable_tasks = []
        self._save_session_snapshot()
        self.broadcast_state()

    # ---------------- Cache Stats & Manual Cleanup ----------------

    def get_cache_info(self) -> dict[str, Any]:
        return self.runner.cache_stats()

    def set_cache_dir(self, new_dir: str) -> tuple[bool, str]:
        if self.queue_running:
            return False, "当前有识别任务正在运行，请先暂停或等待完成后再修改缓存目录"
        cleaned = (new_dir or "").strip().strip('"').strip("'")
        if not cleaned:
            return False, "缓存目录路径不能为空"
        try:
            target = Path(cleaned).expanduser().resolve()
            if target.exists() and target.is_file():
                return False, "所选路径是文件而不是文件夹，请选择有效的文件夹"
            target.mkdir(parents=True, exist_ok=True)
            # Verify write permission cleanly
            probe = target / f".unscan_write_test_{uuid.uuid4().hex[:8]}"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
        except Exception as exc:
            return False, f"无法使用该目录作为缓存目录：{exc}"

        try:
            same = os.path.normcase(str(target)) == os.path.normcase(str(self.cache_root.resolve()))
        except OSError:
            same = str(target) == str(self.cache_root)
        if same:
            return True, "所选目录与当前缓存目录相同，无需更改"

        self.cache_root = target
        self.runner.cache_root = target
        self.config.cache_dir = str(target)
        self._save_config()
        self._refresh_waiting_tasks_cache_status()
        msg = f"已将 OCR 缓存目录修改为：{target}"
        self.add_log("INFO", msg)
        self.broadcast_state()
        return True, msg

    def clear_all_cache(self) -> tuple[bool, str, dict[str, Any]]:
        if self.queue_running:
            return False, "当前有识别任务正在运行，请先暂停或等待完成后再清空缓存", {}
        res = self.runner.clear_all_cache()
        self._refresh_waiting_tasks_cache_status()
        freed_mb = res["freed_mb"]
        msg = (
            f"已清空 OCR 缓存目录（释放 {freed_mb:.2f} MB）"
            if res["freed_bytes"] > 0
            else "已清空 OCR 缓存目录"
        )
        self.add_log("INFO", msg)
        self.broadcast_state()
        return True, msg, res

    # ---------------- Candidate Scan & _OCR Conflict Detection ----------------

    def _build_candidate_entry(self, pdf: Path, queued_norms: set[str]) -> dict[str, Any]:
        stem = book_stem(pdf)
        has_ocr_pdf = (pdf.parent / f"{stem}_OCR.pdf").is_file()
        has_ocr_md = (pdf.parent / f"{stem}_OCR.md").is_file()
        page_count, unreadable = _quick_pdf_page_count(pdf)
        try:
            size_mb = round(pdf.stat().st_size / (1024 * 1024), 2)
        except OSError:
            size_mb = 0.0
        return {
            "pdf_path": str(pdf),
            "display_name": pdf.name,
            "source_dir": str(pdf.parent),
            "page_count": page_count,
            "size_mb": size_mb,
            "has_ocr_pdf": has_ocr_pdf,
            "has_ocr_md": has_ocr_md,
            "in_queue": os.path.normcase(str(pdf)) in queued_norms,
            "unreadable": unreadable,
        }

    def scan_candidates(self, inputs: list[str]) -> dict[str, Any]:
        """Scan files/folders into flat candidates + full nested folder tree (including empty subfolders)."""
        queued_norms = {os.path.normcase(t.pdf_path) for t in self.tasks}
        candidates: list[dict[str, Any]] = []
        seen_files: set[str] = set()
        seen_dirs: set[str] = set()
        tree_roots: list[dict[str, Any]] = []
        loose_files_by_dir: dict[str, dict[str, Any]] = {}
        from_folder = False
        ignored_ocr = 0
        ocr_conflict_count = 0

        def scan_dir_node(dir_path: Path, is_root: bool = False) -> dict[str, Any] | None:
            nonlocal ignored_ocr, ocr_conflict_count
            try:
                resolved = dir_path.resolve()
            except OSError:
                resolved = dir_path
            dir_key = os.path.normcase(str(resolved))
            if dir_key in seen_dirs:
                return None
            seen_dirs.add(dir_key)

            child_dirs: list[Path] = []
            direct_pdfs: list[Path] = []
            local_ignored_ocr = 0

            try:
                entries = sorted(resolved.iterdir(), key=lambda x: x.name.lower())
            except OSError:
                entries = []

            for entry in entries:
                try:
                    if entry.is_dir():
                        child_dirs.append(entry)
                    elif entry.is_file() and entry.suffix.lower() == ".pdf":
                        if entry.stem.lower().endswith("_ocr"):
                            ignored_ocr += 1
                            local_ignored_ocr += 1
                            continue
                        direct_pdfs.append(entry)
                except OSError:
                    continue

            node_files: list[dict[str, Any]] = []
            for pdf_entry in direct_pdfs:
                try:
                    pdf_res = pdf_entry.resolve()
                except OSError:
                    pdf_res = pdf_entry
                fkey = os.path.normcase(str(pdf_res))
                if fkey in seen_files:
                    continue
                seen_files.add(fkey)
                cand = self._build_candidate_entry(pdf_res, queued_norms)
                if cand["has_ocr_pdf"] or cand["has_ocr_md"]:
                    ocr_conflict_count += 1
                candidates.append(cand)
                node_files.append(cand)

            child_nodes: list[dict[str, Any]] = []
            total_pdfs = len(node_files)
            total_ignored_ocr = local_ignored_ocr
            for sub in child_dirs:
                sub_node = scan_dir_node(sub, is_root=False)
                if sub_node is not None:
                    child_nodes.append(sub_node)
                    total_pdfs += sub_node["pdf_count"]
                    total_ignored_ocr += sub_node["ignored_ocr_count"]

            return {
                "path": str(resolved),
                "name": resolved.name or str(resolved),
                "is_root": is_root,
                "files": node_files,
                "children": child_nodes,
                "pdf_count": total_pdfs,
                "ignored_ocr_count": total_ignored_ocr,
            }

        # Process folders first so dragged folder + file from same folder deduplicate cleanly into the folder tree
        cleaned_paths: list[Path] = []
        for raw in inputs:
            cleaned = (raw or "").strip().strip('"').strip("'")
            if not cleaned:
                continue
            p = Path(cleaned)
            if p.exists():
                cleaned_paths.append(p)

        folder_inputs = [p for p in cleaned_paths if p.is_dir()]
        folder_inputs.sort(key=lambda p: len(p.resolve().parts))
        for p in folder_inputs:
            from_folder = True
            node = scan_dir_node(p, is_root=True)
            if node is not None:
                tree_roots.append(node)

        for p in cleaned_paths:
            if not p.is_file():
                continue
            if p.suffix.lower() != ".pdf":
                continue
            if p.stem.lower().endswith("_ocr"):
                ignored_ocr += 1
                continue
            try:
                pdf_res = p.resolve()
            except OSError:
                pdf_res = p
            fkey = os.path.normcase(str(pdf_res))
            if fkey in seen_files:
                continue
            seen_files.add(fkey)
            cand = self._build_candidate_entry(pdf_res, queued_norms)
            if cand["has_ocr_pdf"] or cand["has_ocr_md"]:
                ocr_conflict_count += 1
            candidates.append(cand)

            parent_path = pdf_res.parent
            pkey = os.path.normcase(str(parent_path))
            if pkey not in loose_files_by_dir:
                loose_files_by_dir[pkey] = {
                    "path": str(parent_path),
                    "name": parent_path.name or str(parent_path),
                    "is_root": True,
                    "files": [],
                    "children": [],
                    "pdf_count": 0,
                    "ignored_ocr_count": 0,
                }
            loose_files_by_dir[pkey]["files"].append(cand)
            loose_files_by_dir[pkey]["pdf_count"] += 1

        tree_roots.extend(loose_files_by_dir.values())

        return {
            "candidates": candidates,
            "tree": tree_roots,
            "from_folder": from_folder,
            "ignored_ocr": ignored_ocr,
            "total_found": len(candidates),
            "ocr_conflict_count": ocr_conflict_count,
        }

    # ---------------- Logging & Event Broadcast ----------------

    def add_log(self, level: str, msg: str) -> None:
        safe = self.token_pool.sanitize(msg)
        ts = datetime.now().strftime("%H:%M:%S")
        line = f"{ts} [{level:<4}] {safe}"
        self.logs.append(line)
        if len(self.logs) > 500:
            self.logs = self.logs[-500:]
        self._append_log_file(line)
        self._publish({"type": "log", "line": line})

    def _publish(self, event: dict[str, Any]) -> None:
        dead: list[asyncio.Queue[dict[str, Any]]] = []
        for q in self._subscribers:
            try:
                q.put_nowait(event)
            except asyncio.QueueFull:
                dead.append(q)
        for q in dead:
            self._subscribers.discard(q)

    def broadcast_state(self) -> None:
        self._publish({"type": "state", "snapshot": self.snapshot()})

    def subscribe(self) -> asyncio.Queue[dict[str, Any]]:
        q: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=200)
        self._subscribers.add(q)
        return q

    def unsubscribe(self, q: asyncio.Queue[dict[str, Any]]) -> None:
        self._subscribers.discard(q)

    @property
    def options_locked(self) -> bool:
        """Processing options stay frozen once queue starts until all done or manually cleared."""
        if self.queue_running:
            return True
        if self.queue_started and any(t.status in UNFINISHED_STATUSES for t in self.tasks):
            return True
        return False

    def _sync_queue_lock(self) -> None:
        if not self.queue_running and not any(t.status in UNFINISHED_STATUSES for t in self.tasks):
            self.queue_started = False
            self.paused_by_quota = False

    @staticmethod
    def _next_midnight_iso() -> str:
        now = datetime.now()
        nxt = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        return nxt.isoformat(timespec="seconds")

    def check_daily_quota_refresh(self, today: str | None = None) -> int:
        """Reset any tokens exhausted before `today` (daily 00:00 refresh)."""
        count = self.token_pool.reset_stale_exhausted(today=today)
        if count > 0:
            self.tokens_exhausted_alert = False
            self.exhausted_message = ""
            self._save_config()
            self.add_log("INFO", f"已过凌晨 00:00，自动重置 {count} 个令牌的每日额度状态")
            self.broadcast_state()
        return count

    async def check_daily_quota_refresh_async(
        self, today: str | None = None, auto_resume: bool = True
    ) -> tuple[int, bool]:
        """Async midnight refresh: resets stale exhausted tokens and auto-resumes quota-paused queue."""
        count = self.check_daily_quota_refresh(today=today)
        resumed = False
        if (
            count > 0
            and auto_resume
            and self.paused_by_quota
            and not self.queue_running
            and any(t.status in ("waiting", "resume", "paused") for t in self.tasks)
        ):
            self.paused_by_quota = False
            self.add_log("INFO", "每日额度已刷新，自动恢复此前因额度耗尽暂停的任务队列")
            ok, _ = await self.start()
            resumed = ok
        return count, resumed

    async def run_midnight_watcher(self, poll_seconds: float = 30.0) -> None:
        """Lightweight background watcher checking for local midnight 00:00 quota refresh."""
        while True:
            try:
                await asyncio.sleep(poll_seconds)
                await self.check_daily_quota_refresh_async(auto_resume=True)
            except asyncio.CancelledError:
                break
            except Exception:
                pass

    def snapshot(self) -> dict[str, Any]:
        total_pages = sum(t.total_pages for t in self.tasks)
        done_pages = sum(t.done_pages for t in self.tasks)
        platform_name = "windows" if os.name == "nt" else ("macos" if sys.platform == "darwin" else "other")
        return {
            "is_desktop": self.is_desktop,
            "platform": platform_name,
            "theme": self.config.theme,
            "options": self.config.options.to_dict(),
            "options_locked": self.options_locked,
            "appearance": self.config.appearance.to_dict(),
            "token_summary": self.token_pool.summary(),
            "tokens": self.token_pool.public_list(),
            "queue_running": self.queue_running,
            "queue_started": self.queue_started,
            "pause_requested": self.pause_requested,
            "paused_by_quota": self.paused_by_quota,
            "tokens_exhausted_alert": self.tokens_exhausted_alert,
            "exhausted_message": self.exhausted_message,
            "next_quota_reset_at": self._next_midnight_iso(),
            "recoverable_count": len(self.recoverable_tasks),
            "recoverable_preview": [item["display_name"] for item in self.recoverable_tasks[:3]],
            "log_file_name": self.log_file_path.name,
            "cache_info": self.get_cache_info(),
            "total_files": len(self.tasks),
            "total_pages": total_pages,
            "done_pages": done_pages,
            "tasks": [t.to_dict() for t in self.tasks],
            "logs": list(self.logs[-150:]),
        }

    # ---------------- Config & Token Persistence ----------------

    def _save_config(self) -> None:
        self.config.tokens = self.token_pool.tokens
        self.config_store.save(self.config)

    def update_options(self, patch: dict[str, Any]) -> OcrOptions:
        if self.options_locked:
            raise RuntimeError("处理队列非空闲状态，处理选项已锁定；请等待全部完成或清空队列后再调整")
        opts = self.config.options
        if "engine" in patch and patch["engine"] in ("PP-StructureV3", "PP-OCRv5"):
            opts.engine = patch["engine"]
        if "output_format" in patch and patch["output_format"] in ("both", "pdf", "md"):
            opts.output_format = patch["output_format"]
        if "normalize_size" in patch:
            opts.normalize_size = bool(patch["normalize_size"])
        if "force_overwrite" in patch:
            opts.force_overwrite = bool(patch["force_overwrite"])
        if "ccitt_compress" in patch:
            opts.ccitt_compress = bool(patch["ccitt_compress"])
        self._save_config()
        self._refresh_waiting_tasks_cache_status()
        self.broadcast_state()
        return opts

    def set_theme(self, theme: str) -> str:
        if theme in ("light", "dark"):
            self.config.theme = theme
            self._save_config()
            self._publish({"type": "theme", "theme": self.config.theme})
        return self.config.theme

    def add_tokens_bulk(self, raw_text: str) -> int:
        existing = self.token_pool.tokens
        added = ConfigStore.parse_bulk_tokens(raw_text, existing)
        if added:
            self.token_pool.set_tokens(existing + added)
            self.tokens_exhausted_alert = False
            self.exhausted_message = ""
            self._save_config()
            self.add_log("INFO", f"新增 {len(added)} 个 AI Studio 令牌（当前共 {len(existing) + len(added)} 个）")
            self.broadcast_state()
        return len(added)

    def remove_token(self, token_id: str) -> bool:
        ok = self.token_pool.remove(token_id)
        if ok:
            self._save_config()
            self.broadcast_state()
        return ok

    def move_token(self, token_id: str, direction: str) -> bool:
        ok = self.token_pool.move_up(token_id) if direction == "up" else self.token_pool.move_down(token_id)
        if ok:
            self._save_config()
            self.broadcast_state()
        return ok

    def reset_token(self, token_id: str) -> bool:
        ok = self.token_pool.reset_token(token_id)
        if ok:
            self.tokens_exhausted_alert = False
            self.exhausted_message = ""
            self._save_config()
            self.broadcast_state()
        return ok

    def dismiss_exhausted_alert(self) -> None:
        self.tokens_exhausted_alert = False
        self.broadcast_state()

    # ---------------- Queue Management ----------------

    def add_paths(self, inputs: list[str]) -> tuple[int, int]:
        pdfs, ignored_ocr = collect_pdf_paths(inputs)
        existing_paths = {os.path.normcase(t.pdf_path) for t in self.tasks}
        added_count = 0

        for pdf in pdfs:
            norm = os.path.normcase(str(pdf))
            if norm in existing_paths:
                continue
            existing_paths.add(norm)

            item = self._build_task_item(pdf)
            self.tasks.append(item)
            added_count += 1

        if added_count > 0 or ignored_ocr > 0:
            note = f"（已自动忽略 {ignored_ocr} 个 *_OCR.pdf）" if ignored_ocr else ""
            self.add_log("INFO", f"向任务队列新增 {added_count} 本 PDF{note}")
            self._save_session_snapshot()
            self.broadcast_state()
        return added_count, ignored_ocr

    def _build_task_item(self, pdf: Path) -> TaskItem:
        opts = self.config.options
        stem = book_stem(pdf)
        out_pdf = str(pdf.parent / f"{stem}_OCR.pdf")
        out_md = str(pdf.parent / f"{stem}_OCR.md")

        try:
            insp = quick_inspect_pdf(pdf)
            total_pages = insp.total_pages
            cache_st = self.runner.inspect_cache(pdf, opts.engine)
            skipped = 0
            ocr_pages = max(0, total_pages - skipped)
            total_chunks = math.ceil(ocr_pages / opts.chunk_pages) if ocr_pages > 0 else 0

            tags: list[str] = []
            if insp.bookmark_count > 0:
                tags.append(f"书签 {insp.bookmark_count} 条")
            if insp.landscape_pages:
                tags.append(f"横版 {len(insp.landscape_pages)} 页")

            if cache_st.cached_chunks > 0:
                status = "resume"
                status_text = "待续传"
                done_pages = min(total_pages, skipped + cache_st.cached_pages)
                done_chunks = min(total_chunks, cache_st.cached_chunks)
                tags.insert(0, f"断点缓存 {cache_st.cached_pages} 页")
            else:
                status = "waiting"
                status_text = "等待中"
                done_pages = 0
                done_chunks = 0

            return TaskItem(
                id=uuid.uuid4().hex[:10],
                pdf_path=str(pdf),
                display_name=pdf.name,
                source_dir=str(pdf.parent),
                total_pages=total_pages,
                done_pages=done_pages,
                skipped_pages=skipped,
                total_chunks=total_chunks,
                done_chunks=done_chunks,
                status=status,
                status_text=status_text,
                tags=tags,
                output_pdf=out_pdf,
                output_md=out_md,
            )
        except Exception as e:
            return TaskItem(
                id=uuid.uuid4().hex[:10],
                pdf_path=str(pdf),
                display_name=pdf.name,
                source_dir=str(pdf.parent),
                status="error",
                status_text="无法读取",
                error_message=str(e),
                tags=["文件损坏或加密"],
                output_pdf=out_pdf,
                output_md=out_md,
            )

    def _refresh_waiting_tasks_cache_status(self) -> None:
        opts = self.config.options
        for t in self.tasks:
            if t.status not in ("waiting", "resume", "paused"):
                continue
            p = Path(t.pdf_path)
            if not p.exists():
                continue
            cache_st = self.runner.inspect_cache(p, opts.engine)
            if cache_st.cached_chunks > 0:
                t.status = "resume"
                t.status_text = "待续传"
                t.done_chunks = cache_st.cached_chunks
                t.done_pages = min(t.total_pages, t.skipped_pages + cache_st.cached_pages)
            else:
                if t.status == "resume":
                    t.status = "waiting"
                    t.status_text = "等待中"
                    t.done_chunks = 0
                    t.done_pages = 0

    def remove_task(self, task_id: str) -> bool:
        before = len(self.tasks)
        self.tasks = [t for t in self.tasks if not (t.id == task_id and t.status != "running")]
        if len(self.tasks) < before:
            self._sync_queue_lock()
            self._save_session_snapshot()
            self.broadcast_state()
            return True
        return False

    def clear_completed(self) -> int:
        before = len(self.tasks)
        self.tasks = [t for t in self.tasks if t.status != "done"]
        removed = before - len(self.tasks)
        if removed:
            self._sync_queue_lock()
            self._save_session_snapshot()
            self.broadcast_state()
        return removed

    def clear_queue(self) -> tuple[bool, str, int]:
        if self.queue_running:
            return (False, "当前有任务正在识别中，请先暂停后再清空队列", 0)
        removed = len(self.tasks)
        self.tasks = []
        self.queue_started = False
        self.paused_by_quota = False
        self.tokens_exhausted_alert = False
        self.exhausted_message = ""
        self._save_session_snapshot()
        if removed:
            self.add_log("INFO", f"已手动清空任务队列（共移除 {removed} 本），处理选项已解锁")
        self.broadcast_state()
        return (True, f"已清空队列（共移除 {removed} 本）", removed)

    def retry_task(self, task_id: str) -> bool:
        for t in self.tasks:
            if t.id == task_id and t.status in ("error", "paused"):
                t.status = "waiting"
                t.status_text = "等待中"
                t.error_message = ""
                self._save_session_snapshot()
                self.broadcast_state()
                return True
        return False

    # ---------------- Queue Execution ----------------

    async def start(self) -> tuple[bool, str]:
        if self.queue_running:
            return (True, "队列已在运行中")

        pending = [t for t in self.tasks if t.status in ("waiting", "resume", "paused")]
        if not pending:
            return (False, "当前没有待处理的 PDF 任务")

        # Refresh stale daily-exhausted tokens automatically before starting
        self.check_daily_quota_refresh()

        summary = self.token_pool.summary()
        if summary["total"] == 0:
            self.add_log("WARN", "启动失败：尚未配置任何 AI Studio 访问令牌")
            return (False, "请先点击右上角「令牌」添加百度 AI Studio 访问令牌")
        if summary["available"] == 0:
            self.tokens_exhausted_alert = True
            self.exhausted_message = "所有已配置的令牌今日额度均已用尽或无效，请补充新令牌或等待次日 00:00 自动刷新。"
            self.broadcast_state()
            return (False, self.exhausted_message)

        self.pause_requested = False
        self.paused_by_quota = False
        self.tokens_exhausted_alert = False
        self.exhausted_message = ""
        self.queue_running = True
        self.queue_started = True
        self._save_session_snapshot()
        self.broadcast_state()
        self._worker_task = asyncio.create_task(self._run_loop())
        return (True, "队列已开始处理")

    async def pause(self) -> None:
        if not self.queue_running:
            return
        self.pause_requested = True
        self.paused_by_quota = False
        self.add_log("INFO", "收到暂停请求：当前 50 页分包完成后将安全暂停（已识别分包已自动落盘保存）")
        self.broadcast_state()

    async def _run_loop(self) -> None:
        try:
            for task in list(self.tasks):
                if self.pause_requested:
                    break
                if task.status not in ("waiting", "resume", "paused"):
                    continue
                await self._process_one_task(task)
                if self.tokens_exhausted_alert or self.pause_requested:
                    break
        finally:
            self.queue_running = False
            self.pause_requested = False
            self._sync_queue_lock()
            self._save_config()
            self._save_session_snapshot()
            self.broadcast_state()

    async def _process_one_task(self, task: TaskItem) -> None:
        opts = self.config.options
        pdf_path = Path(task.pdf_path)
        t_start = time.monotonic()

        task.status = "running"
        task.status_text = "准备中"
        task.error_message = ""
        task.elapsed_sec = 0.0
        task.started_at = time.time()
        self._save_session_snapshot()
        self.broadcast_state()

        try:
            insp = await asyncio.to_thread(inspect_pdf, pdf_path)
            task.total_pages = insp.total_pages
            skipped_pages = set() if opts.force_overwrite else set(insp.existing_text_pages)
            pages_to_ocr = [i for i in range(insp.total_pages) if i not in skipped_pages]

            task.skipped_pages = len(skipped_pages)
            task.total_chunks = math.ceil(len(pages_to_ocr) / opts.chunk_pages) if pages_to_ocr else 0
            task.done_pages = len(skipped_pages)
            task.status_text = "识别中" if pages_to_ocr else "合成中"

            want_pdf = opts.output_format in ("both", "pdf")
            want_md = opts.output_format in ("both", "md")
            stem = book_stem(pdf_path)
            task.output_pdf = str(pdf_path.parent / f"{stem}_OCR.pdf") if want_pdf else ""
            task.output_md = str(pdf_path.parent / f"{stem}_OCR.md") if want_md else ""

            tags: list[str] = []
            if want_pdf and opts.normalize_size:
                tags.append(f"目标尺寸 {insp.target_size[0]}×{insp.target_size[1]}")
            if want_pdf and insp.landscape_pages:
                tags.append(f"横版 {len(insp.landscape_pages)} 页")
            if skipped_pages:
                tags.append(f"跳过已有文字 {len(skipped_pages)} 页")
            if want_pdf and insp.bookmark_count:
                tags.append(f"保留 {insp.bookmark_count} 条书签")
            task.tags = tags
            self.broadcast_state()

            self.add_log(
                "INFO",
                f"[{task.display_name}] 共 {insp.total_pages} 页（待识别 {len(pages_to_ocr)} 页，跳过 {len(skipped_pages)} 页，横版 {len(insp.landscape_pages)} 页，书签 {insp.bookmark_count} 条）",
            )

            def on_progress(
                done_chunks: int,
                total_chunks: int,
                done_ocr_pages: int,
                _total_ocr_pages: int,
                token_idx: int | None,
            ) -> None:
                task.done_chunks = done_chunks
                task.total_chunks = total_chunks
                task.done_pages = min(task.total_pages, len(skipped_pages) + done_ocr_pages)
                task.elapsed_sec = time.monotonic() - t_start
                if token_idx is not None:
                    task.active_token_index = token_idx
                self._save_session_snapshot()
                self.broadcast_state()

            async def check_pause() -> bool:
                return self.pause_requested

            ocr_results = await self.runner.recognize_pages(
                pdf_path=pdf_path,
                page_indices=pages_to_ocr,
                engine=opts.engine,
                chunk_pages=opts.chunk_pages,
                log_cb=self.add_log,
                progress_cb=on_progress,
                pause_check=check_pause,
            )

            pdf_stats: dict[str, Any] = {}
            if want_pdf:
                task.status_text = "合成 PDF"
                task.elapsed_sec = time.monotonic() - t_start
                self.broadcast_state()

                pdf_stats = await asyncio.to_thread(
                    build_searchable_pdf,
                    pdf_path,
                    task.output_pdf,
                    ocr_results,
                    opts,
                    skipped_pages,
                )

            md_stats: dict[str, Any] = {}
            if want_md:
                task.status_text = "生成 MD"
                task.elapsed_sec = time.monotonic() - t_start
                self.broadcast_state()

                md_stats = await asyncio.to_thread(
                    build_markdown_file,
                    pdf_path,
                    task.output_md,
                    insp.total_pages,
                    ocr_results,
                    skipped_pages,
                    stem,
                )

            self.runner.clear_cache(pdf_path, opts.engine)

            task.done_pages = insp.total_pages
            task.done_chunks = task.total_chunks
            task.elapsed_sec = time.monotonic() - t_start
            task.started_at = None
            task.status = "done"
            task.status_text = "已完成"

            if want_pdf and want_md:
                done_tags = ["已输出 PDF + MD"]
            elif want_pdf:
                done_tags = ["已输出双层 PDF"]
            else:
                done_tags = ["已输出 Markdown"]

            if want_pdf and pdf_stats.get("bookmark_count"):
                done_tags.append(f"保留 {pdf_stats['bookmark_count']} 条书签")
            if want_pdf and pdf_stats.get("target_size"):
                tw, th = pdf_stats["target_size"]
                done_tags.append(f"统一尺寸 {tw}×{th}")
            if want_pdf and opts.ccitt_compress:
                done_tags.append("CCITT 黑白")
            if want_md and md_stats.get("printed_pages_found"):
                done_tags.append(f"印刷页码 {md_stats['printed_pages_found']} 页")
            task.tags = done_tags

            self.add_log(
                "OK",
                f"[{task.display_name}] 全部完成（耗时 {task.elapsed_sec:.1f}s），已保存至原目录，临时缓存已清理",
            )
            self._save_config()
            self._save_session_snapshot()
            self.broadcast_state()

        except asyncio.CancelledError:
            task.elapsed_sec = time.monotonic() - t_start
            task.started_at = None
            task.status = "paused"
            task.status_text = "已暂停"
            task.tags = ["已保存断点缓存", f"已完成 {task.done_chunks}/{task.total_chunks} 包"]
            self.add_log("INFO", f"[{task.display_name}] 已安全暂停，断点缓存已保留")
            self._save_session_snapshot()
            self.broadcast_state()

        except (AllTokensExhaustedError, NoTokensConfiguredError) as exc:
            task.elapsed_sec = time.monotonic() - t_start
            task.started_at = None
            task.status = "paused"
            task.status_text = "额度耗尽暂停"
            task.tags = ["断点缓存已保存", "凌晨 00:00 自动刷新续跑"]
            self.tokens_exhausted_alert = True
            self.paused_by_quota = isinstance(exc, AllTokensExhaustedError)
            self.exhausted_message = str(exc)
            self.add_log("WARN", f"[{task.display_name}] {exc}")
            self._save_config()
            self._save_session_snapshot()
            self.broadcast_state()

        except Exception as exc:
            safe_err = self.token_pool.sanitize(exc)
            task.elapsed_sec = time.monotonic() - t_start
            task.started_at = None
            task.status = "error"
            task.status_text = "失败"
            task.error_message = safe_err
            task.tags = ["已跳过并继续下一本"]
            self.add_log("ERR", f"[{task.display_name}] 处理失败：{safe_err}")
            self._save_session_snapshot()
            self.broadcast_state()
        finally:
            try:
                pymupdf.TOOLS.store_shrink(100)
            except Exception:
                pass
            gc.collect()
