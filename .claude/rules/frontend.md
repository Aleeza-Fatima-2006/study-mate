---
paths:
  - "frontend/**/*.ts"
  - "frontend/**/*.tsx"
---

# Frontend (Next.js / React / TypeScript) rules

- **App Router.** Server Components by default; add `"use client"` only for state, effects, or browser APIs, and keep client components small and at the leaves.
- **Structure:** routes in `src/app/`, reusable UI in `src/components/<area>/`, non-UI logic in `src/lib/`. File names kebab-case; components PascalCase named exports.
- **API access only via `src/lib/api/client.ts`.** Types in `src/lib/api/types.ts` mirror backend Pydantic schemas: update both sides in the same change and document in `docs/api/README.md`.
- **Env:** read public env through `src/lib/env.ts` only. Anything `NEXT_PUBLIC_*` is shipped to the browser: never put secrets there. The Claude API is called only from the backend.
- **TypeScript strict**, no `any` (use `unknown` + narrowing). `noUncheckedIndexedAccess` is on.
- **Styling:** Tailwind utility classes; no inline style objects except for dynamic values.
- **Accessibility:** semantic elements, labels for inputs, keyboard-reachable controls.
- Formatting by Prettier (hook runs it automatically); lint with `pnpm lint`.
