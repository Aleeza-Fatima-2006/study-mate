---
name: new-feature
description: Plan and implement a new feature end-to-end (spec doc, backend, frontend, tests, docs). Use when the user asks to build a new feature or capability.
---

# New feature workflow

Follow these steps in order. Keep the user in the loop at the checkpoints.

1. **Load context from docs, not code.** Read `docs/README.md`, then the relevant `docs/architecture/*.md` and any related `docs/features/*.md` and ADRs.
2. **Write the spec.** Copy `docs/features/_template.md` to `docs/features/<feature-slug>.md` and fill in Problem, Scope / Non-goals, Design (API, data model, UI), and Acceptance criteria. Status: `draft`.
   - **Checkpoint:** show the user the spec summary and open questions before writing code.
3. **Architectural decision?** If the feature introduces a new dependency, data store, external service, or changes a cross-cutting pattern, run the `adr` skill first.
4. **Implement backend** bottom-up: model + migration (`db-migration` skill) → service → schema → route. Follow `.claude/rules/backend-python.md`.
5. **Implement frontend:** types in `src/lib/api/types.ts` → client function → components → route.
6. **Tests:** unit tests for services; integration test for new endpoints. Run `make test` and `make lint` and fix failures.
7. **Docs:** run the `update-docs` skill. Set the feature doc status to `implemented`.
8. **Report:** summarise what changed, how it was verified, and anything left open.
