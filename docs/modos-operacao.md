# Modos de Operacao

O Pulso opera em dois modos que alteram o comportamento do algoritmo de matching
e o tom das comunicacoes.

## Modo PAZ (rotina)

Modo padrao do sistema. Otimiza o match preciso de habilidades para demandas
rotineiras de ONGs e instituicoes.

**Pesos**: skill 50%, proximidade 20%, disponibilidade 30%
**Top N**: 5 voluntarios
**Tom de comunicacao**: acolhedor, sem pressa

**Exemplo**: ONG precisa de voluntarios para reforco escolar aos sabados.
O sistema prioriza quem tem skills de ensino, mesmo que more um pouco mais longe.

## Modo CRISE (emergencia)

Ativado quando ha desastre ou situacao de emergencia. Prioriza voluntarios
proximos geograficamente e com disponibilidade imediata.

**Pesos**: skill 30%, proximidade 50%, disponibilidade 20%
**Top N**: 10 voluntarios
**Tom de comunicacao**: direto, urgente, sem floreio

**Ativacao**:
1. Comando explicito via `POST /sistema/incidente/ativar`
2. Override automatico quando demanda tem `urgencia="emergencia"`

**Payload de ativacao**:
```json
{
  "cidade": "Cubatao",
  "tipo_incidente": "enchente",
  "raio_km": 15,
  "afetados_estimados": 200,
  "ativado_por": "Defesa Civil"
}
```

**Exemplo**: Enchente em Cubatao. O sistema convoca os 10 voluntarios mais
proximos (Santos, Sao Vicente, Cubatao), mesmo que o match de skill nao seja
perfeito — em emergencia, presenca importa mais que especializacao.

## Alternancia

O modo do sistema e global e afeta todas as operacoes de matching. O status
atual pode ser consultado via `GET /sistema/status`.

Em cenarios reais, a alternancia seria feita pela Defesa Civil ou gestor
da plataforma, nao pelo voluntario.
