# 14 — Plano Camada 2: API FastAPI + Render

> **Propósito**: backend persistente que substitui a Camada 1 (knowledge) por banco real. Os agentes do wxO consumirão via OpenAPI Toolset, ganhando capacidade de **ler E escrever** dados de verdade.

> **Filosofia (do `/docs/08-guia-claude-code.md`)**: cada fase abaixo é **um prompt isolado**. Não execute o próximo antes de validar o anterior. Cada prompt aponta para a fonte canônica relevante e tem critério de aceite testável.

## Visão geral

| Fase | Entrega | Tempo | Dependências |
|---|---|---|---|
| 0 | Esqueleto FastAPI + healthcheck | 15 min | — |
| 1 | Models SQLAlchemy + Seed dos 15 voluntários | 30 min | Fase 0 |
| 2 | Endpoints de leitura (GET) | 20 min | Fase 1 |
| 3 | Endpoints de escrita + ativação de incidente | 20 min | Fase 2 |
| 4 | Algoritmo de matching + endpoint `/matching/rank` | 30 min | Fase 1, 3 |
| 5 | Tests pytest cobrindo cenários da demo | 20 min | Fase 4 |
| 6 | Deploy no Render + keepalive | 25 min | Fase 5 |
| 7 | Importação no wxO Toolset + smoke test | 15 min | Fase 6 |

**Tempo realista total**: 2h30 a 3h. Reserve 1h de buffer pra debug.

## Estrutura final esperada

```
pulso-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app, CORS, startup hook (cria tabelas + seed)
│   ├── database.py          # engine SQLite + SessionLocal + get_db
│   ├── models.py            # SQLAlchemy: Voluntario, Demanda, Instituicao, Comando, Log
│   ├── schemas.py           # Pydantic: *Create, *Update, *Out
│   ├── seed.py              # popula DB com /docs/09-personas-seed.md
│   ├── matching.py          # algoritmo puro (sem DB)
│   └── routers/
│       ├── __init__.py
│       ├── voluntarios.py
│       ├── demandas.py
│       ├── instituicoes.py
│       ├── matching.py
│       └── sistema.py
├── tests/
│   ├── conftest.py
│   ├── test_voluntarios.py
│   ├── test_matching.py
│   └── test_sistema.py
├── scripts/
│   ├── validate_matching.py # smoke test do algoritmo contra cenários conhecidos
│   └── keepalive.md         # como evitar cold start no Render
├── .env.example
├── .gitignore
├── render.yaml
├── requirements.txt
└── README.md
```

## Decisões arquiteturais (já tomadas — não pergunte ao Claude Code)

- **Banco**: SQLite (file `pulso.db`). Re-seed a cada startup se DB vazio. Sem disk persistente no Render free, então o estado **reseta a cada deploy** — isso é desejável pra demo (estado previsível).
- **Auth**: nenhuma. wxO Toolset chama direto, hackathon dura 5 dias, escopo controlado.
- **CORS**: `allow_origins=["*"]` — só durante o hackathon, óbvio.
- **OpenAPI version**: 3.x (auto-gerado pelo FastAPI; lido nativamente pelo wxO).
- **IDs**: `V-NNN`, `D-NNN`, `I-NNN` (string, gerados sequencialmente). Mantém alinhamento com seed.
- **Cold start mitigation**: cron-job.org gratuito pingando `/healthz` a cada 10 min. Documentado no script.

---

# Prompts (copia/cola no Claude Code, em ordem)

> Antes do primeiro prompt: certifique-se que o Claude Code está no diretório raiz do repo Pulso, com `/docs/` indexado.

---

## Prompt 0 — Esqueleto FastAPI

