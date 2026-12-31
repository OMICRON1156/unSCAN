"""Lightweight native Windows 11 / macOS Fluent Design 2 desktop host powered by pywebview.

Provides:
- Genuine Windows 11 Desktop Acrylic system backdrop (DWMWA_SYSTEMBACKDROP_TYPE = 3)
  with live runtime toggling and configurable tint opacity & bloom intensity.
- Always-present Windows native system tray (WinForms NotifyIcon, zero extra dependencies)
  with left-click restore, right-click Show/Exit menu, and background balloon notifications.
- Reliable single-instance activation: re-clicking the shortcut wakes even a tray-hidden
  window via local instance.json + POST /api/window/show.
- Smart Windows close flow (ask / tray / exit) + running-OCR safety guard + remembered window size.
- Zero-copy native drag-and-drop for both PDF files and nested folders via pywebviewFullPath.
"""

from __future__ import annotations

import ctypes
import json
import os
import socket
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any

import uvicorn
import webview
from webview.dom import DOMEventHandler

from .config import default_instance_lock_path
from .core.pipeline import QueueManager
from .models import _clamp_int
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
    """Explicitly set both small (16px) and big (48px) Win32 window icons for Taskbar/Alt-Tab."""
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


def _write_instance_lock(port: int) -> None:
    path = default_instance_lock_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(
            json.dumps({"port": int(port), "pid": os.getpid()}, ensure_ascii=False),
            encoding="utf-8",
        )
        os.replace(tmp, path)
    except OSError:
        pass


def _remove_instance_lock() -> None:
    path = default_instance_lock_path()
    try:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and data.get("pid") == os.getpid():
                path.unlink(missing_ok=True)
    except Exception:
        pass


def _wake_existing_instance() -> bool:
    """Try waking an already running unSCAN instance (even if hidden in Windows tray).

    Uses the verified local instance.json + /api/window/show handshake only.
    Never falls back to blind FindWindowW(None, "unSCAN"), because Windows File Explorer
    tabs or browser windows opened to an "unSCAN" folder share the exact same window title.
    """
    lock_path = default_instance_lock_path()
    if not lock_path.is_file():
        return False

    try:
        data = json.loads(lock_path.read_text(encoding="utf-8"))
        port = int(data.get("port") or 0)
        if port > 0:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/window/show",
                data=b"{}",
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req, timeout=0.8) as resp:
                if resp.status == 200:
                    payload = json.loads(resp.read().decode("utf-8", errors="ignore") or "{}")
                    if isinstance(payload, dict) and payload.get("ok") is True and payload.get("app") == "unSCAN":
                        return True
    except Exception:
        pass

    # Stale lock file from an earlier crashed process; clean up so launch proceeds.
    try:
        lock_path.unlink(missing_ok=True)
    except OSError:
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

        dark_val = 1 if theme == "dark" else 0
        if _dwm_set_attr(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, dark_val) != 0:
            _dwm_set_attr(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE_OLD, dark_val)

        _dwm_set_attr(hwnd, DWMWA_NCRENDERING_POLICY, DWMNCRP_ENABLED)
        _dwm_set_attr(
            hwnd,
            DWMWA_WINDOW_CORNER_PREFERENCE,
            DWMWCP_DONOTROUND if is_maximized else DWMWCP_ROUND,
        )

        if acrylic_enabled:
            _dwm_extend_frame(hwnd, -1)
            _dwm_set_attr(hwnd, DWMWA_SYSTEMBACKDROP_TYPE, DWMSBT_TRANSIENTWINDOW)
        else:
            _dwm_extend_frame(hwnd, 1)
            _dwm_set_attr(hwnd, DWMWA_SYSTEMBACKDROP_TYPE, DWMSBT_NONE)
    except Exception:
        pass


def _apply_windows_surface_colors(native, theme: str, acrylic_enabled: bool) -> None:
    """Update WinForms Form & WebView2 surface colors for live Acrylic ON/OFF switching."""
    try:
        from System.Drawing import Color  # type: ignore[import-not-found]

        if acrylic_enabled:
            native.BackColor = Color.FromArgb(0, 0, 0)
            if getattr(native, "browser", None) and getattr(native.browser, "webview", None):
                native.browser.webview.DefaultBackgroundColor = Color.Transparent
        else:
            solid = Color.FromArgb(32, 32, 32) if theme == "dark" else Color.FromArgb(243, 243, 243)
            native.BackColor = solid
            if getattr(native, "browser", None) and getattr(native.browser, "webview", None):
                native.browser.webview.DefaultBackgroundColor = solid
    except Exception:
        pass


