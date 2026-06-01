Gera e envia um resumo de tudo que aconteceu no Slack no dia anterior.

## Passos

1. Calcule a data de ontem no formato `YYYY-MM-DD` (hoje é sempre a data atual do sistema).

2. Use `slack_search_public_and_private` com o parâmetro `query` contendo `after:ONTEM before:HOJE` (substituindo pelas datas reais) para buscar todas as mensagens de ontem em todos os canais. Faça buscas separadas por tipo se necessário:
   - `"* after:YYYY-MM-DD before:YYYY-MM-DD"` (wildcard para pegar tudo)
   - Use `sort: "timestamp"` e `sort_dir: "asc"`
   - Itere com `cursor` até esgotar os resultados
   - Inclua `channel_types: "public_channel,private_channel,mpim,im"`
   - Use `include_bots: false`
   - Use `limit: 20` por chamada

3. Agrupe as mensagens por canal. Para cada canal com atividade relevante:
   - Leia as mensagens com `slack_read_channel` usando os timestamps `oldest` e `latest` do dia anterior
   - Identifique os tópicos principais discutidos
   - Capture decisões tomadas, problemas levantados e perguntas em aberto
   - Anote menções importantes e menções a pessoas chave

4. Monte um resumo estruturado em português com:
   - **Data**: dia resumido
   - **Visão geral**: 2-3 frases sobre o dia
   - **Por canal**: para cada canal com atividade relevante:
     - Nome do canal
     - Principais tópicos (bullet points concisos)
     - Decisões ou encaminhamentos (se houver)
     - Perguntas em aberto (se houver)
   - **Destaques do dia**: top 3 assuntos mais importantes do dia
   - **Para acompanhar**: itens que precisam de atenção ou resposta

5. Envie o resumo como mensagem DM para o usuário `U0AKBH5SL3F` via `slack_send_message`:
   - Use formatação markdown clara
   - Inclua o cabeçalho: `📋 *Resumo do Slack — DD/MM/YYYY*`
   - Limite o total a algo legível (seja conciso, não copie mensagens inteiras)
   - Se não houver atividade relevante no dia, envie uma mensagem curta informando isso

## Notas

- Ignore mensagens automáticas de bots e integrações a menos que contenham informação relevante
- Priorize canais com mais atividade e discussões com thread
- Se um canal tiver mais de 20 mensagens, use `slack_read_thread` nos threads mais ativos para capturar o contexto completo
- O horário de envio do resumo é pela manhã (8h BRT), referente ao dia anterior completo
