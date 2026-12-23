---
paths:
  - "docs/**/*.md"
  - "**/CLAUDE.md"
  - "CHANGELOG.md"
---

# Documentation rules

- Follow `docs/README.md` → "Doc conventions": front matter (`title`, `status`, `last_updated`, `owner`), one topic per file, kebab-case file names.
- Update `last_updated` (YYYY-MM-DD) on every edit.
- Docs describe **what and why**, plus pointers (`backend/app/services/rag/retriever.py`) to where; don't paste large code blocks that will rot.
- New doc → add it to the index table in `docs/README.md`.
- ADRs are append-only: never rewrite an accepted ADR; supersede it with a new one and set the old status to `Superseded by ADR-XXXX`.
- CLAUDE.md files stay short (< ~150 lines). Put detail in `docs/` and link to it.