def _run_on_ui(window: webview.Window | None, fn, *, async_invoke: bool = False) -> None:
    if window is None:
        return
    native = getattr(window, "native", None)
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


def _setup_initial_windows_chrome(
    win: webview.Window,
    ico_path: Path,
    theme: str,
    acrylic_enabled: bool,
) -> None:
    """Apply initial Win32 icon, surface brush, taskbar-safe bounds, and DWM Acrylic on UI thread."""
    def _do() -> None:
        try:
            from System.Drawing import Icon  # type: ignore[import-not-found]

            native = getattr(win, "native", None)
            if native is None:
                return
            if ico_path.is_file():
                native.Icon = Icon(str(ico_path))
                _apply_win32_window_icon(int(native.Handle.ToInt64()), ico_path)
            _apply_windows_surface_colors(native, theme, acrylic_enabled)
            _sync_maximized_bounds(native)
            _apply_dwm_backdrop(win, theme, acrylic_enabled, is_maximized=False)
            native.Show()
            native.Activate()
        except Exception:
            pass

    _run_on_ui(win, _do, async_invoke=False)


class _WindowsTrayManager:
    """Always-present Windows system tray icon built on WinForms NotifyIcon (zero new deps)."""

    def __init__(
        self,
        window_holder: dict[str, webview.Window],
        qm: QueueManager,
        on_show,
        on_request_exit,
    ) -> None:
        self._holder = window_holder
        self._qm = qm
        self._on_show = on_show
        self._on_request_exit = on_request_exit
        self._icon = None
        self._menu = None
        self._disposed = False

    def create(self, ico_path: Path) -> None:
        if os.name != "nt" or self._icon is not None:
            return
        win = self._holder.get("win")
        if win is None:
            return

        def _init() -> None:
            try:
                import System.Windows.Forms as WinForms  # type: ignore[import-not-found]
                from System.Drawing import Icon  # type: ignore[import-not-found]

                native = getattr(win, "native", None)
                menu = WinForms.ContextMenuStrip()
                item_show = WinForms.ToolStripMenuItem("显示主窗口")
                item_exit = WinForms.ToolStripMenuItem("退出 unSCAN")

                item_show.Click += lambda _s, _e: self._on_show()
                item_exit.Click += lambda _s, _e: self._on_request_exit()
                menu.Items.Add(item_show)
                menu.Items.Add(WinForms.ToolStripSeparator())
                menu.Items.Add(item_exit)

                tray = WinForms.NotifyIcon()
                if ico_path.is_file():
                    tray.Icon = Icon(str(ico_path))
                elif native is not None and getattr(native, "Icon", None) is not None:
                    tray.Icon = native.Icon
                tray.Text = "unSCAN"
                tray.ContextMenuStrip = menu

                def _on_mouse_click(_sender, args) -> None:
                    try:
                        if args.Button == WinForms.MouseButtons.Left:
                            self._on_show()
                    except Exception:
                        pass

                tray.MouseClick += _on_mouse_click
                tray.DoubleClick += lambda _s, _e: self._on_show()
                tray.Visible = True

                self._menu = menu
                self._icon = tray
            except Exception as exc:
                self._qm.add_log("WARN", f"系统托盘初始化失败：{exc}")

        _run_on_ui(win, _init, async_invoke=False)

    def show_balloon(self, title: str, message: str, level: str = "info", *, force: bool = False) -> None:
        if os.name != "nt" or self._disposed or self._icon is None:
            return
        if not self._qm.config.window.tray_notifications:
            return
        win = self._holder.get("win")
        if win is None:
            return

        def _do() -> None:
            try:
                import System.Windows.Forms as WinForms  # type: ignore[import-not-found]

                native = getattr(win, "native", None)
                if not force and native is not None:
                    is_hidden = not bool(native.Visible)
                    is_minimized = native.WindowState == WinForms.FormWindowState.Minimized
                    if not (is_hidden or is_minimized):
                        return
                icon_kind = (
                    WinForms.ToolTipIcon.Warning
                    if level == "warn"
                    else WinForms.ToolTipIcon.Info
                )
                self._icon.ShowBalloonTip(5000, title[:63], message[:240], icon_kind)
            except Exception:
                pass

        _run_on_ui(win, _do, async_invoke=True)

    def dispose(self) -> None:
        if self._disposed:
            return
        self._disposed = True
        tray = self._icon
        menu = self._menu
        self._icon = None
        self._menu = None
        if tray is None and menu is None:
            return

        def _cleanup() -> None:
            try:
                if tray is not None:
                    tray.Visible = False
                    tray.Dispose()
            except Exception:
                pass
            try:
                if menu is not None:
                    menu.Dispose()
            except Exception:
                pass

        win = self._holder.get("win")
        if win is not None:
            _run_on_ui(win, _cleanup, async_invoke=False)
        else:
            _cleanup()


