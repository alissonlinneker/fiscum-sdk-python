"""Main Fiscum client class that composes all resource namespaces."""

from __future__ import annotations

from typing import Any, Optional

from fiscum.client import DEFAULT_BASE_URL, DEFAULT_TIMEOUT, MAX_RETRIES, BaseClient
from fiscum.resources.auth import Auth
from fiscum.resources.calculos import Calculos
from fiscum.resources.changelog import Changelog
from fiscum.resources.conta import Conta
from fiscum.resources.gtin import Gtin
from fiscum.resources.ibpt import Ibpt
from fiscum.resources.ncm import Ncm
from fiscum.resources.portarias import Portarias
from fiscum.resources.produto import Produto
from fiscum.resources.regime_especial import RegimeEspecial
from fiscum.resources.regras_fiscais import RegrasFiscais
from fiscum.resources.webhooks import Webhooks


class Fiscum:
    """Fiscum API client.

    Provides access to all Fiscum Classifica API endpoints through
    namespace-grouped resources.

    Example:
        >>> from fiscum import Fiscum
        >>> client = Fiscum(api_key="fsc_live_...")
        >>> ncm = client.ncm.consultar("21011110")
        >>> rules = client.regras_fiscais.consultar(
        ...     cabecalho={"cnpj": "00000000000191", "crt": 3},
        ...     uf=["SP"],
        ...     produto=[{"ncm": "21011110", "descricao": "Cafe soluvel"}],
        ... )
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: int = DEFAULT_TIMEOUT,
        max_retries: int = MAX_RETRIES,
    ) -> None:
        """Initialise the Fiscum client.

        Args:
            api_key: Your Fiscum API key (format: ``fsc_live_...`` or ``fsc_test_...``).
            base_url: API base URL. Defaults to ``https://api.fiscum.com.br``.
            timeout: Request timeout in seconds. Defaults to 30.
            max_retries: Max retries on 429/5xx. Defaults to 3.
        """
        self._client = BaseClient(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
        )

        # Resource namespaces
        self.auth = Auth(self._client)
        self.regras_fiscais = RegrasFiscais(self._client)
        self.ncm = Ncm(self._client)
        self.gtin = Gtin(self._client)
        self.calculos = Calculos(self._client)
        self.changelog = Changelog(self._client)
        self.webhooks = Webhooks(self._client)
        self.produto = Produto(self._client)
        self.regime_especial = RegimeEspecial(self._client)
        self.ibpt = Ibpt(self._client)
        self.conta = Conta(self._client)
        self.portarias = Portarias(self._client)

    # ------------------------------------------------------------------
    # Top-level convenience methods
    # ------------------------------------------------------------------

    def health(self) -> Any:
        """Check API health status (no auth required).

        Returns:
            Health status payload.
        """
        return self._client.get("/v1/health", auth=False)

    def metrics(self) -> Any:
        """Get system metrics.

        Returns:
            System metrics payload.
        """
        return self._client.get("/v1/metrics")

    def status_cliente(self, cnpj: str) -> Any:
        """Get client status by CNPJ.

        Args:
            cnpj: The CNPJ to check.

        Returns:
            Client status information.
        """
        return self._client.get(f"/v1/status-cliente/{cnpj}")
