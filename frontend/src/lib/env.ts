// Centralised, typed access to public env vars. Never read process.env elsewhere.
export const env = {
  apiUrl: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000",
} as const;
