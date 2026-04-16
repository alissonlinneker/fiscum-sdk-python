"""Custom exception classes for the Fiscum SDK."""

from __future__ import annotations

from typing import Any, Optional


class FiscumError(Exception):
    """Base exception for all Fiscum API errors.

    Attributes:
        status_code: HTTP status code returned by the API.
        code: Machine-readable error code from the API response.
        message: Human-readable error description.
        response_body: Raw response body for debugging.
    """

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        code: Optional[str] = None,
        response_body: Optional[Any] = None,
    ) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        self.response_body = response_body
        super().__init__(self.message)

    def __repr__(self) -> str:
        return (
            f"FiscumError(status_code={self.status_code}, "
            f"code={self.code!r}, message={self.message!r})"
        )


class FiscumAuthError(FiscumError):
    """Raised when authentication fails (401/403)."""

    def __init__(
        self,
        message: str = "Authentication failed. Check your API key.",
        status_code: Optional[int] = 401,
        code: Optional[str] = "auth_error",
        response_body: Optional[Any] = None,
    ) -> None:
        super().__init__(
            message=message,
            status_code=status_code,
            code=code,
            response_body=response_body,
        )


class FiscumRateLimitError(FiscumError):
    """Raised when rate limit is exceeded (429).

    Attributes:
        retry_after: Seconds to wait before retrying (from Retry-After header).
    """

    def __init__(
        self,
        message: str = "Rate limit exceeded. Retry after the specified interval.",
        retry_after: Optional[int] = None,
        response_body: Optional[Any] = None,
    ) -> None:
        self.retry_after = retry_after
        super().__init__(
            message=message,
            status_code=429,
            code="rate_limit_exceeded",
            response_body=response_body,
        )


class FiscumValidationError(FiscumError):
    """Raised when request validation fails (400/422)."""

    def __init__(
        self,
        message: str = "Request validation failed.",
        status_code: int = 400,
        code: Optional[str] = "validation_error",
        response_body: Optional[Any] = None,
    ) -> None:
        super().__init__(
            message=message,
            status_code=status_code,
            code=code,
            response_body=response_body,
        )


class FiscumTimeoutError(FiscumError):
    """Raised when a request times out."""

    def __init__(
        self,
        message: str = "Request timed out.",
    ) -> None:
        super().__init__(message=message, code="timeout")


class FiscumConnectionError(FiscumError):
    """Raised when a connection to the API cannot be established."""

    def __init__(
        self,
        message: str = "Could not connect to the Fiscum API.",
    ) -> None:
        super().__init__(message=message, code="connection_error")
