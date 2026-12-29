"use client";

import Link from "next/link";
import { useAuth } from "./auth-provider";

/** Shows `children` only to logged-in users; everyone else gets links to log in or sign up. */
export function RequireLogin({ children, what }: { children: React.ReactNode; what: string }) {
  const { user } = useAuth();

  if (user === undefined) return <p className="text-sm opacity-50">Loading…</p>;

  if (user === null) {
    return (
      <p className="rounded-md border border-neutral-300 px-4 py-3 text-sm dark:border-neutral-700">
        <Link href="/login" className="underline">
          Log in
        </Link>{" "}
        or{" "}
        <Link href="/register" className="underline">
          create an account
        </Link>{" "}
        to {what}.
      </p>
    );
  }

  return <>{children}</>;
}
