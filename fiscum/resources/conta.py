"""Conta resource — account usage metrics."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class Conta:
    """Account management endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def uso(self, periodo: Optional[str] = None) -> Any:
        """Get account usage metrics.

        Args:
            periodo: Optional period filter in YYYY-MM format.

        Returns:
            Usage data including request counts, quotas, and billing period.
        """
        params = {}
        if periodo is not None:
            params["periodo"] = periodo
        return self._client.get("/v1/minha-conta/uso", params or None)
