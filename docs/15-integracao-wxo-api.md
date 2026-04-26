# 15 — Integracao API <-> watsonx Orchestrate

## Pre-requisitos

- API live no Render: confirmar via `curl https://pulso-api.onrender.com/healthz`
- OpenAPI spec acessivel: `https://pulso-api.onrender.com/openapi.json`
- Acesso ao agente_matchmaker no wxO

## Passo 1 — Baixar o OpenAPI spec

```bash
curl https://pulso-api.onrender.com/openapi.json > pulso-openapi.json
```

## Passo 2 — Importar no wxO Toolset

1. Abrir agente_matchmaker
2. Toolset -> Add tool -> Import from file
3. Upload `pulso-openapi.json`
4. Selecionar quais endpoints expor (recomendacao minima):
   - `rank_volunteers` (POST /matching/rank) — critico
   - `list_voluntarios` (GET /voluntarios)
   - `list_demandas` (GET /demandas)
   - `get_voluntario_by_id` (GET /voluntarios/{id})
   - `get_demanda_by_id` (GET /demandas/{id})
   - `ativar_incidente` (POST /sistema/incidente/ativar)
   - `get_sistema_status` (GET /sistema/status)
5. Done

## Passo 3 — Refinar descriptions das tools

Para cada tool importada, ajustar pra ser MAIS imperativa (o wxO usa pra decidir):

- **rank_volunteers**: "Use SEMPRE este endpoint quando precisar ranquear ou recomendar voluntarios para uma demanda. Retorna ranking ordenado com score e justificativa."
- **ativar_incidente**: "Use quando o usuario pedir pra ativar modo crise / incidente. Muda o sistema para modo emergencia e re-prioriza demandas."
- **list_voluntarios**: "Use para listar ou filtrar voluntarios por skill, cidade, disponibilidade ou status."
- **get_sistema_status**: "Use para verificar o modo atual do sistema (paz ou crise) e detalhes do incidente ativo."

## Passo 4 — Remover knowledge antigo (opcional mas recomendado)

Knowledge da Camada 1 pode confundir o agente agora que ele tem tools. Opcoes:

A) Remover voluntarios.txt do agente_matchmaker (mantem so nos agentes especificos)
B) Manter como fallback (RAG ainda util pra perguntas exploratorias)

## Passo 5 — Atualizar instructions do matchmaker

Adicionar ao final das instructions:

```
Voce TEM ACESSO a tools que consultam dados em tempo real via API:
- list_voluntarios para listar/filtrar voluntarios
- rank_volunteers para gerar rankings ranqueados
- get_sistema_status para saber o modo atual
SEMPRE prefira chamar tools ao inves de consultar knowledge quando disponiveis.
```

## Passo 6 — Smoke test

Save -> Deploy o matchmaker. No Chat:

### Teste A — Modo Paz

```
Modo PAZ. Demanda D-001. Quem voce recomenda?
```

Show Reasoning DEVE mostrar: chamada a `rank_volunteers`
Resposta DEVE incluir: V-005 Elisa em 1o com score 1.00

### Teste B — Modo Crise

```
Ative modo crise para enchente em Cubatao (200 afetados, raio 15km).
Depois rankeie a demanda D-006.
```

Show Reasoning DEVE mostrar: 2 chamadas (`ativar_incidente`, depois `rank_volunteers`)
Resposta DEVE incluir: modo agora crise + V-013 Mariana score 1.00

## Troubleshooting

- **"Tool not callable"**: API offline -> checar Render dashboard, ping /healthz
- **"operationId invalid"**: regenerar OpenAPI spec apos corrigir endpoint, re-importar
- **"Cold start timeout"**: ativar keepalive (ver `scripts/keepalive.md`)
- **"Tool retorna mas agente nao usa o resultado"**: refinar description da tool com linguagem mais imperativa

## Proximo passo

Camada 2 completa. Hora de gravar o video demo (ver /docs/10-cronograma.md dia 5).
