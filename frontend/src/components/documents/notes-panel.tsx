"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, api } from "@/lib/api/client";
import type { DocumentRead } from "@/lib/api/types";

const inputClass =
  "rounded-md border border-neutral-300 bg-transparent px-3 py-2 dark:border-neutral-700";

/** File types the backend reads (ADR-0007). */
const UPLOAD_ACCEPT = ".pdf,.docx,.md,.markdown,.txt";
/** Matches the backend default UPLOAD_MAX_BYTES; the server checks again either way. */
const UPLOAD_MAX_MB = 10;

function errorText(err: unknown): string {
  return err instanceof ApiError ? err.message : "Could not reach the server. Is it running?";
}

/** A subject's notes: list, add by pasting text or uploading a file, delete. The subject's chat answers from these. */
export function NotesPanel({ subjectId }: { subjectId: string }) {
  const [notes, setNotes] = useState<DocumentRead[] | null>(null);
  const [title, setTitle] = useState("");
  const [text, setText] = useState("");
  const [adding, setAdding] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [uploading, setUploading] = useState<string | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);

  const load = useCallback(async () => {
    try {
      setNotes(await api.listDocuments(subjectId));
    } catch (err) {
      setError(errorText(err));
    }
  }, [subjectId]);

  useEffect(() => {
    void load();
  }, [load]);

  async function onAdd(e: React.FormEvent) {
    e.preventDefault();
    if (busy) return;
    setBusy(true);
    setError(null);
    try {
      await api.createDocument(subjectId, { title, text });
      setTitle("");
      setText("");
      setAdding(false);
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  }

  async function onUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    e.target.value = ""; // so picking the same file again still fires onChange
    if (!file || uploading) return;
    setError(null);
    if (file.size > UPLOAD_MAX_MB * 1024 * 1024) {
      setError(`"${file.name}" is too big. Files can be at most ${UPLOAD_MAX_MB} MB.`);
      return;
    }
    setUploading(file.name);
    try {
      await api.uploadDocument(subjectId, file);
      await load();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setUploading(null);
    }
  }

  async function onDelete(note: DocumentRead) {
    if (!window.confirm(`Delete the note "${note.title}"?`)) return;
    setError(null);
    try {
      await api.deleteDocument(note.id);
      await load();
    } catch (err) {
      setError(errorText(err));
    }
  }

  return (
    <section className="flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold">Notes</h2>
        <div className="flex gap-4 text-sm">
          <button
            type="button"
            onClick={() => fileInput.current?.click()}
            disabled={uploading !== null}
            className="underline disabled:opacity-50"
          >
            {uploading ? "Uploading…" : "↑ Upload file"}
          </button>
          {!adding && (
            <button type="button" onClick={() => setAdding(true)} className="underline">
              + Add note
            </button>
          )}
        </div>
        <input
          ref={fileInput}
          type="file"
          accept={UPLOAD_ACCEPT}
          onChange={onUpload}
          className="hidden"
          aria-label="Upload a PDF, Word, Markdown or text file"
        />
      </div>

      {adding && (
        <form onSubmit={onAdd} className="flex flex-col gap-2">
          <label className="flex flex-col gap-1 text-sm">
            Title
            <input
              required
              maxLength={500}
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. Lecture 3: normalization"
              className={inputClass}
            />
          </label>
          <label className="flex flex-col gap-1 text-sm">
            Text
            <textarea
              required
              rows={8}
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Paste your notes here…"
              className={inputClass}
            />
          </label>
          <div className="flex gap-4 text-sm">
            <button
              type="submit"
              disabled={busy}
              className="rounded-md bg-neutral-900 px-4 py-2 text-white disabled:opacity-50 dark:bg-neutral-100 dark:text-neutral-900"
            >
              {busy ? "Saving…" : "Save note"}
            </button>
            <button type="button" onClick={() => setAdding(false)} className="underline">
              Cancel
            </button>
          </div>
        </form>
      )}

      {uploading && (
        <p className="text-sm opacity-60" aria-live="polite">
          Reading “{uploading}”… big PDFs can take a few seconds.
        </p>
      )}
      <p className="text-xs opacity-50">
        Upload PDF, Word (.docx), Markdown or .txt files up to {UPLOAD_MAX_MB} MB. Only the text is
        kept, not the file. Scanned PDFs (pictures of pages) can&apos;t be read yet.
      </p>

      {error && (
        <p role="alert" className="text-sm whitespace-pre-line text-red-600">
          {error}
        </p>
      )}

      {notes === null ? (
        <p className="text-sm opacity-50">Loading…</p>
      ) : notes.length === 0 ? (
        <p className="text-sm opacity-60">
          No notes yet. Add some so the chat can answer from them.
        </p>
      ) : (
        <ul className="flex flex-col gap-1">
          {notes.map((n) => (
            <li
              key={n.id}
              className="flex items-center justify-between rounded-md border border-neutral-300 px-3 py-2 text-sm dark:border-neutral-700"
            >
              <span>
                {n.title}
                {n.source && n.source !== n.title && (
                  <span className="ml-2 opacity-50">{n.source}</span>
                )}
                <span className="ml-2 opacity-50">
                  {new Date(n.created_at).toLocaleDateString()}
                </span>
              </span>
              <button
                type="button"
                onClick={() => onDelete(n)}
                className="text-red-600 underline"
                aria-label={`Delete note ${n.title}`}
              >
                Delete
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
