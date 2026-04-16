"""Auth resource — API key management."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class Auth:
    """API key management endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def gerar(self) -> Any:
        """Generate (rotate) a new API key.

        Returns:
            New API key details (api_key, prefix, aviso).
        """
        return self._client.post("/v1/auth/api-key/gerar")

    def revogar(self, key_id: str) -> Any:
        """Revoke an existing API key.

        Args:
            key_id: The ID of the API key to revoke.

        Returns:
            Confirmation of revocation (mensagem).
        """
        return self._client.delete(f"/v1/auth/api-key/{key_id}")