```
Você está iniciando a Camada 2 do projeto Pulso. Leia /docs/02-arquitetura.md
e /docs/03-stack-tecnica.md para contexto.

Crie o esqueleto da API em /api/ (subdir do repo principal):

Arquivos a criar:
- /api/app/__init__.py (vazio)
- /api/app/main.py: FastAPI app com:
    - title="Pulso API"
    - description="Backend para os agentes do watsonx Orchestrate (Camada 2 do Pulso)"
    - version="0.1.0"
    - endpoint GET /healthz retornando {"status":"ok","service":"pulso-api"}
- /api/requirements.txt:
    fastapi==0.115.0
    uvicorn[standard]==0.32.0
    sqlalchemy==2.0.36
    pydantic==2.9.2
- /api/.env.example: DATABASE_URL=sqlite:///./pulso.db
- /api/.gitignore: __pycache__/, *.pyc, .env, *.db, .pytest_cache/, *.egg-info/
- /api/README.md mínimo: pré-requisitos (Python 3.11+), comando de setup
  (python -m venv .venv, source/activate, pip install -r requirements.txt),
  comando de run (uvicorn app.main:app --reload), URL local

NÃO implemente models, routers ou seed ainda. Foco em ter a base subindo.

Critério de aceite:
1. cd api && python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt — sem erro
2. uvicorn app.main:app --reload — sobe na porta 8000
3. curl http://localhost:8000/healthz retorna {"status":"ok","service":"pulso-api"}
4. http://localhost:8000/docs abre Swagger UI mostrando o endpoint /healthz

Reporte qual versão do Python está no ambiente e confirme que tudo subiu antes de parar.
```

---

## Prompt 1 — Models, DB e Seed

```
Leia CUIDADOSAMENTE estes 2 docs antes de escrever código:
- /docs/04-schema-dados.md (schema completo das 5 abas: Voluntarios, Demandas, Instituicoes, Logs, Comando)
- /docs/09-personas-seed.md (15 voluntários, 3 instituições, 8 demandas + incidente Enchente Cubatão)

Implemente em /api/app/:

1. database.py:
   - engine SQLite a partir de DATABASE_URL (default sqlite:///./pulso.db)
   - SessionLocal e Base
   - get_db() FastAPI dependency

2. models.py — SQLAlchemy 2.0 ORM (use Mapped[] + mapped_column):
   - Voluntario (id PK string V-NNN, email único, skills como string com separador ";",
     lat/long Float, disponibilidade Enum, tem_carro Bool, status default "ativo", criado_em)
   - Demanda (id PK string D-NNN, instituicao_id FK, urgencia Enum, status Enum default "aberta",
     skills_necessarias string ";"-separated, vagas Int, prazo nullable, sugestoes nullable string,
     modo_quando_criada Enum)
   - Instituicao (id PK string I-NNN, tipo Enum, contato_email, contato_responsavel)
   - Comando (linha única id=1: modo_sistema Enum default "paz", cidade_incidente nullable,
     tipo_incidente nullable, ativado_em nullable, ativado_por nullable, raio_km nullable,
     afetados_estimados nullable)
   - Log (id auto-increment, timestamp default now, agente, acao, demanda_id nullable,
     voluntario_id nullable, resultado Enum, detalhes nullable)
   
   Use Python Enums para campos com vocabulário fechado. Os valores DEVEM bater com /docs/04.

3. schemas.py — Pydantic v2:
   - Para cada model, crie *Out (response), *Create (POST body), *Update (PATCH body opcional)
   - Skills como List[str] no schema (converter de/para string ";"-separated nos endpoints)
   - Use Field(..., description="...") em todos os campos — vai pro OpenAPI spec lido pelo wxO

4. seed.py:
   - função seed_database(db: Session) -> dict (retorna contagem do que criou)
   - Popula EXATAMENTE os dados de /docs/09-personas-seed.md:
     * 3 instituições (I-001 Defesa Civil Cubatão, I-002 Aliança Educação, I-003 Casa Refazer)
     * 15 voluntários (V-001 a V-015 com skills, cidades e coordenadas exatas do doc)
     * 8 demandas (D-001 a D-008 — 5 paz + 3 crise da Enchente Cubatão)
     * 1 linha em Comando com modo="paz", todos campos de incidente NULL
   - Idempotente: se já existir voluntário V-001, pular tudo e retornar contagem zero

5. Atualize main.py:
   - startup event: Base.metadata.create_all(engine), depois chamar seed_database
   - log no console: "Seed: criados X voluntários, Y demandas, Z instituições"

NÃO implemente endpoints CRUD ainda — só health + startup com seed.

Critério de aceite:
1. uvicorn app.main:app --reload sobe sem erro
2. Console mostra "Seed: criados 15 voluntários, 8 demandas, 3 instituições" no primeiro start
3. sqlite3 pulso.db "SELECT COUNT(*) FROM voluntarios" → 15
4. sqlite3 pulso.db "SELECT id, nome, cidade FROM voluntarios WHERE id='V-013'" → V-013|Mariana Cunha|Cubatão
5. Reiniciar uvicorn não duplica dados (seed idempotente)

Mostre o output do console no primeiro startup como prova.
```

