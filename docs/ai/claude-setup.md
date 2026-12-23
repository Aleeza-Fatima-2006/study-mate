---
title: Claude Code setup
status: active
last_updated: 2026-12-07
owner: team
---

# Claude Code setup

How this repo is configured for [Claude Code](https://code.claude.com/docs), and how to extend it.

## Context layers

| Layer | File(s) | Loaded | Purpose |
|---|---|---|---|
| Project memory | `CLAUDE.md` | Every session | Overview, commands, golden rules; imports `docs/README.md` |
| Area memory | `backend/CLAUDE.md`, `frontend/CLAUDE.md` | When working in that folder | Where-things-go tables, commands |
| Path rules | `.claude/rules/*.md` | When matching files are touched (`paths:` front matter) | Detailed coding rules per area |
| Docs | `docs/**` | On demand (Claude reads the map, then relevant docs) | What & why |
| Personal | `CLAUDE.local.md`, `.claude/settings.local.json` | Gitignored | Your own preferences |

Keep CLAUDE.md files short; push detail into `docs/` or rules.

## Hooks (`.claude/settings.json` → `.claude/hooks/`)

| Event | Script | Effect |
|---|---|---|
| SessionStart | `session-start.sh` | Injects branch, uncommitted count, latest ADR, docs pointer |
| PreToolUse (Edit/Write) | `protect-files.sh` | Blocks edits to `.env*`, lockfiles, committed migrations |
| PostToolUse (Edit/Write) | `format.sh` | Runs ruff (Python) / Prettier (frontend) on the edited file |
| Stop | `docs-check.sh` | If code changed but no docs/CHANGELOG did, asks Claude once to update docs |

Hooks need `python3` and (for formatting) the project toolchains installed.

## Skills (`.claude/skills/`) — invoke with `/name`

| Skill | Use |
|---|---|
| `/new-feature` | Spec → implement → test → docs |
| `/adr <title>` | Write an ADR |
| `/db-migration <change>` | Model change + reviewed Alembic migration |
| `/update-docs` | Sync docs with current diff |

## Subagents (`.claude/agents/`)

| Agent | Use |
|---|---|
| `code-reviewer` | Read-only review of the diff against rules |
| `docs-keeper` | Finds and fixes docs drift |

## Permissions

`.claude/settings.json` pre-allows safe commands (tests, lint, git read), asks before migrations,
commits and pushes, and denies reading `.env` and destructive commands.

## Optional: MCP servers

Add a `.mcp.json` at the repo root to give Claude live tools, e.g. a read-only Postgres MCP server
for schema inspection, or a docs server for library references. Use read-only DB credentials.

## Extending

- New convention → add to the matching `.claude/rules/*.md` (or create one with `paths:`).
- New repeated workflow → new skill in `.claude/skills/<name>/SKILL.md`.
- New automatic check → script in `.claude/hooks/` + entry in `settings.json`.
