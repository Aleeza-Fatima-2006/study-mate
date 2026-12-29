"use client";

import { useRef, useState } from "react";
import { streamChat } from "@/lib/api/client";
import type { SourceRef } from "@/lib/api/types";

/** Ask questions about one subject's notes; answers stream in with their sources. */
export function ChatPanel({ subjectId }: { subjectId: string }) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState<SourceRef[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim() || loading) return;
    abortRef.current?.abort();
    abortRef.current = new AbortController();
    setAnswer("");
    setSources([]);
    setError(null);
    setLoading(true);
    try {
      for await (const ev of streamChat(subjectId, question, abortRef.current.signal)) {
        if (ev.event === "sources") setSources(ev.data);
        else if (ev.event === "token") setAnswer((a) => a + ev.data.text);
        else if (ev.event === "error") setError(ev.data.message);
      }
    } catch (err) {
      if ((err as Error).name !== "AbortError") setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="flex flex-col gap-4">
      <form onSubmit={onSubmit} className="flex gap-2">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask about your notes…"
          className="flex-1 rounded-md border border-neutral-300 bg-transparent px-3 py-2 dark:border-neutral-700"
        />
        <button
          type="submit"
          disabled={loading}
          className="rounded-md bg-neutral-900 px-4 py-2 text-white disabled:opacity-50 dark:bg-neutral-100 dark:text-neutral-900"
        >
          {loading ? "Thinking…" : "Ask"}
        </button>
      </form>

      {error && <p className="text-sm text-red-600">{error}</p>}
      {answer && <article className="leading-relaxed whitespace-pre-wrap">{answer}</article>}

      {sources.length > 0 && (
        <ol className="flex flex-col gap-2 text-sm opacity-80">
          {sources.map((s) => (
            <li key={s.chunk_id}>
              <span className="font-medium">
                [{s.id}] {s.document_title}
              </span>{" "}
              <span className="opacity-60">({s.score.toFixed(2)})</span>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
