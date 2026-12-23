# ADR-0001: Record architecture decisions

- **Status:** Accepted
- **Date:** 2026-12-07

## Context

Decisions get lost in chat threads and commit messages. Both humans and AI assistants need to
know *why* the system looks the way it does, without re-reading the code.

## Decision

Record significant decisions as ADRs in `docs/adr/`, numbered sequentially, using the template.
Accepted ADRs are immutable; changes happen via a new ADR that supersedes the old one.

## Consequences

- Decision history is searchable and reviewable in PRs.
- Small overhead per decision; the `/adr` skill keeps it quick.
