"use client";

import { use, useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { Globe, Lock } from "lucide-react";

import { WrappedPlayer } from "@/components/wrapped/WrappedPlayer";
import { useSession } from "@/hooks/useSession";
import { ApiError, apiFetch } from "@/lib/api";
import type { WrappedSession, WrappedShareResponse } from "@/types/analytics";

export default function WrappedYearPage({
  params,
}: {
  params: Promise<{ year: string }>;
}) {
  const { year: yearParam } = use(params);
  const year = Number(yearParam) || 2026;
  const { loading, ensureSession } = useSession();
  const [sessionData, setSessionData] = useState<WrappedSession | null>(null);
  const [shareUrl, setShareUrl] = useState<string | null>(null);
  const [fetching, setFetching] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadWrapped = useCallback(async () => {
    setFetching(true);
    setError(null);
    try {
      await ensureSession();
      const data = await apiFetch<WrappedSession>(`/api/v1/wrapped/${year}`);
      setSessionData(data);
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        const generated = await apiFetch<WrappedSession>(
          `/api/v1/wrapped/${year}/generate`,
          { method: "POST" },
        );
        setSessionData(generated);
      } else {
        setError(
          err instanceof Error ? err.message : "Failed to load Wrapped recap.",
        );
      }
    } finally {
      setFetching(false);
    }
  }, [year, ensureSession]);

  useEffect(() => {
    if (!loading) {
      void loadWrapped();
    }
  }, [loading, loadWrapped]);

  async function handleToggleShare() {
    if (!sessionData) return;
    setError(null);
    try {
      if (sessionData.visibility === "public") {
        await apiFetch(`/api/v1/wrapped/${year}/share`, { method: "DELETE" });
        setShareUrl(null);
        setSessionData({ ...sessionData, visibility: "private" });
      } else {
        const res = await apiFetch<WrappedShareResponse>(
          `/api/v1/wrapped/${year}/share`,
          { method: "POST" },
        );
        const origin =
          typeof window !== "undefined" ? window.location.origin : "";
        setShareUrl(`${origin}/share/${res.share_token}`);
        setSessionData({ ...sessionData, visibility: "public" });
      }
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to update share status.",
      );
    }
  }

  if (loading || fetching) {
    return (
      <main className="flex min-h-screen items-center justify-center text-slate-400">
        Building your TechRap {year} experience...
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-4xl px-4 py-10">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <Link
          href="/dashboard"
          className="rounded-xl border border-white/10 px-3.5 py-2 text-xs text-slate-300 hover:bg-white/5"
        >
          Back to Dashboard
        </Link>

        {sessionData && (
          <button
            type="button"
            onClick={handleToggleShare}
            className="inline-flex items-center gap-2 rounded-xl border border-white/15 bg-white/5 px-3.5 py-2 text-xs font-medium text-white hover:bg-white/10"
          >
            {sessionData.visibility === "public" ? (
              <>
                <Globe className="h-3.5 w-3.5 text-cyan-400" />
                Public Share Active (Click to Revoke)
              </>
            ) : (
              <>
                <Lock className="h-3.5 w-3.5 text-slate-400" />
                Private Recap (Click to Publish Share Link)
              </>
            )}
          </button>
        )}
      </div>

      {error && (
        <p className="mb-6 rounded-xl border border-red-500/30 bg-red-500/10 p-3.5 text-sm text-red-300">
          {error}
        </p>
      )}

      {sessionData && (
        <WrappedPlayer
          year={year}
          story={sessionData.story}
          dataCompleteness={sessionData.data_completeness}
          shareUrl={shareUrl}
        />
      )}
    </main>
  );
}
