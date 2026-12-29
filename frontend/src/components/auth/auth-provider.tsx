"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api } from "@/lib/api/client";
import type { LoginRequest, RegisterRequest, UserRead } from "@/lib/api/types";

interface AuthState {
  /** undefined while the first /auth/me check is running, null when logged out. */
  user: UserRead | null | undefined;
  login: (body: LoginRequest) => Promise<void>;
  register: (body: RegisterRequest) => Promise<void>;
  logout: () => Promise<void>;
  /** Re-read the user from the backend, e.g. after the name changed on the profile page. */
  refresh: () => Promise<void>;
}

const AuthContext = createContext<AuthState | null>(null);

/**
 * Knows who is logged in. The session itself is an httpOnly cookie that only the backend can
 * read or clear (ADR-0006), so this asks /auth/me instead of looking at the cookie.
 */
export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserRead | null | undefined>(undefined);

  useEffect(() => {
    api.me().then(setUser, () => setUser(null));
  }, []);

  const login = useCallback(async (body: LoginRequest) => {
    setUser(await api.login(body));
  }, []);

  const register = useCallback(async (body: RegisterRequest) => {
    await api.register(body);
    // Log straight in after signing up.
    setUser(await api.login({ email: body.email, password: body.password }));
  }, []);

  const logout = useCallback(async () => {
    await api.logout();
    setUser(null);
  }, []);

  const refresh = useCallback(async () => {
    setUser(await api.me());
  }, []);

  return (
    <AuthContext.Provider value={{ user, login, register, logout, refresh }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside <AuthProvider>");
  return ctx;
}
