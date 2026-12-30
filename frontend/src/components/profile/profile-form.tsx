"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useAuth } from "@/components/auth/auth-provider";
import { ApiError, api } from "@/lib/api/client";
import type { ProfileRead } from "@/lib/api/types";

const inputClass =
  "rounded-md border border-neutral-300 bg-transparent px-3 py-2 dark:border-neutral-700";
const SEMESTERS = Array.from({ length: 12 }, (_, i) => i + 1);

/** "AI, databases , ,Maths" -> ["AI", "databases", "Maths"] (the backend also dedupes). */
function parseInterests(text: string): string[] {
  return text
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

export function ProfileForm() {
  const { refresh } = useAuth();
  const router = useRouter();
  const [profile, setProfile] = useState<ProfileRead | null>(null);
  const [fullName, setFullName] = useState("");
  const [university, setUniversity] = useState("");
  const [degree, setDegree] = useState("");
  const [semester, setSemester] = useState("");
  const [interests, setInterests] = useState("");
  const [status, setStatus] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  function fill(p: ProfileRead) {
    setProfile(p);
    setFullName(p.full_name);
    setUniversity(p.university ?? "");
    setDegree(p.degree ?? "");
    setSemester(p.semester ? String(p.semester) : "");
    setInterests(p.interests.join(", "));
  }

  useEffect(() => {
    api.getProfile().then(fill, (err: unknown) =>
      setStatus({
        ok: false,
        text: err instanceof Error ? err.message : "Could not load profile",
      }),
    );
  }, []);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (busy || !profile) return;
    setBusy(true);
    setStatus(null);
    try {
      const saved = await api.updateProfile({
        full_name: fullName,
        university: university || null,
        degree: degree || null,
        semester: semester ? Number(semester) : null,
        interests: parseInterests(interests),
      });
      const semesterChanged = saved.semester !== null && saved.semester !== profile.semester;
      fill(saved);
      await refresh(); // the header shows the name
      if (semesterChanged) {
        // New semester: ask about old subjects and this semester's subjects straight away.
        router.push("/semester");
        return;
      }
      setStatus({ ok: true, text: "Saved." });
    } catch (err) {
      setStatus({
        ok: false,
        text: err instanceof ApiError ? err.message : "Could not reach the server. Is it running?",
      });
    } finally {
      setBusy(false);
    }
  }

  if (!profile) {
    return status ? (
      <p role="alert" className="text-sm text-red-600">
        {status.text}
      </p>
    ) : (
      <p className="text-sm opacity-50">Loading…</p>
    );
  }

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-4">
      <p className="text-sm opacity-70">{profile.email}</p>
      <label className="flex flex-col gap-1 text-sm">
        Full name
        <input
          required
          maxLength={200}
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          className={inputClass}
        />
      </label>
      <label className="flex flex-col gap-1 text-sm">
        University
        <input
          maxLength={200}
          value={university}
          onChange={(e) => setUniversity(e.target.value)}
          placeholder="e.g. University of Lahore"
          className={inputClass}
        />
      </label>
      <label className="flex flex-col gap-1 text-sm">
        Degree
        <input
          maxLength={200}
          value={degree}
          onChange={(e) => setDegree(e.target.value)}
          placeholder="e.g. BS Computer Science"
          className={inputClass}
        />
      </label>
      <label className="flex flex-col gap-1 text-sm">
        Current semester
        <select
          value={semester}
          onChange={(e) => setSemester(e.target.value)}
          className={inputClass}
        >
          <option value="">Not set</option>
          {SEMESTERS.map((n) => (
            <option key={n} value={n}>
              Semester {n}
            </option>
          ))}
        </select>
      </label>
      <label className="flex flex-col gap-1 text-sm">
        Interests
        <input
          value={interests}
          onChange={(e) => setInterests(e.target.value)}
          placeholder="e.g. AI, databases, maths"
          className={inputClass}
        />
        <span className="opacity-60">Separate with commas. Up to 20.</span>
      </label>

      {status && (
        <p
          role={status.ok ? "status" : "alert"}
          className={`text-sm whitespace-pre-line ${status.ok ? "text-green-700" : "text-red-600"}`}
        >
          {status.text}
        </p>
      )}

      <button
        type="submit"
        disabled={busy}
        className="rounded-md bg-neutral-900 px-4 py-2 text-white disabled:opacity-50 dark:bg-neutral-100 dark:text-neutral-900"
      >
        {busy ? "Saving…" : "Save profile"}
      </button>
    </form>
  );
}
