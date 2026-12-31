"""Sequential multi-token relay pool with per-engine daily quota, cooldowns, and Beijing midnight reset."""

from __future__ import annotations

import threading
import time
from datetime import datetime, timedelta, timezone
from typing import Iterable

from ..models import TokenItem

BEIJING_TZ = timezone(timedelta(hours=8))
DEFAULT_COOLDOWN_SEC = 60.0
MIDNIGHT_RESUME_BUFFER_SEC = 60


def beijing_now(now_utc: datetime | None = None) -> datetime:
    """Return current time in Beijing Time (UTC+8) without external tzdata dependency."""
    if now_utc is not None:
        if now_utc.tzinfo is None:
            return now_utc.replace(tzinfo=timezone.utc).astimezone(BEIJING_TZ)
        return now_utc.astimezone(BEIJING_TZ)
    return datetime.now(BEIJING_TZ)


def beijing_today_str(now: datetime | None = None) -> str:
    """Return Beijing calendar date YYYY-MM-DD (AI Studio daily quota resets at 00:00 UTC+8)."""
    return beijing_now(now).strftime("%Y-%m-%d")


def is_past_midnight_resume_buffer(
    now: datetime | None = None,
    buffer_seconds: int = MIDNIGHT_RESUME_BUFFER_SEC,
) -> bool:
    """Return True when Beijing clock is at or past 00:01:00 to avoid 00:00 settlement race."""
    bj = beijing_now(now)
    seconds_since_midnight = bj.hour * 3600 + bj.minute * 60 + bj.second
    return seconds_since_midnight >= max(0, int(buffer_seconds))


