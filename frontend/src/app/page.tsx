import { RequireLogin } from "@/components/auth/require-login";
import { SubjectDashboard } from "@/components/subjects/subject-dashboard";

export default function HomePage() {
  return (
    <main className="mx-auto flex max-w-3xl flex-col gap-6 px-4 py-10">
      <header>
        <h1 className="text-2xl font-semibold">Your subjects</h1>
        <p className="text-sm opacity-70">Each subject keeps its own notes and its own chat.</p>
      </header>
      <RequireLogin what="see your subjects and ask questions about your study material">
        <SubjectDashboard />
      </RequireLogin>
    </main>
  );
}
