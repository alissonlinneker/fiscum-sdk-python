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
        fcp: Optional[float] = None,
    ) -> Any:
        """Calculate DIFAL (Diferencial de Aliquota).

        Args:
            ncm: NCM code.
            uf_origem: Origin UF.
            uf_destino: Destination UF.
            valor: Product value.
            crt: Tax regime code (1, 2, or 3).
            contribuinte: Whether the buyer is a contributor (0 or 1).
            fcp: Optional FCP percentage.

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
        if fcp is not None:
            body["fcp"] = fcp
        return self._client.post("/v1/calcular/difal", body)

    def icms_st(
        self,
        ncm: str,
        uf: str,
        valor: float,
        iva: float,
        cest: Optional[str] = None,
        reducao_bc: Optional[float] = None,
    ) -> Any:
        """Calculate ICMS-ST (Substituicao Tributaria).

        Args:
            ncm: NCM code.
            uf: UF code.
            valor: Product value.
            iva: IVA-ST margin percentage.
            cest: Optional CEST code.
            reducao_bc: Optional base reduction percentage.

        Returns:
            ICMS-ST calculation breakdown.
        """
        body: dict[str, Any] = {
            "ncm": ncm,
            "uf": uf,
            "valor": valor,
            "iva": iva,
        }
        if cest is not None:
            body["cest"] = cest
        if reducao_bc is not None:
            body["reducao_bc"] = reducao_bc
        return self._client.post("/v1/calcular/icms-st", body)

    def transparencia_fiscal(
        self,
        ncm: str,
        uf: str,
        valor: float,
        gtin: Optional[str] = None,
        descricao: Optional[str] = None,
    ) -> Any:
        """Calculate fiscal transparency (Lei 12.741 — De Olho no Imposto).

        Args:
            ncm: NCM code.
            uf: UF code.
            valor: Product value.
            gtin: Optional GTIN.
            descricao: Optional product description.

        Returns:
            Tax burden breakdown for consumer transparency.
        """
        body: dict[str, Any] = {
            "ncm": ncm,
            "uf": uf,
            "valor": valor,
        }
        if gtin is not None:
            body["gtin"] = gtin
        if descricao is not None:
            body["descricao"] = descricao
        return self._client.post("/v1/calcular/transparencia-fiscal", body)

    def municipio(
        self,
        ncm: str,
        uf: str,
        municipio_ibge: str,
        valor: float,
    ) -> Any:
        """Calculate municipality-level taxes.

        Args:
            ncm: NCM code.
            uf: UF code.
            municipio_ibge: IBGE municipality code.
            valor: Product value.

        Returns:
            Municipality-level tax calculation.
        """
        body: dict[str, Any] = {
            "ncm": ncm,
            "uf": uf,
            "municipio_ibge": municipio_ibge,
            "valor": valor,
        }
        return self._client.post("/v1/calcular/municipio", body)
