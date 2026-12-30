---
title: Frontend architecture
status: active
last_updated: 2026-12-30
owner: team
---

# Frontend architecture

Next.js (App Router), React 19, TypeScript strict, Tailwind CSS v4, ESLint + Prettier, pnpm.
Built as a standalone output for Docker.

## Structure

| Path | Purpose |
|---|---|
| `src/app/` | Routes and layouts. Server Components by default |
| `src/components/<area>/` | UI components (`chat/chat-panel.tsx`, `auth/`) |
| `src/components/auth/auth-provider.tsx` | `useAuth()`: current user, login, register, logout |
| `src/app/login/`, `src/app/register/` | Auth pages (`auth/auth-form.tsx`) |
| `src/app/profile/` | Profile page (`profile/profile-form.tsx`). Saving a new semester opens `/semester` |
| `src/app/semester/` | Semester review wizard (`semester/semester-review.tsx`): keep / delete chat / delete everything per old subject, then add this semester's subjects |
| `src/app/page.tsx` | Home: the student's subjects by group, an "Add subject" form, and a banner while the semester review is pending (`subjects/subject-dashboard.tsx`) |
| `src/app/subjects/[id]/` | One subject: notes: paste text or upload a PDF/DOCX/Markdown/.txt file (`documents/notes-panel.tsx`, `api.uploadDocument` sends `FormData` without a JSON content type), its saved chat with history, streaming and "Delete chat" (`chat/chat-panel.tsx`), rename, delete (`subjects/subject-detail.tsx`) |
| `src/components/auth/require-login.tsx` | `<RequireLogin what="...">`: shows children only when logged in, else log-in links |
| `src/lib/api/client.ts` | Typed fetch wrapper + SSE parser (`streamChat`) |
| `src/lib/api/types.ts` | TS mirrors of backend Pydantic schemas |
| `src/lib/env.ts` | Typed access to `NEXT_PUBLIC_*` env |

## Data flow

Client components call `src/lib/api/client.ts`, which talks to the backend at
`NEXT_PUBLIC_API_URL`. Chat answers stream via SSE (`POST /api/v1/subjects/{id}/chat/stream`), parsed into
`ChatEvent`s: `sources` → many `token` → `done` | `error`.

## Auth

The session is an httpOnly cookie set by the backend ([ADR-0006](../adr/0006-session-tokens.md)).
The frontend never sees the token. `AuthProvider` (in the root layout) asks `/auth/me` once on
load and keeps the user in React state. All API calls use `credentials: "include"`. Pages that
need login wrap their content in `<RequireLogin>`.

## Decisions pending

- Server state library (TanStack Query vs Server Actions) once more endpoints exist.
- Component library (e.g. shadcn/ui) when UI grows.
- Markdown rendering of answers (citations as links).
- Route guarding for logged-out users (middleware vs. client redirect).
