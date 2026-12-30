"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ApiError, api } from "@/lib/api/client";
import type { ReviewAction, SemesterReviewRead } from "@/lib/api/types";

const inputClass =
  "rounded-md border border-neutral-300 bg-transparent px-3 py-2 dark:border-neutral-700";

const CHOICES: { action: ReviewAction; label: string; help: string }[] = [
  { action: "keep", label: "Keep", help: "Keep its notes and chat under Previous semesters" },
  { action: "delete_chat", label: "Delete chat", help: "Delete the chat, keep the notes" },
  {
    action: "delete_subject",
    label: "Delete everything",
    help: "Delete the subject, its notes and its chat",
  },
];

function errorText(err: unknown): string {
  return err instanceof ApiError ? err.message : "Could not reach the server. Is it running?";
}

/**
 * After a semester change: decide, per old university subject, what to keep, then add this
 * semester's subjects. Self-study subjects are never listed (the backend leaves them out).
 */
export function SemesterReview() {
  const router = useRouter();
  const [review, setReview] = useState<SemesterReviewRead | null>(null);
  const [choices, setChoices] = useState<Record<string, ReviewAction>>({});
  const [newSubjects, setNewSubjects] = useState<string[]>([""]);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.getSemesterReview().then(
      (r) => {
        setReview(r);
        setChoices(Object.fromEntries(r.needs_review.map((s) => [s.id, "keep" as const])));
      },
      (err: unknown) => setError(errorText(err)),
    );
  }, []);

  if (!review) {
    return error ? (
      <p role="alert" className="text-sm text-red-600">
        {error}
      </p>
    ) : (
      <p className="text-sm opacity-50">Loading…</p>
    );
  }

  if (review.semester === null) {
    return (
      <p className="text-sm">
        First set your current semester on your{" "}
        <Link href="/profile" className="underline">
          profile
        </Link>
        .
      </p>
    );
  }

  const names = newSubjects.map((n) => n.trim()).filter(Boolean);
  const nothingToDo = review.needs_review.length === 0 && review.has_current_subjects;

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (busy || !review) return;
    const doomed = review.needs_review.filter((s) => choices[s.id] === "delete_subject");
    if (
      doomed.length > 0 &&
      !window.confirm(
        `Delete ${doomed.map((s) => `"${s.name}"`).join(", ")} with all notes and chats? ` +
          "This can't be undone.",
      )
    ) {
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await api.submitSemesterReview({
        decisions: review.needs_review.map((s) => ({
          subject_id: s.id,
          action: choices[s.id] ?? "keep",
        })),
        new_subjects: names,
      });
      router.push("/");
    } catch (err) {
      setError(errorText(err));
      setBusy(false);
    }
  }

  if (nothingToDo) {
    return (
      <p className="text-sm">
        All set for semester {review.semester}.{" "}
        <Link href="/" className="underline">
          Back to your subjects
        </Link>
      </p>
    );
  }

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-8">
      {review.needs_review.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-lg font-semibold">Subjects from earlier semesters</h2>
          <p className="text-sm opacity-70">
            Choose what happens to each one. Self-study subjects aren&apos;t affected.
          </p>
          <ul className="flex flex-col gap-3">
            {review.needs_review.map((s) => (
              <li
                key={s.id}
                className="rounded-md border border-neutral-300 px-4 py-3 dark:border-neutral-700"
              >
                <fieldset className="flex flex-col gap-2">
                  <legend className="font-medium">
                    {s.name}
                    <span className="ml-2 text-sm font-normal opacity-60">
                      Semester {s.semester}
                    </span>
                  </legend>
                  <div className="flex flex-wrap gap-4 text-sm">
                    {CHOICES.map((c) => (
                      <label key={c.action} className="flex items-center gap-1" title={c.help}>
                        <input
                          type="radio"
                          name={`choice-${s.id}`}
                          checked={choices[s.id] === c.action}
                          onChange={() => setChoices((all) => ({ ...all, [s.id]: c.action }))}
                        />
                        <span className={c.action === "delete_subject" ? "text-red-600" : ""}>
                          {c.label}
                        </span>
                      </label>
                    ))}
                  </div>
                  <p className="text-xs opacity-60">
                    {CHOICES.find((c) => c.action === choices[s.id])?.help}
                  </p>
                </fieldset>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section className="flex flex-col gap-3">
        <h2 className="text-lg font-semibold">Your subjects for semester {review.semester}</h2>
        <p className="text-sm opacity-70">
          {review.has_current_subjects
            ? "Add more if you like, or leave these empty."
            : "Add the subjects you're studying this semester. You can add more later."}
        </p>
        {newSubjects.map((name, i) => (
          <div key={i} className="flex gap-2">
            <label className="sr-only" htmlFor={`new-subject-${i}`}>
              New subject {i + 1}
            </label>
            <input
              id={`new-subject-${i}`}
              value={name}
              maxLength={200}
              onChange={(e) =>
                setNewSubjects((all) => all.map((n, j) => (j === i ? e.target.value : n)))
              }
              placeholder="e.g. Compilers"
              className={`${inputClass} flex-1`}
            />
            {newSubjects.length > 1 && (
              <button
                type="button"
                onClick={() => setNewSubjects((all) => all.filter((_, j) => j !== i))}
                className="text-sm underline"
                aria-label={`Remove new subject ${i + 1}`}
              >
                Remove
              </button>
            )}
          </div>
        ))}
        <button
          type="button"
          onClick={() => setNewSubjects((all) => [...all, ""])}
          className="self-start text-sm underline"
        >
          + Another subject
        </button>
      </section>

      {error && (
        <p role="alert" className="text-sm whitespace-pre-line text-red-600">
          {error}
        </p>
      )}

      <div className="flex gap-4">
        <button
          type="submit"
          disabled={busy}
          className="rounded-md bg-neutral-900 px-4 py-2 text-white disabled:opacity-50 dark:bg-neutral-100 dark:text-neutral-900"
        >
          {busy ? "Saving…" : "Save"}
        </button>
        <Link href="/" className="self-center text-sm underline">
          Later
        </Link>
      </div>
    </form>
  );
}
