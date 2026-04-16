# Fiscum SDK para Python

SDK Python oficial para a [API Fiscum Classifica](https://fiscum.com.br) — regras fiscais brasileiras automatizadas.

[![PyPI version](https://img.shields.io/pypi/v/fiscum-sdk.svg)](https://pypi.org/project/fiscum-sdk/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Instalação

```bash
pip install fiscum-sdk
```

Para suporte assíncrono (opcional):

```bash
pip install fiscum-sdk[async]
```

## Início rápido

```python
from fiscum import Fiscum

client = Fiscum(api_key="fsc_live_sua_chave_aqui")

# Consultar NCM
ncm = client.ncm.consultar("21011110")
print(ncm)

# Validar NCM
valido = client.ncm.validar("21011110")

# Sugestão de NCM por descrição
sugestoes = client.ncm.sugerir("arroz branco tipo 1")

# Consultar regras fiscais
regras = client.regras_fiscais.consultar(
    cabecalho={"cnpj": "00000000000191", "crt": 3},
    uf=["SP", "MG"],
    produto=[
        {"ncm": "21011110", "descricao": "Café solúvel", "valor": 15.90}
    ],
)

# Verificar saúde da API (não requer autenticação)
status = client.health()
```

## Configuração

```python
client = Fiscum(
    api_key="fsc_live_...",                         # Obrigatório
    base_url="https://sandbox.api.fiscum.com.br",   # Opcional (padrão: produção)
    timeout=60,                                      # Opcional (padrão: 30s)
    max_retries=5,                                   # Opcional (padrão: 3)
)
```

A API key pode ser no formato `fsc_live_...` (produção) ou `fsc_test_...` (sandbox).

## Referência da API

### NCM

```python
# Consultar detalhes de um NCM
client.ncm.consultar("21011110")

# Validar se NCM existe
client.ncm.validar("21011110")

# Sugerir NCMs a partir de descrição
client.ncm.sugerir("café solúvel liofilizado")

# Histórico de alterações de um NCM
client.ncm.historico("21011110", uf="SP")

# Reforma tributária para um NCM
client.ncm.reforma("21011110", uf="SP")
```

### GTIN (Código de barras)

```python
# Validar GTIN
client.gtin.validar("7891000315507")

# Enriquecer GTIN com dados fiscais
client.gtin.enriquecer("7891000315507")

# Enriquecimento em lote
client.gtin.bulk(["7891000315507", "7891910000197"])
```

### Regras Fiscais

```python
result = client.regras_fiscais.consultar(
    cabecalho={"cnpj": "00000000000191", "crt": 3, "ie": "123456789"},
    uf=["SP", "RJ", "MG"],
    produto=[
        {"ncm": "21011110", "descricao": "Café solúvel", "valor": 15.90},
        {"ncm": "10063021", "descricao": "Arroz tipo 1", "valor": 25.90},
    ],
)
```

### Cálculos

```python
# DIFAL
client.calculos.difal(
    ncm="21011110",
    uf_origem="SP",
    uf_destino="MG",
    valor=1000.00,
    crt=3,
    contribuinte=0,
)

# ICMS-ST
client.calculos.icms_st(
    ncm="22021000",
    uf="SP",
    valor=500.00,
    iva=40.0,
)

# Transparência fiscal (Lei 12.741)
client.calculos.transparencia_fiscal(
    ncm="10063021",
    uf="SP",
    valor=25.90,
)

# Cálculo municipal
client.calculos.municipio(
    ncm="10063021",
    uf="SP",
    municipio_ibge="3550308",
    valor=1000.00,
)
```

### Changelog

```python
# Listar alterações
client.changelog.listar(page=1, limit=20, uf="SP", desde="2024-01-01")

# Produtos alterados
client.changelog.alterados(cnpj="00000000000191", uf="SP", limite=50)
```

### Webhooks

```python
# Inscrever webhook
client.webhooks.subscribe(
    url="https://meusite.com.br/webhook",
    eventos=["regra.icms.alterada", "regra.piscofins.alterada"],
    ufs=["SP", "MG"],
)

# Listar webhooks ativos
client.webhooks.listar()

# Deletar webhook
client.webhooks.deletar("wh_abc123")
```

### Produto

```python
# Classificar produto (curva ABC)
client.produto.classificar(
    codigo="PROD-001",
    descricao="Arroz tipo 1 pacote 5kg",
    ncm="10063021",
    valor_unitario=25.90,
    volume_vendas_mensal=3000,
)
```

### Regime Especial

```python
client.regime_especial.buscar(uf="SP", cnae="4711302")
```

### IBPT

```python
# Carga tributária IBPT
client.ibpt.consultar("21011110", uf="SP")
```

### Conta

```python
# Métricas de uso
client.conta.uso()
client.conta.uso(periodo="2026-04")
```

### Autenticação

```python
# Gerar nova API key (rotação)
client.auth.gerar()

# Revogar API key
client.auth.revogar("key_abc123")
```

### Status e Saúde

```python
# Health check (sem autenticação)
client.health()

# Métricas do sistema
client.metrics()

# Status do cliente por CNPJ
client.status_cliente("00000000000191")
```

## Tratamento de erros

```python
from fiscum import (
    Fiscum,
    FiscumError,
    FiscumAuthError,
    FiscumRateLimitError,
    FiscumValidationError,
)

client = Fiscum(api_key="fsc_test_...")

try:
    result = client.ncm.consultar("00000000")
except FiscumAuthError as e:
    print(f"Erro de autenticação: {e.message}")
except FiscumRateLimitError as e:
    print(f"Rate limit excedido. Tente novamente em {e.retry_after}s")
except FiscumValidationError as e:
    print(f"Erro de validação: {e.message}")
except FiscumError as e:
    print(f"Erro da API [{e.status_code}]: {e.message}")
```

## Retry automático

O SDK faz retry automático com backoff exponencial em:

- **429 (Rate Limit)** — respeita o header `Retry-After`
- **5xx (Erros do servidor)** — até 3 tentativas por padrão

Configurável via `max_retries`:

```python
client = Fiscum(api_key="fsc_live_...", max_retries=5)
```

## Dependências

**Zero dependências obrigatórias** — usa `urllib.request` da stdlib Python.

Dependência opcional para suporte assíncrono:
- `httpx` >= 0.25.0 (`pip install fiscum-sdk[async]`)

## Requisitos

- Python 3.9+

## Licença

MIT — veja [LICENSE](LICENSE) para detalhes.