def next_beijing_midnight_iso(now: datetime | None = None) -> str:
    """Return ISO timestamp of the next Beijing 00:00:00 (+08:00)."""
    bj = beijing_now(now)
    nxt = (bj + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return nxt.isoformat(timespec="seconds")


# Backwards-compatible alias
local_today_str = beijing_today_str


class AllTokensExhaustedError(RuntimeError):
    """Raised when every configured token is exhausted for the current engine or invalid."""


class NoTokensConfiguredError(RuntimeError):
    """Raised when no AI Studio access tokens have been configured."""


class TokensCoolingDownError(RuntimeError):
    """Raised when no key is immediately ready, but healthy key(s) are in brief cooldown."""

    def __init__(self, wait_seconds: float, message: str = "") -> None:
        self.wait_seconds = max(1.0, float(wait_seconds))
        super().__init__(
            message or f"所有可用 API Key 均在短暂冷却中，预计 {int(round(self.wait_seconds))} 秒后恢复。"
        )


NON_QUOTA_TRANSIENT_HINTS = (
    "file size limit",
    "size limit",
    "page limit",
    "length limit",
    "max file size",
    "timed out",
    "timeout",
    "connection reset",
    "connection refused",
    "bad gateway",
    "service unavailable",
    "gateway timeout",
)

DAILY_QUOTA_KEYWORDS = (
    "daily quota",
    "daily limit",
    "quota exceeded",
    "quota exhausted",
    "out of quota",
    "insufficient balance",
    "insufficient quota",
    "额度已尽",
    "额度用尽",
    "额度不足",
    "配额不足",
    "配额超限",
    "今日上限",
    "今日额度",
    "次数用尽",
)

RATE_LIMIT_KEYWORDS = (
    "too many requests",
    "rate limit",
    "rate_limit",
    "qps",
    "requests per second",
    "频控",
    "请求过于频繁",
    "请求频率",
)

AUTH_KEYWORDS = (
    "invalid token",
    "token invalid",
    "token expired",
    "unauthorized",
    "forbidden",
    "authentication failed",
    "鉴权失败",
    "令牌无效",
    "未授权",
)


def classify_api_error(error: BaseException | str) -> str:
    """Classify an API exception into 'auth' | 'quota_daily' | 'rate_limit' | 'transient'."""
    status_code = getattr(error, "status_code", None)
    if status_code is None:
        resp = getattr(error, "response", None)
        status_code = getattr(resp, "status_code", None)

    cls_name = type(error).__name__
    if cls_name == "AuthError" or status_code in (401, 403):
        return "auth"

    text = str(error).lower()

    # Check explicit daily-quota exhaustion first (even when accompanied by HTTP 429)
    if any(k in text for k in DAILY_QUOTA_KEYWORDS):
        return "quota_daily"

    # Explicit HTTP 429 / RateLimitError without daily-quota wording -> brief cooldown first
    if cls_name == "RateLimitError" or status_code == 429:
        return "rate_limit"

    # Guard against unrelated 'limit' errors (e.g., file size limit, timeout)
    if any(k in text for k in NON_QUOTA_TRANSIENT_HINTS):
        return "transient"

    if any(k in text for k in RATE_LIMIT_KEYWORDS):
        return "rate_limit"

    if any(k in text for k in AUTH_KEYWORDS):
        return "auth"

    return "transient"


def sanitize_message(msg: object, tokens: Iterable[TokenItem]) -> str:
    """Replace any raw token strings in logs or error messages with [Key#N]."""
    text = str(msg)
    for idx, item in enumerate(tokens, start=1):
        if item.token and item.token in text:
            text = text.replace(item.token, f"[Key#{idx}]")
    return text


class TokenPool:
    """Strict sequential API Key relay pool with per-engine daily quota & Beijing midnight reset.

    - Consumes keys strictly in order (#1 -> #2 -> #N) for the selected engine.
    - Tracks daily exhaustion independently per engine (PP-StructureV3 vs PP-OCRv5).
    - Distinguishes transient 429 / 300s timeout (60s cooldown + immediate switch) from
      confirmed daily quota exhaustion (2nd 429 on same engine or explicit quota message).
    - Resets daily usage counters and expired exhaustion dates at Beijing Time 00:00 (UTC+8).
    """

    def __init__(self, tokens: list[TokenItem] | None = None) -> None:
        self._lock = threading.RLock()
        self._tokens: list[TokenItem] = list(tokens or [])
        self._active_token_id: str | None = None

    @property
    def tokens(self) -> list[TokenItem]:
        with self._lock:
            return list(self._tokens)

    def set_tokens(self, tokens: list[TokenItem]) -> None:
        with self._lock:
            self._tokens = list(tokens)
            valid_ids = {t.id for t in self._tokens}
            if self._active_token_id not in valid_ids:
                self._active_token_id = None

    def sanitize(self, msg: object) -> str:
        with self._lock:
            return sanitize_message(msg, self._tokens)

    def _sync_legacy_status(self, item: TokenItem, engine: str, today_str: str, now_ts: float) -> None:
        eff, _ = item.effective_status(
            engine=engine,
            today_str=today_str,
            now_ts=now_ts,
            is_active=(item.id == self._active_token_id),
        )
        item.status = eff

    def summary(
        self,
        engine: str = "PP-StructureV3",
        today: str | None = None,
        now_ts: float | None = None,
    ) -> dict[str, int | None]:
        current_day = today or beijing_today_str()
        now = time.time() if now_ts is None else now_ts
        with self._lock:
            total = len(self._tokens)
            available = 0
            cooling_down = 0
            exhausted = 0
            invalid = 0
            today_pages = 0
            current_index: int | None = None

            for i, t in enumerate(self._tokens):
                eff, _ = t.effective_status(
                    engine=engine,
                    today_str=current_day,
                    now_ts=now,
                    is_active=(t.id == self._active_token_id),
                )
                today_pages += t.pages_today_for(engine, today_str=current_day)
                if eff in ("ready", "active"):
                    available += 1
                    if current_index is None:
                        current_index = i + 1
                elif eff == "cooldown":
                    cooling_down += 1
                elif eff == "exhausted":
                    exhausted += 1
                elif eff == "invalid":
                    invalid += 1

            return {
                "total": total,
                "available": available,
                "cooling_down": cooling_down,
                "exhausted": exhausted,
                "invalid": invalid,
                "current_index": current_index,
                "today_pages": today_pages,
            }

    def public_list(
        self,
        engine: str = "PP-StructureV3",
        today: str | None = None,
        now_ts: float | None = None,
    ) -> list[dict]:
        current_day = today or beijing_today_str()
        now = time.time() if now_ts is None else now_ts
        with self._lock:
            return [
                t.to_public_dict(
                    i,
                    engine=engine,
                    today_str=current_day,
                    now_ts=now,
                    is_active=(t.id == self._active_token_id),
                )
                for i, t in enumerate(self._tokens)
            ]

    def acquire(
        self,
        engine: str = "PP-StructureV3",
        today: str | None = None,
        now_ts: float | None = None,
    ) -> tuple[int, TokenItem]:
        """Return (1-based index, TokenItem) for the first usable key in strict sequence."""
        current_day = today or beijing_today_str()
        now = time.time() if now_ts is None else now_ts
        with self._lock:
            if not self._tokens:
                raise NoTokensConfiguredError("尚未配置 API Key，请先点击右上角「设置」添加。")

            # Always expire previous Beijing day's quota marks before picking a key
            self.reset_if_new_day(today=current_day)

            min_cooldown: float | None = None
            for i, item in enumerate(self._tokens):
                eff, rem = item.effective_status(
                    engine=engine,
                    today_str=current_day,
                    now_ts=now,
                    is_active=(item.id == self._active_token_id),
                )
                if eff in ("ready", "active"):
                    self._active_token_id = item.id
                    for other in self._tokens:
                        self._sync_legacy_status(other, engine, current_day, now)
                    return i + 1, item
                if eff == "cooldown":
                    if min_cooldown is None or rem < min_cooldown:
                        min_cooldown = float(rem)

            if min_cooldown is not None:
                raise TokensCoolingDownError(min_cooldown)

            raise AllTokensExhaustedError(
                f"所有 API Key 在 {engine} 引擎的今日额度均已用尽或无效，任务队列已安全暂停。"
            )

    def record_usage(
        self,
        token_id: str,
        engine: str,
        page_count: int,
        today: str | None = None,
    ) -> None:
        """Accumulate today's recognized page count and clear transient cooldown hits on success."""
        current_day = today or beijing_today_str()
        with self._lock:
            self.reset_if_new_day(today=current_day)
            for item in self._tokens:
                if item.id == token_id:
                    if item.usage_date and item.usage_date != current_day:
                        item.today_pages = {}
                    item.usage_date = current_day
                    if page_count > 0:
                        item.today_pages[engine] = int(item.today_pages.get(engine, 0)) + int(page_count)
                    item.cooldown_hits.pop(engine, None)
                    item.cooldown_until = 0.0
                    item.cooldown_engine = ""
                    item.last_error = ""
                    self._sync_legacy_status(item, engine, current_day, time.time())
                    break

    def report_timeout(
        self,
        token_id: str,
        engine: str = "PP-StructureV3",
        error: BaseException | str = "",
        cooldown_sec: float | None = None,
        today: str | None = None,
        now_ts: float | None = None,
    ) -> tuple[bool, float]:
        """Put a timed-out key into short cooldown without banning it for the whole day.

        Returns (has_other_immediate_key, min_wait_seconds).
        """
        current_day = today or beijing_today_str()
        now = time.time() if now_ts is None else now_ts
        cd = DEFAULT_COOLDOWN_SEC if cooldown_sec is None else max(1.0, float(cooldown_sec))
        with self._lock:
            clean_err = sanitize_message(error, self._tokens)[:240]
            for item in self._tokens:
                if item.id == token_id:
                    item.cooldown_until = now + cd
                    item.cooldown_engine = engine
                    if clean_err:
                        item.last_error = clean_err
                    if self._active_token_id == item.id:
                        self._active_token_id = None
                    self._sync_legacy_status(item, engine, current_day, now)
                    break

            has_other_ready = False
            min_wait: float = cd
            for t in self._tokens:
                eff, rem = t.effective_status(engine=engine, today_str=current_day, now_ts=now)
                if eff in ("ready", "active"):
                    has_other_ready = True
                    min_wait = 0.0
                    break
                if eff == "cooldown":
                    min_wait = min(min_wait, float(rem))
            return has_other_ready, min_wait

    def clear_cooldown(self, token_id: str) -> None:
        with self._lock:
            for item in self._tokens:
                if item.id == token_id:
                    item.cooldown_until = 0.0
                    item.cooldown_engine = ""
                    break

    def report_failure(
        self,
        token_id: str,
        error: BaseException | str,
        engine: str = "PP-StructureV3",
        today: str | None = None,
        now_ts: float | None = None,
        cooldown_sec: float | None = None,
    ) -> tuple[str, bool]:
        """Record a token failure for `engine`.

        Returns (resolved_kind, has_recoverable_key):
        - resolved_kind: 'auth' | 'quota_daily' | 'rate_limit' | 'transient'
        - has_recoverable_key: True if any key remains ready, active, or cooling down for `engine`.
        """
        raw_kind = classify_api_error(error)
        current_day = today or beijing_today_str()
        now = time.time() if now_ts is None else now_ts
        cd = DEFAULT_COOLDOWN_SEC if cooldown_sec is None else max(1.0, float(cooldown_sec))

        with self._lock:
            clean_err = sanitize_message(error, self._tokens)[:240]
            resolved_kind = raw_kind

            for item in self._tokens:
                if item.id != token_id:
                    continue
                if raw_kind == "auth":
                    item.auth_status = "invalid"
                    item.cooldown_until = 0.0
                    item.cooldown_engine = ""
                    item.last_error = clean_err
                    if self._active_token_id == item.id:
                        self._active_token_id = None
                elif raw_kind == "quota_daily":
                    item.exhausted_dates[engine] = current_day
                    item.exhausted_date = current_day
                    item.cooldown_until = 0.0
                    item.cooldown_engine = ""
                    item.cooldown_hits.pop(engine, None)
                    item.last_error = clean_err
                    if self._active_token_id == item.id:
                        self._active_token_id = None
                elif raw_kind == "rate_limit":
                    hits = int(item.cooldown_hits.get(engine, 0)) + 1
                    item.cooldown_hits[engine] = hits
                    item.last_error = clean_err
                    if self._active_token_id == item.id:
                        self._active_token_id = None
                    if hits >= 2:
                        # Second 429 on same engine after cooldown -> confirm daily exhaustion
                        resolved_kind = "quota_daily"
                        item.exhausted_dates[engine] = current_day
                        item.exhausted_date = current_day
                        item.cooldown_until = 0.0
                        item.cooldown_engine = ""
                        item.cooldown_hits.pop(engine, None)
                    else:
                        item.cooldown_until = now + cd
                        item.cooldown_engine = engine
                self._sync_legacy_status(item, engine, current_day, now)
                break

            has_recoverable = False
            for t in self._tokens:
                eff, _ = t.effective_status(engine=engine, today_str=current_day, now_ts=now)
                if eff in ("ready", "active", "cooldown"):
                    has_recoverable = True
                    break

            return resolved_kind, has_recoverable

    def apply_probe_result(
        self,
        token_id: str,
        ok: bool,
        status_label: str,
        msg: str,
        engine: str = "PP-StructureV3",
        today: str | None = None,
        now_ts: float | None = None,
    ) -> None:
        """Apply zero-quota probe outcome WITHOUT clobbering today's exhausted_dates."""
        current_day = today or beijing_today_str()
        now = time.time() if now_ts is None else now_ts
        with self._lock:
            clean_msg = sanitize_message(msg, self._tokens)[:240]
            for item in self._tokens:
                if item.id != token_id:
                    continue
                if status_label == "invalid":
                    item.auth_status = "invalid"
                    item.last_error = clean_msg
                elif status_label == "ready" or ok:
                    item.auth_status = "valid"
                    # Preserve active today exhaustion; only clear stale auth errors
                    if item.exhausted_dates.get(engine, "") < current_day:
                        item.last_error = ""
                elif status_label == "exhausted":
                    item.auth_status = "valid"
                    item.exhausted_dates[engine] = current_day
                    item.exhausted_date = current_day
                    item.last_error = clean_msg
                self._sync_legacy_status(item, engine, current_day, now)
                break

    def reset_token(self, token_id: str, engine: str | None = None) -> bool:
        with self._lock:
            now = time.time()
            today_str = beijing_today_str()
            for item in self._tokens:
                if item.id == token_id:
                    item.auth_status = "valid"
                    if engine is None:
                        item.exhausted_dates.clear()
                        item.exhausted_date = ""
                        item.cooldown_hits.clear()
                    else:
                        item.exhausted_dates.pop(engine, None)
                        item.cooldown_hits.pop(engine, None)
                        item.exhausted_date = max(item.exhausted_dates.values(), default="")
                    item.cooldown_until = 0.0
                    item.cooldown_engine = ""
                    item.last_error = ""
                    self._sync_legacy_status(item, engine or "PP-StructureV3", today_str, now)
                    return True
            return False

    def reset_all_exhausted(self, engine: str | None = None) -> int:
        with self._lock:
            now = time.time()
            today_str = beijing_today_str()
            count = 0
            for item in self._tokens:
                if item.auth_status == "invalid":
                    continue
                changed = False
                if engine is None:
                    if item.exhausted_dates or item.cooldown_until > 0 or item.status == "exhausted":
                        item.exhausted_dates.clear()
                        item.exhausted_date = ""
                        item.cooldown_until = 0.0
                        item.cooldown_engine = ""
                        item.cooldown_hits.clear()
                        item.last_error = ""
                        changed = True
                else:
                    if engine in item.exhausted_dates or item.cooldown_until > 0:
                        item.exhausted_dates.pop(engine, None)
                        item.cooldown_hits.pop(engine, None)
                        item.cooldown_until = 0.0
                        item.cooldown_engine = ""
                        item.exhausted_date = max(item.exhausted_dates.values(), default="")
                        item.last_error = ""
                        changed = True
                if changed:
                    self._sync_legacy_status(item, engine or "PP-StructureV3", today_str, now)
                    count += 1
            return count

    def reset_if_new_day(self, today: str | None = None) -> int:
        """Reset expired daily exhaustion marks and previous-day page counters at Beijing 00:00."""
        current_day = today or beijing_today_str()
        now = time.time()
        with self._lock:
            changed_tokens = 0
            for item in self._tokens:
                token_changed = False

                stale_engines = [
                    eng for eng, dt in item.exhausted_dates.items() if not dt or dt < current_day
                ]
                for eng in stale_engines:
                    item.exhausted_dates.pop(eng, None)
                    token_changed = True

                if item.exhausted_date and item.exhausted_date < current_day:
                    item.exhausted_date = max(item.exhausted_dates.values(), default="")
                    token_changed = True

                # Legacy single-status cleanup when no valid date remains
                if (
                    item.auth_status == "valid"
                    and item.status == "exhausted"
                    and not item.exhausted_dates
                ):
                    item.status = "ready"
                    item.last_error = ""
                    token_changed = True

                if item.usage_date and item.usage_date < current_day:
                    if item.today_pages:
                        item.today_pages = {}
                        token_changed = True
                    item.usage_date = current_day
                    item.cooldown_hits.clear()

                if token_changed:
                    if item.auth_status == "valid" and not item.exhausted_dates:
                        item.last_error = ""
                    self._sync_legacy_status(item, "PP-StructureV3", current_day, now)
                    changed_tokens += 1

            return changed_tokens

    def reset_stale_exhausted(self, today: str | None = None) -> int:
        """Backwards-compatible alias for reset_if_new_day()."""
        return self.reset_if_new_day(today=today)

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
            if self._active_token_id == token_id:
                self._active_token_id = None
            return len(self._tokens) < before
