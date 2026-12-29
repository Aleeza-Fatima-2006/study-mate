// Mirrors backend Pydantic schemas (backend/app/schemas). Keep in sync; see docs/api/README.md.

export interface RegisterRequest {
  email: string;
  password: string; // 8..128 chars
  full_name: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface UserRead {
  id: string;
  email: string;
  full_name: string;
  created_at: string;
}

export interface ProfileRead {
  email: string;
  full_name: string;
  university: string | null;
  degree: string | null;
  semester: number | null; // 1..12
  interests: string[];
}

/** PATCH: send only the fields to change; null clears one (except full_name). */
export interface ProfileUpdate {
  full_name?: string;
  university?: string | null;
  degree?: string | null;
  semester?: number | null;
  interests?: string[];
}

export type SubjectKind = "semester" | "self_study";
/** current = this semester's university subject · previous = another semester's. */
export type SubjectGroup = "current" | "self_study" | "previous";

export interface SubjectRead {
  id: string;
  name: string;
  kind: SubjectKind;
  semester: number | null;
  archived: boolean;
  group: SubjectGroup;
  created_at: string;
}

export interface SubjectCreate {
  name: string;
  kind: SubjectKind;
}

export interface SubjectUpdate {
  name: string;
}

export interface DocumentRead {
  id: string;
  subject_id: string;
  title: string;
  source: string | null;
  created_at: string;
}

export interface DocumentCreate {
  title: string;
  text: string;
  source?: string | null;
  metadata?: Record<string, unknown>;
}

export interface SourceRef {
  id: number;
  chunk_id: string;
  document_id: string;
  document_title: string;
  score: number;
  preview: string;
}

export type ChatEvent =
  | { event: "sources"; data: SourceRef[] }
  | { event: "token"; data: { text: string } }
  | { event: "done"; data: Record<string, never> }
  | { event: "error"; data: { message: string } };