---

## Prompt 2 — Endpoints de leitura

```
Pré-requisito: Fase 1 concluída. Models e seed funcionando.

Implemente os routers de leitura em /api/app/routers/:

1. voluntarios.py:
   - GET /voluntarios
     Query params (todos opcionais): skill, cidade, disponibilidade, status, tem_carro
     Default: status=ativo. Múltiplos filtros = AND.
     Filtro skill: voluntário cujo campo skills CONTÉM a string passada.
     Response: List[VoluntarioOut]
   - GET /voluntarios/{id}
     404 se não existe.

2. demandas.py:
   - GET /demandas
     Query params opcionais: status, urgencia, cidade, categoria, instituicao_id
     Default: sem filtro (retorna todas).
   - GET /demandas/{id}
     404 se não existe.

3. instituicoes.py:
   - GET /instituicoes
   - GET /instituicoes/{id}

4. sistema.py:
   - GET /sistema/status
     Retorna: {modo, cidade_incidente, tipo_incidente, ativado_em, ativado_por,
               raio_km, afetados_estimados}
   - GET /logs
     Query params: since (ISO datetime opcional), limit (default 50, max 500)
     Retorna ordenado decrescente por timestamp.

5. Registre todos no main.py via app.include_router(prefix correto, tags=["..."]).

Cada endpoint:
- response_model declarado
- summary curto + description detalhado (vão pro OpenAPI lido pelo wxO — IMPORTANTE)
- operation_id explícito snake_case (ex: "list_voluntarios", "get_voluntario_by_id")
  → evita o problema de operationIds quebrados na importação OpenAPI do wxO
- HTTPException 404 quando aplicável

Critério de aceite (executar e mostrar output):
1. curl "http://localhost:8000/voluntarios?cidade=Cubatão" → array com V-004 e V-013 (2 itens)
2. curl "http://localhost:8000/voluntarios?skill=primeiros_socorros" → V-008 e V-013
3. curl "http://localhost:8000/voluntarios/V-999" → 404
4. curl "http://localhost:8000/sistema/status" → {"modo":"paz", ...campos null}
5. curl "http://localhost:8000/demandas?urgencia=emergencia" → 3 demandas (D-006, D-007, D-008)
6. http://localhost:8000/openapi.json — JSON válido, todas as operationIds presentes e snake_case

NÃO implemente POSTs ainda.
```

---

## Prompt 3 — Endpoints de escrita + ativação de incidente

```
Pré-requisito: Fase 2 concluída. GETs funcionando.

Implemente os endpoints de escrita:

1. POST /voluntarios:
   - Body: VoluntarioCreate (sem id — gerar V-NNN sequencial: max(id atual) + 1)
   - Validar email único → 409 Conflict se duplicado
   - Loga em Log: agente="api", acao="cadastrou_voluntario", voluntario_id=novo
   - Retorna 201 + VoluntarioOut

2. POST /demandas:
   - Body: DemandaCreate (sem id — gerar D-NNN sequencial)
   - Auto-preenche modo_quando_criada com modo atual da Comando
   - Auto-preenche criada_em
   - Loga em Log: acao="cadastrou_demanda"
   - Retorna 201 + DemandaOut

3. POST /instituicoes:
   - Body: InstituicaoCreate
   - Validar nome único → 409 se duplicado
   - Retorna 201

4. POST /sistema/incidente/ativar:
   - Body: {tipo, cidade, raio_km, afetados_estimados, ativado_por}
   - Atualiza Comando: modo_sistema="crise", preenche todos os campos de incidente,
     ativado_em=now()
   - Loga em Log: acao="ativou_incidente", detalhes=JSON do payload
   - Retorna ComandoOut atualizado

5. POST /sistema/incidente/desativar:
   - Sem body
   - Atualiza Comando: modo_sistema="paz", limpa cidade_incidente, tipo_incidente,
     raio_km, afetados_estimados, ativado_em, ativado_por
   - Loga em Log: acao="desativou_incidente"
   - Retorna ComandoOut atualizado

Cada POST:
- operation_id snake_case (create_voluntario, ativar_incidente, etc)
- summary descritivo IMPERATIVO (ex: "Cria um novo voluntário", "Ativa modo de crise")
  → o wxO usa isso pra decidir quando chamar a tool

Critério de aceite:
1. POST /sistema/incidente/ativar com body do "Enchente Cubatão 2026" (ver /docs/09):
   {"tipo":"enchente","cidade":"Cubatão","raio_km":15,"afetados_estimados":200,
    "ativado_por":"Defesa Civil de Cubatão — Marcos Oliveira"}
   → GET /sistema/status retorna modo=crise com todos os campos preenchidos
2. POST /sistema/incidente/desativar → GET /sistema/status retorna modo=paz, campos limpos
3. POST /voluntarios com payload válido → 201 + ID V-016
4. Repetir POST com mesmo email → 409
5. GET /logs mostra entradas das ações acima
```

