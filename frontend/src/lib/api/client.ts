import { env } from "@/lib/env";
import type {
  ChatEvent,
  ChatMessageRead,
  DocumentCreate,
  DocumentRead,
  LoginRequest,
  ProfileRead,
  ProfileUpdate,
  RegisterRequest,
  SemesterReviewRead,
  SemesterReviewSubmit,
  SubjectCreate,
  SubjectRead,
  SubjectUpdate,
  UserRead,
} from "./types";

const BASE = `${env.apiUrl}/api/v1`;

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
  ) {
    super(message);
  }
}

const FIELD_LABELS: Record<string, string> = {
  email: "Email",
  password: "Password",
  full_name: "Full name",
};

/**
 * One line per invalid field from a FastAPI 422, e.g.
 * "Email: The part after the @-sign is not valid. It should have a period."
 */
function validationMessage(detail: unknown[]): string {
  const lines = detail.flatMap((item) => {
    if (!item || typeof item !== "object") return [];
    const { loc, msg, ctx } = item as { loc?: unknown; msg?: unknown; ctx?: unknown };
    const field = Array.isArray(loc) ? String(loc[loc.length - 1]) : "";
    // `ctx.reason` is the plain explanation (email errors); otherwise use `msg`.
    const reason =
      ctx && typeof ctx === "object" && "reason" in ctx && typeof ctx.reason === "string"
        ? ctx.reason
        : typeof msg === "string"
          ? msg
          : "";
    if (!reason) return [];
    const text = reason.charAt(0).toUpperCase() + reason.slice(1);
    return [field in FIELD_LABELS ? `${FIELD_LABELS[field]}: ${text}` : text];
  });
  return lines.length ? lines.join("\n") : "Please check the form fields and try again.";
}

/** Turn an error response into a readable message (FastAPI sends `{"detail": ...}`). */
async function errorFrom(res: Response): Promise<ApiError> {
  const text = await res.text();
  let message = text || res.statusText;
  try {
    const body: unknown = JSON.parse(text);
    if (body && typeof body === "object" && "detail" in body) {
      const { detail } = body;
      if (typeof detail === "string") message = detail;
      else if (Array.isArray(detail)) message = validationMessage(detail);
    }
  } catch {
    // not JSON: keep the raw text
  }
  return new ApiError(res.status, message);
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    ...init,
    // Send and accept the httpOnly session cookie set by the backend (ADR-0006).
    credentials: "include",
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!res.ok) throw await errorFrom(res);
  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}

export const api = {
  register: (body: RegisterRequest) =>
    request<UserRead>("/auth/register", { method: "POST", body: JSON.stringify(body) }),
  login: (body: LoginRequest) =>
    request<UserRead>("/auth/login", { method: "POST", body: JSON.stringify(body) }),
  logout: () => request<void>("/auth/logout", { method: "POST" }),
  getProfile: () => request<ProfileRead>("/profile"),
  updateProfile: (body: ProfileUpdate) =>
    request<ProfileRead>("/profile", { method: "PATCH", body: JSON.stringify(body) }),
  listSubjects: () => request<SubjectRead[]>("/subjects"),
  getSubject: (id: string) => request<SubjectRead>(`/subjects/${encodeURIComponent(id)}`),
  createSubject: (body: SubjectCreate) =>
    request<SubjectRead>("/subjects", { method: "POST", body: JSON.stringify(body) }),
  renameSubject: (id: string, body: SubjectUpdate) =>
    request<SubjectRead>(`/subjects/${encodeURIComponent(id)}`, {
      method: "PATCH",
      body: JSON.stringify(body),
    }),
  deleteSubject: (id: string) =>
    request<void>(`/subjects/${encodeURIComponent(id)}`, { method: "DELETE" }),
  getSemesterReview: () => request<SemesterReviewRead>("/semester/review"),
  submitSemesterReview: (body: SemesterReviewSubmit) =>
    request<SemesterReviewRead>("/semester/review", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  /** The logged-in user, or null if not logged in. */
  me: async (): Promise<UserRead | null> => {
    try {
      return await request<UserRead>("/auth/me");
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) return null;
      throw err;
    }
  },
  listDocuments: (subjectId: string) =>
    request<DocumentRead[]>(`/subjects/${encodeURIComponent(subjectId)}/documents`),
  createDocument: (subjectId: string, body: DocumentCreate) =>
    request<DocumentRead>(`/subjects/${encodeURIComponent(subjectId)}/documents`, {
      method: "POST",
      body: JSON.stringify(body),
    }),
  /** Upload a PDF / DOCX / Markdown / .txt file as a note. Only its text is kept (ADR-0007). */
  uploadDocument: async (subjectId: string, file: File, title?: string): Promise<DocumentRead> => {
    const form = new FormData();
    form.append("file", file);
    if (title) form.append("title", title);
    // No Content-Type header: the browser sets multipart/form-data with its boundary.
    const res = await fetch(`${BASE}/subjects/${encodeURIComponent(subjectId)}/documents/upload`, {
      method: "POST",
      body: form,
      credentials: "include",
    });
    if (!res.ok) throw await errorFrom(res);
    return (await res.json()) as DocumentRead;
  },
  getChat: (subjectId: string) =>
    request<ChatMessageRead[]>(`/subjects/${encodeURIComponent(subjectId)}/chat`),
  deleteChat: (subjectId: string) =>
    request<void>(`/subjects/${encodeURIComponent(subjectId)}/chat`, { method: "DELETE" }),
  deleteDocument: (id: string) =>
    request<void>(`/documents/${encodeURIComponent(id)}`, { method: "DELETE" }),
};

/** POST a question about one subject and yield parsed SSE events from its chat stream. */
export async function* streamChat(
  subjectId: string,
  question: string,
  signal?: AbortSignal,
): AsyncGenerator<ChatEvent> {
  const res = await fetch(`${BASE}/subjects/${encodeURIComponent(subjectId)}/chat/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
    credentials: "include",
    signal,
  });
  if (!res.ok || !res.body) throw await errorFrom(res);

  const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += value;
    let sep: number;
    while ((sep = buffer.indexOf("\n\n")) !== -1) {
      const raw = buffer.slice(0, sep);
      buffer = buffer.slice(sep + 2);
      const event = /^event: (.*)$/m.exec(raw)?.[1];
      const data = /^data: (.*)$/m.exec(raw)?.[1];
      if (event && data) yield { event, data: JSON.parse(data) } as ChatEvent;
    }
  }
}
