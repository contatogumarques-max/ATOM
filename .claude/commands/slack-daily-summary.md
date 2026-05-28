Gera e envia um resumo diário de tudo que aconteceu no Slack no dia anterior.

## Destinatário

- **Usuário:** Gustavo Marques
- **Slack User ID:** `U0AKBH5SL3F`

## Passos

1. Calcule a data de ontem no fuso horário de Brasília (BRT = UTC-3). Formate como `YYYY-MM-DD`.

2. Use `slack_search_public_and_private` com o filtro `after:YYYY-MM-DD before:YYYY-MM-DD` (substituindo pelas datas corretas — use `after` = dois dias atrás e `before` = hoje, ou equivalente ao dia anterior completo) para buscar mensagens de ontem em todos os canais. Faça buscas com query `*` ou `after:YYYY-MM-DD` para capturar todo o conteúdo. Se necessário, pagine com `cursor` para cobrir mais resultados.

3. Agrupe as mensagens por canal. Para cada canal relevante (ignore canais com apenas 1 mensagem de bot), colete:
   - Nome do canal
   - Principais tópicos discutidos
   - Decisões tomadas
   - Problemas levantados
   - Links ou arquivos importantes compartilhados
   - Menções importantes (@here, @channel, menções a pessoas-chave)

4. Monte o resumo em português, estruturado assim:

```
📅 *Resumo do Slack — {data de ontem em DD/MM/YYYY}*

{Para cada canal com atividade relevante:}
*#{nome-do-canal}*
• [ponto principal 1]
• [ponto principal 2]
• [decisões / ações / alertas, se houver]

{Se nada de relevante aconteceu em alguma categoria:}
_Nenhuma atividade relevante nos demais canais._

---
_Gerado automaticamente às {hora atual BRT}_
```

5. Envie o resumo como DM para o usuário `U0AKBH5SL3F` usando `slack_send_message` com `channel_id: "U0AKBH5SL3F"`.

## Regras

- Seja conciso: máximo 3 bullets por canal, foco no que importa para um gestor de TA/RH.
- Ignore mensagens de bots, notificações automáticas e mensagens triviais ("ok", "👍", etc).
- Se um canal não teve atividade relevante, omita-o do resumo.
- Se o dia anterior foi sábado ou domingo, inclua o final de semana completo.
- Sempre envie a mensagem, mesmo que o dia tenha sido tranquilo (informe que foi um dia calmo).
