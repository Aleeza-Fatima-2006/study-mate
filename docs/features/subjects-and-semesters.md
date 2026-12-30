---
title: Profile, subjects, private notes, chat per subject, semester change
status: implemented
last_updated: 2026-12-30
owner: team
---

# Profile, subjects and semesters

## Problem

After Phase 1 every student has an account, but study material is still shared by everyone.
Chat searches all documents, and nothing remembers earlier questions. Students study in
**subjects**. Some belong to the current university semester; others are side subjects for
self-study. Each subject needs its own private notes and its own ongoing chat. When the
semester changes, old subjects need tidying up without losing self-study work.

## Scope

- In scope: student profile (university, degree, semester, interests); subjects of two kinds
  (`semester`, `self_study`); private notes per subject (pasted text, then PDF/DOCX/Markdown
  upload); one saved chat per subject that remembers recent messages; a semester-change review.
- Non-goals (for now): sharing subjects between students, multiple chats per subject, storing
  original files, OCR for scanned PDFs, a real embedding provider (ADR-0004, Phase 3).

## Design

Built in steps, each committed separately:

| Step | What | Status |
|---|---|---|
| 1 | Profile: columns on `users` (migration 0003), `GET/PATCH /profile`, `/profile` page | done |
| 2 | Subjects: `subjects` table (0004), CRUD, home page lists subjects | done |
| 3 | Private notes: `documents.user_id` + `subject_id` (0005), retrieval scoped to the subject; chat moved to `/subjects/{id}/chat/stream` (brought forward from Step 4) | done |
| 4 | Chat history: `chat_messages` (0006), saved history, recent messages sent to Claude (`RAG_SYSTEM_V2`) | done |
| 5 | Semester change review: `/semester/review` API, `/semester` wizard, home-page banner, profile redirect | done |
| 6 | File upload: PDF, DOCX, Markdown, .txt → extracted text only (ADR-0007), `POST /subjects/{id}/documents/upload`, "Upload file" in the notes panel | done |

### User experience

- **Home** (logged in): subjects grouped as "This semester", "Self-study" and "Previous
  semesters", plus "Add subject". A banner appears when the semester needs reviewing.
- **Subject page:** the subject's notes (add, upload, delete) and its chat (history and
  streaming answers, "Delete chat").
- **Semester change:** saving a new semester on `/profile` opens `/semester`. For each subject
  from an older semester, the student picks **Keep** / **Delete chat** / **Delete everything**
  (the default is Keep, and Delete everything asks for confirmation). Then they add this
  semester's subjects. Self-study subjects are never listed. Until the review is done, the home
  page keeps asking, even after the app is closed, because "needs review" is worked out from
  the data.

### Data model

- `users` gains nullable `university`, `degree`, `semester` (1–12), and `interests` (text array).
- `subjects`: owner, name, `kind` (`semester` | `self_study`), `semester` (for `semester`
  kind, copied from the profile when the subject is created), `archived` (kept from a previous
  semester).
- `documents` gains NOT NULL `user_id` and `subject_id`.
- `chat_messages`: subject, `role` (`user` | `assistant`), content, sources (citations).
  "One chat per subject" means a subject's messages are its chat.
- Deleting a subject cascades to its notes, chunks and chat. Deleting a user cascades to
  everything they own.

### Privacy

Every query filters by the logged-in user. Another student's subject, note or chat returns
**404** (its existence is not confirmed). Retrieval filters on both `subject_id` and
`user_id`.

### LLM / RAG impact

- Retrieval searches only the subject's chunks. A pgvector 0.8 iterative HNSW scan keeps
  filtered top-k results complete.
- The last `CHAT_HISTORY_MESSAGES` (default 10) messages are sent as earlier turns, so
  follow-ups work. Sources stay in the user turn's `<context>` (see `architecture/rag.md`
  Security). This means more input tokens per question.

## Acceptance criteria

- [x] A student can view and edit their profile.
- [x] A student can create, rename and delete subjects of both kinds.
- [x] Notes and chat are private: another student gets 404 and never sees them in retrieval.
- [x] Each subject's chat is saved and remembers recent messages.
- [x] Changing semester prompts for new subjects and a per-subject keep / delete chat /
      delete everything decision. Self-study subjects are never affected.
- [x] PDF, DOCX and Markdown files can be uploaded; only their text is stored.

## Notes from building it

- Correcting the semester *downwards* (e.g. a typo, 4 → 3) also makes semester-4 subjects
  "need review". Choosing Keep handles that. We may add an "undo" later if it confuses people.
- "Later" on the wizard is allowed: the banner keeps asking until every old subject is decided.
- Scanned PDFs (pages that are only pictures) have no text, so they are refused with a clear
  message. OCR would fix this; it's not planned yet.

## Related

- ADRs: 0005, 0006 (auth), 0007 (parsing libraries, Step 6)
- Depends on: [authentication.md](authentication.md)
