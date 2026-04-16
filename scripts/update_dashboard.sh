#!/bin/bash
set -euo pipefail

PROJECT_DIR="/home/user/ATOM"
LOG_FILE="$PROJECT_DIR/logs/dashboard_update.log"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] === Iniciando atualização do dashboard ===" >> "$LOG_FILE"

cd "$PROJECT_DIR"

claude --print "/update-dashboard" >> "$LOG_FILE" 2>&1
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] Dashboard atualizado com sucesso." >> "$LOG_FILE"
else
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] ERRO: atualização falhou com código $EXIT_CODE." >> "$LOG_FILE"
fi

echo "" >> "$LOG_FILE"
exit $EXIT_CODE
