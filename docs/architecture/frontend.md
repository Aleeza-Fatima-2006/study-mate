---
title: Frontend architecture
status: active
last_updated: 2026-12-07
owner: team
---

# Frontend architecture

Next.js (App Router), React 19, TypeScript strict, Tailwind CSS v4, ESLint + Prettier, pnpm.
Built as a standalone output for Docker.

## Structure

| Path | Purpose |
|---|---|
| `src/app/` | Routes and layouts. Server Components by default |
| `src/components/<area>/` | UI components (`chat/chat-panel.tsx`) |
| `src/lib/api/client.ts` | Typed fetch wrapper + SSE parser (`streamChat`) |
| `src/lib/api/types.ts` | TS mirrors of backend Pydantic schemas |
| `src/lib/env.ts` | Typed access to `NEXT_PUBLIC_*` env |

## Data flow

Client components call `src/lib/api/client.ts`, which talks to the backend at
`NEXT_PUBLIC_API_URL`. Chat answers stream via SSE (`POST /api/v1/chat/stream`), parsed into
`ChatEvent`s: `sources` → many `token` → `done` | `error`.

## Decisions pending

- Server state library (TanStack Query vs Server Actions) once more endpoints exist.
- Component library (e.g. shadcn/ui) when UI grows.
- Markdown rendering of answers (citations as links).
- Auth (affects middleware and API calls).
