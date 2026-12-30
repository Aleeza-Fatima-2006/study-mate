"use client";

import { useEffect, useRef, useState } from "react";
import { ApiError, api, streamChat } from "@/lib/api/client";
import type { SourceRef } from "@/lib/api/types";

interface Bubble {
  key: string;
  role: "user" | "assistant";
  content: string;
  sources: SourceRef[];
  error?: string;
}

function errorText(err: unknown): string {
  return err instanceof ApiError ? err.message : "Could not reach the server. Is it running?";
}

/**
 * A subject's chat: the saved conversation plus a box for the next question. Answers stream
 * in. The backend saves both sides and sends Claude the recent messages, so follow-ups work.
 */
export function ChatPanel({ subjectId }: { subjectId: string }) {
  const [bubbles, setBubbles] = useState<Bubble[] | null>(null);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);
  const endRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    api.getChat(subjectId).then(
      (messages) =>
        setBubbles(
          messages.map((m) => ({
            key: m.id,
            role: m.role,
            content: m.content,
            sources: m.sources,
          })),
        ),
      (err: unknown) => setError(errorText(err)),
    );
    return () => abortRef.current?.abort();
  }, [subjectId]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "nearest" });
  }, [bubbles]);

  /** Change the last bubble (the answer being streamed). */
  function updateAnswer(change: (b: Bubble) => Bubble) {
    setBubbles((all) => {
      if (!all || all.length === 0) return all;
      const last = all[all.length - 1];
      return last ? [...all.slice(0, -1), change(last)] : all;
    });
  }

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    const text = question.trim();
    if (!text || loading) return;
    abortRef.current?.abort();
    abortRef.current = new AbortController();
    const stamp = Date.now();
    setBubbles((all) => [
      ...(all ?? []),
      { key: `q-${stamp}`, role: "user", content: text, sources: [] },
      { key: `a-${stamp}`, role: "assistant", content: "", sources: [] },
    ]);
    setQuestion("");
    setError(null);
    setLoading(true);
    try {
      for await (const ev of streamChat(subjectId, text, abortRef.current.signal)) {
        if (ev.event === "sources") updateAnswer((b) => ({ ...b, sources: ev.data }));
        else if (ev.event === "token")
          updateAnswer((b) => ({ ...b, content: b.content + ev.data.text }));
        else if (ev.event === "error") updateAnswer((b) => ({ ...b, error: ev.data.message }));
      }
    } catch (err) {
      if ((err as Error).name !== "AbortError")
        updateAnswer((b) => ({ ...b, error: errorText(err) }));
    } finally {
      setLoading(false);
    }
  }

  async function onDeleteChat() {
    if (!window.confirm("Delete this subject's whole chat? Its notes stay.")) return;
    abortRef.current?.abort();
    try {
      await api.deleteChat(subjectId);
      setBubbles([]);
    } catch (err) {
      setError(errorText(err));
    }
  }

  return (
    <section className="flex flex-col gap-4">
      {bubbles === null && !error && <p className="text-sm opacity-50">Loading chat…</p>}
      {bubbles?.length === 0 && (
        <p className="text-sm opacity-60">No messages yet. Ask your first question below.</p>
      )}

      {bubbles && bubbles.length > 0 && (
        <ol className="flex flex-col gap-3" aria-label="Chat messages">
          {bubbles.map((b) => (
            <li
              key={b.key}
              className={
                b.role === "user"
                  ? "max-w-[85%] self-end rounded-lg bg-neutral-900 px-3 py-2 whitespace-pre-wrap text-white dark:bg-neutral-100 dark:text-neutral-900"
                  : "max-w-[95%] rounded-lg border border-neutral-300 px-3 py-2 dark:border-neutral-700"
              }
            >
              <span className="sr-only">{b.role === "user" ? "You:" : "Study Mate:"}</span>
              {b.content && <div className="leading-relaxed whitespace-pre-wrap">{b.content}</div>}
              {b.role === "assistant" && !b.content && !b.error && (
                <span className="text-sm opacity-50">Thinking…</span>
              )}
              {b.error && <p className="text-sm text-red-600">{b.error}</p>}
              {b.sources.length > 0 && (
                <details className="mt-2 text-sm opacity-80">
                  <summary className="cursor-pointer">Sources ({b.sources.length})</summary>
                  <ol className="mt-1 flex flex-col gap-1">
                    {b.sources.map((s) => (
                      <li key={`${b.key}-${s.id}`}>
                        <span className="font-medium">
                          [{s.id}] {s.document_title}
                        </span>{" "}
                        <span className="opacity-60">({s.score.toFixed(2)})</span>
                      </li>
                    ))}
                  </ol>
                </details>
              )}
            </li>
          ))}
        </ol>
      )}
      <div ref={endRef} />

      {error && (
        <p role="alert" className="text-sm text-red-600">
          {error}
        </p>
      )}

      <form onSubmit={onSubmit} className="flex gap-2">
        <label className="sr-only" htmlFor={`question-${subjectId}`}>
          Your question
        </label>
        <input
          id={`question-${subjectId}`}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          maxLength={8000}
          placeholder="Ask about this subject's notes…"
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

      {bubbles && bubbles.length > 0 && (
        <button
          type="button"
          onClick={onDeleteChat}
          disabled={loading}
          className="self-start text-sm text-red-600 underline disabled:opacity-50"
        >
          Delete chat
        </button>
      )}
    </section>
  );
}
