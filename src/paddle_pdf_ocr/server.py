"""Local FastAPI server for PDF OCR powered by Paddle OCR (127.0.0.1 only)."""

from __future__ import annotations

import asyncio
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Callable

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .config import resource_root
from .core.ocr_client import test_token_connection
from .core.pipeline import QueueManager


def _resolve_web_dir() -> Path:
    bundled = resource_root() / "paddle_pdf_ocr" / "web"
    if bundled.is_dir():
        return bundled
    return Path(__file__).resolve().parent / "web"


WEB_DIR = _resolve_web_dir()
ASSETS_DIR = resource_root() / "assets"


class ThemeRequest(BaseModel):
    theme: str


class OptionsRequest(BaseModel):
    engine: str | None = None
    output_format: str | None = None
    normalize_size: bool | None = None
    force_overwrite: bool | None = None
    ccitt_compress: bool | None = None


class BulkTokensRequest(BaseModel):
    raw_text: str


class MoveTokenRequest(BaseModel):
    direction: str


class AddPathsRequest(BaseModel):
    paths: list[str]


class ChangeCacheDirRequest(BaseModel):
    path: str


def _pick_files_tkinter() -> list[str]:
    """Open native Windows multi-file PDF picker via stdlib tkinter (topmost)."""
    import tkinter as tk
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        paths = filedialog.askopenfilenames(
            title="选择要 OCR 识别的 PDF 文件",
            filetypes=[("PDF 文件", "*.pdf"), ("所有文件", "*.*")],
        )
        return list(paths) if paths else []
    finally:
        root.destroy()


def _pick_folder_tkinter() -> str:
    """Open native Windows folder picker via stdlib tkinter (topmost)."""
    import tkinter as tk
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        folder = filedialog.askdirectory(title="选择包含扫描版 PDF 的文件夹（支持递归扫描子目录）")
        return folder or ""
    finally:
        root.destroy()


def _open_in_explorer(target_file: str, fallback_dir: str) -> None:
    """Open Windows Explorer / macOS Finder and select the output file if it exists."""
    if os.name == "nt":
        if target_file and os.path.exists(target_file):
            subprocess.Popen(["explorer", "/select,", os.path.normpath(target_file)])
        elif fallback_dir and os.path.isdir(fallback_dir):
            os.startfile(os.path.normpath(fallback_dir))
    elif sys.platform == "darwin":
        if target_file and os.path.exists(target_file):
            subprocess.Popen(["open", "-R", target_file])
        elif fallback_dir and os.path.isdir(fallback_dir):
            subprocess.Popen(["open", fallback_dir])
    elif fallback_dir and os.path.isdir(fallback_dir):
        webbrowser.open(Path(fallback_dir).as_uri())


