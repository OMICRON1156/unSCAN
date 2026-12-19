"""Lightweight native Windows 11 Fluent Design 2 window host powered by pywebview (Edge WebView2).

Provides:
- Genuine Windows 11 Desktop Acrylic system backdrop (DWMWA_SYSTEMBACKDROP_TYPE = 3)
  with transparent Edge WebView2 surface and configurable tint opacity in config.json.
- Frameless extended WinUI 3 chrome with authentic Windows 11 8px rounded corners,
  native drop shadow, taskbar-safe maximize, Win32 native dragging (with Aero Snap),
  and 8-direction native edge/corner resizing.
- Single-instance activation: re-clicking the shortcut brings the existing window to front.
- Zero-copy native drag-and-drop for both PDF files and nested folders via pywebviewFullPath.
- Smart close confirmation: instant close when idle, confirmation dialog when OCR is running.
"""

from __future__ import annotations

import ctypes
import json
import os
import socket
import sys
import threading
import time
from pathlib import Path

import uvicorn
import webview
from webview.dom import DOMEventHandler

from .core.pipeline import QueueManager
from .server import ASSETS_DIR, create_app, find_free_port

WINDOW_TITLE = "unSCAN"

# Win32 / DWM constants
WM_NCLBUTTONDOWN = 0x00A1
HTCAPTION = 2
EDGE_HIT_TEST: dict[str, int] = {
    "left": 10,
    "right": 11,
    "top": 12,
    "top-left": 13,
    "top-right": 14,
    "bottom": 15,
    "bottom-left": 16,
    "bottom-right": 17,
}

DWMWA_NCRENDERING_POLICY = 2
DWMNCRP_ENABLED = 2
DWMWA_USE_IMMERSIVE_DARK_MODE = 20
DWMWA_USE_IMMERSIVE_DARK_MODE_OLD = 19
DWMWA_WINDOW_CORNER_PREFERENCE = 33
DWMWCP_DONOTROUND = 1
DWMWCP_ROUND = 2
DWMWA_SYSTEMBACKDROP_TYPE = 38
DWMSBT_NONE = 1
DWMSBT_TRANSIENTWINDOW = 3  # Windows 11 Desktop Acrylic


class _MARGINS(ctypes.Structure):
    _fields_ = [
        ("cxLeftWidth", ctypes.c_int),
        ("cxRightWidth", ctypes.c_int),
        ("cyTopHeight", ctypes.c_int),
        ("cyBottomHeight", ctypes.c_int),
    ]


def _dwm_set_attr(hwnd: int, attr: int, value: int) -> int:
    try:
        val = ctypes.c_int(value)
        return int(
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                ctypes.c_void_p(hwnd),
                ctypes.c_uint(attr),
                ctypes.byref(val),
                ctypes.sizeof(val),
            )
        )
    except Exception:
        return -1


def _dwm_extend_frame(hwnd: int, margin: int) -> int:
    try:
        m = _MARGINS(margin, margin, margin, margin)
        return int(
            ctypes.windll.dwmapi.DwmExtendFrameIntoClientArea(
                ctypes.c_void_p(hwnd),
                ctypes.byref(m),
            )
        )
    except Exception:
        return -1


def _set_windows_app_id() -> None:
    """Assign a dedicated Windows AppUserModelID so Taskbar shows unSCAN's own icon cleanly."""
    if os.name != "nt":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("unSCAN.Desktop.App")
    except Exception:
        pass


