"""Sequential multi-token relay pool with quota failover and log sanitization."""

from __future__ import annotations

import threading
from datetime import datetime
from typing import Iterable

from ..models import TokenItem


def local_today_str() -> str:
    """Return local calendar date YYYY-MM-DD (quota refreshes at local midnight 00:00)."""
    return datetime.now().strftime("%Y-%m-%d")


class AllTokensExhaustedError(RuntimeError):
    """Raised when every configured token is exhausted or invalid."""


class NoTokensConfiguredError(RuntimeError):
    """Raised when no AI Studio access tokens have been configured."""


QUOTA_KEYWORDS = (
    "429",
    "quota",
    "limit",
    "rate limit",
    "too many requests",
    "exceeded",
    "exhausted",
    "insufficient",
    "balance",
    "额度",
    "配额",
    "超限",
    "次数用尽",
    "上限",
    "频控",
)

AUTH_KEYWORDS = (
    "401",
    "403",
    "unauthorized",
    "forbidden",
    "invalid token",
    "access token",
    "authentication",
    "鉴权失败",
    "令牌无效",
    "未授权",
)


def classify_api_error(error: BaseException | str) -> str:
    """Classify an API exception into 'quota', 'auth', or 'transient'."""
    status_code = getattr(error, "status_code", None)
    if status_code is None:
        resp = getattr(error, "response", None)
        status_code = getattr(resp, "status_code", None)

    if status_code == 429:
        return "quota"
    if status_code in (401, 403):
        return "auth"

    text = str(error).lower()
    if any(k in text for k in QUOTA_KEYWORDS):
        return "quota"
    if any(k in text for k in AUTH_KEYWORDS):
        return "auth"
    return "transient"


def sanitize_message(msg: object, tokens: Iterable[TokenItem]) -> str:
    """Replace any raw token strings in logs or error messages with [Token#N]."""
    text = str(msg)
    for idx, item in enumerate(tokens, start=1):
        if item.token and item.token in text:
            text = text.replace(item.token, f"[Token#{idx}]")
    return text


class TokenPool:
    """Manages an ordered list of AI Studio tokens using strict sequential relay.

    Always selects the lowest-index token that is still available ('ready' or 'active').
    When a token hits daily quota or auth failure, it is marked accordingly and the
    pool seamlessly advances to the next token. When all tokens are unavailable,
    AllTokensExhaustedError is raised so the queue can pause safely.
    """

    def __init__(self, tokens: list[TokenItem] | None = None) -> None:
        self._lock = threading.RLock()
        self._tokens: list[TokenItem] = list(tokens or [])

    @property
    def tokens(self) -> list[TokenItem]:
        with self._lock:
            return list(self._tokens)

    def set_tokens(self, tokens: list[TokenItem]) -> None:
        with self._lock:
            self._tokens = list(tokens)

    def sanitize(self, msg: object) -> str:
        with self._lock:
            return sanitize_message(msg, self._tokens)

    def summary(self) -> dict[str, int | None]:
        with self._lock:
            total = len(self._tokens)
            available = sum(1 for t in self._tokens if t.status in ("ready", "active"))
            current_index: int | None = None
            for i, t in enumerate(self._tokens):
                if t.status in ("ready", "active"):
                    current_index = i + 1
                    break
            return {
                "total": total,
                "available": available,
                "current_index": current_index,
            }

    def public_list(self) -> list[dict]:
        with self._lock:
            return [t.to_public_dict(i) for i, t in enumerate(self._tokens)]

    def acquire(self) -> tuple[int, TokenItem]:
        """Return (1-based index, TokenItem) for the first usable token in sequence."""
        with self._lock:
            if not self._tokens:
                raise NoTokensConfiguredError("尚未配置百度 AI Studio 访问令牌，请先点击「API Key 管理」添加。")
            for i, item in enumerate(self._tokens):
                if item.status in ("ready", "active"):
                    # Mark only this token active; demote any other active back to ready
                    for j, other in enumerate(self._tokens):
                        if j != i and other.status == "active":
                            other.status = "ready"
                    item.status = "active"
                    return i + 1, item
            raise AllTokensExhaustedError(
                "所有已配置的 AI Studio 令牌今日额度均已用尽或无效，任务队列已安全暂停。"
            )

    def report_failure(self, token_id: str, error: BaseException | str) -> tuple[str, bool]:
        """Record a token failure.

        Returns (error_kind, has_next_token):
        - error_kind: 'quota' | 'auth' | 'transient'
        - has_next_token: True if another usable token remains in the pool.
        """
        kind = classify_api_error(error)
        with self._lock:
            clean_err = sanitize_message(error, self._tokens)[:240]
            if kind in ("quota", "auth"):
                today = local_today_str()
                for item in self._tokens:
                    if item.id == token_id:
                        item.status = "exhausted" if kind == "quota" else "invalid"
                        item.last_error = clean_err
                        item.exhausted_date = today if kind == "quota" else ""
                        break
            has_next = any(t.status in ("ready", "active") for t in self._tokens)
            return kind, has_next

    def reset_token(self, token_id: str) -> bool:
        with self._lock:
            for item in self._tokens:
                if item.id == token_id:
                    item.status = "ready"
                    item.last_error = ""
                    item.exhausted_date = ""
                    return True
            return False

    def reset_all_exhausted(self) -> int:
        with self._lock:
            count = 0
            for item in self._tokens:
                if item.status == "exhausted":
                    item.status = "ready"
                    item.last_error = ""
                    item.exhausted_date = ""
                    count += 1
            return count

    def reset_stale_exhausted(self, today: str | None = None) -> int:
        """Reset tokens whose daily quota was exhausted before `today` (00:00 refresh)."""
        current_day = today or local_today_str()
        with self._lock:
            count = 0
            for item in self._tokens:
                if item.status == "exhausted" and (
                    not item.exhausted_date or item.exhausted_date < current_day
                ):
                    item.status = "ready"
                    item.last_error = ""
                    item.exhausted_date = ""
                    count += 1
            return count

    def move_up(self, token_id: str) -> bool:
        with self._lock:
            for i, item in enumerate(self._tokens):
                if item.id == token_id and i > 0:
                    self._tokens[i - 1], self._tokens[i] = self._tokens[i], self._tokens[i - 1]
                    return True
            return False

    def move_down(self, token_id: str) -> bool:
        with self._lock:
            for i, item in enumerate(self._tokens):
                if item.id == token_id and i < len(self._tokens) - 1:
                    self._tokens[i + 1], self._tokens[i] = self._tokens[i], self._tokens[i + 1]
                    return True
            return False

    def remove(self, token_id: str) -> bool:
        with self._lock:
            before = len(self._tokens)
            self._tokens = [t for t in self._tokens if t.id != token_id]
            return len(self._tokens) < before
