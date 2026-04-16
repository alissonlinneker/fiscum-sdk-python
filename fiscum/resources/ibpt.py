"""IBPT resource — tax burden lookup."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class Ibpt:
    """IBPT (Instituto Brasileiro de Planejamento e Tributacao) endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def consultar(self, ncm: str, uf: Optional[str] = None) -> Any:
        """Look up IBPT tax burden for an NCM code.

        Args:
            ncm: NCM code.
            uf: Optional UF code for state-level data.

        Returns:
            IBPT tax burden percentages (federal, state, municipal, import).
        """
        params = {}
        if uf is not None:
            params["uf"] = uf
        return self._client.get(f"/v1/ibpt/{ncm}", params or None)
