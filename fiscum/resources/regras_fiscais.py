"""Regras Fiscais resource — main fiscal rules endpoint."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class RegrasFiscais:
    """POST /v1/regras-fiscais — classify products with full tax rules."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def consultar(
        self,
        cabecalho: Dict[str, Any],
        uf: List[str],
        produto: List[Dict[str, Any]],
    ) -> Any:
        """Classify products and retrieve applicable fiscal rules.

        Args:
            cabecalho: Request header with CNPJ, CRT, IE.
            uf: List of UF codes (e.g. ["SP", "MG"]).
            produto: List of product objects with NCM, description, etc.

        Returns:
            API response with fiscal rules for each product/UF pair.
        """
        body: Dict[str, Any] = {
            "cabecalho": cabecalho,
            "uf": uf,
            "produto": produto,
        }
        return self._client.post("/v1/regras-fiscais", body)
