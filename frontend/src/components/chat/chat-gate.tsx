"use client";

import Link from "next/link";
import { useAuth } from "@/components/auth/auth-provider";
import { ChatPanel } from "./chat-panel";

/** Chat needs a logged-in user (the backend returns 401 otherwise), so ask to log in first. */
export function ChatGate() {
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
        to ask questions about your study material.
      </p>
    );
  }

  return <ChatPanel />;
}
