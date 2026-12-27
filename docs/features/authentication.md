---
title: Authentication (register, login)
status: draft
last_updated: 2026-12-23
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
| 2 | `POST /api/v1/auth/register`: validate, hash password, save | planned |
| 3 | `POST /api/v1/auth/login` returns a JWT; `GET /api/v1/auth/me` | planned |
| 4 | `get_current_user` dependency to protect routes | planned |
| 5 | Frontend register / login / logout pages | planned |

### Data model

`users`: `id` (uuid), `email` (unique, stored lowercased), `hashed_password`, `full_name`,
`created_at`, `updated_at`. See [database.md](../architecture/database.md).
Academic profile fields (university, degree, semester, interests) come later in the profile step.

### Security notes

- The plain password is never stored or logged; only a slow one-way hash (library choice and
  ADR in Step 2).
- Emails are normalised to lowercase before saving and lookup, so case variants can't create
  duplicate accounts.

## Acceptance criteria

- [x] `users` table exists via migration; email is unique.
- [ ] A student can register and log in; wrong passwords are rejected.
- [ ] Protected routes reject requests without a valid token.
- [ ] Frontend pages for register, login, logout.

## Related

- Code: `backend/app/models/user.py`, `backend/alembic/versions/20261223_0002_create_users.py`
- Docs updated: `architecture/database.md`, `CHANGELOG.md`