class _WindowBridge:
    """JS-accessible bridge for frameless Fluent 2 chrome, drag, resize, and Windows tray flow."""

    def __init__(
        self,
        window_holder: dict[str, webview.Window],
        qm: QueueManager,
        close_flag: dict[str, bool],
        hide_cb,
        save_size_cb,
    ) -> None:
        self._holder = window_holder
        self._qm = qm
        self._close_flag = close_flag
        self._hide_cb = hide_cb
        self._save_size_cb = save_size_cb

    def _native(self):
        win = self._holder.get("win")
        return getattr(win, "native", None) if win is not None else None

    def _run_ui(self, fn, *, async_invoke: bool = False) -> None:
        _run_on_ui(self._holder.get("win"), fn, async_invoke=async_invoke)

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
                self._save_size_cb()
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

    def hide_to_tray(self) -> bool:
        self._hide_cb()
        return True

    def choose_close_action(self, action: str, remember: bool = False) -> bool:
        """Handle user choice inside the Windows Close Choice ContentDialog."""
        act = str(action or "").strip().lower()
        if remember and act in ("tray", "exit"):
            self._qm.update_window_prefs({"close_action": act})

        if act == "tray":
            self._hide_cb()
            return True

        if act == "exit":
            if self._qm.queue_running:
                win = self._holder.get("win")
                if win is not None:
                    threading.Thread(
                        target=lambda: win.evaluate_js(
                            "window.__openExitConfirmDialog && window.__openExitConfirmDialog()"
                        ),
                        daemon=True,
                    ).start()
                return True
            return self.force_close()
        return False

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
        if _wake_existing_instance():
            return

    preferred_port = int(os.environ.get("PADDLE_PDF_OCR_PORT") or 8765)
    port = find_free_port(preferred_port)
    url = f"http://127.0.0.1:{port}/?v={int(time.time())}"

    window_holder: dict[str, webview.Window] = {}
    close_flag: dict[str, bool] = {"force": False}
    tray_tip_shown: dict[str, bool] = {"shown": False}
    tray_holder: dict[str, _WindowsTrayManager | None] = {"tray": None}

    def notify_user(title: str, message: str, level: str = "info") -> None:
        tray = tray_holder.get("tray")
        if tray is not None:
            tray.show_balloon(title, message, level)

    qm = QueueManager(is_desktop=True, notify_cb=notify_user)
    acrylic_enabled = is_windows and qm.config.appearance.acrylic_enabled

    if is_windows:
        # Enable transparent WebView2 surface from start so runtime Acrylic ON/OFF toggles cleanly
        os.environ.setdefault("WEBVIEW2_DEFAULT_BACKGROUND_COLOR", "00000000")

    def save_normal_window_size() -> None:
        win = window_holder.get("win")
        if win is None:
            return
        try:
            if is_windows:
                import System.Windows.Forms as WinForms  # type: ignore[import-not-found]

                native = getattr(win, "native", None)
                if native is not None and native.WindowState == WinForms.FormWindowState.Normal:
                    w = _clamp_int(native.Width, 840, 3840, qm.config.window.width)
                    h = _clamp_int(native.Height, 620, 2160, qm.config.window.height)
                    qm.config.window.width = w
                    qm.config.window.height = h
            else:
                w = _clamp_int(getattr(win, "width", 1120), 840, 3840, qm.config.window.width)
                h = _clamp_int(getattr(win, "height", 860), 620, 2160, qm.config.window.height)
                qm.config.window.width = w
                qm.config.window.height = h
        except Exception:
            pass

    def show_window_from_tray() -> None:
        win = window_holder.get("win")
        if win is None:
            return
        if not is_windows:
            try:
                win.restore()
            except Exception:
                pass
            return

        def _do() -> None:
            try:
                import System.Windows.Forms as WinForms  # type: ignore[import-not-found]

                native = getattr(win, "native", None)
                if native is None:
                    return
                if not native.Visible:
                    native.Show()
                if native.WindowState == WinForms.FormWindowState.Minimized:
                    native.WindowState = WinForms.FormWindowState.Normal
                is_max = native.WindowState == WinForms.FormWindowState.Maximized
                _apply_windows_surface_colors(native, qm.config.theme, qm.config.appearance.acrylic_enabled)
                _apply_dwm_backdrop(win, qm.config.theme, qm.config.appearance.acrylic_enabled, is_maximized=is_max)
                native.TopMost = True
                native.TopMost = False
                native.Activate()
            except Exception:
                pass

        _run_on_ui(win, _do, async_invoke=True)

    def hide_window_to_tray() -> None:
        win = window_holder.get("win")
        if not is_windows or win is None:
            return

        def _do() -> None:
            try:
                save_normal_window_size()
                qm._save_config()
                native = getattr(win, "native", None)
                if native is not None:
                    native.Hide()
            except Exception:
                pass

        _run_on_ui(win, _do, async_invoke=True)
        tray = tray_holder.get("tray")
        if tray is not None and not tray_tip_shown["shown"]:
            tray_tip_shown["shown"] = True
            tip_msg = (
                "正在后台继续识别，完成后会自动提醒你。"
                if qm.queue_running
                else "单击右下角托盘图标可随时唤回主窗口。"
            )
            tray.show_balloon("unSCAN 已缩到后台托盘", tip_msg, "info", force=True)

    bridge = _WindowBridge(window_holder, qm, close_flag, hide_window_to_tray, save_normal_window_size)

    def request_exit_from_tray() -> None:
        if qm.queue_running:
            show_window_from_tray()
            win = window_holder.get("win")
            if win is not None:
                threading.Thread(
                    target=lambda: (
                        time.sleep(0.12),
                        win.evaluate_js(
                            "window.__openExitConfirmDialog && window.__openExitConfirmDialog()"
                        ),
                    ),
                    daemon=True,
                ).start()
        else:
            bridge.force_close()

    tray_mgr = _WindowsTrayManager(window_holder, qm, show_window_from_tray, request_exit_from_tray)
    tray_holder["tray"] = tray_mgr

    def on_theme_changed(theme: str) -> None:
        if not is_windows:
            return
        win = window_holder.get("win")
        if win is not None:
            def _do() -> None:
                native = getattr(win, "native", None)
                if native is not None and not qm.config.appearance.acrylic_enabled:
                    _apply_windows_surface_colors(native, theme, False)
                _update_dwm_theme_only(win, theme)

            _run_on_ui(win, _do, async_invoke=True)

    def on_appearance_changed(appearance_dict: dict[str, Any]) -> None:
        if not is_windows:
            return
        win = window_holder.get("win")
        if win is None:
            return
        enabled = bool(appearance_dict.get("acrylic_enabled", True))

        def _do() -> None:
            try:
                import System.Windows.Forms as WinForms  # type: ignore[import-not-found]

                native = getattr(win, "native", None)
                if native is None:
                    return
                is_max = native.WindowState == WinForms.FormWindowState.Maximized
                _apply_windows_surface_colors(native, qm.config.theme, enabled)
                _apply_dwm_backdrop(win, qm.config.theme, enabled, is_maximized=is_max)
            except Exception:
                pass

        _run_on_ui(win, _do, async_invoke=True)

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
        appearance_change_cb=on_appearance_changed,
        show_window_cb=show_window_from_tray,
        enable_startup_update_check=True,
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
    _write_instance_lock(port)

    bg_color = "#202020" if qm.config.theme == "dark" else "#F3F3F3"
    window = webview.create_window(
        WINDOW_TITLE,
        url=url,
        width=qm.config.window.width,
        height=qm.config.window.height,
        min_size=(840, 620),
        background_color=bg_color,
        frameless=is_windows,
        transparent=is_windows,
        easy_drag=False,
        shadow=True,
        resizable=True,
        confirm_close=False,
        js_api=bridge,
    )
    window_holder["win"] = window

    def on_closing() -> bool:
        if not close_flag["force"]:
            if is_windows:
                action = qm.config.window.close_action
                if action == "tray":
                    hide_window_to_tray()
                    return False
                if action == "ask":
                    try:
                        threading.Thread(
                            target=lambda: window.evaluate_js(
                                "window.__openCloseChoiceDialog && window.__openCloseChoiceDialog()"
                            ),
                            daemon=True,
                        ).start()
                    except Exception:
                        pass
                    return False
            if qm.queue_running:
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

        save_normal_window_size()
        qm._save_config()
        qm._save_session_snapshot()
        _remove_instance_lock()
        tray_mgr.dispose()
        return True

    def on_closed() -> None:
        _remove_instance_lock()
        tray_mgr.dispose()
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
        win.events.shown.wait(10)
        if is_windows:
            ico_path = ASSETS_DIR / "app_icon.ico"
            _setup_initial_windows_chrome(win, ico_path, qm.config.theme, acrylic_enabled)
            tray_mgr.create(ico_path)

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
