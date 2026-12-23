#!/usr/bin/env bash
# PostToolUse (Edit|Write|MultiEdit): auto-format the file Claude just changed.
# Never blocks: formatting problems are reported, not fatal.
set -uo pipefail

input="$(cat)"
file_path="$(printf '%s' "$input" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))')"
[ -z "$file_path" ] || [ ! -f "$file_path" ] && exit 0

root="${CLAUDE_PROJECT_DIR:-$PWD}"

case "$file_path" in
  "$root"/backend/*.py)
    cd "$root/backend" || exit 0
    if command -v uv >/dev/null 2>&1 && [ -d .venv ]; then
      uv run --quiet ruff check --fix --quiet "$file_path" || true
      uv run --quiet ruff format --quiet "$file_path" || true
    elif command -v ruff >/dev/null 2>&1; then
      ruff check --fix --quiet "$file_path" || true
      ruff format --quiet "$file_path" || true
    fi ;;
  "$root"/frontend/*.ts|"$root"/frontend/*.tsx|"$root"/frontend/*.js|"$root"/frontend/*.mjs|"$root"/frontend/*.css|"$root"/frontend/*.json)
    cd "$root/frontend" || exit 0
    [ -x node_modules/.bin/prettier ] && node_modules/.bin/prettier --write --log-level=warn "$file_path" || true ;;
esac

exit 0
