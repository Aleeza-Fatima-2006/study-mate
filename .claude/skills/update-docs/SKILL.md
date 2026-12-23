---
name: update-docs
description: Bring docs in line with the current code changes (architecture docs, API reference, config guide, changelog). Use after implementing changes, or when the Stop hook reports docs are stale.
---

# Update docs for the current change

1. Run `git status` and `git diff` (staged and unstaged) to see what changed.
2. Map each change to docs using the "When to update which doc" table in `docs/README.md`.
3. Edit those docs. Keep them factual and short; link to source paths rather than pasting code. Update `last_updated` in front matter.
4. Add a line under `## [Unreleased]` in `CHANGELOG.md` (Added / Changed / Fixed / Removed).
5. If a new doc was created, add it to the index in `docs/README.md`.
6. If conventions changed, update the relevant CLAUDE.md or `.claude/rules/*.md`.
7. Report which docs were updated and why. If none needed changes, say why.
