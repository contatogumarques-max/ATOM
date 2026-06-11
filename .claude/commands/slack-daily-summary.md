Gera um resumo de tudo que aconteceu no Slack no dia anterior e envia como mensagem direta para Gustavo (user ID: U0AKBH5SL3F).

## Passos

1. Determine a data de ontem com base na data atual do sistema (formato: YYYY-MM-DD).

2. Liste os canais ativos usando `slack_search_channels` com queries amplas (ex: `""`, `"geral"`, `"time"`, `"eng"`) para mapear os principais canais do workspace. Repita com diferentes termos para cobrir bem o workspace.

3. Para cada canal encontrado, use `slack_read_channel` com:
   - `oldest`: timestamp Unix do início de ontem (YYYY-MM-DD 00:00:00 BRT = YYYY-MM-DD 03:00:00 UTC)
   - `latest`: timestamp Unix do fim de ontem (YYYY-MM-DD 23:59:59 BRT = YYYY-MM-DD+1 02:59:59 UTC)
   - `limit`: 100
   - `response_format`: `concise`
   
   Se `oldest`/`latest` não filtrarem corretamente, use `slack_search_public_and_private` com `query: "after:YYYY-MM-DD before:YYYY-MM-DD+1 in:#nome-canal"`.

4. Complemente com uma busca geral em todos os canais:
   - `slack_search_public_and_private` com `query: "after:YYYY-MM-DD"`, `before` = timestamp do fim de ontem, `channel_types: "public_channel,private_channel,mpim"`, `sort: "timestamp"`, paginando até cobrir todos os resultados.

5. Agrupe todas as mensagens por canal. Ignore mensagens de bots automatizados sem conteúdo relevante.

6. Para cada canal com atividade, identifique:
   - Tópicos e discussões principais
   - Decisões tomadas
   - Itens de ação ou tarefas mencionadas
   - Problemas, alertas ou bloqueios levantados
   - Anúncios e novidades importantes

7. Envie o resumo via `slack_send_message` para o user ID `U0AKBH5SL3F` no seguinte formato:

```
*📋 Resumo do Slack — DD/MM/YYYY*

*Destaques do dia*
[2-4 bullets com os assuntos mais relevantes do dia]

━━━━━━━━━━━━━━━━━━━━━━

*Por Canal*

*#nome-canal*
[resumo objetivo do que foi discutido]

*#nome-canal-2*
[resumo objetivo do que foi discutido]

[... demais canais com atividade ...]

━━━━━━━━━━━━━━━━━━━━━━

*⚡ Itens de Ação*
• [ação] — @responsável (se mencionado)
[ou "Nenhum item de ação identificado." se não houver]

_Gerado automaticamente às HH:MM (horário de Brasília)_
```

Se não houver nenhuma mensagem no dia anterior (ex: fim de semana ou feriado), envie:

```
*📋 Resumo do Slack — DD/MM/YYYY*

Nenhuma mensagem encontrada ontem. Pode ter sido feriado ou fim de semana. 🌴
```