---

## Prompt 4 — Algoritmo de matching

```
Pré-requisito: Fases 1-3 concluídas.

LEITURA OBRIGATÓRIA antes de escrever uma linha:
/docs/06-algoritmo-matching.md (fórmula completa, pesos, exemplos numéricos)

Implemente em /api/app/matching.py (PURO Python, sem dependência de DB):

1. Funções auxiliares:
   - skills_to_set(s: str | list) -> set[str]: aceita string ";"-separated ou lista
   - cidades_vizinhas(cidade: str) -> set[str]: dict hardcoded com pelo menos:
       São Paulo ↔ {Guarulhos, Santo André, São Caetano, Osasco}
       Cubatão ↔ {Santos, São Vicente, São Caetano}
       Santos ↔ {São Vicente, Cubatão, Guarujá}
       Campinas ↔ {Valinhos, Sumaré, Hortolândia}

2. Funções de scoring (todas retornam float entre 0 e 1):
   - match_skill(skills_voluntario, skills_demanda) -> |∩|/|skills_demanda|
   - score_prox(cidade_voluntario, cidade_demanda) -> 1.0 mesma, 0.7 vizinha, 0.1 outra
   - match_disp(disponibilidade_vol, urgencia_demanda) -> tabela de /docs/06:
       imediata + qualquer urgência = 1.0
       flexivel + qualquer = 0.8
       semana + rotina/urgente = 0.6, semana + emergencia = 0.3
       fim_semana + rotina = 0.6, + urgente = 0.3, + emergencia = 0.2

3. Função principal:
   score_voluntario(voluntario, demanda, modo: Literal["paz","crise"]) -> dict
   Retorna: {
     "voluntario_id": "V-013",
     "nome": "Mariana Cunha",
     "score": 1.0,
     "componentes": {"match_skill": 1.0, "score_prox": 1.0, "match_disp": 1.0},
     "justificativa": "Skill perfeita (1.0); mesma cidade da demanda (1.0); disponibilidade imediata compatível com emergência (1.0)"
   }
   
   Pesos:
   - modo="paz":   skill 0.5, prox 0.2, disp 0.3
   - modo="crise": skill 0.3, prox 0.5, disp 0.2

4. Endpoint POST /matching/rank em /api/app/routers/matching.py:
   Body: {
     "demanda_id": str (obrigatório),
     "modo": "paz" | "crise" | null (default = modo atual da Comando),
     "top_n": int | null (default = 5 paz, 10 crise),
     "incluir_inelegiveis": bool (default false — se true, retorna até inelegíveis com score baixo)
   }
   Lógica:
   - Carregar demanda; 404 se não existe
   - Carregar todos os voluntários ativos
   - Filtrar elegíveis: pelo menos 1 skill ∩ skills_necessarias > 0 (a menos que incluir_inelegiveis=true)
   - Calcular score de cada elegível
   - Ordenar decrescente, pegar top_n
   - Atualizar coluna sugestoes da demanda com IDs separados por ";"
   - Logar: agente="matchmaker", acao="ranqueou_demanda", demanda_id, detalhes=top scores
   - Retornar: {"demanda_id", "modo_aplicado", "total_elegiveis", "ranking": [...]}

5. Crie /api/scripts/validate_matching.py:
   - Sobe app em test client
   - Roda os 3 cenários de validação:
     A) POST /matching/rank {demanda_id:"D-001", modo:"paz"} 
        → assert ranking[0].voluntario_id == "V-005" and abs(score - 1.0) < 0.01
     B) POST /matching/rank {demanda_id:"D-006", modo:"crise"} 
        → assert ranking[0].voluntario_id == "V-013" and abs(score - 1.0) < 0.01
        → assert ranking[1].voluntario_id == "V-008"
     C) POST /matching/rank {demanda_id:"D-006", modo:"paz"} vs modo:"crise"
        → assert ordens diferentes (provando que pesos mudam comportamento)
   - Print OK/FAIL com detalhes pra cada cenário
   - Exit code 0 se tudo passa, 1 se algo falha

Critério de aceite:
1. python scripts/validate_matching.py → todos 3 cenários OK
2. curl -X POST http://localhost:8000/matching/rank -H "Content-Type: application/json" \
     -d '{"demanda_id":"D-006","modo":"crise"}' 
   → V-013 em 1º com score próximo de 1.00
3. GET /demandas/D-006 → campo sugestoes preenchido com "V-013;V-008;..."
4. GET /logs?limit=5 mostra ação ranqueou_demanda

ESTE É O CORAÇÃO DO PROJETO. Não pule a validação.
```

