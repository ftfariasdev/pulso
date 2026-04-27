# Arquitetura do Pulso

## Visao de alto nivel

O Pulso e composto por 4 agentes especializados rodando no IBM watsonx Orchestrate,
com uma API REST (FastAPI + SQLite) como camada de dados.

```
              Usuario (web / WhatsApp)
                       |
           +--------------------------+
           |   agente_matchmaker      |  <- ponto unico de entrada
           |   (orquestra + ranqueia) |
           +------------+-------------+
                        |
          +-------------+-------------+
          |             |             |
   +------v------+ +---v--------+ +--v-----------+
   | agente_     | | agente_    | | agente_      |
   | voluntario  | | instituicao| | comunicador  |
   | (cadastro)  | | (demandas) | | (convocacoes)|
   +------+------+ +-----+------+ +------+-------+
          |               |               |
          +-------+-------+-------+-------+
                  |               |
           +------v------+  +----v-------+
           |  Pulso API  |  |   Email /  |
           |  (FastAPI)  |  |  WhatsApp  |
           +------+------+  +------------+
                  |
           +------v------+
           |  Pulso DB   |
           |  (SQLite)   |
           +-------------+
```

## Os 4 agentes

### agente_matchmaker (orquestrador)

Ponto de entrada unico para o usuario. Detecta intencao e delega para o agente
apropriado. Apos cadastro ou criacao de demanda, executa o algoritmo de matching
e retorna ranking. Tambem gerencia a alternancia entre modo PAZ e modo CRISE.

### agente_voluntario

Conduz conversa natural para cadastro de voluntarios. Extrai skills explicitas
e implicitas a partir de historias pessoais (ex: "cuidei da minha avo" ->
`cuidado_idosos`, `paciencia`). Coleta cidade, disponibilidade, contato.

### agente_instituicao

Recebe demandas de ONGs e instituicoes. Classifica urgencia (rotina/urgente/emergencia),
identifica skills necessarias, estrutura a demanda para o matching.

### agente_comunicador

Gera e dispara convocacoes personalizadas (email/WhatsApp) para voluntarios
selecionados pelo ranking. Usa templates diferentes para modo PAZ (acolhedor)
e modo CRISE (direto e urgente).

## Camada de dados (Pulso API)

API REST em FastAPI com os seguintes recursos:

- `GET/POST /voluntarios` — CRUD de voluntarios
- `GET/POST /demandas` — CRUD de demandas
- `GET/POST /instituicoes` — CRUD de instituicoes
- `POST /matching/rank` — executa algoritmo de matching
- `POST /sistema/incidente/ativar` — ativa modo CRISE
- `GET /sistema/status` — retorna modo atual (paz/crise)

A API gera OpenAPI 3.0.3 compativel com watsonx Orchestrate, permitindo que
os agentes chamem endpoints como tools nativamente.

## Deploy

- API hospedada no Render (free tier)
- Banco SQLite com seed automatico no startup
- Keepalive configurado para evitar cold start
