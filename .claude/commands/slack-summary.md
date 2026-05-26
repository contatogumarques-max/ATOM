Gera e envia por DM um resumo de tudo que aconteceu no Slack no dia anterior.

## Destinatário

Enviar o resumo como mensagem direta para o usuário com ID `U0AKBH5SL3F` (Gustavo Marques).

## Passo 1 — Calcular o intervalo de tempo

O fuso horário de referência é **América/São_Paulo (BRT = UTC-3)**.

Calcule os timestamps Unix do **dia anterior completo** em horário de Brasília:
- `oldest` = ontem às 00:00:00 BRT → converta para Unix timestamp
- `latest` = ontem às 23:59:59 BRT → converta para Unix timestamp

Exemplo de cálculo: se hoje é 2026-05-26, ontem é 2026-05-25.
- oldest = 1748131200 (2026-05-25 00:00:00 BRT = 2026-05-25 03:00:00 UTC)
- latest = 1748217599 (2026-05-25 23:59:59 BRT = 2026-05-26 02:59:59 UTC)

Use a data atual do sistema para calcular os valores corretos dinamicamente.

## Passo 2 — Ler os canais

Leia as mensagens de **cada canal abaixo** usando `slack_read_channel` com `oldest` e `latest` calculados e `limit: 100`. Se um canal retornar erro de acesso, pule-o silenciosamente.

### Canais prioritários (ler sempre)
| Canal | ID |
|---|---|
| #comunicados | C01H6FPUDB6 |
| #familia-atom | C01GKHKCSJ3 |
| #atom-brasil- | C09M2PNK8N8 |
| #reclutamiento-sales-atom | C03PYUJ1RJP |
| #atomic-leaders | C06A21TRNCS |
| #lideres-atomicos-por-pais | C089A7F2SMN |
| #new-clients-atom | C08BE37P2R3 |
| #reconocimientos-kudos-best-atomics | C06K09HN0FL |

### Canais secundários (ler se tiverem mensagens)
| Canal | ID |
|---|---|
| #the-wolf-of-atom | C01KXND95BN |
| #marketing | C02TC8DS9UN |
| #atom-fun-club | C01M3C5PDHB |
| #atom-system-updates | C01L8RZCL68 |
| #atom-bot | C04QT8HHX2M |

## Passo 3 — Compilar o resumo

Para cada canal com atividade, extraia:
- Decisões tomadas ou anúncios importantes
- Assuntos discutidos com mais engajamento
- Perguntas pendentes sem resposta
- Menções relevantes a processos de recrutamento ou pessoas

Descarte mensagens automáticas de bots, notificações de sistema, e threads sem conteúdo substantivo.

## Passo 4 — Enviar o resumo via DM

Use `slack_send_message` com `channel_id: U0AKBH5SL3F` para enviar o resumo no seguinte formato:

```
📋 *Resumo do Slack — [DATA DO DIA ANTERIOR, ex: 25/05/2026]*

[Se não houve atividade relevante em nenhum canal, diga isso claramente.]

[Para cada canal com atividade relevante:]

*#nome-do-canal*
• [ponto 1]
• [ponto 2]
...

---
_Resumo automático gerado às [hora atual BRT]_
```

Use linguagem direta e objetiva em português. Cada ponto deve ser uma frase completa e informativa. Máximo de 5 pontos por canal.
