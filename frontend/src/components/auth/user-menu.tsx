"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "./auth-provider";

/** Header corner: who is logged in plus "Log out", or links to log in / sign up. */
export function UserMenu() {
  const { user, logout } = useAuth();
  const router = useRouter();

  if (user === undefined) return <span className="text-sm opacity-50">…</span>;

  if (user === null) {
    return (
      <nav className="flex gap-4 text-sm">
        <Link href="/login" className="underline">
          Log in
        </Link>
        <Link href="/register" className="underline">
          Sign up
        </Link>
      </nav>
    );
  }

  return (
    <div className="flex items-center gap-4 text-sm">
      <span>
        Logged in as <span className="font-medium">{user.full_name}</span>{" "}
        <span className="opacity-60">({user.email})</span>
      </span>
      <Link href="/profile" className="underline">
        Profile
      </Link>
      <button
        type="button"
        onClick={async () => {
          await logout();
          router.push("/login");
        }}
        className="underline"
      >
        Log out
      </button>
    </div>
  );
}
