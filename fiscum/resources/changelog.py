"""Changelog resource — list fiscal rule changes and altered products."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List, Optional

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class Changelog:
    """Changelog and altered-products endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def listar(
        self,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        uf: Optional[str] = None,
        desde: Optional[str] = None,
        tipo: Optional[str] = None,
        fonte: Optional[str] = None,
    ) -> Any:
        """List fiscal rule changes.

        Args:
            page: Page number.
            limit: Items per page.
            uf: Filter by UF.
            desde: Filter changes since date (ISO format).
            tipo: Filter by change type.
            fonte: Filter by source.

        Returns:
            Paginated list of changes.
        """
        params: Dict[str, Any] = {}
        if page is not None:
            params["page"] = page
        if limit is not None:
            params["limit"] = limit
        if uf is not None:
            params["uf"] = uf
        if desde is not None:
            params["desde"] = desde
        if tipo is not None:
            params["tipo"] = tipo
        if fonte is not None:
            params["fonte"] = fonte
        return self._client.get("/v1/changelog", params or None)

    def alterados(
        self,
        cnpj: str,
        uf: str,
        limite: Optional[int] = None,
    ) -> Any:
        """Get products affected by recent changes.

        Args:
            cnpj: CNPJ of the partner (14 digits).
            uf: UF code (2 letters).
            limite: Optional max number of results.

        Returns:
            List of altered products with header and product list.
        """
        dados = f"{cnpj}|{uf}"
        if limite is not None:
            dados = f"{dados}|{limite}"
        body: Dict[str, Any] = {
            "nomeServico": "ALTERADOS",
            "dados": dados,
        }
        return self._client.post("/v1/alterados", body)
