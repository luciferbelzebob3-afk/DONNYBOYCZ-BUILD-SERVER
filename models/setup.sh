#!/usr/bin/env bash
set -euo pipefail
export OLLAMA_HOST=127.0.0.1:11434
command -v ollama >/dev/null || { echo "Nejprve nainstalujte Ollama z https://ollama.com/download"; exit 1; }
if ! ollama show qwen2.5:3b >/dev/null 2>&1; then
  ollama pull qwen2.5:3b
fi
ollama create donny-cz -f "$(dirname "$0")/Modelfile"