def create_app(
    manager: QueueManager | None = None,
    file_picker: Callable[[], list[str]] | None = None,
    folder_picker: Callable[[], str] | None = None,
    theme_change_cb: Callable[[str], None] | None = None,
) -> FastAPI:
    qm = manager or QueueManager()

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        watcher = asyncio.create_task(qm.run_midnight_watcher(poll_seconds=30.0))
        try:
            yield
        finally:
            watcher.cancel()
            try:
                await watcher
            except asyncio.CancelledError:
                pass

    app = FastAPI(
        title="unSCAN",
        docs_url=None,
        redoc_url=None,
        lifespan=lifespan,
    )
    app.state.qm = qm
    app.state.file_picker = file_picker or _pick_files_tkinter
    app.state.folder_picker = folder_picker or _pick_folder_tkinter
    app.state.theme_change_cb = theme_change_cb

    @app.middleware("http")
    async def disable_local_asset_cache(request, call_next):
        response = await call_next(request)
        path = request.url.path
        if path in ("/", "/favicon.ico", "/app-icon.png") or path.startswith("/static/"):
            response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            response.headers["Pragma"] = "no-cache"
        return response

    if WEB_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")

    @app.get("/")
    async def index() -> FileResponse:
        return FileResponse(str(WEB_DIR / "index.html"))

    @app.get("/app-icon.png")
    async def app_icon_png() -> FileResponse:
        png = ASSETS_DIR / "app_icon.png"
        if png.exists():
            return FileResponse(str(png), media_type="image/png")
        raise HTTPException(status_code=404, detail="Icon PNG not found")

    @app.get("/favicon.ico")
    async def favicon() -> FileResponse:
        ico = ASSETS_DIR / "app_icon.ico"
        if ico.exists():
            return FileResponse(str(ico), media_type="image/x-icon")
        raise HTTPException(status_code=404, detail="Icon not found")

    @app.get("/api/state")
    async def get_state() -> dict[str, Any]:
        return qm.snapshot()

    @app.get("/api/events")
    async def sse_events() -> StreamingResponse:
        q = qm.subscribe()

        async def event_stream():
            try:
                init_payload = json.dumps({"type": "state", "snapshot": qm.snapshot()}, ensure_ascii=False)
                yield f"data: {init_payload}\n\n"
                while True:
                    try:
                        event = await asyncio.wait_for(q.get(), timeout=20.0)
                        payload = json.dumps(event, ensure_ascii=False)
                        yield f"data: {payload}\n\n"
                    except asyncio.TimeoutError:
                        yield ": keep-alive\n\n"
            finally:
                qm.unsubscribe(q)

        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    @app.post("/api/theme")
    async def update_theme(req: ThemeRequest) -> dict[str, Any]:
        theme = qm.set_theme(req.theme)
        if app.state.theme_change_cb:
            try:
                app.state.theme_change_cb(theme)
            except Exception:
                pass
        return {"ok": True, "theme": theme}

    @app.post("/api/options")
    async def update_options(req: OptionsRequest) -> dict[str, Any]:
        patch = {k: v for k, v in req.model_dump().items() if v is not None}
        try:
            opts = qm.update_options(patch)
        except RuntimeError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        return {"ok": True, "options": opts.to_dict(), "snapshot": qm.snapshot()}

    # ---------------- Token Pool Routes ----------------

    @app.post("/api/tokens/add")
    async def add_tokens(req: BulkTokensRequest) -> dict[str, Any]:
        added = qm.add_tokens_bulk(req.raw_text)
        return {"ok": True, "added": added, "snapshot": qm.snapshot()}

    @app.delete("/api/tokens/{token_id}")
    async def delete_token(token_id: str) -> dict[str, Any]:
        ok = qm.remove_token(token_id)
        return {"ok": ok, "snapshot": qm.snapshot()}

    @app.post("/api/tokens/{token_id}/move")
    async def move_token(token_id: str, req: MoveTokenRequest) -> dict[str, Any]:
        ok = qm.move_token(token_id, req.direction)
        return {"ok": ok, "snapshot": qm.snapshot()}

    @app.post("/api/tokens/{token_id}/reset")
    async def reset_token(token_id: str) -> dict[str, Any]:
        ok = qm.reset_token(token_id)
        return {"ok": ok, "snapshot": qm.snapshot()}

    @app.post("/api/tokens/{token_id}/test")
    async def test_single_token(token_id: str) -> dict[str, Any]:
        target = next((t for t in qm.token_pool.tokens if t.id == token_id), None)
        if target is None:
            raise HTTPException(status_code=404, detail="未找到指定令牌")
        ok, status_label, msg = await test_token_connection(target.token)
        if status_label in ("ready", "invalid", "exhausted"):
            target.status = status_label  # type: ignore[assignment]
            target.last_error = "" if ok else msg
            qm._save_config()
            qm.broadcast_state()
        return {"ok": ok, "status": status_label, "message": msg, "snapshot": qm.snapshot()}

    @app.post("/api/tokens/test-all")
    async def test_all_tokens() -> dict[str, Any]:
        tokens = qm.token_pool.tokens
        results = []
        ok_count = 0
        for idx, t in enumerate(tokens, start=1):
            ok, status_label, msg = await test_token_connection(t.token)
            if status_label in ("ready", "invalid", "exhausted"):
                t.status = status_label  # type: ignore[assignment]
                t.last_error = "" if ok else msg
            if ok:
                ok_count += 1
            results.append({"index": idx, "ok": ok, "status": status_label, "message": msg})
        qm._save_config()
        qm.broadcast_state()
        return {
            "ok": True,
            "ok_count": ok_count,
            "total": len(tokens),
            "results": results,
            "snapshot": qm.snapshot(),
        }

    @app.post("/api/alerts/dismiss-exhausted")
    async def dismiss_exhausted() -> dict[str, Any]:
        qm.dismiss_exhausted_alert()
        return {"ok": True}

    # ---------------- Session Recovery & Persistent Logs ----------------

    @app.post("/api/session/restore")
    async def restore_session() -> dict[str, Any]:
        restored = qm.restore_previous_session()
        return {"ok": True, "restored": restored, "snapshot": qm.snapshot()}

    @app.post("/api/session/dismiss")
    async def dismiss_session() -> dict[str, Any]:
        qm.dismiss_recoverable_session()
        return {"ok": True, "snapshot": qm.snapshot()}

    @app.post("/api/logs/open-dir")
    async def open_logs_dir() -> dict[str, Any]:
        qm.logs_dir.mkdir(parents=True, exist_ok=True)
        await asyncio.to_thread(_open_in_explorer, str(qm.log_file_path), str(qm.logs_dir))
        return {"ok": True}

    @app.post("/api/cache/open-dir")
    async def open_cache_dir() -> dict[str, Any]:
        qm.cache_root.mkdir(parents=True, exist_ok=True)
        await asyncio.to_thread(_open_in_explorer, "", str(qm.cache_root))
        return {"ok": True}

    @app.post("/api/cache/pick-dir")
    async def pick_cache_dir() -> dict[str, Any]:
        folder = await asyncio.to_thread(app.state.folder_picker)
        if not folder:
            return {"ok": True, "cancelled": True, "path": ""}
        return {"ok": True, "cancelled": False, "path": folder}

    @app.post("/api/cache/set-dir")
    async def set_cache_dir(req: ChangeCacheDirRequest) -> dict[str, Any]:
        ok, msg = await asyncio.to_thread(qm.set_cache_dir, req.path)
        return {"ok": ok, "message": msg, "snapshot": qm.snapshot()}

    @app.post("/api/cache/clear")
    async def clear_cache() -> dict[str, Any]:
        ok, msg, res = await asyncio.to_thread(qm.clear_all_cache)
        return {
            "ok": ok,
            "message": msg,
            "freed_bytes": res.get("freed_bytes", 0),
            "freed_mb": res.get("freed_mb", 0.0),
            "snapshot": qm.snapshot(),
        }

    # ---------------- Native Pickers, Scanning & Queue Routes ----------------

    @app.post("/api/scan-paths")
    async def scan_paths(req: AddPathsRequest) -> dict[str, Any]:
        scan = await asyncio.to_thread(qm.scan_candidates, req.paths)
        return {"ok": True, **scan}

    @app.post("/api/picker/files")
    async def pick_files() -> dict[str, Any]:
        paths = await asyncio.to_thread(app.state.file_picker)
        if not paths:
            return {"ok": True, "cancelled": True, "candidates": [], "tree": [], "from_folder": False, "ignored_ocr": 0, "total_found": 0, "ocr_conflict_count": 0}
        scan = await asyncio.to_thread(qm.scan_candidates, paths)
        return {"ok": True, "cancelled": False, **scan}

    @app.post("/api/picker/folder")
    async def pick_folder() -> dict[str, Any]:
        folder = await asyncio.to_thread(app.state.folder_picker)
        if not folder:
            return {"ok": True, "cancelled": True, "candidates": [], "tree": [], "from_folder": True, "ignored_ocr": 0, "total_found": 0, "ocr_conflict_count": 0}
        scan = await asyncio.to_thread(qm.scan_candidates, [folder])
        return {"ok": True, "cancelled": False, **scan}

    @app.post("/api/tasks/add-paths")
    async def add_paths(req: AddPathsRequest) -> dict[str, Any]:
        added, ignored = await asyncio.to_thread(qm.add_paths, req.paths)
        return {"ok": True, "added": added, "ignored_ocr": ignored, "snapshot": qm.snapshot()}

    @app.delete("/api/tasks/{task_id}")
    async def delete_task(task_id: str) -> dict[str, Any]:
        ok = qm.remove_task(task_id)
        return {"ok": ok, "snapshot": qm.snapshot()}

    @app.post("/api/tasks/{task_id}/retry")
    async def retry_task(task_id: str) -> dict[str, Any]:
        ok = qm.retry_task(task_id)
        return {"ok": ok, "snapshot": qm.snapshot()}

    @app.post("/api/tasks/{task_id}/open-folder")
    async def open_task_folder(task_id: str) -> dict[str, Any]:
        task = next((t for t in qm.tasks if t.id == task_id), None)
        if task is None:
            raise HTTPException(status_code=404, detail="未找到该任务")
        target = ""
        if task.output_pdf and os.path.exists(task.output_pdf):
            target = task.output_pdf
        elif task.output_md and os.path.exists(task.output_md):
            target = task.output_md
        await asyncio.to_thread(_open_in_explorer, target, task.source_dir)
        return {"ok": True}

    @app.post("/api/tasks/clear-completed")
    async def clear_completed() -> dict[str, Any]:
        removed = qm.clear_completed()
        return {"ok": True, "removed": removed, "snapshot": qm.snapshot()}

    @app.post("/api/tasks/clear-all")
    async def clear_all_tasks() -> dict[str, Any]:
        ok, msg, removed = qm.clear_queue()
        return {"ok": ok, "message": msg, "removed": removed, "snapshot": qm.snapshot()}

    @app.post("/api/queue/start")
    async def start_queue() -> JSONResponse:
        ok, msg = await qm.start()
        return JSONResponse({"ok": ok, "message": msg, "snapshot": qm.snapshot()})

    @app.post("/api/queue/pause")
    async def pause_queue() -> dict[str, Any]:
        await qm.pause()
        return {"ok": True, "snapshot": qm.snapshot()}

    @app.post("/api/shutdown")
    async def shutdown_server() -> dict[str, Any]:
        qm.add_log("INFO", "正在安全关闭本机服务...")

        def _exit_later() -> None:
            os._exit(0)

        threading.Timer(0.35, _exit_later).start()
        return {"ok": True, "message": "本机服务已安全关闭，你可以关闭此网页标签。"}

    return app


