"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ApiError, api } from "@/lib/api/client";
import type { SubjectRead } from "@/lib/api/types";

const inputClass =
  "rounded-md border border-neutral-300 bg-transparent px-3 py-2 dark:border-neutral-700";

function errorText(err: unknown): string {
  return err instanceof ApiError ? err.message : "Could not reach the server. Is it running?";
}

function describe(s: SubjectRead): string {
  if (s.kind === "self_study") return "Self-study";
  return s.group === "current"
    ? `This semester (semester ${s.semester})`
    : `Semester ${s.semester}`;
}

/** One subject: its name (rename), delete, and, in later steps, its notes and chat. */
export function SubjectDetail({ id }: { id: string }) {
  const router = useRouter();
  const [subject, setSubject] = useState<SubjectRead | null>(null);
  const [notFound, setNotFound] = useState(false);
  const [name, setName] = useState("");
  const [renaming, setRenaming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.getSubject(id).then(
      (s) => {
        setSubject(s);
        setName(s.name);
      },
      (err: unknown) => {
        if (err instanceof ApiError && err.status === 404) setNotFound(true);
        else setError(errorText(err));
      },
    );
  }, [id]);

  if (notFound) {
    return (
      <p className="text-sm">
        Subject not found.{" "}
        <Link href="/" className="underline">
          Back to your subjects
        </Link>
      </p>
    );
  }
  if (!subject) {
    return error ? (
      <p role="alert" className="text-sm text-red-600">
        {error}
      </p>
    ) : (
      <p className="text-sm opacity-50">Loading…</p>
    );
  }

  async function onRename(e: React.FormEvent) {
    e.preventDefault();
    if (busy) return;
    setBusy(true);
    setError(null);
    try {
      const saved = await api.renameSubject(id, { name });
      setSubject(saved);
      setRenaming(false);
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  }

  async function onDelete() {
    if (busy || !subject) return;
    if (
      !window.confirm(
        `Delete "${subject.name}" with all its notes and its chat? This can't be undone.`,
      )
    ) {
      return;
    }
    setBusy(true);
    try {
      await api.deleteSubject(id);
      router.push("/");
    } catch (err) {
      setError(errorText(err));
      setBusy(false);
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <Link href="/" className="text-sm underline">
        ← All subjects
      </Link>

      {renaming ? (
        <form onSubmit={onRename} className="flex flex-wrap gap-2">
          <label className="sr-only" htmlFor="rename">
            Subject name
          </label>
          <input
            id="rename"
            required
            maxLength={200}
            value={name}
            onChange={(e) => setName(e.target.value)}
            className={`${inputClass} flex-1`}
          />
          <button type="submit" disabled={busy} className="underline">
            Save
          </button>
          <button
            type="button"
            onClick={() => {
              setRenaming(false);
              setName(subject.name);
            }}
            className="underline"
          >
            Cancel
          </button>
        </form>
      ) : (
        <header className="flex flex-col gap-1">
          <h1 className="text-2xl font-semibold">{subject.name}</h1>
          <p className="text-sm opacity-70">{describe(subject)}</p>
        </header>
      )}

      {error && (
        <p role="alert" className="text-sm whitespace-pre-line text-red-600">
          {error}
        </p>
      )}

      <p className="rounded-md border border-dashed border-neutral-300 px-4 py-3 text-sm opacity-70 dark:border-neutral-700">
        Notes and this subject&apos;s chat are coming next.
      </p>

      <div className="flex gap-4 text-sm">
        {!renaming && (
          <button type="button" onClick={() => setRenaming(true)} className="underline">
            Rename
          </button>
        )}
        <button
          type="button"
          onClick={onDelete}
          disabled={busy}
          className="text-red-600 underline disabled:opacity-50"
        >
          Delete subject
        </button>
      </div>
    </div>
  );
}
