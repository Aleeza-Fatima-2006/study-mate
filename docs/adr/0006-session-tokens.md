# ADR-0006: Login sessions as a JWT in an httpOnly cookie

- **Status:** Accepted
- **Date:** 2026-12-28

## Context

After login ([features/authentication.md](../features/authentication.md)), every request must
show which user sent it. The frontend (`localhost:3000`) and the API (`localhost:8000`) run on
different ports, so they are the same *site* but different *origins*. Refresh tokens are
out of scope for now (see the spec's non-goals).

Forces: keep the token away from JavaScript (XSS), avoid CSRF, no extra infrastructure, simple
enough to build in one step.

## Options considered

### Option A: JWT in an httpOnly cookie (PyJWT)
- Pros: page JavaScript can't read the token, so an injected script can't steal it. The
  browser sends it automatically. `SameSite=Lax` blocks cross-site POSTs (CSRF). No server-side
  storage.
- Cons: logout needs a backend call, since JS can't clear the cookie. A token stays valid until
  it expires, even after logout, because there is no server-side revocation. CORS must allow
  credentials for the exact frontend origin.

### Option B: JWT in `localStorage`, sent as `Authorization: Bearer`
- Pros: the most common tutorial approach. Easy for non-browser clients.
- Cons: any XSS can read the token and use it from anywhere.

### Option C: server-side sessions table (opaque session id in a cookie)
- Pros: instant revocation, and "log out everywhere" is possible.
- Cons: a database lookup on every request, plus a new table and cleanup job. More than we
  need today.

## Decision

We will use **Option A**: an HS256 JWT signed with `AUTH_SECRET_KEY` and set by
`POST /auth/login` as the `studymate_session` cookie (`HttpOnly`, `SameSite=Lax`, `Secure`
outside local/test, 7 days by default). The token holds only the user id and timestamps. Code:
`backend/app/services/auth/tokens.py`, `backend/app/api/deps.py` (`CurrentUser`).

## Consequences

- Positive: no token handling in frontend code, and strong defaults against XSS theft and CSRF.
- Negative / risks: no revocation before expiry. Rotating `AUTH_SECRET_KEY` logs everyone out.
  Without `AUTH_SECRET_KEY`, local runs use a random key per process, so a server restart logs
  you out. Opening the app on `127.0.0.1` instead of `localhost` breaks CORS (origin mismatch).
- Follow-ups: rate-limit login. Consider Option C or refresh tokens if revocation becomes a
  need. If a mobile or other non-browser client arrives, also accept a Bearer header.
