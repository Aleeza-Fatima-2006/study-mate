# ADR-0005: Password hashing with Argon2id (argon2-cffi)

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

Accounts ([features/authentication.md](../features/authentication.md)) store a password hash in
`users.hashed_password`, never the password. We need a slow, salted, one-way hash that is safe
today and can be strengthened later without forcing every user to reset their password.

Constraints:

- Python 3.12+ and async FastAPI: hashing is deliberately CPU-heavy, so it must not block the
  event loop.
- One algorithm is enough: there are no legacy hashes to migrate.
- Few, well-maintained dependencies.

## Options considered

### Option A: argon2-cffi directly (Argon2id)
- Pros: Argon2id won the Password Hashing Competition and is OWASP's first choice. It's the
  reference Python binding and actively maintained. `PasswordHasher` sets the salt, encodes the
  parameters in the hash string and offers `check_needs_rehash()` for later upgrades. Its
  defaults follow RFC 9106.
- Cons: no multi-algorithm framework, so we write a ~20-line wrapper ourselves.

### Option B: pwdlib[argon2]
- Pros: the FastAPI tutorial now uses it. It gives a small multi-algorithm `PasswordHash` API
  and uses argon2-cffi underneath.
- Cons: an extra layer and dependency for flexibility we don't need, and a younger project.

### Option C: bcrypt
- Pros: battle-tested and widely supported.
- Cons: only uses the first 72 bytes of the password (newer versions reject longer input), has
  no memory hardness, and is weaker than Argon2id against GPU attacks.

### Option D: passlib
- Pros: the historic FastAPI default, supports many algorithms.
- Cons: unmaintained. It breaks with recent `bcrypt` releases and relies on the `crypt` module,
  which was removed in Python 3.13.

## Decision

We will hash passwords with **Argon2id via `argon2-cffi`** (default `PasswordHasher`
parameters), wrapped in `backend/app/services/auth/passwords.py`. It is the strongest
mainstream option with the fewest moving parts. Hashing runs in a worker thread
(`run_in_threadpool`), so it never blocks the event loop.

## Consequences

- Positive: a strong, memory-hard hash. Its parameters live in the hash string, so they can be
  raised later and old hashes upgraded on the next login via `check_needs_rehash()`.
- Negative / risks: each hash or verify costs about 50 ms of CPU and 64 MiB of memory, which
  limits login throughput per worker. Login (Step 3) will need rate limiting later.
- Follow-ups: Step 3 verifies at login and rehashes when needed. Only the wrapper module
  imports `argon2`.
