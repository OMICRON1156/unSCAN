"""Data models for PDF OCR powered by Paddle OCR."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Literal

EngineType = Literal["PP-StructureV3", "PP-OCRv5"]
OutputFormat = Literal["both", "pdf", "md"]
TokenStatus = Literal["ready", "active", "exhausted", "invalid"]
TaskStatus = Literal["waiting", "running", "paused", "resume", "done", "error"]
ThemeMode = Literal["light", "dark"]


def mask_token(token: str) -> str:
    """Return a safely masked representation of an API token."""
    raw = (token or "").strip()
    if len(raw) <= 8:
        return "••••••••" if raw else ""
    return f"{raw[:6]}••••••••••••{raw[-4:]}"


@dataclass
class TokenItem:
    id: str
    token: str
    label: str = ""
    status: TokenStatus = "ready"
    last_error: str = ""
    exhausted_date: str = ""

    def to_public_dict(self, index: int) -> dict[str, Any]:
        return {
            "id": self.id,
            "index": index + 1,
            "label": self.label or f"Token #{index + 1}",
            "masked": mask_token(self.token),
            "status": self.status,
            "last_error": self.last_error,
            "exhausted_date": self.exhausted_date,
        }

    def to_storage_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "token": self.token,
            "label": self.label,
            "status": self.status,
            "last_error": self.last_error,
            "exhausted_date": self.exhausted_date,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TokenItem":
        status = data.get("status", "ready")
        if status not in ("ready", "active", "exhausted", "invalid"):
            status = "ready"
        return cls(
            id=str(data.get("id", "")),
            token=str(data.get("token", "")).strip(),
            label=str(data.get("label", "")).strip(),
            status=status,
            last_error=str(data.get("last_error", "")),
            exhausted_date=str(data.get("exhausted_date", "") or "").strip(),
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
        if engine not in ("PP-StructureV3", "PP-OCRv5"):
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


def _clamp_opacity(value: Any, default: float) -> float:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return default
    return round(max(0.20, min(0.96, v)), 2)


@dataclass
class AppearanceOptions:
    """Backend-configurable Windows 11 Acrylic material settings (no UI sliders)."""

    acrylic_enabled: bool = True
    acrylic_tint_opacity_light: float = 0.72
    acrylic_tint_opacity_dark: float = 0.70

    def to_dict(self) -> dict[str, Any]:
        return {
            "acrylic_enabled": self.acrylic_enabled,
            "acrylic_tint_opacity_light": self.acrylic_tint_opacity_light,
            "acrylic_tint_opacity_dark": self.acrylic_tint_opacity_dark,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AppearanceOptions":
        return cls(
            acrylic_enabled=bool(data.get("acrylic_enabled", True)),
            acrylic_tint_opacity_light=_clamp_opacity(
                data.get("acrylic_tint_opacity_light", 0.72), 0.72
            ),
            acrylic_tint_opacity_dark=_clamp_opacity(
                data.get("acrylic_tint_opacity_dark", 0.70), 0.70
            ),
        )


@dataclass
class AppConfig:
    tokens: list[TokenItem] = field(default_factory=list)
    options: OcrOptions = field(default_factory=OcrOptions)
    appearance: AppearanceOptions = field(default_factory=AppearanceOptions)
    theme: ThemeMode = "light"
    cache_dir: str = ""

    def to_storage_dict(self) -> dict[str, Any]:
        return {
            "tokens": [t.to_storage_dict() for t in self.tokens],
            "options": self.options.to_dict(),
            "appearance": self.appearance.to_dict(),
            "theme": self.theme,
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
        theme = data.get("theme", "light")
        if theme not in ("light", "dark"):
            theme = "light"
        cache_dir = str(data.get("cache_dir", "") or "").strip()
        return cls(
            tokens=tokens,
            options=options,
            appearance=appearance,
            theme=theme,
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
