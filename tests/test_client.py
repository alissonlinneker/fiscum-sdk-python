"""Tests for the Fiscum SDK with mocked HTTP responses."""

from __future__ import annotations

import http.server
import json
import threading
from typing import Any, Dict, Optional
from unittest.mock import MagicMock, patch

import pytest

from fiscum import (
    Fiscum,
    FiscumAuthError,
    FiscumError,
    FiscumRateLimitError,
    FiscumValidationError,
)
from fiscum.client import BaseClient


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _mock_response(data: Any, status: int = 200) -> MagicMock:
    """Create a mock urllib response."""
    body = json.dumps(data).encode("utf-8") if data is not None else b""
    mock = MagicMock()
    mock.read.return_value = body
    mock.status = status
    mock.__enter__ = MagicMock(return_value=mock)
    mock.__exit__ = MagicMock(return_value=False)
    return mock


# ---------------------------------------------------------------------------
# Client initialisation
# ---------------------------------------------------------------------------


class TestClientInit:
    def test_requires_api_key(self) -> None:
        with pytest.raises(ValueError, match="api_key is required"):
            Fiscum(api_key="")

    def test_default_base_url(self) -> None:
        client = Fiscum(api_key="fsc_test_abc123")
        assert client._client._base_url == "https://api.fiscum.com.br"

    def test_custom_base_url(self) -> None:
        client = Fiscum(api_key="fsc_test_abc123", base_url="https://sandbox.api.fiscum.com.br")
        assert client._client._base_url == "https://sandbox.api.fiscum.com.br"

    def test_trailing_slash_stripped(self) -> None:
        client = Fiscum(api_key="fsc_test_abc123", base_url="https://api.fiscum.com.br/")
        assert client._client._base_url == "https://api.fiscum.com.br"

    def test_custom_timeout(self) -> None:
        client = Fiscum(api_key="fsc_test_abc123", timeout=60)
        assert client._client._timeout == 60

    def test_namespaces_exist(self) -> None:
        client = Fiscum(api_key="fsc_test_abc123")
        assert hasattr(client, "ncm")
        assert hasattr(client, "gtin")
        assert hasattr(client, "regras_fiscais")
        assert hasattr(client, "calculos")
        assert hasattr(client, "changelog")
        assert hasattr(client, "webhooks")
        assert hasattr(client, "produto")
        assert hasattr(client, "regime_especial")
        assert hasattr(client, "ibpt")
        assert hasattr(client, "conta")
        assert hasattr(client, "auth")


# ---------------------------------------------------------------------------
# URL building
# ---------------------------------------------------------------------------


class TestUrlBuilding:
    def setup_method(self) -> None:
        self.base = BaseClient(api_key="fsc_test_abc123")

    def test_simple_path(self) -> None:
        url = self.base._build_url("/v1/health")
        assert url == "https://api.fiscum.com.br/v1/health"

    def test_path_with_params(self) -> None:
        url = self.base._build_url("/v1/changelog", {"page": 1, "limit": 20})
        assert "page=1" in url
        assert "limit=20" in url

    def test_none_params_filtered(self) -> None:
        url = self.base._build_url("/v1/changelog", {"page": 1, "uf": None})
        assert "page=1" in url
        assert "uf" not in url


# ---------------------------------------------------------------------------
# Headers
# ---------------------------------------------------------------------------


class TestHeaders:
    def setup_method(self) -> None:
        self.base = BaseClient(api_key="fsc_test_secret")

    def test_auth_header_present(self) -> None:
        headers = self.base._build_headers(auth=True)
        assert headers["X-API-Key"] == "fsc_test_secret"
        assert headers["Content-Type"] == "application/json"
        assert "fiscum-sdk-python" in headers["User-Agent"]

    def test_no_auth_header(self) -> None:
        headers = self.base._build_headers(auth=False)
        assert "X-API-Key" not in headers


# ---------------------------------------------------------------------------
# Mocked API calls
# ---------------------------------------------------------------------------


