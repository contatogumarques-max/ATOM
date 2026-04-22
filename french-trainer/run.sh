#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

if [ -z "$ANTHROPIC_API_KEY" ]; then
  echo "❌ ANTHROPIC_API_KEY não está definida."
  echo "   Execute: export ANTHROPIC_API_KEY=sk-ant-..."
  exit 1
fi

echo "📦 Instalando dependências..."
pip install -q -r backend/requirements.txt

echo ""
echo "🇫🇷 French Trainer iniciando em http://localhost:8000"
echo "   Abra no Chrome para suporte ao reconhecimento de voz."
echo ""

uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload --app-dir "$SCRIPT_DIR"
