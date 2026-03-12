#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -z "${ANTHROPIC_API_KEY:-}" ]]; then
  if [[ -n "${CLAUDE_API_KEY:-}" ]]; then
    export ANTHROPIC_API_KEY="${CLAUDE_API_KEY}"
  else
    echo "Set ANTHROPIC_API_KEY or CLAUDE_API_KEY before running Harbor." >&2
    exit 1
  fi
fi

# Safer Terminus-2 defaults:
# - xml parser is less fragile than the json parser for long interactive runs
# - temperature=0 reduces malformed command batches and recovery thrash
# - max_turns puts a ceiling on endless terminal recovery loops
# - larger tmux pane gives the model more visible context while debugging
exec harbor run --debug \
  -p "${ROOT_DIR}/task" \
  -a terminus-2 \
  -m "anthropic/claude-opus-4-6" \
  --ak parser_name=\"xml\" \
  --ak temperature=0.0 \
  --ak max_turns=120 \
  --ak tmux_pane_width=220 \
  --ak tmux_pane_height=60 \
  "$@"