class TestApiCalls:
    def setup_method(self) -> None:
        self.client = Fiscum(api_key="fsc_test_abc123")

    @patch("fiscum.client.urllib.request.urlopen")
    def test_health_check(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({"status": "ok"})
        result = self.client.health()
        assert result == {"status": "ok"}

    @patch("fiscum.client.urllib.request.urlopen")
    def test_ncm_consultar(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "ncm": "21011110",
            "descricao": "Cafe soluvel",
        })
        result = self.client.ncm.consultar("21011110")
        assert result["ncm"] == "21011110"

    @patch("fiscum.client.urllib.request.urlopen")
    def test_ncm_validar(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({"valido": True})
        result = self.client.ncm.validar("21011110")
        assert result["valido"] is True

    @patch("fiscum.client.urllib.request.urlopen")
    def test_ncm_sugerir(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "sugestoes": [{"ncm": "10063021", "descricao": "Arroz", "confianca": 0.95}]
        })
        result = self.client.ncm.sugerir("arroz branco")
        assert len(result["sugestoes"]) == 1

    @patch("fiscum.client.urllib.request.urlopen")
    def test_gtin_validar(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({"valido": True, "formato": "EAN-13"})
        result = self.client.gtin.validar("7891000315507")
        assert result["valido"] is True

    @patch("fiscum.client.urllib.request.urlopen")
    def test_gtin_enriquecer(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "gtin": "7891000315507",
            "ncm": "21011110",
            "descricao": "Nescafe",
        })
        result = self.client.gtin.enriquecer("7891000315507")
        assert result["ncm"] == "21011110"

    @patch("fiscum.client.urllib.request.urlopen")
    def test_gtin_bulk(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "resultados": [{"gtin": "7891000315507", "ncm": "21011110"}]
        })
        result = self.client.gtin.bulk(["7891000315507"])
        assert len(result["resultados"]) == 1

    @patch("fiscum.client.urllib.request.urlopen")
    def test_regras_fiscais(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "regras": [{"ncm": "21011110", "uf": "SP", "icms": 18.0}]
        })
        result = self.client.regras_fiscais.consultar(
            cabecalho={"cnpj": "00000000000191", "crt": 3},
            uf=["SP"],
            produto=[{"ncm": "21011110"}],
        )
        assert result["regras"][0]["uf"] == "SP"

    @patch("fiscum.client.urllib.request.urlopen")
    def test_calculos_difal(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "difal": 50.0, "fcp": 10.0, "total": 60.0,
        })
        result = self.client.calculos.difal(
            ncm="21011110",
            uf_origem="SP",
            uf_destino="MG",
            valor=1000,
            crt=3,
            contribuinte=0,
        )
        assert result["difal"] == 50.0

    @patch("fiscum.client.urllib.request.urlopen")
    def test_calculos_icms_st(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({"icms_st": 75.0})
        result = self.client.calculos.icms_st(
            ncm="22021000", uf="SP", valor=500, iva=40,
        )
        assert result["icms_st"] == 75.0

    @patch("fiscum.client.urllib.request.urlopen")
    def test_calculos_transparencia(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "federal": 15.5, "estadual": 18.0, "municipal": 5.0,
        })
        result = self.client.calculos.transparencia_fiscal(
            ncm="10063021", uf="SP", valor=25.9,
        )
        assert "federal" in result

    @patch("fiscum.client.urllib.request.urlopen")
    def test_calculos_municipio(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({"imposto_municipal": 12.5})
        result = self.client.calculos.municipio(
            ncm="10063021", uf="SP", municipio_ibge="3550308", valor=1000,
        )
        assert result["imposto_municipal"] == 12.5

    @patch("fiscum.client.urllib.request.urlopen")
    def test_changelog_listar(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "data": [], "total": 0, "page": 1,
        })
        result = self.client.changelog.listar(page=1, limit=20, uf="SP")
        assert result["page"] == 1

    @patch("fiscum.client.urllib.request.urlopen")
    def test_webhooks_subscribe(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({"id": "wh_123", "status": "active"})
        result = self.client.webhooks.subscribe(
            url="https://example.com/hook",
            eventos=["regra.icms.alterada"],
            ufs=["SP"],
        )
        assert result["id"] == "wh_123"

    @patch("fiscum.client.urllib.request.urlopen")
    def test_webhooks_listar(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({"webhooks": []})
        result = self.client.webhooks.listar()
        assert result["webhooks"] == []

    @patch("fiscum.client.urllib.request.urlopen")
    def test_webhooks_deletar(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({"deleted": True})
        result = self.client.webhooks.deletar("wh_123")
        assert result["deleted"] is True

    @patch("fiscum.client.urllib.request.urlopen")
    def test_produto_classificar(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "curva": "A", "prioridade": "alta",
        })
        result = self.client.produto.classificar(
            codigo="PROD-001",
            descricao="Arroz tipo 1",
            ncm="10063021",
            valor_unitario=25.9,
            volume_vendas_mensal=3000,
        )
        assert result["curva"] == "A"

    @patch("fiscum.client.urllib.request.urlopen")
    def test_regime_especial_buscar(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({"regimes": []})
        result = self.client.regime_especial.buscar(uf="SP", cnae="4711302")
        assert result["regimes"] == []

    @patch("fiscum.client.urllib.request.urlopen")
    def test_ibpt_consultar(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "nacional": 15.5, "estadual": 18.0, "importado": 22.0,
        })
        result = self.client.ibpt.consultar("21011110", uf="SP")
        assert result["nacional"] == 15.5

    @patch("fiscum.client.urllib.request.urlopen")
    def test_conta_uso(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "requisicoes": 1500, "limite": 10000,
        })
        result = self.client.conta.uso()
        assert result["requisicoes"] == 1500

    @patch("fiscum.client.urllib.request.urlopen")
    def test_auth_gerar(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "id": "key_123", "key": "fsc_live_new_key",
        })
        result = self.client.auth.gerar(nome="Production Key")
        assert result["key"].startswith("fsc_live_")

    @patch("fiscum.client.urllib.request.urlopen")
    def test_auth_revogar(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({"revoked": True})
        result = self.client.auth.revogar("key_123")
        assert result["revoked"] is True

    @patch("fiscum.client.urllib.request.urlopen")
    def test_status_cliente(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({
            "cnpj": "00000000000191", "ativo": True,
        })
        result = self.client.status_cliente("00000000000191")
        assert result["ativo"] is True

    @patch("fiscum.client.urllib.request.urlopen")
    def test_metrics(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.return_value = _mock_response({"uptime": 99.9})
        result = self.client.metrics()
        assert result["uptime"] == 99.9


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------


class TestErrorHandling:
    def setup_method(self) -> None:
        self.client = Fiscum(api_key="fsc_test_abc123", max_retries=0)

    def _make_http_error(
        self, status: int, body: Dict[str, Any], headers: Optional[Dict[str, str]] = None,
    ) -> Any:
        """Create a urllib HTTPError mock."""
        import urllib.error

        body_bytes = json.dumps(body).encode("utf-8")
        from io import BytesIO
        from http.client import HTTPResponse

        error = urllib.error.HTTPError(
            url="https://api.fiscum.com.br/v1/test",
            code=status,
            msg="Error",
            hdrs=MagicMock(),  # type: ignore
            fp=BytesIO(body_bytes),
        )
        if headers:
            error.headers = MagicMock()
            error.headers.get = lambda key, default=None: headers.get(key, default)
        return error

    @patch("fiscum.client.urllib.request.urlopen")
    def test_401_raises_auth_error(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.side_effect = self._make_http_error(
            401, {"message": "Invalid API key", "code": "invalid_key"}
        )
        with pytest.raises(FiscumAuthError) as exc_info:
            self.client.health()
        assert exc_info.value.status_code == 401

    @patch("fiscum.client.urllib.request.urlopen")
    def test_403_raises_auth_error(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.side_effect = self._make_http_error(
            403, {"message": "Forbidden"}
        )
        with pytest.raises(FiscumAuthError) as exc_info:
            self.client.ncm.consultar("00000000")
        assert exc_info.value.status_code == 403

    @patch("fiscum.client.urllib.request.urlopen")
    def test_429_raises_rate_limit_error(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.side_effect = self._make_http_error(
            429, {"message": "Rate limit exceeded"}, {"Retry-After": "30"},
        )
        with pytest.raises(FiscumRateLimitError) as exc_info:
            self.client.ncm.consultar("21011110")
        assert exc_info.value.retry_after == 30

    @patch("fiscum.client.urllib.request.urlopen")
    def test_400_raises_validation_error(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.side_effect = self._make_http_error(
            400, {"message": "NCM is required", "code": "validation_error"}
        )
        with pytest.raises(FiscumValidationError) as exc_info:
            self.client.regras_fiscais.consultar({}, [], [])
        assert exc_info.value.status_code == 400

    @patch("fiscum.client.urllib.request.urlopen")
    def test_500_raises_fiscum_error(self, mock_urlopen: MagicMock) -> None:
        mock_urlopen.side_effect = self._make_http_error(
            500, {"message": "Internal server error"}
        )
        with pytest.raises(FiscumError) as exc_info:
            self.client.health()
        assert exc_info.value.status_code == 500


# ---------------------------------------------------------------------------
# Retry logic
# ---------------------------------------------------------------------------


class TestRetryLogic:
    @patch("fiscum.client.time.sleep", return_value=None)
    @patch("fiscum.client.urllib.request.urlopen")
    def test_retries_on_500(self, mock_urlopen: MagicMock, mock_sleep: MagicMock) -> None:
        client = Fiscum(api_key="fsc_test_abc123", max_retries=2)

        # Fail twice with 500, then succeed
        import urllib.error
        from io import BytesIO

        error_body = json.dumps({"message": "Internal error"}).encode()
        errors = [
            urllib.error.HTTPError(
                url="https://api.fiscum.com.br/v1/health",
                code=500, msg="Error", hdrs=MagicMock(), fp=BytesIO(error_body),
            )
            for _ in range(2)
        ]
        success = _mock_response({"status": "ok"})
        mock_urlopen.side_effect = [*errors, success]

        result = client.health()
        assert result == {"status": "ok"}
        assert mock_urlopen.call_count == 3
        assert mock_sleep.call_count == 2

    @patch("fiscum.client.time.sleep", return_value=None)
    @patch("fiscum.client.urllib.request.urlopen")
    def test_exhausts_retries_on_500(self, mock_urlopen: MagicMock, mock_sleep: MagicMock) -> None:
        client = Fiscum(api_key="fsc_test_abc123", max_retries=1)

        import urllib.error
        from io import BytesIO

        error_body = json.dumps({"message": "Internal error"}).encode()
        errors = [
            urllib.error.HTTPError(
                url="https://api.fiscum.com.br/v1/health",
                code=500, msg="Error", hdrs=MagicMock(), fp=BytesIO(error_body),
            )
            for _ in range(3)
        ]
        mock_urlopen.side_effect = errors

        with pytest.raises(FiscumError) as exc_info:
            client.health()
        assert exc_info.value.status_code == 500
        # 1 initial + 1 retry = 2 calls
        assert mock_urlopen.call_count == 2


# ---------------------------------------------------------------------------
# Exception repr
# ---------------------------------------------------------------------------


class TestExceptionRepr:
    def test_fiscum_error_repr(self) -> None:
        err = FiscumError("test error", status_code=500, code="server_error")
        assert "500" in repr(err)
        assert "server_error" in repr(err)

    def test_rate_limit_error_retry_after(self) -> None:
        err = FiscumRateLimitError(retry_after=60)
        assert err.retry_after == 60
        assert err.status_code == 429
