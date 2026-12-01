#!/usr/bin/env bash
set -euo pipefail
if ! command -v ollama >/dev/null; then
  curl -fsSL https://ollama.com/install.sh -o /tmp/install-ollama.sh
  sh /tmp/install-ollama.sh
fi
sudo systemctl stop ollama || true
mkdir -p "$HOME/.cache/donny-ollama-models"
OLLAMA_MODELS="$HOME/.cache/donny-ollama-models" OLLAMA_HOST=127.0.0.1:11434 ollama serve >/tmp/ollama.log 2>&1 &
for i in $(seq 1 60); do
  if curl -fsS http://127.0.0.1:11434/api/tags; then break; fi
  sleep 2
done
curl -fsS http://127.0.0.1:11434/api/tags
bash models/setup.sh
