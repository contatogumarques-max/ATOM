Lê todas as mensagens do Slack do dia anterior e envia um resumo por DM para o usuário U0AKBH5SL3F.

## Passos

1. Calcule a data de ontem no formato `YYYY-MM-DD`.

2. Use `slack_search_public_and_private` com os seguintes parâmetros para buscar todas as mensagens do dia anterior:
   - `query`: `after:ONTEM before:HOJE` (substitua ONTEM e HOJE pelas datas calculadas)
   - `sort`: `timestamp`
   - `sort_dir`: `asc`
   - `limit`: 20
   - `include_bots`: false
   - `include_context`: false
   - `channel_types`: `public_channel,private_channel,mpim,im`
   - Pagine com `cursor` até obter todos os resultados (repita até não haver mais páginas)

3. Agrupe as mensagens por canal. Para cada canal com atividade:
   - Nome do canal
   - Número de mensagens
   - Principais tópicos discutidos (resumo)
   - Decisões ou ações importantes mencionadas
   - Links ou arquivos compartilhados relevantes

4. Identifique:
   - Mensagens direcionadas ao usuário U0AKBH5SL3F (menções com `<@U0AKBH5SL3F>`)
   - Mensagens que requerem resposta ou ação
   - Assuntos urgentes ou com prazo

5. Monte o resumo em português no seguinte formato:

```
📋 *Resumo do Slack — [DIA DA SEMANA], [DD/MM/YYYY]*

*Atividade geral:* X mensagens em Y canais

---
*📣 Canais ativos:*

*#nome-do-canal* (N msgs)
> Resumo do que foi discutido. Decisões tomadas, se houver.

[repetir para cada canal]

---
*🔔 Menções a você:*
[Listar cada mensagem que mencionou @U0AKBH5SL3F com contexto]

---
*✅ Ações pendentes identificadas:*
[Lista de itens que parecem requerer resposta ou ação, com canal de origem]

---
*📎 Links e arquivos compartilhados:*
[Lista de links/arquivos relevantes, se houver]

---
_Resumo automático gerado às HH:MM do dia DD/MM/YYYY._
```

6. Se não houver nenhuma mensagem no dia anterior, envie: `📋 *Resumo do Slack — [data]* \n\nNenhuma atividade registrada no dia anterior.`

7. Envie o resumo como DM para `U0AKBH5SL3F` usando `slack_send_message` com `channel_id: U0AKBH5SL3F`.
