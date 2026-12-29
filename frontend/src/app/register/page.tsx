import type { Metadata } from "next";
import { AuthForm } from "@/components/auth/auth-form";

export const metadata: Metadata = { title: "Sign up · Study Mate" };

export default function RegisterPage() {
  return (
    <main className="mx-auto flex max-w-sm flex-col gap-6 px-4 py-10">
      <h1 className="text-2xl font-semibold">Create your account</h1>
      <AuthForm mode="register" />
    </main>
  );
}
