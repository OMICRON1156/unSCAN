"""Data models for unSCAN (PDF OCR powered by Paddle OCR)."""

from __future__ import annotations

import math
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

EngineType = Literal["PP-StructureV3", "PP-OCRv5"]
OutputFormat = Literal["both", "pdf", "md"]
AuthStatus = Literal["valid", "invalid"]
TokenStatus = Literal["ready", "active", "cooldown", "exhausted", "invalid"]
TaskStatus = Literal["waiting", "running", "paused", "resume", "done", "error"]
ThemeMode = Literal["light", "dark"]
AccentColor = Literal["blue", "purple", "amber", "green"]
CloseAction = Literal["ask", "tray", "exit"]

VALID_ENGINES = ("PP-StructureV3", "PP-OCRv5")
VALID_ACCENTS = ("blue", "purple", "amber", "green")
VALID_CLOSE_ACTIONS = ("ask", "tray", "exit")


def mask_token(token: str) -> str:
    """Return a safely masked representation of an API token."""
    raw = (token or "").strip()
    if len(raw) <= 8:
        return "••••••••" if raw else ""
    return f"{raw[:6]}••••••••••••{raw[-4:]}"


def _clamp_float(value: Any, lo: float, hi: float, default: float) -> float:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return default
    if math.isnan(v) or math.isinf(v):
        return default
    return round(max(lo, min(hi, v)), 2)


def _clamp_int(value: Any, lo: int, hi: int, default: int) -> int:
    try:
        v = int(round(float(value)))
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, v))


@dataclass
class TokenItem:
    id: str
    token: str
    label: str = ""
    auth_status: AuthStatus = "valid"
    status: TokenStatus = "ready"
    last_error: str = ""
    exhausted_date: str = ""
    exhausted_dates: dict[str, str] = field(default_factory=dict)
    today_pages: dict[str, int] = field(default_factory=dict)
    usage_date: str = ""
    # Runtime-only transient cooldown tracking (never persisted to config.json)
    cooldown_until: float = 0.0
    cooldown_engine: str = ""
    cooldown_hits: dict[str, int] = field(default_factory=dict)

    def effective_status(
        self,
        engine: str = "PP-StructureV3",
        today_str: str = "",
        now_ts: float | None = None,
        is_active: bool = False,
    ) -> tuple[TokenStatus, int]:
        """Compute live token state for the selected engine."""
        now = time.time() if now_ts is None else now_ts
        if self.auth_status == "invalid":
            return ("invalid", 0)
        ex_dt = self.exhausted_dates.get(engine, "")
        if ex_dt and (not today_str or ex_dt >= today_str):
            return ("exhausted", 0)
        if self.cooldown_until > now and (not self.cooldown_engine or self.cooldown_engine == engine):
            rem = max(1, int(math.ceil(self.cooldown_until - now)))
            return ("cooldown", rem)
        if is_active:
            return ("active", 0)
        return ("ready", 0)

    def pages_today_for(self, engine: str, today_str: str = "") -> int:
        if today_str and self.usage_date and self.usage_date != today_str:
            return 0
        return int(self.today_pages.get(engine, 0) or 0)

    def pages_today_total(self, today_str: str = "") -> int:
        if today_str and self.usage_date and self.usage_date != today_str:
            return 0
        return sum(int(v or 0) for v in self.today_pages.values())

    def to_public_dict(
        self,
        index: int,
        engine: str = "PP-StructureV3",
        today_str: str = "",
        now_ts: float | None = None,
        is_active: bool = False,
    ) -> dict[str, Any]:
        eff_status, cooldown_rem = self.effective_status(
            engine=engine,
            today_str=today_str,
            now_ts=now_ts,
            is_active=is_active,
        )
        return {
            "id": self.id,
            "index": index + 1,
            "label": self.label or f"Key #{index + 1}",
            "masked": mask_token(self.token),
            "status": eff_status,
            "auth_status": self.auth_status,
            "cooldown_remaining_sec": cooldown_rem,
            "last_error": self.last_error,
            "exhausted_date": self.exhausted_dates.get(engine, ""),
            "exhausted_dates": dict(self.exhausted_dates),
            "today_pages": self.pages_today_for(engine, today_str=today_str),
            "today_pages_total": self.pages_today_total(today_str=today_str),
            "usage_date": self.usage_date,
        }

    def to_storage_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "token": self.token,
            "label": self.label,
            "auth_status": self.auth_status,
            "status": "invalid" if self.auth_status == "invalid" else (
                "exhausted" if self.exhausted_dates else "ready"
            ),
            "last_error": self.last_error,
            "exhausted_date": self.exhausted_date,
            "exhausted_dates": dict(self.exhausted_dates),
            "today_pages": {k: int(v) for k, v in self.today_pages.items() if int(v or 0) > 0},
            "usage_date": self.usage_date,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TokenItem":
        raw_status = str(data.get("status", "ready") or "ready")
        if raw_status not in ("ready", "active", "cooldown", "exhausted", "invalid"):
            raw_status = "ready"

        raw_auth = data.get("auth_status")
        if raw_auth in ("valid", "invalid"):
            auth_status: AuthStatus = raw_auth
        else:
            auth_status = "invalid" if raw_status == "invalid" else "valid"

        legacy_ex_date = str(data.get("exhausted_date", "") or "").strip()
        raw_ex_dates = data.get("exhausted_dates")
        exhausted_dates: dict[str, str] = {}
        if isinstance(raw_ex_dates, dict):
            for k, v in raw_ex_dates.items():
                ks = str(k).strip()
                vs = str(v or "").strip()
                if ks and vs:
                    exhausted_dates[ks] = vs
        elif raw_status == "exhausted" and legacy_ex_date:
            # Smoothly migrate v0.1 single-date exhaustion onto both engines
            for eng in VALID_ENGINES:
                exhausted_dates[eng] = legacy_ex_date

        raw_pages = data.get("today_pages")
        today_pages: dict[str, int] = {}
        if isinstance(raw_pages, dict):
            for k, v in raw_pages.items():
                try:
                    n = int(v)
                except (TypeError, ValueError):
                    n = 0
                if n > 0:
                    today_pages[str(k).strip()] = n

        usage_date = str(data.get("usage_date", "") or "").strip()
        if auth_status == "invalid":
            norm_status: TokenStatus = "invalid"
        elif exhausted_dates:
            norm_status = "exhausted"
        else:
            norm_status = "ready"

        return cls(
            id=str(data.get("id", "")),
            token=str(data.get("token", "")).strip(),
            label=str(data.get("label", "")).strip(),
            auth_status=auth_status,
            status=norm_status,
            last_error=str(data.get("last_error", "")),
            exhausted_date=legacy_ex_date,
            exhausted_dates=exhausted_dates,
            today_pages=today_pages,
            usage_date=usage_date,
        )


