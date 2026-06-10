Lê todas as mensagens do Slack do dia anterior e envia um resumo via DM para Gustavo Marques (U0AKBH5SL3F).

## Configuração

- **Destinatário:** Gustavo Marques — Slack user ID `U0AKBH5SL3F`
- **Período:** dia anterior completo (00:00 às 23:59 no fuso horário America/Sao_Paulo)

## Passos

1. Calcule a data de ontem no fuso `America/Sao_Paulo` e converta para timestamps Unix (início e fim do dia).

2. Use `slack_search_channels` para listar todos os canais públicos e privados acessíveis.

3. Para cada canal encontrado, use `slack_read_channel` passando `oldest` e `latest` com os timestamps do dia anterior para buscar mensagens. Use `response_format: "concise"` e `limit: 100`. Ignore canais sem mensagens.

4. Para threads relevantes (mensagens com replies), use `slack_read_thread` para obter o conteúdo completo das discussões importantes.

5. Analise e sintetize o conteúdo coletado, organizando por canal. Para cada canal com atividade, identifique:
   - Principais decisões ou anúncios
   - Perguntas ou problemas levantados e se foram resolvidos
   - Ações pendentes ou follow-ups necessários
   - Compartilhamento de arquivos, links ou recursos importantes

6. Monte o resumo em português (pt-BR) com o seguinte formato:

```
📋 *Resumo do Slack — [DATA DD/MM/YYYY]*

[Para cada canal com atividade:]
*#nome-do-canal* — X mensagens
• Ponto principal 1
• Ponto principal 2
[...]

💬 *Threads em destaque:*
• [thread relevante]: resumo rápido

✅ *Ações e follow-ups identificados:*
• [ação] — responsável (se identificável)

_Resumo gerado automaticamente às [HORA] de [DATA]._
```

7. Se nenhum canal tiver atividade no dia anterior, envie: `📋 *Resumo do Slack — [DATA]* \n\nNenhuma atividade encontrada nos canais do dia anterior.`

8. Envie o resumo como DM usando `slack_send_message` com `channel_id: "U0AKBH5SL3F"`.
