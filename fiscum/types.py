"""TypedDict definitions for Fiscum API request and response payloads."""

from __future__ import annotations

import sys
from typing import Any, Dict, List, Optional

if sys.version_info >= (3, 11):
    from typing import NotRequired, TypedDict
else:
    from typing import TypedDict

    try:
        from typing_extensions import NotRequired
    except ImportError:
        # Fallback: NotRequired is not strictly required at runtime
        from typing import Optional as NotRequired  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Regras Fiscais
# ---------------------------------------------------------------------------


class RegrasCabecalho(TypedDict, total=False):
    """Header for the fiscal rules request."""

    cnpj: str
    crt: int
    ie: str


class RegrasProduto(TypedDict, total=False):
    """Product payload for the fiscal rules request."""

    ncm: str
    codigo: str
    descricao: str
    cfop: str
    cest: str
    gtin: str
    origem: int
    valor: float


class RegrasFiscaisRequest(TypedDict):
    """POST /v1/regras-fiscais body."""

    cabecalho: RegrasCabecalho
    uf: List[str]
    produto: List[RegrasProduto]


# ---------------------------------------------------------------------------
# NCM
# ---------------------------------------------------------------------------


class NcmSugerirRequest(TypedDict):
    """POST /v1/ncm/sugerir body."""

    descricao: str


# ---------------------------------------------------------------------------
# GTIN
# ---------------------------------------------------------------------------


class GtinBulkRequest(TypedDict):
    """POST /v1/gtin/bulk body."""

    gtins: List[str]


# ---------------------------------------------------------------------------
# Calculos
# ---------------------------------------------------------------------------


class DifalRequest(TypedDict, total=False):
    """POST /v1/calcular/difal body."""

    ncm: str
    uf_origem: str
    uf_destino: str
    valor: float
    crt: int
    contribuinte: int
    fcp: float


class IcmsStRequest(TypedDict, total=False):
    """POST /v1/calcular/icms-st body."""

    ncm: str
    uf: str
    valor: float
    iva: float
    cest: str
    reducao_bc: float


class TransparenciaFiscalRequest(TypedDict, total=False):
    """POST /v1/calcular/transparencia-fiscal body."""

    ncm: str
    uf: str
    valor: float
    gtin: str
    descricao: str


class MunicipioRequest(TypedDict, total=False):
    """POST /v1/calcular/municipio body."""

    ncm: str
    uf: str
    municipio_ibge: str
    valor: float


# ---------------------------------------------------------------------------
# Changelog
# ---------------------------------------------------------------------------


class AlteradosRequest(TypedDict, total=False):
    """POST /v1/alterados body."""

    desde: str
    uf: str
    ncms: List[str]


# ---------------------------------------------------------------------------
# Webhooks
# ---------------------------------------------------------------------------


class WebhookSubscribeRequest(TypedDict):
    """POST /v1/webhooks/subscribe body."""

    url: str
    eventos: List[str]
    ufs: List[str]


# ---------------------------------------------------------------------------
# Produto
# ---------------------------------------------------------------------------


class ProdutoClassificarRequest(TypedDict, total=False):
    """POST /v1/produto/classificar body."""

    codigo: str
    descricao: str
    ncm: str
    valor_unitario: float
    volume_vendas_mensal: int


# ---------------------------------------------------------------------------
# Regime Especial
# ---------------------------------------------------------------------------


class RegimeEspecialBuscarRequest(TypedDict, total=False):
    """POST /v1/regime-especial/buscar body."""

    uf: str
    cnae: str
    ncm: str
    regime: str


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------


class ApiKeyGerarRequest(TypedDict, total=False):
    """POST /v1/auth/api-key/gerar body."""

    nome: str
    permissoes: List[str]


# ---------------------------------------------------------------------------
# Generic response type alias
# ---------------------------------------------------------------------------

ApiResponse = Dict[str, Any]
