<div align="center">

<img src="assets/logo-pulso-R.png" alt="Pulso — Conectando quem ajuda a quem precisa" width="400">

<br>

[![watsonx Orchestrate](https://img.shields.io/badge/IBM-watsonx%20Orchestrate-0f62fe)](https://www.ibm.com/products/watsonx-orchestrate)
[![Python](https://img.shields.io/badge/Python-3.11+-3776ab)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Hackathon](https://img.shields.io/badge/Hackathon-IA%20Descomplicada%202026-orange)](https://github.com)

<!-- Substitua pelo GIF de demo quando disponivel -->
<!-- <img src="assets/screenshots/demo.gif" alt="Demo do Pulso" width="600"> -->

</div>

---

## O Problema

No Brasil, enchentes, deslizamentos e desastres naturais atingem milhares de pessoas todos os anos — Petropolis em 2022, Rio Grande do Sul em 2024, a Baixada Santista recorrentemente. Voluntarios aparecem em massa, mas a ajuda se perde por falta de coordenacao: ONGs ligam para listas desatualizadas, voluntarios querem ajudar mas nao sabem onde, e em emergencias cada minuto perdido pode custar vidas.

Em tempos de paz, o cenario e outro mas igualmente ineficiente: instituicoes precisam de habilidades especificas que voluntarios nem sabem que podem oferecer.

## A Solucao

**Pulso** e uma plataforma conversacional multiagente que conecta voluntarios a demandas em segundos, via WhatsApp ou web. Quatro agentes de IA especializados trabalham em conjunto sobre o IBM watsonx Orchestrate para cadastrar, classificar, ranquear e convocar — tudo em linguagem natural, em portugues.

O sistema opera em dois modos:

- **Modo PAZ** — matching continuo por habilidades para demandas rotineiras de ONGs
- **Modo CRISE** — mobilizacao emergencial em minutos, priorizando proximidade geografica

## Diferencial

- **Conversacional**: cadastro acontece em dialogo natural, com extracao implicita de habilidades a partir da historia do voluntario ("cuidei da minha avo" vira `cuidado_idosos` + `empatia`)
- **Bimodal**: mesma plataforma, dois comportamentos — rotina e emergencia — com pesos diferentes no algoritmo
- **Multiagente**: 4 agentes especializados se coordenando, nao um unico modelo tentando fazer tudo
- **Multicanal**: WhatsApp + Web, mesma experiencia

## Arquitetura

```mermaid
flowchart TD
    U["Usuario\n(Web / WhatsApp)"] --> M["Agente Matchmaker\n(orquestrador)"]
    M --> V["Agente Voluntario\n(cadastro)"]
    M --> I["Agente Instituicao\n(demandas)"]
    M --> C["Agente Comunicador\n(convocacoes)"]
    V --> API["Pulso API\n(FastAPI)"]
    I --> API
    M --> API
    C --> CH["Email / WhatsApp"]
    API --> DB["Pulso DB\n(SQLite)"]
```

| Agente | Responsabilidade |
|---|---|
| **Matchmaker** | Ponto de entrada, detecta intencao, delega, executa ranking |
| **Voluntario** | Cadastro conversacional com extracao implicita de skills |
| **Instituicao** | Recebe e classifica demandas de ONGs e orgaos publicos |
| **Comunicador** | Gera e dispara convocacoes personalizadas |

## Como Funciona

### 1. Voluntario se cadastra (conversa natural)

> **Maria**: "Oi, quero ajudar!"
>
> **Pulso**: "Que bom! Como e seu nome e cidade?"
>
> **Maria**: "Maria Silva, de Santos. Sou enfermeira, cuidei da minha avo com Alzheimer por 3 anos..."
>
> **Pulso**: Extrai automaticamente: `enfermagem`, `cuidado_idosos`, `cuidado_pessoa_doente`, `paciencia`, `empatia`

### 2. Instituicao registra uma emergencia

> **Defesa Civil**: "Enchente em Cubatao, 200 afetados. Precisamos de 8 voluntarios com primeiros socorros."
>
> **Pulso**: Classifica como `emergencia`, ativa Modo CRISE, cria demanda estruturada.

### 3. Pulso ranqueia e convoca em segundos

> O algoritmo roda com pesos de crise (proximidade 50%), encontra os 10 voluntarios mais proximos com skills compativeis, e dispara convocacoes personalizadas.

## Algoritmo de Matching

```
score = w_skill x match_skill + w_prox x score_prox + w_disp x match_disp
```

| Componente | Modo PAZ | Modo CRISE |
|---|---|---|
| Habilidades (w_skill) | **0.5** | 0.3 |
| Proximidade (w_prox) | 0.2 | **0.5** |
| Disponibilidade (w_disp) | 0.3 | 0.2 |
| Voluntarios retornados | Top 5 | Top 10 |

**Em PAZ**, o que mais importa e o match preciso de habilidades.
**Em CRISE**, proximidade domina — qualquer pessoa perto que possa ajudar vale mais que um especialista distante.

Detalhes completos em [`docs/algoritmo-matching.md`](docs/algoritmo-matching.md).

## Stack

| Componente | Tecnologia |
|---|---|
| Orquestracao de agentes | IBM watsonx Orchestrate |
| Motor de inferencia | IBM watsonx.ai + Granite |
| API de dados | Python 3.11 + FastAPI |
| Banco de dados | SQLite (seed automatico) |
| Deploy | Render (free tier) |
| Spec de integracao | OpenAPI 3.0.3 |

## Estrutura do Repositorio

```
pulso/
├── README.md
├── LICENSE
├── .gitignore
├── api/                        # API REST (FastAPI)
│   ├── app/
│   │   ├── main.py             # Entrypoint + OpenAPI customizado
│   │   ├── models.py           # SQLAlchemy models
│   │   ├── schemas.py          # Pydantic schemas
│   │   ├── matching.py         # Algoritmo de matching
│   │   ├── seed.py             # Dados de seed
│   │   └── routers/            # Endpoints por recurso
│   ├── tests/
│   ├── requirements.txt
│   └── render.yaml             # Deploy config
├── IBM Orchestrate/            # Agentes exportados do watsonx Orchestrate
│   ├── agente_matchmaker.zip   # Orquestrador central
│   ├── agente_voluntario.zip   # Especialista em cadastro de voluntarios
│   ├── agente_instituicao.zip  # Especialista em demandas e instituicoes
│   └── agente_comunicador.zip  # Especialista em convocacoes
├── prompts/                    # Prompts dos 4 agentes (referencia legivel)
│   ├── agente_matchmaker.md
│   ├── agente_voluntario.md
│   ├── agente_instituicao.md
│   └── agente_comunicador.md
├── docs/                       # Documentacao tecnica
│   ├── arquitetura.md
│   ├── algoritmo-matching.md
│   ├── modos-operacao.md
│   └── jornada-usuario.md
└── assets/                     # Logo e screenshots
```

## Como Rodar

### API local

```bash
cd api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API disponivel em `http://localhost:8000` | Swagger em `http://localhost:8000/docs`

### Testes

```bash
cd api
pytest -v
```

### Deploy (Render)

1. Push para o repositorio conectado ao Render
2. Render detecta `render.yaml` e faz deploy automatico
3. URL publica: `https://pulso-api-jkof.onrender.com`
4. Healthcheck: `GET /healthz`

### Importar os Agentes no watsonx Orchestrate

Os 4 agentes estao exportados em `IBM Orchestrate/` e podem ser importados em qualquer instancia do watsonx Orchestrate via ADK:

**Pre-requisitos:**
```bash
pip install ibm-watsonx-orchestrate
orchestrate env add --name pulso --url "<SUA_INSTANCE_URL>" --activate
# Informe sua API key quando solicitado
```

**Importar os agentes:**
```bash
orchestrate agents import -f "IBM Orchestrate/agente_voluntario.zip"
orchestrate agents import -f "IBM Orchestrate/agente_instituicao.zip"
orchestrate agents import -f "IBM Orchestrate/agente_comunicador.zip"
orchestrate agents import -f "IBM Orchestrate/agente_matchmaker.zip"
```

> Importe nessa ordem: colaboradores antes do orquestrador.

**Verificar:**
```bash
orchestrate agents list
```

### Integracao com watsonx Orchestrate

1. Baixar OpenAPI spec: `GET /openapi.json`
2. Importar como Toolset no agente_matchmaker
3. Selecionar endpoints a expor (ver [`docs/15-integracao-wxo-api.md`](docs/15-integracao-wxo-api.md))

## Metricas de Demo

- Cadastro completo em menos de 2 minutos de conversa natural
- Ranking de 15 voluntarios em menos de 1 segundo
- Convocacao multicanal disparada com 1 confirmacao
- Alternancia PAZ/CRISE em tempo real

## Time

Desenvolvido para o **Hackathon IA Descomplicada 2026** — UNASP + IBM.

## Licenca

[MIT](LICENSE)