---

## Prompt 5 — Tests pytest

```
Pré-requisito: Fase 4 concluída. validate_matching.py passa.

Implemente /api/tests/ com pytest + httpx:

1. Adicionar ao requirements.txt:
   pytest==8.3.3
   httpx==0.27.2
   pytest-asyncio==0.24.0

2. /api/tests/conftest.py:
   - Fixture client: TestClient com DB em memória (DATABASE_URL=sqlite:///:memory:)
   - Fixture autouse seed_db: re-seedeia antes de cada teste (isolamento total)
   - Override get_db pra usar a session da fixture

3. /api/tests/test_health.py:
   - test_healthz: GET /healthz → 200 + {"status":"ok"}

4. /api/tests/test_voluntarios.py:
   - test_list_all: GET /voluntarios → 15 itens
   - test_filter_by_cidade: ?cidade=Cubatão → 2 itens (V-004, V-013)
   - test_filter_by_skill: ?skill=primeiros_socorros → 2 itens (V-008, V-013)
   - test_get_by_id: GET /voluntarios/V-013 → status 200, nome="Mariana Cunha"
   - test_get_not_found: GET /voluntarios/V-999 → 404
   - test_create: POST /voluntarios payload válido → 201, ID V-016
   - test_create_duplicate_email: POST com email já existente → 409

5. /api/tests/test_matching.py:
   - test_paz_d001: rank D-001 modo paz → ranking[0].voluntario_id == "V-005", score ~ 1.0
   - test_crise_d006: rank D-006 modo crise → ranking[0].voluntario_id == "V-013", score ~ 1.0
   - test_modo_muda_ordem: rank D-006 paz vs crise → ordens diferentes
   - test_inexistente: rank demanda_id="D-999" → 404
   - test_atualiza_sugestoes: após rank, GET /demandas/D-006 tem sugestoes preenchido

6. /api/tests/test_sistema.py:
   - test_status_default: GET /sistema/status → modo="paz"
   - test_ativar_incidente: POST ativar Cubatão → status muda pra crise
   - test_desativar_incidente: ativar depois desativar → volta pra paz, campos limpos
   - test_ativar_loga: ativar incidente cria entry em /logs com acao="ativou_incidente"

Critério de aceite:
1. cd api && pytest -v → TODOS verdes
2. Output mostra cada teste passando individualmente
3. Coverage mínimo: rotas críticas (matching, sistema) com pelo menos 1 teste cada

Mostre o output completo do pytest -v como prova.
```

---

## Prompt 6 — Deploy Render + keepalive

