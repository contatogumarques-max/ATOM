Gera e envia um resumo diário de tudo que aconteceu no Slack no dia anterior, via DM para o usuário.

## Destinatário

**Slack user ID:** `U0AKBH5SL3F`

## Passos

1. Calcule o intervalo de tempo do dia anterior completo (00:00:00 até 23:59:59, horário de Brasília = UTC-3). Converta para Unix timestamps.

2. Use `slack_search_public_and_private` com os filtros de data (`after` e `before`) para buscar mensagens do dia anterior. Faça buscas por canal usando `in:` para os canais mais relevantes, ou use uma query ampla como `*` com filtros de data. Inclua todos os tipos: `public_channel,private_channel,mpim,im`. Exclua bots (`include_bots: false`).

3. Agrupe as mensagens por canal. Para cada canal com atividade relevante, identifique:
   - Principais tópicos discutidos
   - Decisões tomadas
   - Tarefas ou ações mencionadas
   - Anúncios importantes
   - Perguntas em aberto (sem resposta conclusiva)

4. Descarte mensagens triviais (ex: "ok", "👍", check-ins automáticos, notificações de sistema).

5. Monte o resumo no seguinte formato em Markdown para o Slack:

```
*📋 Resumo do Slack — [DIA DA SEMANA], [DD/MM/YYYY]*

Aqui está o que aconteceu ontem nos canais:

*#nome-do-canal*
• [ponto 1]
• [ponto 2]

*#outro-canal*
• [ponto 1]

---
_[X] mensagens em [Y] canais · Gerado automaticamente às [HH:MM] BRT_
```

6. Se não houver atividade relevante no dia anterior, envie uma mensagem informando que foi um dia tranquilo.

7. Use `slack_send_message` com `channel_id: U0AKBH5SL3F` para enviar o resumo como DM.
