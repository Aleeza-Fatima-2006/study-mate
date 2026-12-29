import type { Metadata } from "next";
import { RequireLogin } from "@/components/auth/require-login";
import { ProfileForm } from "@/components/profile/profile-form";

export const metadata: Metadata = { title: "Profile · Study Mate" };

export default function ProfilePage() {
  return (
    <main className="mx-auto flex max-w-sm flex-col gap-6 px-4 py-10">
      <h1 className="text-2xl font-semibold">Your profile</h1>
      <RequireLogin what="see your profile">
        <ProfileForm />
      </RequireLogin>
    </main>
  );
}
