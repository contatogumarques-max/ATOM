Gera e envia um resumo de tudo que aconteceu no Slack no dia anterior, como uma DM para Gustavo (user_id: U0AKBH5SL3F).

## Passos

1. Calcule a data de ontem no fuso horário de Brasília (BRT = UTC-3). Use `date -d 'yesterday' '+%Y-%m-%d'` como referência.

2. Busque mensagens de ontem em **todos os canais públicos e privados** usando `slack_search_public_and_private` com o filtro `on:YYYY-MM-DD` (data de ontem). Faça múltiplas buscas por categorias para cobrir tudo:
   - Mensagens gerais: query `* on:YYYY-MM-DD` (caractere curinga)
   - Decisões e ações: query `decisão OR decision OR aprovado OR aprovada OR definido on:YYYY-MM-DD`
   - Bugs e incidentes: query `bug OR erro OR error OR incidente OR urgente on:YYYY-MM-DD`
   - Novidades e anúncios: query `anuncio OR lançamento OR release OR novo OR feature on:YYYY-MM-DD`
   - Também tente buscar por cada canal principal separadamente se necessário

3. Agrupe as mensagens por canal e identifique:
   - Principais tópicos discutidos em cada canal
   - Decisões tomadas
   - Ações definidas / tarefas atribuídas
   - Alertas, bugs ou incidentes reportados
   - Anúncios ou novidades relevantes
   - Perguntas sem resposta (se houver)

4. Produza um resumo estruturado e envie como DM para o usuário `U0AKBH5SL3F` usando `slack_send_message` com `channel_id: U0AKBH5SL3F`.

## Formato da mensagem

```
📋 *Resumo do Slack — [DIA DA SEMANA], [DD/MM/YYYY]*

[Se não houve atividade relevante, informe isso de forma amigável.]

[Para cada canal com atividade, um bloco como:]

*#nome-do-canal*
• Tópico 1: descrição breve
• Tópico 2: descrição breve
• ✅ Decisão: [o que foi decidido]
• 🔴 Alerta: [se houver algo urgente]

---

*Destaques do dia:*
• [2-4 pontos mais importantes de todo o Slack]

_Resumo gerado automaticamente às [HH:MM] BRT_
```

## Regras

- Seja conciso mas completo — o objetivo é que Gustavo possa se atualizar rapidamente
- Priorize conteúdo humano (não mensagens de bots ou notificações automáticas), use `include_bots: false`
- Se um canal não teve atividade relevante, omita-o do resumo
- Mantenha o tom profissional e direto
- Se não encontrar mensagens para o dia anterior, informe e tente buscar com filtros mais amplos
