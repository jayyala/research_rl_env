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

exec harbor run --debug \
  -p "${ROOT_DIR}/task" \
  -a claude-code \
  -m "anthropic/claude-opus-4-6" \
  --ak max_turns=60 \
  --ak max_thinking_tokens=1024 \
  --ae CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
  --ae DISABLE_NON_ESSENTIAL_MODEL_CALLS=1 \
  "$@"