```
Pré-requisito: Fase 5 concluída. Todos os testes passam.

Prepare para deploy no Render (free tier):

1. /api/render.yaml:
   services:
     - type: web
       name: pulso-api
       runtime: python
       region: oregon  # ou ohio — qualquer um próximo
       plan: free
       buildCommand: "pip install -r requirements.txt"
       startCommand: "uvicorn app.main:app --host 0.0.0.0 --port $PORT"
       healthCheckPath: /healthz
       autoDeploy: true
       envVars:
         - key: PYTHON_VERSION
           value: "3.11"
         - key: DATABASE_URL
           value: "sqlite:///./pulso.db"

2. Atualize /api/app/main.py:
   - Adicione middleware CORS:
       from fastapi.middleware.cors import CORSMiddleware
       app.add_middleware(
           CORSMiddleware,
           allow_origins=["*"],
           allow_methods=["*"],
           allow_headers=["*"],
       )
   - Atualize startup hook pra logar versão + modo atual:
       print(f"[Pulso API v{app.version}] startup completo. Modo: {modo_atual}")

3. /api/scripts/keepalive.md:
   Documento markdown explicando:
   - Por que Render free dorme após 15 min sem requisições
   - Solução: cron-job.org gratuito pingando /healthz a cada 10 min
   - Passo a passo:
     a) criar conta em https://cron-job.org
     b) criar novo cronjob
     c) URL: https://pulso-api.onrender.com/healthz (substituir pela URL real)
     d) Schedule: */10 * * * * (a cada 10 min)
     e) salvar e ativar
   - Ativar 1h antes da demo pra garantir que API está acordada

4. Atualize /api/README.md com seções:
   ## Rodando local
   (...)
   
   ## Deploy
   1. Push do diretório /api/ pro repo conectado ao Render
   2. Render auto-detecta render.yaml e deploya
   3. Aguardar status "Live" no dashboard
   4. URL pública: https://pulso-api.onrender.com (ou similar)
   5. Confirmar: curl https://pulso-api.onrender.com/healthz
   
   ## OpenAPI Spec (pra wxO)
   - URL: https://pulso-api.onrender.com/openapi.json
   - Salvar como pulso-openapi.json
   - Ver /docs/15-integracao-wxo-api.md para passo a passo de importação
   
   ## Keepalive
   Ver scripts/keepalive.md

5. Verifique que .gitignore tem *.db (NÃO commitar pulso.db local).

Critério de aceite:
1. render.yaml válido (YAML lint)
2. README atualizado com 4 seções acima
3. CORS funcionando local: curl -H "Origin: https://example.com" http://localhost:8000/healthz
   retorna headers Access-Control-Allow-Origin: *
4. keepalive.md claro o suficiente pra alguém leigo configurar o cronjob

NÃO faça push pro Render — eu vou fazer manualmente após revisar.
```

---

## Prompt 7 — Documentação de integração com wxO

