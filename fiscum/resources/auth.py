"""Auth resource — API key management."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List, Optional

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class Auth:
    """API key management endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def gerar(
        self,
        nome: Optional[str] = None,
        permissoes: Optional[List[str]] = None,
    ) -> Any:
        """Generate (rotate) a new API key.

        Args:
            nome: Optional name for the new key.
            permissoes: Optional list of permission scopes.

        Returns:
            New API key details.
        """
        body: Dict[str, Any] = {}
        if nome is not None:
            body["nome"] = nome
        if permissoes is not None:
            body["permissoes"] = permissoes
        return self._client.post("/v1/auth/api-key/gerar", body)

    def revogar(self, key_id: str) -> Any:
        """Revoke an existing API key.

        Args:
            key_id: The ID of the API key to revoke.

        Returns:
            Confirmation of revocation.
        """
        return self._client.delete(f"/v1/auth/api-key/{key_id}")
