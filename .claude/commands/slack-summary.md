Gera e envia um resumo executivo de tudo que aconteceu no Slack no dia anterior, entregue como DM para o usuário.

## Configuração

- **Destinatário**: `U0AKBH5SL3F` (DM direto para o usuário)
- **Período**: ontem, do início ao fim do dia (horário de Brasília, UTC-3)
- **Canais**: todos os canais públicos e privados acessíveis

## Passos

1. Calcule as datas de ontem em BRT (UTC-3):
   - Início: `YYYY-MM-DD 00:00` de ontem em BRT
   - Fim: `YYYY-MM-DD 23:59` de ontem em BRT
   - Converta para timestamps Unix para filtrar as buscas

2. Use `slack_search_public_and_private` com `after` e `before` (timestamps Unix de ontem) para buscar mensagens de todos os canais. Faça buscas temáticas variadas para garantir cobertura ampla:
   - Busca geral: `* after:YYYY-MM-DD before:YYYY-MM-DD` (data de ontem)
   - Repita com termos como `decisão`, `urgente`, `alerta`, `reunião`, `prazo`, `aprovado`, `cancelado`, `lançamento`
   - Use `sort="timestamp"` e `include_bots=false`
   - Agrupe resultados por canal

3. Para cada canal que teve atividade significativa (mais de 2 mensagens), use `slack_read_channel` com os parâmetros `oldest` e `latest` correspondentes ao período de ontem para ler o histórico completo (até 100 mensagens).

4. Analise o conteúdo de todos os canais e identifique:
   - **Decisões tomadas**: aprovações, definições, mudanças de plano
   - **Itens de ação**: tarefas atribuídas, prazos mencionados, responsáveis
   - **Alertas e urgências**: problemas, bugs, incidentes, bloqueios
   - **Anúncios importantes**: novidades, lançamentos, comunicados
   - **Métricas e números**: KPIs, resultados, metas citadas
   - **Discussões relevantes**: tópicos com muita participação ou debate

5. Compile o resumo e envie via `slack_send_message` para o canal `U0AKBH5SL3F` com a seguinte estrutura:

```
📋 *Resumo do Slack — [DIA DA SEMANA], [DD/MM/YYYY]*

> _Cobertura: [N] canais · [N] mensagens analisadas_

---

🔴 *URGENTES / ALERTAS*
• [item] — #canal

✅ *DECISÕES TOMADAS*
• [decisão] — #canal

📌 *ITENS DE AÇÃO*
• [tarefa] → @responsável (prazo: DD/MM) — #canal

📢 *ANÚNCIOS E NOVIDADES*
• [anúncio] — #canal

💬 *PRINCIPAIS DISCUSSÕES*
• *#canal*: [resumo do tema discutido em 1-2 linhas]

📊 *NÚMEROS E MÉTRICAS CITADOS*
• [métrica/número] — #canal

---
_Gerado automaticamente às [HH:MM] BRT. Período: [DD/MM] 00:00–23:59 BRT._
```

6. Se não houver atividade em alguma seção, omita essa seção do resumo.
7. Se não houver nenhuma mensagem de ontem, envie uma mensagem simples informando que não houve atividade registrada no período.
