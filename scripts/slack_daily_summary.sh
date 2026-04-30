#!/bin/bash
set -euo pipefail

PROJECT_DIR="/home/user/ATOM"
LOG_FILE="$PROJECT_DIR/logs/slack_daily_summary.log"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] === Iniciando resumo diário do Slack ===" >> "$LOG_FILE"

cd "$PROJECT_DIR"

claude --print "/slack-daily-summary" >> "$LOG_FILE" 2>&1
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] Resumo enviado com sucesso." >> "$LOG_FILE"
else
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ERRO: resumo falhou com código $EXIT_CODE." >> "$LOG_FILE"
fi

echo "" >> "$LOG_FILE"
exit $EXIT_CODE
