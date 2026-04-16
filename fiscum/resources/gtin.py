"""GTIN resource — validation, enrichment, and bulk operations."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, List

if TYPE_CHECKING:
    from fiscum.client import BaseClient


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

        Args:
            gtins: List of GTIN codes to enrich.

        Returns:
            Enriched data for all requested GTINs.
        """
        return self._client.post("/v1/gtin/bulk", {"gtins": gtins})
