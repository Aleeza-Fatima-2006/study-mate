import { ChatPanel } from "@/components/chat/chat-panel";

export default function HomePage() {
  return (
    <main className="mx-auto flex max-w-3xl flex-col gap-6 px-4 py-10">
      <header>
        <h1 className="text-2xl font-semibold">Study Mate</h1>
        <p className="text-sm opacity-70">Ask questions about your study material.</p>
      </header>
      <ChatPanel />
    </main>
  );
}