@dataclass
class OcrOptions:
    engine: EngineType = "PP-StructureV3"
    output_format: OutputFormat = "both"
    normalize_size: bool = True
    force_overwrite: bool = False
    ccitt_compress: bool = False
    chunk_pages: int = 50

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "OcrOptions":
        engine = data.get("engine", "PP-StructureV3")
        if engine not in VALID_ENGINES:
            engine = "PP-StructureV3"
        output_format = data.get("output_format", "both")
        if output_format not in ("both", "pdf", "md"):
            output_format = "both"
        chunk_pages = int(data.get("chunk_pages", 50) or 50)
        if chunk_pages <= 0:
            chunk_pages = 50
        return cls(
            engine=engine,
            output_format=output_format,
            normalize_size=bool(data.get("normalize_size", True)),
            force_overwrite=bool(data.get("force_overwrite", False)),
            ccitt_compress=bool(data.get("ccitt_compress", False)),
            chunk_pages=chunk_pages,
        )


@dataclass
class AppearanceOptions:
    """Configurable Windows 11 Acrylic backdrop and ambient bloom settings."""

    acrylic_enabled: bool = True
    acrylic_tint_opacity_light: float = 0.72
    acrylic_tint_opacity_dark: float = 0.70
    bloom_opacity: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "acrylic_enabled": self.acrylic_enabled,
            "acrylic_tint_opacity_light": self.acrylic_tint_opacity_light,
            "acrylic_tint_opacity_dark": self.acrylic_tint_opacity_dark,
            "bloom_opacity": self.bloom_opacity,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AppearanceOptions":
        return cls(
            acrylic_enabled=bool(data.get("acrylic_enabled", True)),
            acrylic_tint_opacity_light=_clamp_float(
                data.get("acrylic_tint_opacity_light", 0.72), 0.20, 0.96, 0.72
            ),
            acrylic_tint_opacity_dark=_clamp_float(
                data.get("acrylic_tint_opacity_dark", 0.70), 0.20, 0.96, 0.70
            ),
            bloom_opacity=_clamp_float(
                data.get("bloom_opacity", 1.0), 0.0, 1.0, 1.0
            ),
        )


