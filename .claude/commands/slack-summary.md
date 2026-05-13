Lê todas as mensagens do Slack do dia anterior e envia um resumo por DM para o usuário.

## Destinatário

Enviar o resumo por DM para o usuário com ID `U0AKBH5SL3F`.

## Canais a Monitorar

| Canal | ID |
|---|---|
| #comunicados | C01H6FPUDB6 |
| #familia-atom | C01GKHKCSJ3 |
| #the-wolf-of-atom | C01KXND95BN |
| #new-clients-atom | C08BE37P2R3 |
| #comercial-brasil | C0A84764TDL |
| #deals-brasil | C0AQEDL3HS4 |
| #marketing | C02TC8DS9UN |
| #tech-leadership | C036RHG0CFQ |
| #data | C04CQS3DD4P |
| #atom-id-sync | C0ATKDG0CE5 |
| #inbound_bot | C0ATJ738SCT |
| #alertas-crm | C0AT3A3M5DK |
| #produto-oficial-feedback | C0A4KL743NU |
| #implementação-tickets | C0AJTE60886 |
| #leads-partners | C09GBSV391P |
| #facturacion | C020Z3GUXJ7 |
| #soporte-bots | C03UWTQSPRD |

## Passos

1. Calcule os timestamps Unix do dia anterior:
   - `oldest` = início do dia anterior às 00:00:00 (horário de Brasília, UTC-3)
   - `latest` = fim do dia anterior às 23:59:59 (horário de Brasília, UTC-3)

2. Para cada canal da lista acima, use `slack_read_channel` com os parâmetros `oldest` e `latest` calculados e `limit: 100` para buscar todas as mensagens do dia anterior. Se um canal não tiver mensagens, anote como "sem atividade".

3. Consolide todas as mensagens lidas e produza um resumo em **português** com o seguinte formato:

```
📋 *Resumo do Slack — <DATA_DIA_ANTERIOR em DD/MM/YYYY>*

*Destaques do dia:*
• [2-4 pontos mais importantes de toda a empresa, cross-canais]

---

*Por canal:*

📢 *#comunicados*
• [resumo das mensagens ou "Sem atividade"]

👨‍👩‍👧 *#familia-atom*
• [resumo]

🐺 *#the-wolf-of-atom*
• [resumo]

🎉 *#new-clients-atom*
• [resumo]

🇧🇷 *#comercial-brasil*
• [resumo]

💼 *#deals-brasil*
• [resumo]

📣 *#marketing*
• [resumo]

⚙️ *#tech-leadership*
• [resumo]

📊 *#data*
• [resumo]

🔄 *#atom-id-sync*
• [resumo]

🤖 *#inbound_bot*
• [resumo]

🚨 *#alertas-crm*
• [resumo]

💬 *#produto-oficial-feedback*
• [resumo]

🎫 *#implementação-tickets*
• [resumo]

🤝 *#leads-partners*
• [resumo]

💰 *#facturacion*
• [resumo]

🛠️ *#soporte-bots*
• [resumo]

---
_Resumo gerado automaticamente em <HORA_ATUAL> (horário de Brasília)_
```

4. Envie o resumo via `slack_send_message` para o canal/DM `U0AKBH5SL3F`.

## Regras do Resumo

- Seja objetivo e informativo: capture decisões, alertas, novidades e números relevantes
- Ignore mensagens de bot repetitivas ou notificações automáticas sem relevância
- Se um canal teve apenas notificações automáticas sem conteúdo humano relevante, escreva "Apenas notificações automáticas"
- Agrupe mensagens relacionadas de um mesmo assunto em um único bullet
- Máximo de 5 bullets por canal; priorize o mais importante
- Canais com "Sem atividade" podem ser omitidos do resumo final para manter o texto limpo
