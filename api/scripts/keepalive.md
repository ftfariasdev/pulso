# Keepalive — Evitando Cold Start no Render Free

## Por que isso e necessario

O Render no plano gratuito "adormece" o servico apos 15 minutos sem nenhuma requisicao.
Quando uma nova requisicao chega, o servico precisa "acordar" (cold start), o que leva
de 30 a 60 segundos. Isso pode causar timeout na primeira chamada do wxO.

## Solucao: Cron-Job.org

Usar o servico gratuito cron-job.org para pingar o endpoint /healthz a cada 10 minutos.

### Passo a passo

1. Acesse https://cron-job.org e crie uma conta gratuita
2. Clique em "Create cronjob"
3. Configure:
   - **Title**: Pulso API Keepalive
   - **URL**: `https://pulso-api.onrender.com/healthz` (substitua pela URL real do seu deploy)
   - **Schedule**: Every 10 minutes (`*/10 * * * *`)
   - **Request method**: GET
   - **Request timeout**: 30 seconds
4. Clique em "Create" para salvar e ativar

### Antes da demo

Ative o cronjob pelo menos 1 hora antes da demonstracao para garantir que a API
esteja "acordada" e respondendo rapidamente.

### Verificando

Apos configurar, acesse o dashboard do cron-job.org para ver o historico de execucoes.
Todas devem retornar status 200.
