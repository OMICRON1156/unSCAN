"""Cross-platform local configuration and data path resolution for unSCAN."""

from __future__ import annotations

import json
import os
import sys
import uuid
from pathlib import Path

from .models import AppConfig, TokenItem

APP_NAME = "unSCAN"


def is_frozen() -> bool:
    """Return True when running inside a PyInstaller standalone bundle."""
    return bool(getattr(sys, "frozen", False))


def resource_root() -> Path:
    """Resolve the read-only bundle/project root containing static assets and icons."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return Path(meipass).resolve()
    # src/paddle_pdf_ocr/config.py -> project root
    return Path(__file__).resolve().parents[2]


def default_user_data_dir() -> Path:
    """Resolve the OS-standard writable directory for user config, OCR cache, and logs.

    - Windows: %LOCALAPPDATA%\\unSCAN
    - macOS: ~/Library/Application Support/unSCAN
    - Linux/Other: $XDG_DATA_HOME/unSCAN or ~/.local/share/unSCAN
    """
    env_home = os.environ.get("UNSCAN_HOME") or os.environ.get("PADDLE_PDF_OCR_HOME")
    if env_home:
        return Path(env_home).resolve()
    if os.name == "nt":
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            return Path(local_app_data) / APP_NAME
        return Path.home() / "AppData" / "Local" / APP_NAME
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / APP_NAME
    xdg_data = os.environ.get("XDG_DATA_HOME")
    if xdg_data:
        return Path(xdg_data) / APP_NAME
    return Path.home() / ".local" / "share" / APP_NAME


def default_runtime_data_dir() -> Path:
    """Resolve the directory for mutable runtime data (OCR cache, temp chunks, logs)."""
    env_cache = os.environ.get("UNSCAN_CACHE_DIR") or os.environ.get("PADDLE_PDF_OCR_CACHE_DIR")
    if env_cache:
        return Path(env_cache).resolve()
    return default_user_data_dir()


def default_config_path() -> Path:
    return default_user_data_dir() / "config.json"


def default_cache_dir() -> Path:
    return default_runtime_data_dir() / "ocr_cache"


def default_logs_dir() -> Path:
    return default_runtime_data_dir() / "logs"


def default_startup_log_path() -> Path:
    return default_logs_dir() / "startup.log"


def default_instance_lock_path() -> Path:
    """Path storing active local server port & PID for single-instance tray wake."""
    return default_user_data_dir() / "instance.json"


class ConfigStore:
    """Thread-safe atomic JSON store for app settings and token list."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = Path(path) if path else default_config_path()

    def load(self) -> AppConfig:
        if not self.path.exists():
            return AppConfig()
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                return AppConfig()
            cfg = AppConfig.from_dict(raw)
            # Ensure every token has a stable id, reset transient 'active' back to 'ready',
            # and materialize default 'appearance' keys in config.json for easy backend tuning
            changed = "appearance" not in raw or "window" not in raw or "accent_color" not in raw
            for item in cfg.tokens:
                if not item.id:
                    item.id = uuid.uuid4().hex[:10]
                    changed = True
                if item.status in ("active", "cooldown"):
                    item.status = "ready"
                    changed = True
            if changed:
                self.save(cfg)
            return cfg
        except Exception:
            return AppConfig()

    def save(self, config: AppConfig) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self.path.with_suffix(".json.tmp")
        tmp_path.write_text(
            json.dumps(config.to_storage_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        os.replace(tmp_path, self.path)

    @staticmethod
    def parse_bulk_tokens(raw_text: str, existing: list[TokenItem]) -> list[TokenItem]:
        """Parse newline/comma separated tokens, deduplicating against existing tokens."""
        seen = {t.token for t in existing}
        added: list[TokenItem] = []
        for line in (raw_text or "").splitlines():
            for part in line.split(","):
                tok = part.strip()
                if not tok or tok in seen:
                    continue
                seen.add(tok)
                added.append(
                    TokenItem(
                        id=uuid.uuid4().hex[:10],
                        token=tok,
                        status="ready",
                    )
                )
        return added
