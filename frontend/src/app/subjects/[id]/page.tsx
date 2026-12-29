import type { Metadata } from "next";
import { RequireLogin } from "@/components/auth/require-login";
import { SubjectDetail } from "@/components/subjects/subject-detail";

export const metadata: Metadata = { title: "Subject · Study Mate" };

export default async function SubjectPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return (
    <main className="mx-auto flex max-w-3xl flex-col gap-6 px-4 py-10">
      <RequireLogin what="see this subject">
        <SubjectDetail id={id} />
      </RequireLogin>
    </main>
  );
}
