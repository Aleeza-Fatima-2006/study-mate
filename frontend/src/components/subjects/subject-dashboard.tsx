"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { ApiError, api } from "@/lib/api/client";
import type { SemesterReviewRead, SubjectGroup, SubjectKind, SubjectRead } from "@/lib/api/types";

const inputClass =
  "rounded-md border border-neutral-300 bg-transparent px-3 py-2 dark:border-neutral-700";

const SECTIONS: { group: SubjectGroup; title: string; empty: string }[] = [
  { group: "current", title: "This semester", empty: "No subjects for this semester yet." },
  { group: "self_study", title: "Self-study", empty: "No self-study subjects yet." },
  { group: "previous", title: "Previous semesters", empty: "" },
];

function errorText(err: unknown): string {
  return err instanceof ApiError ? err.message : "Could not reach the server. Is it running?";
}

/** Home page for a logged-in student: their subjects by group, and a form to add one. */
export function SubjectDashboard() {
  const [subjects, setSubjects] = useState<SubjectRead[] | null>(null);
  const [semester, setSemester] = useState<number | null | undefined>(undefined);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [review, setReview] = useState<SemesterReviewRead | null>(null);

  const load = useCallback(async () => {
    try {
      const [list, profile, pending] = await Promise.all([
        api.listSubjects(),
        api.getProfile(),
        api.getSemesterReview(),
      ]);
      setSubjects(list);
      setSemester(profile.semester);
      setReview(pending);
    } catch (err) {
      setLoadError(errorText(err));
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  if (loadError) {
    return (
      <p role="alert" className="text-sm text-red-600">
        {loadError}
      </p>
    );
  }
  if (!subjects || semester === undefined) return <p className="text-sm opacity-50">Loading…</p>;

  return (
    <div className="flex flex-col gap-8">
      {review && <ReviewBanner review={review} />}
      {SECTIONS.map(({ group, title, empty }) => {
        const items = subjects.filter((s) => s.group === group);
        if (group === "previous" && items.length === 0) return null;
        return (
          <section key={group} className="flex flex-col gap-2">
            <h2 className="text-lg font-semibold">
              {title}
              {group === "current" && semester !== null && (
                <span className="ml-2 text-sm font-normal opacity-60">Semester {semester}</span>
              )}
            </h2>
            {items.length === 0 ? (
              <p className="text-sm opacity-60">{empty}</p>
            ) : (
              <ul className="grid gap-2 sm:grid-cols-2">
                {items.map((s) => (
                  <li key={s.id}>
                    <Link
                      href={`/subjects/${s.id}`}
                      className="block rounded-md border border-neutral-300 px-4 py-3 hover:bg-neutral-100 dark:border-neutral-700 dark:hover:bg-neutral-900"
                    >
                      <span className="font-medium">{s.name}</span>
                      {group === "previous" && (
                        <span className="ml-2 text-sm opacity-60">Semester {s.semester}</span>
                      )}
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </section>
        );
      })}

      <AddSubjectForm semester={semester} onAdded={load} />
    </div>
  );
}

function AddSubjectForm({
  semester,
  onAdded,
}: {
  semester: number | null;
  onAdded: () => Promise<void>;
}) {
  const [name, setName] = useState("");
  const [kind, setKind] = useState<SubjectKind>(semester === null ? "self_study" : "semester");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (busy || !name.trim()) return;
    setBusy(true);
    setError(null);
    try {
      await api.createSubject({ name, kind });
      setName("");
      await onAdded();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="flex flex-col gap-2">
      <h2 className="text-lg font-semibold">Add a subject</h2>
      <form onSubmit={onSubmit} className="flex flex-wrap gap-2">
        <label className="sr-only" htmlFor="subject-name">
          Subject name
        </label>
        <input
          id="subject-name"
          required
          maxLength={200}
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="e.g. Databases"
          className={`${inputClass} min-w-48 flex-1`}
        />
        <label className="sr-only" htmlFor="subject-kind">
          Kind
        </label>
        <select
          id="subject-kind"
          value={kind}
          onChange={(e) => setKind(e.target.value as SubjectKind)}
          className={inputClass}
        >
          <option value="semester" disabled={semester === null}>
            {semester === null ? "This semester (set it on your profile)" : `Semester ${semester}`}
          </option>
          <option value="self_study">Self-study</option>
        </select>
        <button
          type="submit"
          disabled={busy}
          className="rounded-md bg-neutral-900 px-4 py-2 text-white disabled:opacity-50 dark:bg-neutral-100 dark:text-neutral-900"
        >
          {busy ? "Adding…" : "Add"}
        </button>
      </form>
      {semester === null && (
        <p className="text-sm opacity-70">
          To add university subjects, first set your current semester on your{" "}
          <Link href="/profile" className="underline">
            profile
          </Link>
          .
        </p>
      )}
      {error && (
        <p role="alert" className="text-sm whitespace-pre-line text-red-600">
          {error}
        </p>
      )}
    </section>
  );
}

/**
 * Asks again on every visit until it's answered: shown while old subjects wait for a decision
 * or the current semester has no subjects yet ("needs review" is worked out by the backend).
 */
function ReviewBanner({ review }: { review: SemesterReviewRead }) {
  if (review.semester === null) return null;
  const pending = review.needs_review.length;
  if (pending === 0 && review.has_current_subjects) return null;
  return (
    <div
      role="status"
      className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-amber-400 bg-amber-50 px-4 py-3 text-sm dark:bg-amber-950"
    >
      <span>
        {pending > 0
          ? `You're in semester ${review.semester} now. Decide what to do with ${pending} subject${pending === 1 ? "" : "s"} from earlier semesters.`
          : `Add your subjects for semester ${review.semester}.`}
      </span>
      <Link href="/semester" className="font-medium underline">
        {pending > 0 ? "Review now" : "Add subjects"}
      </Link>
    </div>
  );
}
