Gera um resumo completo de tudo que aconteceu no Slack no dia anterior e envia como DM para Gustavo (user ID: U0AKBH5SL3F).

## Passos

1. Calcule a data de ontem e hoje no formato YYYY-MM-DD com base na data atual do sistema.
2. Use `slack_search_public_and_private` com `after:ONTEM before:HOJE` para buscar todas as mensagens do dia anterior em todos os canais (públicos, privados, DMs e group DMs). Faça múltiplas buscas se necessário para cobrir diferentes canais e tópicos.
3. Para cada canal com atividade, leia as mensagens usando `slack_read_channel` com os timestamps do dia anterior para obter mais contexto.
4. Para threads com muitas respostas (mais de 3 replies), use `slack_read_thread` para obter o conteúdo completo.
5. Analise e sintetize as informações por canal, identificando:
   - Principais discussões e tópicos abordados
   - Decisões tomadas
   - Action items e tarefas mencionadas
   - Problemas ou alertas reportados
   - Informações importantes compartilhadas
6. Envie o resumo como DM para U0AKBH5SL3F usando `slack_send_message` com o seguinte formato:

```
📋 *Resumo do Slack — [DATA DE ONTEM ex: 11/06/2026]*

[Para cada canal com atividade relevante, ordenado por volume de discussão:]

*#nome-do-canal*
• [Ponto principal 1]
• [Ponto principal 2]
• [Decisão ou action item, se houver]

---
*📊 Visão Geral do Dia*
• Canais ativos: X
• Mensagens (aprox.): X
• Principais temas: [lista dos 3-5 temas mais relevantes do dia]

_Resumo gerado automaticamente pelo Claude_
```

Se não houver mensagens no dia anterior (final de semana, feriado, etc.), envie uma mensagem simples informando que não houve atividade.