def _apply_win32_window_icon(hwnd: int, ico_path: Path) -> None:
    """Explicitly set both small (16px) and big (32/48px) Win32 window icons for Taskbar/Alt-Tab."""
    if os.name != "nt" or not ico_path.is_file():
        return
    try:
        IMAGE_ICON = 1
        LR_LOADFROMFILE = 0x0010
        WM_SETICON = 0x0080
        ICON_SMALL = 0
        ICON_BIG = 1
        user32 = ctypes.windll.user32
        h_small = user32.LoadImageW(None, str(ico_path), IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
        h_big = user32.LoadImageW(None, str(ico_path), IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
        if h_small:
            user32.SendMessageW(ctypes.c_void_p(hwnd), WM_SETICON, ICON_SMALL, h_small)
        if h_big:
            user32.SendMessageW(ctypes.c_void_p(hwnd), WM_SETICON, ICON_BIG, h_big)
    except Exception:
        pass


def _focus_existing_window() -> bool:
    """If an instance of this app is already open, restore & bring it to foreground."""
    if os.name != "nt":
        return False
    try:
        user32 = ctypes.windll.user32
        hwnd = user32.FindWindowW(None, WINDOW_TITLE)
        if hwnd:
            SW_RESTORE = 9
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)
            return True
    except Exception:
        pass
    return False


def _wait_for_port(host: str, port: int, timeout: float = 15.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.2):
                return True
        except OSError:
            time.sleep(0.1)
    return False


def _sync_maximized_bounds(native) -> None:
    """Ensure frameless WinForms window respects the Windows taskbar when maximized."""
    try:
        import System.Windows.Forms as WinForms  # type: ignore[import-not-found]
        from System.Drawing import Rectangle  # type: ignore[import-not-found]

        screen = WinForms.Screen.FromHandle(native.Handle)
        wa = screen.WorkingArea
        bounds = screen.Bounds
        native.MaximizedBounds = Rectangle(
            wa.X - bounds.X,
            wa.Y - bounds.Y,
            wa.Width,
            wa.Height,
        )
    except Exception:
        pass


def _update_dwm_theme_only(window: webview.Window, theme: str) -> None:
    """Flip only DWM immersive dark/light mode without rebuilding the Acrylic backdrop surface."""
    if os.name != "nt":
        return
    try:
        native = getattr(window, "native", None)
        if native is None:
            return
        hwnd = int(native.Handle.ToInt64())
        dark_val = 1 if theme == "dark" else 0
        if _dwm_set_attr(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, dark_val) != 0:
            _dwm_set_attr(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE_OLD, dark_val)
    except Exception:
        pass


def _apply_dwm_backdrop(window: webview.Window, theme: str, acrylic_enabled: bool, is_maximized: bool = False) -> None:
    """Apply Windows 11 Desktop Acrylic, dark/light immersive mode, and rounded corners."""
    if os.name != "nt":
        return
    try:
        native = getattr(window, "native", None)
        if native is None:
            return
        hwnd = int(native.Handle.ToInt64())

        # 1. Dark/Light immersive mode (controls Windows 11 Acrylic base tint & shadow contrast)
        dark_val = 1 if theme == "dark" else 0
        if _dwm_set_attr(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, dark_val) != 0:
            _dwm_set_attr(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE_OLD, dark_val)

        # 2. Windows 11 native 8px rounded corners (square when maximized) + drop shadow
        _dwm_set_attr(hwnd, DWMWA_NCRENDERING_POLICY, DWMNCRP_ENABLED)
        _dwm_set_attr(
            hwnd,
            DWMWA_WINDOW_CORNER_PREFERENCE,
            DWMWCP_DONOTROUND if is_maximized else DWMWCP_ROUND,
        )

        # 3. Genuine Windows 11 Desktop Acrylic backdrop
        if acrylic_enabled:
            _dwm_extend_frame(hwnd, -1)
            _dwm_set_attr(hwnd, DWMWA_SYSTEMBACKDROP_TYPE, DWMSBT_TRANSIENTWINDOW)
        else:
            _dwm_extend_frame(hwnd, 1)
            _dwm_set_attr(hwnd, DWMWA_SYSTEMBACKDROP_TYPE, DWMSBT_NONE)
    except Exception:
        pass


def _apply_windows_fluent_chrome(
    window: webview.Window,
    ico_path: Path,
    theme: str,
    acrylic_enabled: bool,
) -> None:
    """Configure icon, glass BackColor, maximized bounds, DWM Acrylic, and focus on UI thread."""
    if os.name != "nt":
        return
    try:
        native = getattr(window, "native", None)
        if native is None:
            return

        def _apply() -> None:
            try:
                from System.Drawing import Color, Icon  # type: ignore[import-not-found]

                if ico_path.is_file():
                    native.Icon = Icon(str(ico_path))
                    _apply_win32_window_icon(int(native.Handle.ToInt64()), ico_path)
                if acrylic_enabled:
                    # Pure black (0,0,0) acts as alpha=0 glass under DwmExtendFrameIntoClientArea(-1)
                    native.BackColor = Color.FromArgb(0, 0, 0)
                    if getattr(native, "browser", None) and getattr(native.browser, "webview", None):
                        native.browser.webview.DefaultBackgroundColor = Color.Transparent
                _sync_maximized_bounds(native)
                _apply_dwm_backdrop(window, theme, acrylic_enabled, is_maximized=False)
                native.Show()
                native.Activate()
            except Exception:
                pass

        if hasattr(native, "Invoke"):
            from System import Action  # type: ignore[import-not-found]

            native.Invoke(Action(_apply))
        else:
            _apply()
    except Exception:
        pass


class _WindowBridge:
    """JS-accessible bridge for frameless Fluent 2 caption buttons, drag, and 8-way resize."""

    def __init__(
        self,
        window_holder: dict[str, webview.Window],
        qm: QueueManager,
        close_flag: dict[str, bool],
    ) -> None:
        self._holder = window_holder
        self._qm = qm
        self._close_flag = close_flag

    def _native(self):
        win = self._holder.get("win")
        return getattr(win, "native", None) if win is not None else None

    def _run_ui(self, fn, *, async_invoke: bool = False) -> None:
        native = self._native()
        if native is None:
            return
        try:
            from System import Action  # type: ignore[import-not-found]

            if async_invoke and hasattr(native, "BeginInvoke"):
                native.BeginInvoke(Action(fn))
            elif hasattr(native, "Invoke"):
                native.Invoke(Action(fn))
            else:
                fn()
        except Exception:
            pass

    def minimize(self) -> bool:
        def _do() -> None:
            import System.Windows.Forms as WinForms  # type: ignore[import-not-found]

            native = self._native()
            if native is not None:
                native.WindowState = WinForms.FormWindowState.Minimized

        self._run_ui(_do, async_invoke=True)
        return True

    def is_maximized(self) -> bool:
        native = self._native()
        if native is None:
            return False
        try:
            import System.Windows.Forms as WinForms  # type: ignore[import-not-found]

            return native.WindowState == WinForms.FormWindowState.Maximized
        except Exception:
            return False

    def toggle_maximize(self) -> bool:
        result = {"maximized": False}

        def _do() -> None:
            import System.Windows.Forms as WinForms  # type: ignore[import-not-found]

            win = self._holder.get("win")
            native = self._native()
            if native is None or win is None:
                return
            if native.WindowState == WinForms.FormWindowState.Maximized:
                native.WindowState = WinForms.FormWindowState.Normal
                result["maximized"] = False
            else:
                _sync_maximized_bounds(native)
                native.WindowState = WinForms.FormWindowState.Maximized
                result["maximized"] = True
            _apply_dwm_backdrop(
                win,
                self._qm.config.theme,
                self._qm.config.appearance.acrylic_enabled,
                is_maximized=result["maximized"],
            )

        self._run_ui(_do, async_invoke=False)
        return result["maximized"]

    def close(self) -> bool:
        if os.name != "nt":
            win = self._holder.get("win")
            if win is not None:
                try:
                    win.destroy()
                except Exception:
                    pass
            return True

        def _do() -> None:
            native = self._native()
            if native is not None:
                native.Close()

        self._run_ui(_do, async_invoke=True)
        return True

    def force_close(self) -> bool:
        """Close immediately after user confirms exit inside the Fluent 2 ContentDialog."""
        self._close_flag["force"] = True
        return self.close()

    def start_drag(self) -> bool:
        if os.name != "nt":
            return False

        def _do() -> None:
            native = self._native()
            if native is None:
                return
            hwnd = int(native.Handle.ToInt64())
            ctypes.windll.user32.ReleaseCapture()
            ctypes.windll.user32.SendMessageW(
                ctypes.c_void_p(hwnd), WM_NCLBUTTONDOWN, HTCAPTION, 0
            )

        self._run_ui(_do, async_invoke=True)
        return True

    def start_resize(self, edge: str) -> bool:
        if os.name != "nt":
            return False
        ht = EDGE_HIT_TEST.get(str(edge or "").lower())
        if not ht:
            return False

        def _do() -> None:
            native = self._native()
            if native is None:
                return
            hwnd = int(native.Handle.ToInt64())
            ctypes.windll.user32.ReleaseCapture()
            ctypes.windll.user32.SendMessageW(
                ctypes.c_void_p(hwnd), WM_NCLBUTTONDOWN, ht, 0
            )

        self._run_ui(_do, async_invoke=True)
        return True


def main() -> None:
    is_windows = os.name == "nt"
    if is_windows:
        _set_windows_app_id()
        # Single-instance check: if already open, focus existing window and exit cleanly
        if _focus_existing_window():
            return

    preferred_port = int(os.environ.get("PADDLE_PDF_OCR_PORT") or 8765)
    port = find_free_port(preferred_port)
    url = f"http://127.0.0.1:{port}/?v={int(time.time())}"

    qm = QueueManager(is_desktop=True)
    acrylic_enabled = is_windows and qm.config.appearance.acrylic_enabled

    if acrylic_enabled:
        # Prevent initial white flash before WebView2 finishes setting transparent background
        os.environ.setdefault("WEBVIEW2_DEFAULT_BACKGROUND_COLOR", "00000000")

    window_holder: dict[str, webview.Window] = {}
    close_flag: dict[str, bool] = {"force": False}
    bridge = _WindowBridge(window_holder, qm, close_flag)

    def on_theme_changed(theme: str) -> None:
        if not is_windows:
            return
        win = window_holder.get("win")
        if win is not None:
            _update_dwm_theme_only(win, theme)

    def pick_files_webview() -> list[str]:
        win = window_holder.get("win")
        if win is not None:
            res = win.create_file_dialog(
                webview.FileDialog.OPEN,
                allow_multiple=True,
                file_types=("PDF 文件 (*.pdf)", "所有文件 (*.*)"),
            )
            return list(res) if res else []
        return []

    def pick_folder_webview() -> str:
        win = window_holder.get("win")
        if win is not None:
            res = win.create_file_dialog(webview.FileDialog.FOLDER)
            if isinstance(res, (list, tuple)) and res:
                return str(res[0])
            if isinstance(res, str):
                return res
        return ""

    app = create_app(
        manager=qm,
        file_picker=pick_files_webview,
        folder_picker=pick_folder_webview,
        theme_change_cb=on_theme_changed,
    )

    uv_config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=port,
        log_level="warning",
        use_colors=False,
    )
    uv_server = uvicorn.Server(uv_config)
    uv_thread = threading.Thread(target=uv_server.run, daemon=True)
    uv_thread.start()

    _wait_for_port("127.0.0.1", port, timeout=15.0)

    bg_color = "#202020" if qm.config.theme == "dark" else "#F3F3F3"
    window = webview.create_window(
        WINDOW_TITLE,
        url=url,
        width=1120,
        height=860,
        min_size=(840, 620),
        background_color=bg_color,
        frameless=is_windows,
        transparent=acrylic_enabled,
        easy_drag=False,
        shadow=True,
        resizable=True,
        confirm_close=False,
        js_api=bridge,
    )
    window_holder["win"] = window

    def on_closing() -> bool:
        if qm.queue_running and not close_flag["force"]:
            # Show in-app Fluent Design 2 confirmation ContentDialog instead of legacy MessageBoxW
            try:
                threading.Thread(
                    target=lambda: window.evaluate_js(
                        "window.__openExitConfirmDialog && window.__openExitConfirmDialog()"
                    ),
                    daemon=True,
                ).start()
            except Exception:
                pass
            return False
        qm._save_config()
        qm._save_session_snapshot()
        return True

    def on_closed() -> None:
        uv_server.should_exit = True
        os._exit(0)

    def on_maximized() -> None:
        _apply_dwm_backdrop(window, qm.config.theme, qm.config.appearance.acrylic_enabled, is_maximized=True)
        try:
            window.evaluate_js("window.__onWindowStateChanged && window.__onWindowStateChanged(true)")
        except Exception:
            pass

    def on_restored() -> None:
        _apply_dwm_backdrop(window, qm.config.theme, qm.config.appearance.acrylic_enabled, is_maximized=False)
        try:
            window.evaluate_js("window.__onWindowStateChanged && window.__onWindowStateChanged(false)")
        except Exception:
            pass

    window.events.closing += on_closing
    window.events.closed += on_closed
    window.events.maximized += on_maximized
    window.events.restored += on_restored

    def bind_native_handlers(win: webview.Window) -> None:
        # Wait until window is shown and DOM is loaded so DWM Acrylic & drop events attach cleanly ONCE
        win.events.shown.wait(10)
        if is_windows:
            _apply_windows_fluent_chrome(
                win,
                ASSETS_DIR / "app_icon.ico",
                qm.config.theme,
                acrylic_enabled,
            )
        win.events.loaded.wait(15)

        def on_drag_enter(_e) -> None:
            try:
                win.evaluate_js("window.__setDropActive && window.__setDropActive(true)")
            except Exception:
                pass

        def on_drag_over(_e) -> None:
            pass

        def on_drop(e) -> None:
            try:
                win.evaluate_js("window.__setDropActive && window.__setDropActive(false)")
            except Exception:
                pass
            files = (e or {}).get("dataTransfer", {}).get("files", []) or []
            paths: list[str] = []
            for f in files:
                full_path = f.get("pywebviewFullPath") if isinstance(f, dict) else None
                if full_path:
                    paths.append(str(full_path))
            if paths:
                payload = json.dumps(paths, ensure_ascii=False)
                try:
                    win.evaluate_js(f"window.__onNativePathsDropped && window.__onNativePathsDropped({payload})")
                except Exception:
                    pass

        try:
            doc_events = win.dom.document.events
            doc_events.dragenter += DOMEventHandler(on_drag_enter, True, True)
            doc_events.dragstart += DOMEventHandler(on_drag_enter, True, True)
            doc_events.dragover += DOMEventHandler(on_drag_over, True, True, debounce=200)
            doc_events.drop += DOMEventHandler(on_drop, True, True)
        except Exception as exc:
            qm.add_log("WARN", f"原生拖拽事件绑定失败：{exc}")

    ico_file = ASSETS_DIR / "app_icon.ico"
    start_kwargs: dict[str, object] = {"private_mode": False}
    if is_windows and ico_file.is_file():
        start_kwargs["icon"] = str(ico_file)
    webview.start(
        bind_native_handlers,
        window,
        **start_kwargs,
    )


if __name__ == "__main__":
    main()
