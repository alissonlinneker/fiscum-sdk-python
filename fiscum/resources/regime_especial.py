"""Regime Especial resource — search special tax regimes."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class RegimeEspecial:
    """Special tax regime endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def buscar(
        self,
        uf: str,
        cnae: Optional[str] = None,
        ncm: Optional[str] = None,
        regime: Optional[str] = None,
    ) -> Any:
        """Search for special tax regimes.

        Args:
            uf: UF code (required).
            cnae: Optional CNAE code filter.
            ncm: Optional NCM code filter.
            regime: Optional regime type filter.

        Returns:
            List of matching special regimes.
        """
        body: dict[str, Any] = {"uf": uf}
        if cnae is not None:
            body["cnae"] = cnae
        if ncm is not None:
            body["ncm"] = ncm
        if regime is not None:
            body["regime"] = regime
        return self._client.post("/v1/regime-especial/buscar", body)
