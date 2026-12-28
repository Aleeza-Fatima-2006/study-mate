import type { Metadata } from "next";
import { AuthForm } from "@/components/auth/auth-form";

export const metadata: Metadata = { title: "Log in · Study Mate" };

export default function LoginPage() {
  return (
    <main className="mx-auto flex max-w-sm flex-col gap-6 px-4 py-10">
      <h1 className="text-2xl font-semibold">Log in</h1>
      <AuthForm mode="login" />
    </main>
  );
}
