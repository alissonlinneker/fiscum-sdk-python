"""Base HTTP client with authentication, retry logic, and error handling.

Uses stdlib urllib.request for zero-dependency sync HTTP. Optionally uses
httpx when installed for async support.
"""

from __future__ import annotations

import json
import random
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Tuple, Union

from fiscum.exceptions import (
    FiscumAuthError,
    FiscumConnectionError,
    FiscumError,
    FiscumRateLimitError,
    FiscumTimeoutError,
    FiscumValidationError,
)

DEFAULT_BASE_URL = "https://api.fiscum.com.br"
DEFAULT_TIMEOUT = 30
MAX_RETRIES = 3
INITIAL_BACKOFF = 0.5  # seconds
SDK_VERSION = "1.0.0"


class BaseClient:
    """Low-level HTTP client that handles auth, serialisation, retries, and errors."""

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: int = DEFAULT_TIMEOUT,
        max_retries: int = MAX_RETRIES,
    ) -> None:
        if not api_key:
            raise ValueError("api_key is required")

        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._max_retries = max_retries

        # Reusable SSL context
        self._ssl_ctx = ssl.create_default_context()

    # ------------------------------------------------------------------
    # Public request helpers
    # ------------------------------------------------------------------

    def get(
        self,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        *,
        auth: bool = True,
    ) -> Any:
        """Perform a GET request."""
        return self._request("GET", path, params=params, auth=auth)

    def post(
        self,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        *,
        auth: bool = True,
    ) -> Any:
        """Perform a POST request."""
        return self._request("POST", path, body=body, auth=auth)

    def delete(
        self,
        path: str,
        *,
        auth: bool = True,
    ) -> Any:
        """Perform a DELETE request."""
        return self._request("DELETE", path, auth=auth)

    # ------------------------------------------------------------------
    # Internal implementation
    # ------------------------------------------------------------------

    def _build_url(self, path: str, params: Optional[Dict[str, Any]] = None) -> str:
        url = f"{self._base_url}{path}"
        if params:
            # Filter out None values
            filtered = {k: v for k, v in params.items() if v is not None}
            if filtered:
                url = f"{url}?{urllib.parse.urlencode(filtered)}"
        return url

    def _build_headers(self, auth: bool) -> Dict[str, str]:
        headers: Dict[str, str] = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": f"fiscum-sdk-python/{SDK_VERSION}",
        }
        if auth:
            headers["X-API-Key"] = self._api_key
        return headers

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        body: Optional[Dict[str, Any]] = None,
        auth: bool = True,
    ) -> Any:
        url = self._build_url(path, params)
        headers = self._build_headers(auth)
        data = json.dumps(body).encode("utf-8") if body is not None else None

        last_error: Optional[Exception] = None
        for attempt in range(self._max_retries + 1):
            try:
                return self._do_request(method, url, headers, data)
            except (FiscumRateLimitError, FiscumError) as exc:
                # Retry on 429 and 5xx
                should_retry = False
                if isinstance(exc, FiscumRateLimitError):
                    should_retry = True
                elif exc.status_code is not None and exc.status_code >= 500:
                    should_retry = True

                if should_retry and attempt < self._max_retries:
                    last_error = exc
                    wait = self._backoff_delay(attempt, exc)
                    time.sleep(wait)
                    continue
                raise
            except FiscumTimeoutError:
                if attempt < self._max_retries:
                    last_error = FiscumTimeoutError()
                    time.sleep(self._backoff_delay(attempt))
                    continue
                raise
            except FiscumConnectionError:
                if attempt < self._max_retries:
                    last_error = FiscumConnectionError()
                    time.sleep(self._backoff_delay(attempt))
                    continue
                raise

        # Should not reach here, but just in case
        raise last_error or FiscumError("Max retries exceeded")  # pragma: no cover

    def _do_request(
        self,
        method: str,
        url: str,
        headers: Dict[str, str],
        data: Optional[bytes],
    ) -> Any:
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme not in ("http", "https"):
            raise ValueError(f"URL scheme not allowed: {parsed.scheme}")
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(
                req, timeout=self._timeout, context=self._ssl_ctx
            ) as resp:
                body = resp.read().decode("utf-8")
                if not body:
                    return None
                return json.loads(body)
        except urllib.error.HTTPError as exc:
            return self._handle_http_error(exc)
        except urllib.error.URLError as exc:
            if "timed out" in str(exc.reason):
                raise FiscumTimeoutError() from exc
            raise FiscumConnectionError(
                f"Could not connect to the Fiscum API: {exc.reason}"
            ) from exc
        except TimeoutError as exc:
            raise FiscumTimeoutError() from exc
        except OSError as exc:
            raise FiscumConnectionError(
                f"Could not connect to the Fiscum API: {exc}"
            ) from exc

    def _handle_http_error(self, exc: urllib.error.HTTPError) -> Any:
        status = exc.code
        body_raw = ""
        try:
            body_raw = exc.read().decode("utf-8")
        except Exception:
            pass

        body: Dict[str, Any] = {}
        try:
            body = json.loads(body_raw) if body_raw else {}
        except (json.JSONDecodeError, ValueError):
            pass

        message = body.get("erro") or body.get("message") or body.get("error") or body_raw or str(exc)
        code = body.get("codigo") or body.get("code")

        if status in (401, 403):
            raise FiscumAuthError(
                message=str(message),
                status_code=status,
                code=code,
                response_body=body or body_raw,
            )
        if status == 429:
            retry_after = None
            retry_header = exc.headers.get("Retry-After") if exc.headers else None
            if retry_header:
                try:
                    retry_after = int(retry_header)
                except (ValueError, TypeError):
                    pass
            raise FiscumRateLimitError(
                message=str(message),
                retry_after=retry_after,
                response_body=body or body_raw,
            )
        if status in (400, 422):
            raise FiscumValidationError(
                message=str(message),
                status_code=status,
                code=code,
                response_body=body or body_raw,
            )

        raise FiscumError(
            message=str(message),
            status_code=status,
            code=code,
            response_body=body or body_raw,
        )

    def _backoff_delay(
        self, attempt: int, exc: Optional[Exception] = None
    ) -> float:
        """Calculate exponential backoff with jitter."""
        if isinstance(exc, FiscumRateLimitError) and exc.retry_after:
            return float(exc.retry_after)
        base = INITIAL_BACKOFF * (2**attempt)
        jitter = random.uniform(0, base * 0.5)  # noqa: S311
        return base + jitter
