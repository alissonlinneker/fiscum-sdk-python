"""Fiscum SDK — Python client for the Fiscum Classifica API.

Usage:
    >>> from fiscum import Fiscum
    >>> client = Fiscum(api_key="fsc_live_...")
    >>> ncm = client.ncm.consultar("21011110")
"""

from fiscum.exceptions import (
    FiscumAuthError,
    FiscumConnectionError,
    FiscumError,
    FiscumRateLimitError,
    FiscumTimeoutError,
    FiscumValidationError,
)
from fiscum.fiscum import Fiscum
from fiscum.resources.portarias import (
    ListPortariasResponse,
    Portaria,
    PortariaDetalhe,
    PortariaNcmAfetado,
)

__all__ = [
    "Fiscum",
    "FiscumAuthError",
    "FiscumConnectionError",
    "FiscumError",
    "FiscumRateLimitError",
    "FiscumTimeoutError",
    "FiscumValidationError",
    "Portaria",
    "PortariaDetalhe",
    "PortariaNcmAfetado",
    "ListPortariasResponse",
]

__version__ = "1.0.0"
