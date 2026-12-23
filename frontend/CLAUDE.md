# Frontend: Next.js app

Run from `frontend/`. Tooling: `pnpm`, Next.js App Router, TypeScript strict, Tailwind v4,
ESLint (flat config), Prettier.

## Where things go

| Need to... | Put it in |
|---|---|
| A page/route | `src/app/<route>/page.tsx` (Server Component by default) |
| Reusable UI | `src/components/<area>/<name>.tsx` |
| Call the backend | `src/lib/api/client.ts` (+ types in `src/lib/api/types.ts`) |
| Read env | `src/lib/env.ts` |

The backend chat endpoint streams SSE; `streamChat()` in `src/lib/api/client.ts` parses it into
typed `ChatEvent`s. The browser never talks to Claude directly.

## Commands

```bash
pnpm install
pnpm dev          # :3000
pnpm lint && pnpm typecheck
pnpm format
pnpm build
```

Details: `docs/architecture/frontend.md`.
