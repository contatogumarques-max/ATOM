#!/bin/bash
set -euo pipefail

PROJECT_DIR="/home/user/ATOM"
LOG_FILE="$PROJECT_DIR/logs/slack_summary.log"

mkdir -p "$PROJECT_DIR/logs"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] === Iniciando geração do resumo do Slack ===" >> "$LOG_FILE"

cd "$PROJECT_DIR"

claude --print "/slack-summary" >> "$LOG_FILE" 2>&1
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] Resumo enviado com sucesso." >> "$LOG_FILE"
else
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ERRO: geração falhou com código $EXIT_CODE." >> "$LOG_FILE"
fi

echo "" >> "$LOG_FILE"
exit $EXIT_CODE
