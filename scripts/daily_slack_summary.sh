#!/bin/bash
set -euo pipefail

PROJECT_DIR="/home/user/ATOM"
LOG_FILE="$PROJECT_DIR/logs/daily_slack_summary.log"

YESTERDAY=$(TZ="America/Sao_Paulo" date -d "yesterday" "+%Y-%m-%d")
OLDEST=$(TZ="America/Sao_Paulo" date -d "yesterday 00:00:00" "+%s.000000")
LATEST=$(TZ="America/Sao_Paulo" date -d "yesterday 23:59:59" "+%s.999999")

echo "[$(date '+%Y-%m-%d %H:%M:%S')] === Gerando resumo do Slack: $YESTERDAY ===" >> "$LOG_FILE"

cd "$PROJECT_DIR"

PROMPT="Sua tarefa é gerar e enviar o resumo diário do Slack da Atom referente ao dia $YESTERDAY.

PASSO 1 — Leia as mensagens de ontem de cada canal abaixo usando oldest=$OLDEST e latest=$LATEST. Leia cada canal com slack_read_channel usando esses timestamps. Canais a ler:
- C01GKHKCSJ3 (#familia-atom)
- C01H6FPUDB6 (#comunicados)
- C06K09HN0FL (#reconocimientos-kudos-best-atomics)
- C0AFYUV75DW (#ai-learning-crew)
- C01KXND95BN (#the-wolf-of-atom)
- C030YK3CB2T (#soporte-desarrollo)
- C0A3JGPDFKM (#producto-oficial-updates)
- C0A4KL743NU (#producto-oficial-feedback)
- C01KAUD1S95 (#onboarding)
- C034KM6721M (#producto-status)
- C0AQEDL3HS4 (#deals-brasil)
- C0ARZ24Q37T (#n8n-slack-notificaciones)
- C0AM867FG7L (#alertas-consumo-tokens)
- C09EQ1A9WLU (#atc-y-soporte)
- C0A9X2YAL59 (#smb)

PASSO 2 — Monte um resumo em português com este formato exato:

*📋 Resumo do Slack — $YESTERDAY*

Para cada canal que teve atividade, inclua:
*#nome-do-canal*
• [pontos principais, decisões, anúncios, problemas]

Canais sem mensagens ontem devem ser omitidos.

No final, adicione:
*✨ Destaques do Dia*
• [top 3-5 pontos mais importantes de todos os canais]

PASSO 3 — Envie o resumo completo como mensagem direta para o usuário com ID U0AKBH5SL3F no Slack usando slack_send_message."

claude --dangerously-skip-permissions --print "$PROMPT" >> "$LOG_FILE" 2>&1
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] Resumo enviado com sucesso." >> "$LOG_FILE"
else
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ERRO: falhou com código $EXIT_CODE." >> "$LOG_FILE"
fi

echo "" >> "$LOG_FILE"
exit $EXIT_CODE
