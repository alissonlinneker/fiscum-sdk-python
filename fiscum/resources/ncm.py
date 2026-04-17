"""NCM resource — lookup, validation, suggestion, history, and tax reform."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    from fiscum.client import BaseClient


class Ncm:
    """NCM-related endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def consultar(self, ncm: str) -> Any:
        """Lookup an NCM code.

        Args:
            ncm: The NCM code (8 digits).

        Returns:
            NCM details including description, TIPI, CEST and ``atributos``.

            The ``atributos`` field contains official Siscomex CADA attributes
            grouped by modality and has the shape
            :class:`fiscum.types.NcmAtributos` —
            ``{"IMPORTACAO": [NcmAtributo, ...], "EXPORTACAO": [...]}``.
            When the ``ncm_atributos`` seed does not yet cover the code, both
            lists come back empty.
        """
        return self._client.get(f"/v1/ncm/{ncm}")

    def validar(self, ncm: str) -> Any:
        """Validate whether an NCM code exists and is active.

        Args:
            ncm: The NCM code to validate.

        Returns:
            Validation result with status.
        """
        return self._client.get(f"/v1/ncm/{ncm}/validar")

    def sugerir(self, descricao: str) -> Any:
        """Suggest NCM codes based on a product description.

        Args:
            descricao: Free-text product description.

        Returns:
            List of suggested NCM codes with confidence scores.
        """
        return self._client.post("/v1/ncm/sugerir", {"descricao": descricao})

    def historico(self, ncm: str, uf: Optional[str] = None) -> Any:
        """Retrieve the change history for an NCM code.

        Args:
            ncm: The NCM code.
            uf: Optional UF filter.

        Returns:
            Historical changes for the NCM.
        """
        params = {}
        if uf is not None:
            params["uf"] = uf
        return self._client.get(f"/v1/ncm/{ncm}/historico", params or None)

    def reforma(self, ncm: str, uf: Optional[str] = None) -> Any:
        """Get tax reform information for an NCM code.

        Args:
            ncm: The NCM code.
            uf: Optional UF filter.

        Returns:
            Tax reform details for the NCM.
        """
        params = {}
        if uf is not None:
            params["uf"] = uf
        return self._client.get(f"/v1/ncm/{ncm}/reforma", params or None)
