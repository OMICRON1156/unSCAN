"""Lightweight pure-httpx async client for the official PaddleOCR cloud API.

Replaces the heavy `paddleocr` / `paddlex` SDK (which pulls in numpy, opencv,
shapely, pypdfium2, etc.) with a direct protocol-compatible httpx implementation
for `/api/v2/ocr/jobs`, shrinking standalone Windows/macOS builds by >150 MB.
"""

from __future__ import annotations

import asyncio
import json
import os
from typing import Any

import httpx

DEFAULT_BASE_URL = "https://paddleocr.aistudio-app.com"
API_PATH = "/api/v2/ocr/jobs"

DEFAULT_INITIAL_INTERVAL = 3.0
DEFAULT_MULTIPLIER = 1.5
DEFAULT_MAX_INTERVAL = 15.0


class PaddleOCRAPIError(Exception):
    """Base exception for PaddleOCR API errors."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class AuthError(PaddleOCRAPIError):
    """Token missing, invalid, or expired (HTTP 401/403)."""


class InvalidRequestError(PaddleOCRAPIError):
    """Invalid parameters (HTTP 400)."""


class APIError(PaddleOCRAPIError):
    """Non-2xx HTTP response or non-zero API code."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        super().__init__(f"HTTP {status_code}: {message}")


class RateLimitError(APIError):
    """Daily quota exceeded (HTTP 429)."""

    def __init__(self, message: str) -> None:
        super().__init__(429, message)


class ServiceUnavailableError(APIError):
    """Server overloaded or gateway timeout (HTTP 503/504)."""

    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(status_code, message)


class JobFailedError(PaddleOCRAPIError):
    """Job execution failed on the server side."""

    def __init__(self, job_id: str, error_msg: str) -> None:
        self.job_id = job_id
        self.error_msg = error_msg
        super().__init__(f"Job {job_id} failed: {error_msg}")


class RequestTimeoutError(PaddleOCRAPIError):
    """A single HTTP request exceeded the configured timeout."""


class PollTimeoutError(PaddleOCRAPIError):
    """Polling timed out waiting for job completion."""

    def __init__(self, job_id: str, elapsed: float) -> None:
        self.job_id = job_id
        self.elapsed = elapsed
        super().__init__(f"Timed out after {elapsed:.1f}s waiting for job {job_id}")


class ResponseFormatError(PaddleOCRAPIError):
    """A successful API response did not match the documented schema."""


class ResultParseError(PaddleOCRAPIError):
    """A result JSONL payload could not be parsed."""


class NetworkError(PaddleOCRAPIError):
    """Network connection failure."""


def _extract_api_message(payload: dict[str, Any]) -> str | None:
    for key in ("msg", "errorMsg", "message"):
        val = payload.get(key)
        if val:
            return str(val)
    data = payload.get("data")
    if isinstance(data, dict) and data.get("errorMsg"):
        return str(data["errorMsg"])
    return None


def _raise_for_status(status_code: int, msg: str) -> None:
    if 200 <= status_code < 300:
        return
    if status_code in (401, 403):
        raise AuthError(f"Authentication failed: {msg}")
    if status_code == 400:
        raise InvalidRequestError(f"Bad request: {msg}")
    if status_code == 429:
        raise RateLimitError(f"Rate limit exceeded: {msg}")
    if status_code in (503, 504):
        raise ServiceUnavailableError(status_code, f"Service unavailable: {msg}")
    raise APIError(status_code, msg)


def _unwrap_response(resp: httpx.Response) -> dict[str, Any]:
    if not (200 <= resp.status_code < 300):
        msg = resp.text
        try:
            body = resp.json()
            if isinstance(body, dict):
                extracted = _extract_api_message(body)
                if extracted:
                    msg = extracted
        except Exception:
            pass
        _raise_for_status(resp.status_code, msg)

    try:
        payload = resp.json()
    except Exception as exc:
        raise ResponseFormatError(f"Response body is not valid JSON: {exc}") from exc

    if not isinstance(payload, dict):
        raise ResponseFormatError("Response body must be a JSON object.")

    code = payload.get("code", 0)
    if code not in (0, None):
        raise APIError(resp.status_code, _extract_api_message(payload) or "")

    data = payload.get("data")
    if not isinstance(data, dict):
        raise ResponseFormatError("Response JSON must contain object field 'data'.")
    return data


def _parse_jsonl_text(text: str) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    try:
        for line in text.strip().splitlines():
            stripped = line.strip()
            if stripped:
                obj = json.loads(stripped)
                if isinstance(obj, dict):
                    results.append(obj)
        return results
    except json.JSONDecodeError as exc:
        raise ResultParseError(f"Malformed JSONL result payload: {exc}") from exc


