"""Direct launcher for unSCAN (powered by PaddleOCR API).

Default mode: lightweight native desktop window (pywebview: Edge WebView2 on Windows,
WKWebView on macOS) supporting zero-copy drag-and-drop for files and folders.
Pass `--browser` or `--no-browser` to run in pure local web server mode.
"""

from __future__ import annotations

import io
import sys
import traceback
from pathlib import Path

if not getattr(sys, "frozen", False):
    ROOT_DIR = Path(__file__).resolve().parent
    SRC_DIR = ROOT_DIR / "src"
    if str(SRC_DIR) not in sys.path:
        sys.path.insert(0, str(SRC_DIR))

# Under windowed bundles / pythonw.exe (no console), sys.stdout and sys.stderr are None.
# Redirect them to the OS-standard startup log so uvicorn/pywebview never crash.
if sys.stdout is None or sys.stderr is None:
    try:
        from paddle_pdf_ocr.config import default_startup_log_path

        log_path = default_startup_log_path()
        log_path.parent.mkdir(parents=True, exist_ok=True)
        _log_fh = open(log_path, "a", encoding="utf-8", buffering=1)
        if sys.stdout is None:
            sys.stdout = _log_fh  # type: ignore[assignment]
        if sys.stderr is None:
            sys.stderr = _log_fh  # type: ignore[assignment]
    except OSError:
        if sys.stdout is None:
            sys.stdout = io.StringIO()  # type: ignore[assignment]
        if sys.stderr is None:
            sys.stderr = io.StringIO()  # type: ignore[assignment]


def main() -> None:
    use_browser_mode = "--browser" in sys.argv or "--no-browser" in sys.argv
    if use_browser_mode:
        from paddle_pdf_ocr.server import main as server_main

        server_main()
        return

    try:
        from paddle_pdf_ocr.desktop import main as desktop_main

        desktop_main()
    except Exception:
        traceback.print_exc()
        from paddle_pdf_ocr.server import main as server_main

        server_main()


if __name__ == "__main__":
    main()
