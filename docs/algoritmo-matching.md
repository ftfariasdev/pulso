# Algoritmo de Matching

## Formula

Para cada voluntario ativo, o score e calculado como:

```
score = w_skill * match_skill + w_prox * score_prox + w_disp * match_disp
```

## Pesos por modo

| Componente | Modo PAZ | Modo CRISE |
|---|---|---|
| w_skill (habilidades) | 0.5 | 0.3 |
| w_prox (proximidade) | 0.2 | 0.5 |
| w_disp (disponibilidade) | 0.3 | 0.2 |
| Top N retornados | 5 | 10 |

## Componentes

### match_skill

Interseccao entre skills do voluntario e skills requeridas pela demanda:

```
match_skill = |skills_voluntario ∩ skills_requeridas| / |skills_requeridas|
```

### score_prox

Baseado na relacao geografica entre voluntario e demanda:

- **1.0** — mesma cidade
- **0.7** — cidade vizinha (mapa de adjacencia)
- **0.1** — caso contrario

Mapa de cidades vizinhas:
- Sao Paulo <-> Guarulhos, Santo Andre, Sao Caetano, Osasco
- Cubatao <-> Santos, Sao Vicente, Sao Caetano
- Santos <-> Sao Vicente, Cubatao, Guaruja
- Campinas <-> Valinhos, Sumare, Hortolandia

### match_disp

Matriz de compatibilidade entre disponibilidade do voluntario e urgencia da demanda:

| Disponibilidade / Urgencia | rotina | urgente | emergencia |
|---|---|---|---|
| imediata | 1.0 | 1.0 | 1.0 |
| flexivel | 0.8 | 0.8 | 0.8 |
| semana | 0.6 | 0.6 | 0.3 |
| fim_semana | 0.6 | 0.3 | 0.2 |

## Filtros

- Voluntarios com `status="ocupado"` sao excluidos (score = 0)
- Em modo CRISE com `urgencia="emergencia"`, o modo e forcado automaticamente

## Saida

O endpoint `POST /matching/rank` retorna para cada voluntario:

```json
{
  "voluntario_id": "V-005",
  "nome": "Elisa Nakamura",
  "score": 0.87,
  "componentes": {
    "match_skill": 1.0,
    "score_prox": 0.7,
    "match_disp": 0.8
  },
  "justificativa": "Skill perfeita (1.0); cidade vizinha (0.7); disponibilidade flexivel parcialmente compativel (0.8)"
}
```
