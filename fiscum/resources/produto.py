"""Produto resource — product classification (ABC curve)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class Produto:
    """Product classification endpoint."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def classificar(
        self,
        codigo: str,
        descricao: str,
        ncm: str,
        valor_unitario: float,
        volume_vendas_mensal: int,
    ) -> Any:
        """Classify a product on the ABC curve.

        Args:
            codigo: Internal product code.
            descricao: Product description.
            ncm: NCM code.
            valor_unitario: Unit price.
            volume_vendas_mensal: Monthly sales volume.

        Returns:
            Product classification result with curve position.
        """
        body: dict[str, Any] = {
            "codigo": codigo,
            "descricao": descricao,
            "ncm": ncm,
            "valor_unitario": valor_unitario,
            "volume_vendas_mensal": volume_vendas_mensal,
        }
        return self._client.post("/v1/produto/classificar", body)
