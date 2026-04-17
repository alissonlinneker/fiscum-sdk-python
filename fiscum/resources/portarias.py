"""Portarias resource — state fiscal ordinances (SEFAZ, decrees, resolutions)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Dict, List, Optional

if TYPE_CHECKING:
    from fiscum.client import BaseClient


# ---------------------------------------------------------------------------
# Dataclasses — mirror the OpenAPI Portaria / PortariaDetalhe schemas
# ---------------------------------------------------------------------------


@dataclass
class Portaria:
    """Summary metadata of a state fiscal ordinance."""

    numero: str
    tipo: str
    uf: str
    orgao_emissor: str
    data_publicacao: str
    dtvig_ini: Optional[str] = None
    dtvig_fin: Optional[str] = None
    assunto: Optional[str] = None
    resumo: Optional[str] = None
    url: Optional[str] = None
    extra: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Portaria":
        known = {
            "numero",
            "tipo",
            "uf",
            "orgao_emissor",
            "data_publicacao",
            "dtvig_ini",
            "dtvig_fin",
            "assunto",
            "resumo",
            "url",
        }
        extra = {k: v for k, v in data.items() if k not in known}
        return cls(
            numero=data["numero"],
            tipo=data["tipo"],
            uf=data["uf"],
            orgao_emissor=data["orgao_emissor"],
            data_publicacao=data["data_publicacao"],
            dtvig_ini=data.get("dtvig_ini"),
            dtvig_fin=data.get("dtvig_fin"),
            assunto=data.get("assunto"),
            resumo=data.get("resumo"),
            url=data.get("url"),
            extra=extra,
        )


@dataclass
class PortariaNcmAfetado:
    """NCM affected by a portaria."""

    ncm: str
    cest: Optional[str] = None
    mva: Optional[float] = None
    aliq: Optional[float] = None
    observacao: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PortariaNcmAfetado":
        return cls(
            ncm=data["ncm"],
            cest=data.get("cest"),
            mva=data.get("mva"),
            aliq=data.get("aliq"),
            observacao=data.get("observacao"),
        )


@dataclass
class PortariaDetalhe(Portaria):
    """Full detail of a portaria, including integral text and affected NCMs."""

    texto_integral: str = ""
    ncms: List[PortariaNcmAfetado] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PortariaDetalhe":  # type: ignore[override]
        base = Portaria.from_dict(data)
        return cls(
            numero=base.numero,
            tipo=base.tipo,
            uf=base.uf,
            orgao_emissor=base.orgao_emissor,
            data_publicacao=base.data_publicacao,
            dtvig_ini=base.dtvig_ini,
            dtvig_fin=base.dtvig_fin,
            assunto=base.assunto,
            resumo=base.resumo,
            url=base.url,
            extra=base.extra,
            texto_integral=data.get("texto_integral", ""),
            ncms=[PortariaNcmAfetado.from_dict(n) for n in data.get("ncms", [])],
        )


@dataclass
class ListPortariasResponse:
    """Paginated response from GET /v1/portarias."""

    total: int
    itens: List[Portaria]
    limite: Optional[int] = None
    offset: Optional[int] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListPortariasResponse":
        return cls(
            total=int(data.get("total", 0)),
            itens=[Portaria.from_dict(p) for p in data.get("itens", [])],
            limite=data.get("limite"),
            offset=data.get("offset"),
        )


# ---------------------------------------------------------------------------
# Resource
# ---------------------------------------------------------------------------


class Portarias:
    """Portarias estaduais — list and detail endpoints."""

    def __init__(self, client: "BaseClient") -> None:
        self._client = client

    def list(
        self,
        uf: Optional[str] = None,
        ncm: Optional[str] = None,
        tipo: Optional[str] = None,
        desde: Optional[str] = None,
        limite: int = 50,
        offset: int = 0,
    ) -> ListPortariasResponse:
        """List portarias with optional filters.

        Args:
            uf: Two-letter UF of the issuing authority (e.g. ``"SP"``).
            ncm: NCM (8 digits) or prefix (min 2 digits) to filter by impacted NCM.
            tipo: Act type — ``"portaria"``, ``"resolucao"``, ``"decreto"``,
                ``"instrucao_normativa"``, ``"ato_declaratorio"`` or ``"comunicado"``.
            desde: ISO date (YYYY-MM-DD); return only portarias published
                from this date onwards.
            limite: Max items per page (default 50, max 200).
            offset: Pagination offset (default 0).

        Returns:
            A :class:`ListPortariasResponse` with ``total`` and ``itens``.
        """
        params: Dict[str, Any] = {}
        if uf is not None:
            params["uf"] = uf
        if ncm is not None:
            params["ncm"] = ncm
        if tipo is not None:
            params["tipo"] = tipo
        if desde is not None:
            params["desde"] = desde
        if limite is not None:
            params["limite"] = limite
        if offset is not None:
            params["offset"] = offset
        raw = self._client.get("/v1/portarias", params or None)
        return ListPortariasResponse.from_dict(raw or {})

    def get(self, uf: str, tipo: str, numero: str) -> PortariaDetalhe:
        """Get the full detail of a single portaria.

        Args:
            uf: Two-letter UF of the issuing authority.
            tipo: Act type (see :meth:`list`).
            numero: Portaria number (e.g. ``"3045/2025"``); the client
                handles URL-encoding for you.

        Returns:
            :class:`PortariaDetalhe` including ``texto_integral`` and ``ncms``.
        """
        import urllib.parse

        uf_enc = urllib.parse.quote(uf, safe="")
        tipo_enc = urllib.parse.quote(tipo, safe="")
        numero_enc = urllib.parse.quote(numero, safe="")
        raw = self._client.get(f"/v1/portarias/{uf_enc}/{tipo_enc}/{numero_enc}")
        return PortariaDetalhe.from_dict(raw or {})