def extract_pages_from_jsonl(
    jsonl_data: list[dict[str, Any]],
    engine: str,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Extract raw page items and dataInfo from PaddleOCR JSONL result lines."""
    items_key = "layoutParsingResults" if engine == "PP-StructureV3" else "ocrResults"
    raw_pages: list[dict[str, Any]] = []
    data_info: dict[str, Any] = {}
    try:
        for line_obj in jsonl_data:
            result = line_obj["result"]
            if isinstance(result.get("dataInfo"), dict):
                data_info.update(result["dataInfo"])
            page_list = result.get(items_key)
            if page_list is None:
                # Fallback if server returns the alternate key
                alt_key = "ocrResults" if items_key == "layoutParsingResults" else "layoutParsingResults"
                page_list = result.get(alt_key, [])
            for item in page_list:
                if isinstance(item, dict):
                    raw_pages.append(item)
        return raw_pages, data_info
    except (KeyError, TypeError) as exc:
        raise ResultParseError(f"Malformed result payload: {exc}") from exc


class PaddleCloudClient:
    """Async httpx client for PaddleOCR v2 cloud jobs API."""

    def __init__(
        self,
        token: str,
        *,
        base_url: str | None = None,
        request_timeout: float = 120.0,
        poll_timeout: float = 300.0,
        initial_poll_interval: float = DEFAULT_INITIAL_INTERVAL,
        max_poll_interval: float = DEFAULT_MAX_INTERVAL,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        clean = (token or "").strip()
        if not clean:
            raise AuthError("Token is required.")
        self._token = clean
        resolved_base = (base_url or os.environ.get("PADDLEOCR_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self._jobs_url = f"{resolved_base}{API_PATH}"
        self._request_timeout = request_timeout
        self._poll_timeout = poll_timeout
        self._initial_poll_interval = initial_poll_interval
        self._max_poll_interval = max_poll_interval
        self._transport = transport
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> "PaddleCloudClient":
        self._client = httpx.AsyncClient(
            headers={"Authorization": f"Bearer {self._token}"},
            timeout=httpx.Timeout(self._request_timeout),
            transport=self._transport,
            follow_redirects=True,
        )
        return self

    async def __aexit__(self, *args: Any) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    def _ensure_client(self) -> httpx.AsyncClient:
        if self._client is None:
            raise RuntimeError("PaddleCloudClient must be used as an async context manager.")
        return self._client

    async def submit_file(
        self,
        model: str,
        file_path: str,
        optional_payload: dict[str, Any],
    ) -> str:
        if not os.path.exists(file_path):
            raise FileNotFoundError(file_path)
        client = self._ensure_client()
        with open(file_path, "rb") as fh:
            file_bytes = fh.read()
        data = {
            "model": model,
            "optionalPayload": json.dumps(optional_payload, ensure_ascii=False),
        }
        files = {
            "file": (os.path.basename(file_path), file_bytes, "application/pdf"),
        }
        try:
            resp = await client.post(self._jobs_url, data=data, files=files)
        except httpx.TimeoutException as exc:
            raise RequestTimeoutError(f"Request timed out: {exc}") from exc
        except httpx.HTTPError as exc:
            raise NetworkError(f"Connection failed: {exc}") from exc

        payload_data = _unwrap_response(resp)
        job_id = payload_data.get("jobId")
        if not isinstance(job_id, str) or not job_id:
            raise ResponseFormatError("Response data must contain non-empty string 'jobId'.")
        return job_id

    async def get_job_status(self, job_id: str, timeout: float | None = None) -> dict[str, Any]:
        client = self._ensure_client()
        req_timeout = httpx.Timeout(timeout) if timeout is not None else None
        try:
            resp = await client.get(f"{self._jobs_url}/{job_id}", timeout=req_timeout)
        except httpx.TimeoutException as exc:
            raise RequestTimeoutError(f"Request timed out: {exc}") from exc
        except httpx.HTTPError as exc:
            raise NetworkError(f"Connection failed: {exc}") from exc
        return _unwrap_response(resp)

    async def fetch_jsonl(self, url: str, timeout: float | None = None) -> list[dict[str, Any]]:
        """Fetch pre-signed result JSONL URL without attaching the Bearer token header."""
        eff_timeout = self._request_timeout if timeout is None else max(5.0, min(self._request_timeout, timeout))
        try:
            async with httpx.AsyncClient(
                timeout=httpx.Timeout(eff_timeout),
                transport=self._transport,
                follow_redirects=True,
            ) as bare:
                resp = await bare.get(url)
        except httpx.TimeoutException as exc:
            raise RequestTimeoutError(f"Request timed out: {exc}") from exc
        except httpx.HTTPError as exc:
            raise NetworkError(f"Connection failed: {exc}") from exc

        if not (200 <= resp.status_code < 300):
            _raise_for_status(resp.status_code, resp.text)
        return _parse_jsonl_text(resp.text)

    async def poll_until_done(self, job_id: str) -> list[dict[str, Any]]:
        interval = self._initial_poll_interval
        loop = asyncio.get_running_loop()
        start = loop.time()
        deadline = start + self._poll_timeout

        while True:
            now = loop.time()
            remaining = deadline - now
            if remaining <= 0:
                raise PollTimeoutError(job_id, now - start)

            req_budget = max(5.0, min(self._request_timeout, remaining))
            data = await self.get_job_status(job_id, timeout=req_budget)
            state = data.get("state")
            if state not in {"pending", "running", "done", "failed"}:
                raise ResponseFormatError(f"Unknown or missing job state: {state}")

            if state == "done":
                result_url = data.get("resultUrl")
                json_url = result_url.get("jsonUrl") if isinstance(result_url, dict) else None
                if not isinstance(json_url, str) or not json_url:
                    raise ResponseFormatError("Done job response must contain resultUrl.jsonUrl.")
                fetch_budget = max(5.0, deadline - loop.time())
                return await self.fetch_jsonl(json_url, timeout=fetch_budget)

            if state == "failed":
                raise JobFailedError(job_id, str(data.get("errorMsg") or "Unknown error"))

            remaining = deadline - loop.time()
            if remaining <= 0:
                raise PollTimeoutError(job_id, loop.time() - start)
            await asyncio.sleep(min(interval, remaining))
            interval = min(interval * DEFAULT_MULTIPLIER, self._max_poll_interval)
