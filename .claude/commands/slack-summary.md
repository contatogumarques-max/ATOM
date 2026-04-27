Gera um resumo completo de tudo que aconteceu no Slack no dia anterior e envia ao usuário via mensagem direta.

## Passos

1. Calcule a data de ontem no formato `YYYY-MM-DD` (ex: se hoje é 2026-04-27, ontem é 2026-04-26).

2. Use `slack_search_public_and_private` com a query `after:YYYY-MM-DD-1 before:YYYY-MM-DD` (substituindo pelas datas reais) para buscar todas as mensagens enviadas ontem em todos os canais públicos e privados acessíveis ao bot.

3. Se a busca retornar muitos resultados, faça buscas adicionais por canal usando `slack_read_channel` nos canais mais ativos para capturar contexto completo das threads.

4. Para threads relevantes, use `slack_read_thread` para obter o conteúdo completo da discussão.

5. Analise todas as mensagens e organize por canal. Para cada canal ativo, identifique:
   - Principais tópicos discutidos
   - Decisões tomadas ou aprovadas
   - Action items e tarefas mencionadas (especialmente com @menções)
   - Avisos importantes ou urgências
   - Links ou materiais compartilhados relevantes
   - Perguntas sem resposta

6. Monte um resumo estruturado em português com:
   - **Cabeçalho**: "📋 Resumo do Slack – [DIA DA SEMANA], [DD/MM/YYYY]"
   - **Destaques do Dia**: 3-5 pontos mais importantes de toda a empresa
   - **Por Canal**: Para cada canal com atividade relevante, um parágrafo curto com os principais assuntos
   - **Action Items**: Lista consolidada de tarefas e pendências identificadas
   - **Para Acompanhar**: Perguntas abertas ou discussões sem conclusão
   - **Rodapé**: "Gerado automaticamente às HH:MM de DD/MM/YYYY"

7. Use `slack_send_message` para enviar o resumo ao canal ou usuário definido na variável de ambiente `SLACK_SUMMARY_DESTINATION` (ID de canal como `C123456` ou ID de usuário para DM como `U123456`).

## Regras

- Se não houver mensagens relevantes (fim de semana, feriado), envie uma mensagem curta informando que não houve atividade significativa.
- Mantenha o resumo objetivo e acionável — foco em decisões, ações e informações importantes, não em conversas informais.
- Nunca inclua conteúdo sensível como senhas, tokens ou dados pessoais no resumo.
- Limite cada seção de canal a no máximo 3-4 frases para manter o resumo legível.
