# Pulso API

Backend para os agentes do watsonx Orchestrate (Camada 2 do Pulso).

## Pre-requisitos

- Python 3.11+

## Rodando local

```bash
cd api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API disponivel em http://localhost:8000
Swagger UI em http://localhost:8000/docs

## Testes

```bash
pytest -v
```

## Deploy

1. Push do diretorio `/api/` pro repo conectado ao Render
2. Render auto-detecta `render.yaml` e deploya
3. Aguardar status "Live" no dashboard
4. URL publica: `https://pulso-api.onrender.com` (ou similar)
5. Confirmar: `curl https://pulso-api.onrender.com/healthz`

## OpenAPI Spec (pra wxO)

- URL: `https://pulso-api.onrender.com/openapi.json`
- Salvar como `pulso-openapi.json`
- Ver `/docs/15-integracao-wxo-api.md` para passo a passo de importacao

## Keepalive

Ver `scripts/keepalive.md`
