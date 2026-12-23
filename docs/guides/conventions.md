---
title: Conventions
status: active
last_updated: 2026-12-07
owner: team
---

# Conventions

## Code

| | Backend | Frontend |
|---|---|---|
| Formatter / linter | ruff (format + lint), mypy strict | Prettier, ESLint (next config) |
| Files | `snake_case.py` | `kebab-case.tsx` |
| Types | Full hints, Pydantic for I/O | TS strict, no `any` |
| Tests | `tests/unit/test_<module>.py` | colocated `*.test.ts(x)` (when added) |

Detailed per-area rules: `.claude/rules/*.md` (read by Claude, equally valid for humans).

## Git

- Branches: `feat/<slug>`, `fix/<slug>`, `chore/<slug>`, `docs/<slug>`.
- Commits: [Conventional Commits](https://www.conventionalcommits.org/) —
  `feat(rag): add hybrid retrieval`, `fix(api): ...`, `docs: ...`.
- PRs: small and focused; include tests and doc updates; link the feature spec / ADR.

## Definition of done

- [ ] Tests added/updated and passing (`make test`)
- [ ] Lint and types clean (`make lint`)
- [ ] Docs updated per the table in `docs/README.md`
- [ ] `CHANGELOG.md` entry under `[Unreleased]`
- [ ] New env vars in `.env.example` and `configuration.md`
