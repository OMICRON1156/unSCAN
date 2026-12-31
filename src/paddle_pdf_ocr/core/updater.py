"""Lightweight async GitHub Releases update checker for unSCAN."""

from __future__ import annotations

import re
from typing import Any

import httpx

from .. import GITHUB_RELEASES_API, GITHUB_URL, __version__


def parse_version_tuple(raw: str) -> tuple[int, ...]:
    """Parse version strings like 'v0.2', '0.2.0', 'v1.2.3-beta' into comparable tuples."""
    cleaned = (raw or "").strip().lstrip("vV")
    m = re.match(r"^(\d+(?:\.\d+)*)", cleaned)
    if not m:
        return (0,)
    parts = [int(p) for p in m.group(1).split(".")]
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


def is_newer_version(latest: str, current: str) -> bool:
    """Return True strictly when `latest` represents a higher release than `current`."""
    return parse_version_tuple(latest) > parse_version_tuple(current)


def default_update_info(current_version: str = __version__) -> dict[str, Any]:
    ver_label = f"v{current_version.lstrip('vV')}"
    return {
        "checked": False,
        "ok": True,
        "current_version": ver_label,
        "latest_version": ver_label,
        "has_update": False,
        "release_url": f"{GITHUB_URL}/releases",
        "repo_url": GITHUB_URL,
        "status_text": f"当前版本 {ver_label}",
        "error": "",
    }


async def check_github_release(
    current_version: str = __version__,
    api_url: str = GITHUB_RELEASES_API,
    timeout: float = 8.0,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, Any]:
    """Query GitHub latest release API cleanly without ever throwing unhandled errors."""
    info = default_update_info(current_version)
    ver_label = info["current_version"]

    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(timeout),
            follow_redirects=True,
            transport=transport,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": f"unSCAN/{current_version}",
            },
        ) as client:
            resp = await client.get(api_url)
    except Exception as exc:
        info.update(
            {
                "checked": True,
                "ok": False,
                "status_text": f"检查更新失败（{ver_label}）",
                "error": f"网络或代理异常：{type(exc).__name__}",
            }
        )
        return info

    if resp.status_code == 404:
        info.update(
            {
                "checked": True,
                "ok": True,
                "status_text": f"当前已是最新版本（{ver_label}）",
            }
        )
        return info

    if resp.status_code != 200:
        info.update(
            {
                "checked": True,
                "ok": False,
                "status_text": f"检查更新失败（HTTP {resp.status_code}）",
                "error": f"GitHub API 返回 HTTP {resp.status_code}",
            }
        )
        return info

    try:
        payload = resp.json()
    except Exception:
        info.update(
            {
                "checked": True,
                "ok": False,
                "status_text": f"检查更新失败（{ver_label}）",
                "error": "无法解析更新响应",
            }
        )
        return info

    tag_name = str(payload.get("tag_name") or "").strip()
    html_url = str(payload.get("html_url") or "").strip() or f"{GITHUB_URL}/releases"
    if not tag_name:
        info.update(
            {
                "checked": True,
                "ok": True,
                "status_text": f"当前已是最新版本（{ver_label}）",
            }
        )
        return info

    newer = is_newer_version(tag_name, current_version)
    info.update(
        {
            "checked": True,
            "ok": True,
            "latest_version": tag_name,
            "has_update": newer,
            "release_url": html_url,
            "status_text": f"发现新版本 {tag_name}" if newer else f"当前已是最新版本（{ver_label}）",
            "error": "",
        }
    )
    return info
