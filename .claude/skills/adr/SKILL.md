---
name: adr
description: Record an Architecture Decision Record in docs/adr. Use when a technical decision is made or proposed (new library, database, provider, pattern, or reversal of an earlier decision).
argument-hint: "<decision title>"
---

# Write an ADR

1. List `docs/adr/` and pick the next number (4 digits, zero-padded).
2. Copy `docs/adr/0000-template.md` to `docs/adr/NNNN-<kebab-title>.md`.
3. Fill in Context (forces, constraints), Options considered (at least two, with pros/cons), Decision, Consequences (positive, negative, follow-ups).
4. Status is `Proposed` unless the user has explicitly decided; then `Accepted`.
5. If it replaces an earlier ADR, set that ADR's status to `Superseded by ADR-NNNN` (the only edit allowed to an accepted ADR).
6. Add the ADR to the table in `docs/adr/README.md`.
7. If the decision changes how code should be written, update the matching `.claude/rules/*.md` or CLAUDE.md so future sessions follow it.
