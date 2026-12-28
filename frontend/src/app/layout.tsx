import type { Metadata } from "next";
import Link from "next/link";
import { AuthProvider } from "@/components/auth/auth-provider";
import { UserMenu } from "@/components/auth/user-menu";
import "./globals.css";

export const metadata: Metadata = {
  title: "Study Mate",
  description: "Ask questions about your own study material.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">
        <AuthProvider>
          <header className="border-b border-neutral-200 dark:border-neutral-800">
            <div className="mx-auto flex max-w-3xl items-center justify-between px-4 py-3">
              <Link href="/" className="font-semibold">
                Study Mate
              </Link>
              <UserMenu />
            </div>
          </header>
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}
