"""Webhooks resource — subscribe, list, and delete."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List, Optional

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class Webhooks:
    """Webhook management endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def subscribe(
        self,
        url: str,
        eventos: List[str],
        ufs: Optional[List[str]] = None,
    ) -> Any:
        """Subscribe to webhook notifications.

        Args:
            url: The callback URL for webhook delivery.
            eventos: List of event types to subscribe to.
            ufs: Optional list of UF codes to filter events. When omitted,
                notifications are delivered for every UF (matches the API default).

        Returns:
            Created webhook subscription details.
        """
        payload: Dict[str, Any] = {"url": url, "eventos": eventos}
        if ufs is not None:
            payload["ufs"] = ufs
        return self._client.post("/v1/webhooks/subscribe", payload)

    def listar(self) -> Any:
        """List all active webhook subscriptions.

        Returns:
            List of webhook subscriptions.
        """
        return self._client.get("/v1/webhooks")

    def deletar(self, webhook_id: str) -> Any:
        """Delete a webhook subscription.

        Args:
            webhook_id: The ID of the webhook to delete.

        Returns:
            Confirmation of deletion.
        """
        return self._client.delete(f"/v1/webhooks/{webhook_id}")
