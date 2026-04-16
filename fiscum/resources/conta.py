"""Conta resource — account usage metrics."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class Conta:
    """Account management endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def uso(self) -> Any:
        """Get account usage metrics.

        Returns:
            Usage data including request counts, quotas, and billing period.
        """
        return self._client.get("/v1/minha-conta/uso")
