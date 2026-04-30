Lê todos os canais relevantes do Slack do **dia anterior** e envia um resumo completo por DM para Gustavo Marques (U0AKBH5SL3F).

## Configuração

- **Usuário destinatário:** `U0AKBH5SL3F` (Gustavo Marques)
- **Fuso horário:** America/Sao_Paulo (UTC-3)
- **Período:** Das 00:00 às 23:59 do dia anterior

## Canais a monitorar

| Canal | ID | Descrição |
|---|---|---|
| #comunicados | C01H6FPUDB6 | Comunicados gerais da empresa |
| #familia-atom | C01GKHKCSJ3 | Canal geral da equipe |
| #the-wolf-of-atom | C01KXND95BN | Resultados de vendas |
| #new-clients-atom | C08BE37P2R3 | Novos clientes anunciados |
| #atom-system-updates | C01L8RZCL68 | Atualizações do sistema Atom |
| #atomic-leaders | C06A21TRNCS | Canal de liderança |
| #reconocimientos-kudos-best-atomics | C06K09HN0FL | Reconhecimentos e kudos |
| #reclutamiento-sales-atom | C03PYUJ1RJP | Recrutamento sales |
| #marketing | C02TC8DS9UN | Marketing |
| #sales-atom | C03QDC1A4SU | Sales |
| #ci-cd-atom | C05L1P6N6T0 | CI/CD e deploy |
| #atom-id-sync | C0ATKDG0CE5 | Atualizações do Atom ID |
| #soporte-bots | C03UWTQSPRD | Suporte a bots |

## Passos

1. Calcule os timestamps Unix do início (00:00:00) e fim (23:59:59) do dia anterior no fuso America/Sao_Paulo.

2. Para cada canal da lista acima, use `slack_read_channel` com os parâmetros `oldest` e `latest` correspondentes ao dia anterior. Ignore canais sem mensagens no período. Use `response_format: concise` para economizar tokens.

3. Para cada mensagem relevante, use `slack_read_thread` se houver replies significativos.

4. Analise e classifique as mensagens por tema:
   - 📣 **Comunicados e anúncios importantes**
   - 🆕 **Novos clientes / negócios fechados**
   - 🏆 **Reconhecimentos e kudos**
   - 👥 **Recrutamento e pessoas**
   - 🔧 **Produto e tecnologia**
   - 💬 **Discussões relevantes**
   - 📊 **Resultados e métricas**

5. Monte o resumo em **português** com o seguinte formato:

```
*📋 Resumo do Slack — [DATA_DIA_ANTERIOR]*

Bom dia, Gustavo! Aqui está o que aconteceu ontem na Atom:

*📣 Comunicados e Anúncios*
• [mensagem resumida + autor + canal]

*🆕 Novos Clientes / Negócios*
• [mensagem resumida + autor + canal]

*🏆 Reconhecimentos*
• [mensagem resumida + autor + canal]

*👥 Recrutamento & Pessoas*
• [mensagem resumida + autor + canal]

*🔧 Produto & Tecnologia*
• [mensagem resumida + autor + canal]

*💬 Discussões em Destaque*
• [mensagem resumida + autor + canal]

*📊 Resultados & Métricas*
• [mensagem resumida + autor + canal]

_Total: X mensagens em Y canais monitorados._
_Gerado automaticamente às [HORA] de [DATA]._
```

   - Se não houver mensagens em uma categoria, omita a seção.
   - Seja conciso: máximo 2-3 bullets por categoria.
   - Inclua nome do autor e canal entre parênteses em cada bullet.

6. Envie o resumo como DM para `U0AKBH5SL3F` usando `slack_send_message`.