def find_free_port(preferred: int = 8765) -> int:
    for port in range(preferred, preferred + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return 0


def _is_our_server_running(port: int) -> bool:
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"http://127.0.0.1:{port}/api/state", timeout=0.6) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8", errors="ignore"))
                return isinstance(data, dict) and "tasks" in data and "tokens" in data
    except Exception:
        return False
    return False


def _open_browser_when_ready(host: str, port: int, url: str) -> None:
    for _ in range(100):
        try:
            with socket.create_connection((host, port), timeout=0.25):
                webbrowser.open(url)
                return
        except OSError:
            time.sleep(0.2)


def main() -> None:
    preferred_port = int(os.environ.get("PADDLE_PDF_OCR_PORT") or 8765)
    no_browser = "--no-browser" in sys.argv or os.environ.get("PADDLE_PDF_OCR_NO_BROWSER") == "1"

    if _is_our_server_running(preferred_port):
        if not no_browser:
            webbrowser.open(f"http://127.0.0.1:{preferred_port}")
        return

    port = find_free_port(preferred_port)
    url = f"http://127.0.0.1:{port}"

    if not no_browser:
        threading.Thread(
            target=_open_browser_when_ready,
            args=("127.0.0.1", port, url),
            daemon=True,
        ).start()

    app = create_app()
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=port,
        log_level="warning",
        use_colors=False,
    )


if __name__ == "__main__":
    main()
