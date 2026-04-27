# Jornadas do Usuario

## Jornada 1 — Maria se cadastra como voluntaria

```
Maria: Oi, quero ajudar!

Pulso: Que bom! Como e seu nome e em qual cidade voce mora?

Maria: Maria Silva, de Santos.

Pulso: Prazer, Maria! Me conta um pouco sobre voce — o que faz,
       experiencias que marcaram...

Maria: Sou enfermeira ha 8 anos. Cuidei da minha avo com Alzheimer
       por 3 anos. Falo ingles fluente.

Pulso: Experiencia valiosa! Voce tem carro? E quais dias consegue
       dedicar?

Maria: Tenho carro. Fins de semana geralmente.

Pulso: Qual seu email?

Maria: maria@email.com

Pulso: Confere? Enfermeira, experiencia com cuidado de idosos e
       pessoa doente, ingles, tem carro, fins de semana, Santos.

Maria: Isso!

-> Cadastro criado: V-042
-> Skills extraidas: enfermagem, cuidado_idosos, cuidado_pessoa_doente,
   ingles, paciencia, empatia
```

**Ponto-chave**: skills como `cuidado_idosos` e `paciencia` foram inferidas
da historia, nao declaradas explicitamente.

## Jornada 2 — ONG registra uma demanda

```
ONG Refazer: Precisamos de 3 voluntarios para acompanhar idosos
             em visitas ao medico, sabados de manha, aqui em Santos.

Pulso: Entendi. Isso e rotineiro ou tem prazo?

ONG: E continuo, sem pressa.

Pulso: Classifico como: "Acompanhamento de idosos", Santos,
       urgencia rotina, skills: cuidado_idosos + empatia,
       3 vagas. Confirma?

ONG: Sim!

-> Demanda criada: D-015
-> Skills: cuidado_idosos, empatia
-> Urgencia: rotina
```

## Jornada 3 — Matching e convocacao (modo PAZ)

```
Matchmaker recebe D-015 (rotina, Santos, cuidado_idosos + empatia)

Ranking (modo PAZ — skill 50%, prox 20%, disp 30%):
1. V-042 Maria Silva  — score 0.92 (skill perfeita, mesma cidade, fim_semana)
2. V-018 Joao Santos  — score 0.78
3. V-023 Ana Lima     — score 0.71
4. V-031 Pedro Costa  — score 0.65
5. V-045 Lucia Ramos  — score 0.58

Comunicador envia 5 emails com template PAZ:

  "Oi Maria, a Casa de Apoio Refazer esta procurando voluntarios
   para acompanhar idosos em Santos. Sua experiencia em enfermagem
   e cuidado de idosos combina perfeitamente..."
```

## Jornada 4 — Emergencia (modo CRISE)

```
Defesa Civil: Ativar incidente — enchente em Cubatao, 200 afetados.

-> Sistema muda para MODO CRISE
-> Pesos: proximidade 50%, skill 30%, disp 20%
-> Top N: 10

Ranking para D-006 (emergencia, Cubatao, primeiros_socorros):
1. V-013 Mariana Oliveira — score 1.00 (Cubatao, imediata, skill match)
2. V-007 Carlos Santos   — score 0.85 (Santos, imediata)
...ate 10 voluntarios

Comunicador envia 10 mensagens com template CRISE:

  "SOS Cubatao — enchente ativa. Precisamos de voce nas proximas horas.
   Confirme se pode ajudar."
```
