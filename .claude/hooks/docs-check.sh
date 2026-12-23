#!/usr/bin/env bash
# Stop: if source code changed but nothing under docs/ or CHANGELOG.md did,
# ask Claude (once) to update docs before finishing. Keeps docs as the source of context.
set -uo pipefail

input="$(cat)"
# Avoid infinite loops: if we already blocked once in this stop cycle, let it stop.
active="$(printf '%s' "$input" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("stop_hook_active", False))')"
[ "$active" = "True" ] && exit 0

cd "${CLAUDE_PROJECT_DIR:-$PWD}" || exit 0
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || exit 0

changed="$(git status --porcelain --untracked-files=all 2>/dev/null | awk '{print $NF}')"
[ -z "$changed" ] && exit 0

code_changed="$(printf '%s\n' "$changed" | grep -E '^(backend/(app|alembic)/|frontend/src/|docker-compose.yml)' | head -5)"
docs_changed="$(printf '%s\n' "$changed" | grep -E '^(docs/|CHANGELOG.md|.*CLAUDE.md)' | head -1)"

if [ -n "$code_changed" ] && [ -z "$docs_changed" ]; then
  reason="Source files changed but no docs were updated:
$code_changed
Check docs/README.md's 'When to update which doc' table. Update the affected docs and add a line under [Unreleased] in CHANGELOG.md. If the change genuinely needs no docs update (e.g. a pure refactor or test-only change), say so in one sentence and stop."
  python3 -c 'import json,sys; print(json.dumps({"decision":"block","reason":sys.argv[1]}))' "$reason"
fi
exit 0