```
Pré-requisito: Fase 6 concluída. API deployada no Render.

Crie /docs/15-integracao-wxo-api.md documentando o procedimento completo de
substituir a Camada 1 (knowledge) pela Camada 2 (tools OpenAPI):

Estrutura do documento:

# 15 — Integração API ↔ watsonx Orchestrate

## Pré-requisitos
- API live no Render: confirmar via curl /healthz
- OpenAPI spec acessível: https://<URL>/openapi.json
- Acesso ao agente_matchmaker no wxO

## Passo 1 — Baixar o OpenAPI spec
curl https://pulso-api.onrender.com/openapi.json > pulso-openapi.json

## Passo 2 — Importar no wxO Toolset
1. Abrir agente_matchmaker
2. Toolset → Add tool → Import from file
3. Upload pulso-openapi.json
4. Selecionar quais endpoints expor (recomendação mínima):
   - rank_volunteers (POST /matching/rank) ← crítico
   - list_voluntarios (GET /voluntarios)
   - list_demandas (GET /demandas)
   - get_voluntario_by_id (GET /voluntarios/{id})
   - get_demanda_by_id (GET /demandas/{id})
   - ativar_incidente (POST /sistema/incidente/ativar)
   - get_sistema_status (GET /sistema/status)
5. Done

## Passo 3 — Refinar descriptions das tools
Para cada tool importada, ajustar pra ser MAIS imperativa (o wxO usa pra decidir):
- rank_volunteers: "Use SEMPRE este endpoint quando precisar ranquear ou recomendar
  voluntários para uma demanda. Retorna ranking ordenado com score e justificativa."
- ativar_incidente: "Use quando o usuário pedir pra ativar modo crise / incidente.
  Muda o sistema para modo emergência e re-prioriza demandas."

## Passo 4 — Remover knowledge antigo (opcional mas recomendado)
Knowledge da Camada 1 pode confundir o agente agora que ele tem tools. Opções:
A) Remover voluntarios.txt do agente_matchmaker (mantém só nos agentes específicos)
B) Manter como fallback (RAG ainda útil pra perguntas exploratórias)

## Passo 5 — Atualizar instructions do matchmaker
Adicionar ao final das instructions:
"Você TEM ACESSO a tools que consultam dados em tempo real via API:
- list_voluntarios para listar/filtrar voluntários
- rank_volunteers para gerar rankings ranqueados
- get_sistema_status para saber o modo atual
SEMPRE prefira chamar tools ao invés de consultar knowledge quando disponíveis."

## Passo 6 — Smoke test
Save → Deploy o matchmaker. No Chat:

Teste A — Modo Paz:
"Modo PAZ. Demanda D-001. Quem você recomenda?"
Show Reasoning DEVE mostrar: chamada a rank_volunteers
Resposta DEVE incluir: V-005 Elisa em 1º com score 1.00

Teste B — Modo Crise:
"Ative modo crise para enchente em Cubatão (200 afetados, raio 15km).
Depois rankeie a demanda D-006."
Show Reasoning DEVE mostrar: 2 chamadas (ativar_incidente, depois rank_volunteers)
Resposta DEVE incluir: modo agora crise + V-013 Mariana score 1.00

## Troubleshooting
- "Tool not callable": API offline → checar Render dashboard, ping /healthz
- "operationId invalid": regenerar OpenAPI spec após corrigir endpoint, re-importar
- "Cold start timeout": ativar keepalive (ver scripts/keepalive.md)
- "Tool retorna mas agente não usa o resultado": refinar description da tool com
  linguagem mais imperativa

## Próximo passo
Camada 2 completa. Hora de gravar o vídeo demo (ver /docs/10-cronograma.md dia 5).

Critério de aceite:
- Documento criado seguindo estrutura acima
- Todos os comandos copy-paste sem placeholders genéricos (substituir <URL> pela URL real
  do Render quando souber)
```

---

# Como usar este plano

## Workflow recomendado

1. **Roda 1 prompt por vez** no Claude Code
2. **Valida o critério de aceite** antes de avançar
3. **Se falhar**: NÃO siga pro próximo. Debug com o Claude Code mesmo:
   `"O critério X falhou com erro Y. Investigue e corrija. Não modifique fases anteriores que estão funcionando."`
4. **Após cada fase passar**, commit no git com mensagem clara:
   `git commit -m "feat(api): fase N - <descrição>"`

## Checkpoints obrigatórios

| Após fase | O que verificar manualmente |
|---|---|
| 1 | Banco populado com 15 voluntários (sqlite3 query) |
| 4 | `validate_matching.py` retorna OK em todos 3 cenários |
| 5 | `pytest -v` 100% verde |
| 6 | render.yaml validado, CORS funcionando |
| 7 | Smoke test no wxO retorna Mariana score 1.00 chamando tool real |

## Quando NÃO usar este plano

- Se sobrar menos de 3h até a entrega: pula direto pra Fase 7 mantendo Camada 1 (knowledge)
- Se a Fase 4 (matching) der trabalho >1h: aceita versão simplificada (só skill match, sem prox/disp) — ainda demonstra o conceito
- Se Render der problema: tenta Railway como fallback (mesma render.yaml não funciona, mas o app FastAPI roda igual)

## Próximo passo após terminar

Volte aqui no Claude (chat) com o resultado da Fase 7 e a gente parte pra:
- Roteiro do vídeo demo (5 min, mostrando os 2 modos com tools reais)
- README final do repo principal (versão "vitrine")
- Checklist de submissão final
