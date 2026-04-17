"""GTIN resource — validation, enrichment, and bulk operations."""

from __future__ import annotations

import warnings
from typing import TYPE_CHECKING, Any, List

if TYPE_CHECKING:
    from fiscum.client import BaseClient


_BULK_DEPRECATED_MESSAGE = (
    "POST /v1/gtin/bulk is temporarily disabled and returns HTTP 503 "
    "BULK_DISABLED. Use Gtin.enriquecer(gtin) for each code instead."
)


class Gtin:
    """GTIN-related endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def validar(self, gtin: str) -> Any:
        """Validate a GTIN (barcode) number.

        Args:
            gtin: The GTIN to validate (EAN-13, EAN-8, UPC-A, etc.).

        Returns:
            Validation result with status and check-digit info.
        """
        return self._client.get(f"/v1/gtin/{gtin}/validar")

    def enriquecer(self, gtin: str) -> Any:
        """Enrich a GTIN with fiscal data (NCM, CEST, description).

        Args:
            gtin: The GTIN to enrich.

        Returns:
            Enriched product data with NCM, CEST, and description.
        """
        return self._client.get(f"/v1/gtin/{gtin}/enriquecer")

    def bulk(self, gtins: List[str]) -> Any:
        """Bulk GTIN enrichment.

        .. deprecated::
            ``POST /v1/gtin/bulk`` is temporarily disabled on production and
            responds with HTTP 503 ``BULK_DISABLED``. Use
            :meth:`Gtin.enriquecer` for each GTIN individually instead. This
            method emits a :class:`DeprecationWarning` and still issues the
            request (which will return 503) so existing integrations surface
            the change explicitly.

        Args:
            gtins: List of GTIN codes to enrich.

        Returns:
            Enriched data for all requested GTINs.
        """
        warnings.warn(
            _BULK_DEPRECATED_MESSAGE,
            DeprecationWarning,
            stacklevel=2,
        )
        return self._client.post("/v1/gtin/bulk", {"gtins": gtins})
