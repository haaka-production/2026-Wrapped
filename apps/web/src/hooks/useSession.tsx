"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";

import { ApiError, apiFetch } from "@/lib/api";

export interface AnonymousSession {
  session_id: string;
  status: string;
  created_at: string;
  expires_at: string;
  last_active_at: string;
}

interface SessionContextValue {
  session: AnonymousSession | null;
  loading: boolean;
  ensureSession: () => Promise<AnonymousSession>;
  refreshSession: () => Promise<AnonymousSession | null>;
  resetSession: () => Promise<void>;
}

const SessionContext = createContext<SessionContextValue | null>(null);

export function SessionProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<AnonymousSession | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshSession =
    useCallback(async (): Promise<AnonymousSession | null> => {
      try {
        const active = await apiFetch<AnonymousSession>(
          "/api/v1/sessions/current",
        );
        setSession(active);
        return active;
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) {
          setSession(null);
          return null;
        }
        setSession(null);
        return null;
      } finally {
        setLoading(false);
      }
    }, []);

  useEffect(() => {
    void refreshSession();
  }, [refreshSession]);

  const ensureSession = useCallback(async (): Promise<AnonymousSession> => {
    if (session) return session;
    const created = await apiFetch<AnonymousSession>(
      "/api/v1/sessions/anonymous",
      { method: "POST" },
    );
    setSession(created);
    return created;
  }, [session]);

  const resetSession = useCallback(async () => {
    try {
      await apiFetch<{ status: string }>("/api/v1/sessions/current", {
        method: "DELETE",
      });
    } finally {
      setSession(null);
    }
  }, []);

  return (
    <SessionContext.Provider
      value={{
        session,
        loading,
        ensureSession,
        refreshSession,
        resetSession,
      }}
    >
      {children}
    </SessionContext.Provider>
  );
}

export function useSession(): SessionContextValue {
  const ctx = useContext(SessionContext);
  if (!ctx) {
    throw new Error("useSession must be used inside SessionProvider");
  }
  return ctx;
}
