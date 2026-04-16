"""Calculos resource — DIFAL, ICMS-ST, fiscal transparency, and municipality."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class Calculos:
    """Tax calculation endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def difal(
        self,
        ncm: str,
        uf_origem: str,
        uf_destino: str,
        valor: float,
        crt: int,
        contribuinte: int,
        importado: Optional[bool] = None,
    ) -> Any:
        """Calculate DIFAL (Diferencial de Aliquota).

        Args:
            ncm: NCM code.
            uf_origem: Origin UF.
            uf_destino: Destination UF.
            valor: Product value.
            crt: Tax regime code (1, 2, or 3).
            contribuinte: Whether the buyer is a contributor (0 or 1).
            importado: Optional flag indicating if the product is imported.

        Returns:
            DIFAL calculation breakdown.
        """
        body: dict[str, Any] = {
            "ncm": ncm,
            "uf_origem": uf_origem,
            "uf_destino": uf_destino,
            "valor": valor,
            "crt": crt,
            "contribuinte": contribuinte,
        }
        if importado is not None:
            body["importado"] = importado
        return self._client.post("/v1/calcular/difal", body)

    def icms_st(
        self,
        ncm: str,
        uf: str,
        valor: float,
        iva: float,
    ) -> Any:
        """Calculate ICMS-ST (Substituicao Tributaria).

        Args:
            ncm: NCM code.
            uf: UF code.
            valor: Product value.
            iva: IVA-ST margin percentage.

        Returns:
            ICMS-ST calculation breakdown.
        """
        body: dict[str, Any] = {
            "ncm": ncm,
            "uf": uf,
            "valor": valor,
            "iva": iva,
        }
        return self._client.post("/v1/calcular/icms-st", body)

    def transparencia_fiscal(
        self,
        ncm: str,
        uf: str,
        valor: float,
    ) -> Any:
        """Calculate fiscal transparency (Lei 12.741 — De Olho no Imposto).

        Args:
            ncm: NCM code.
            uf: UF code.
            valor: Product value.

        Returns:
            Tax burden breakdown for consumer transparency.
        """
        body: dict[str, Any] = {
            "ncm": ncm,
            "uf": uf,
            "valor": valor,
        }
        return self._client.post("/v1/calcular/transparencia-fiscal", body)

    def municipio(
        self,
        ncm: str,
        uf: str,
        municipio_ibge: str,
        valor: float,
        tipo_servico: Optional[str] = None,
    ) -> Any:
        """Calculate municipality-level taxes.

        Args:
            ncm: NCM code.
            uf: UF code.
            municipio_ibge: IBGE municipality code.
            valor: Product value.
            tipo_servico: Optional service type for ISS calculation.

        Returns:
            Municipality-level tax calculation.
        """
        body: dict[str, Any] = {
            "ncm": ncm,
            "uf": uf,
            "municipio_ibge": municipio_ibge,
            "valor": valor,
        }
        if tipo_servico is not None:
            body["tipo_servico"] = tipo_servico
        return self._client.post("/v1/calcular/municipio", body)