@dataclass
class WindowOptions:
    """Windows close/tray preferences and remembered desktop window size."""

    close_action: CloseAction = "ask"
    tray_notifications: bool = True
    width: int = 1120
    height: int = 860

    def to_dict(self) -> dict[str, Any]:
        return {
            "close_action": self.close_action,
            "tray_notifications": self.tray_notifications,
            "width": self.width,
            "height": self.height,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WindowOptions":
        action = data.get("close_action", "ask")
        if action not in VALID_CLOSE_ACTIONS:
            action = "ask"
        return cls(
            close_action=action,
            tray_notifications=bool(data.get("tray_notifications", True)),
            width=_clamp_int(data.get("width", 1120), 840, 3840, 1120),
            height=_clamp_int(data.get("height", 860), 620, 2160, 860),
        )


@dataclass
class AppConfig:
    tokens: list[TokenItem] = field(default_factory=list)
    options: OcrOptions = field(default_factory=OcrOptions)
    appearance: AppearanceOptions = field(default_factory=AppearanceOptions)
    window: WindowOptions = field(default_factory=WindowOptions)
    theme: ThemeMode = "light"
    accent_color: AccentColor = "blue"
    auto_check_updates: bool = True
    cache_dir: str = ""

    def to_storage_dict(self) -> dict[str, Any]:
        return {
            "tokens": [t.to_storage_dict() for t in self.tokens],
            "options": self.options.to_dict(),
            "appearance": self.appearance.to_dict(),
            "window": self.window.to_dict(),
            "theme": self.theme,
            "accent_color": self.accent_color,
            "auto_check_updates": self.auto_check_updates,
            "cache_dir": self.cache_dir,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AppConfig":
        tokens = [
            TokenItem.from_dict(item)
            for item in data.get("tokens", [])
            if isinstance(item, dict) and str(item.get("token", "")).strip()
        ]
        options = OcrOptions.from_dict(data.get("options", {}) or {})
        appearance = AppearanceOptions.from_dict(data.get("appearance", {}) or {})
        window = WindowOptions.from_dict(data.get("window", {}) or {})
        theme = data.get("theme", "light")
        if theme not in ("light", "dark"):
            theme = "light"
        accent = data.get("accent_color", "blue")
        if accent not in VALID_ACCENTS:
            accent = "blue"
        auto_check_updates = bool(data.get("auto_check_updates", True))
        cache_dir = str(data.get("cache_dir", "") or "").strip()
        return cls(
            tokens=tokens,
            options=options,
            appearance=appearance,
            window=window,
            theme=theme,
            accent_color=accent,
            auto_check_updates=auto_check_updates,
            cache_dir=cache_dir,
        )


@dataclass
class TaskItem:
    id: str
    pdf_path: str
    display_name: str
    source_dir: str
    total_pages: int = 0
    done_pages: int = 0
    skipped_pages: int = 0
    total_chunks: int = 0
    done_chunks: int = 0
    status: TaskStatus = "waiting"
    status_text: str = "等待中"
    tags: list[str] = field(default_factory=list)
    error_message: str = ""
    elapsed_sec: float = 0.0
    started_at: float | None = None
    output_pdf: str = ""
    output_md: str = ""
    active_token_index: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "pdf_path": self.pdf_path,
            "display_name": self.display_name,
            "source_dir": self.source_dir,
            "total_pages": self.total_pages,
            "done_pages": self.done_pages,
            "skipped_pages": self.skipped_pages,
            "total_chunks": self.total_chunks,
            "done_chunks": self.done_chunks,
            "status": self.status,
            "status_text": self.status_text,
            "tags": list(self.tags),
            "error_message": self.error_message,
            "elapsed_sec": round(self.elapsed_sec, 1),
            "started_at": self.started_at,
            "output_pdf": self.output_pdf,
            "output_md": self.output_md,
            "active_token_index": self.active_token_index,
        }
