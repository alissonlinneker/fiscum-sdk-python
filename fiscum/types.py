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


class NcmAtributo(TypedDict, total=False):
    """Atributo oficial do Siscomex (CADA) vinculado a um NCM.

    Exposto em ``GET /v1/ncm/{ncm}`` via ``atributos.IMPORTACAO`` /
    ``atributos.EXPORTACAO``. Campos opcionais podem vir ``None`` quando a
    fonte Siscomex não preenche o dado.
    """

    codigo: str
    nome: str
    obrigatorio: bool
    formaPreenchimento: Optional[str]  # noqa: N815 — matches API field name
    dominio: Any
    fundamentoLegal: Optional[str]  # noqa: N815 — matches API field name


class NcmAtributos(TypedDict):
    """Atributos Siscomex CADA agrupados por modalidade.

    Quando o seed da tabela ``ncm_atributos`` ainda não cobre o NCM, ambas
    as listas chegam vazias.
    """

    IMPORTACAO: List[NcmAtributo]
    EXPORTACAO: List[NcmAtributo]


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
    importado: bool


class IcmsStRequest(TypedDict, total=False):
    """POST /v1/calcular/icms-st body."""

    ncm: str
    uf: str
    valor: float
    iva: float


class TransparenciaFiscalRequest(TypedDict, total=False):
    """POST /v1/calcular/transparencia-fiscal body."""

    ncm: str
    uf: str
    valor: float


class MunicipioRequest(TypedDict, total=False):
    """POST /v1/calcular/municipio body."""

    ncm: str
    uf: str
    municipio_ibge: str
    valor: float
    tipo_servico: str


# ---------------------------------------------------------------------------
# Changelog
# ---------------------------------------------------------------------------


class AlteradosRequest(TypedDict):
    """POST /v1/alterados body."""

    nomeServico: str  # noqa: N815 — matches API field name
    dados: str  # Format: "CNPJ|UF|LIMITE"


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
    tipo: str


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------


class ApiKeyGerarRequest(TypedDict, total=False):
    """POST /v1/auth/api-key/gerar body — no body params required."""

    pass


# ---------------------------------------------------------------------------
# Generic response type alias
# ---------------------------------------------------------------------------

ApiResponse = Dict[str, Any]
