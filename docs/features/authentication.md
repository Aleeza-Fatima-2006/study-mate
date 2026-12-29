---
title: Authentication (register, login)
status: implemented
last_updated: 2026-12-28
owner: team
---

# Authentication

## Problem

Every Study-Mate feature (profile, courses, materials, quizzes, history) belongs to one student.
Before building any of them we need accounts: a student registers, logs in, and the backend
knows who is making each request.

## Scope

- In scope: register with email + password + name, log in, get the current user, protect routes,
  register/login/logout pages in the frontend.
- Non-goals (for now): email verification, password reset, social login, roles/admins,
  refresh tokens.

## Design

Built in small steps (roadmap Phase 1):

| Step | What | Status |
|---|---|---|
| 1 | `users` table + migration 0002 | done |
| 2 | `POST /api/v1/auth/register`: validate, hash password, save | done |
| 3 | `POST /api/v1/auth/login` sets a JWT cookie; `GET /api/v1/auth/me`; `POST /api/v1/auth/logout` | done |
| 4 | `get_current_user` dependency to protect routes | done for `/chat`; `/documents` stays open until per-user documents (Phase 2) |
| 5 | Frontend register / login / logout pages | done |

### Data model

`users`: `id` (uuid), `email` (unique, stored lowercased), `hashed_password`, `full_name`,
`created_at`, `updated_at`. See [database.md](../architecture/database.md).
Academic profile fields (university, degree, semester, interests) come later in the profile step.

### Security notes

- The plain password is never stored or logged; only a slow one-way Argon2id hash
  ([ADR-0005](../adr/0005-password-hashing.md)). Hashing runs in a worker thread so it doesn't
  block the event loop.
- Passwords are 8 to 128 characters and are never trimmed.
- A duplicate email returns `409`. This reveals that the email has an account, which is
  acceptable while there's no email verification. Revisit when password reset arrives.
- Sessions are a JWT in an httpOnly, `SameSite=Lax` cookie ([ADR-0006](../adr/0006-session-tokens.md)).
  The token holds only the user id. Unknown emails and wrong passwords get the same 401 and take
  the same time (a dummy hash is verified).
- Emails are normalised to lowercase before saving and lookup, so case variants can't create
  duplicate accounts.

## Acceptance criteria

- [x] `users` table exists via migration; email is unique.
- [x] A student can register; a duplicate email (any case) is rejected.
- [x] A student can log in; wrong passwords are rejected.
- [x] Protected routes (`/chat`) reject requests without a valid token.
- [x] Frontend pages for register, login, logout.

## Related

- Code: `backend/app/models/user.py`, `backend/alembic/versions/20261223_0002_create_users.py`,
  `backend/app/services/auth/`, `backend/app/schemas/auth.py`, `backend/app/api/v1/routes/auth.py`,
  `backend/app/api/deps.py`, `frontend/src/components/auth/`, `frontend/src/app/{login,register}/`
- Docs updated: `architecture/database.md`, `api/README.md`, `CHANGELOG.md`, `guides/configuration.md`, `architecture/frontend.md`, ADR-0005, ADR-0006
