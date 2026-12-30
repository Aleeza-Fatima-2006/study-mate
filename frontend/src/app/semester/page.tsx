import type { Metadata } from "next";
import { RequireLogin } from "@/components/auth/require-login";
import { SemesterReview } from "@/components/semester/semester-review";

export const metadata: Metadata = { title: "New semester · Study Mate" };

export default function SemesterPage() {
  return (
    <main className="mx-auto flex max-w-3xl flex-col gap-6 px-4 py-10">
      <h1 className="text-2xl font-semibold">New semester</h1>
      <RequireLogin what="set up your semester">
        <SemesterReview />
      </RequireLogin>
    </main>
  );
}
