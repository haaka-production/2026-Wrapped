"use client";

import { use, useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { Globe, Lock } from "lucide-react";

import { InlineNotice, StatePanel } from "@/components/ui/StatePanel";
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
  const [sharing, setSharing] = useState(false);

  const loadWrapped = useCallback(async () => {
    setFetching(true);
    setError(null);
    try {
      await ensureSession();
      const data = await apiFetch<WrappedSession>(`/api/v1/wrapped/${year}`);
      setSessionData(data);
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        try {
          const generated = await apiFetch<WrappedSession>(
            `/api/v1/wrapped/${year}/generate`,
            { method: "POST" },
          );
          setSessionData(generated);
        } catch (genErr) {
          setError(
            genErr instanceof Error
              ? genErr.message
              : "Failed to generate Wrapped recap.",
          );
        }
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
    setSharing(true);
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
    } finally {
      setSharing(false);
    }
  }

  if (loading || fetching) {
    return (
      <StatePanel
        busy
        eyebrow={`Compiling ${year}`}
        title="Building your story…"
        body="Reading your public activity and composing the chapters."
      />
    );
  }

  if (!sessionData) {
    return (
      <StatePanel
        tone="error"
        eyebrow="Something went wrong"
        title="We couldn't load your recap."
        body={error ?? "Please try again, or generate it from the home page."}
        action={
          <div className="flex gap-3">
            <button type="button" onClick={() => void loadWrapped()} className="btn-primary">
              Try again
            </button>
            <Link href="/" className="btn-ghost">
              Back home
            </Link>
          </div>
        }
      />
    );
  }

  const isPublic = sessionData.visibility === "public";

  return (
    <WrappedPlayer
      year={year}
      story={sessionData.story}
      dataCompleteness={sessionData.data_completeness}
      shareUrl={shareUrl}
      toolbar={
        <div className="space-y-4">
          {error && <InlineNotice tone="error">{error}</InlineNotice>}
          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={handleToggleShare}
              disabled={sharing}
              aria-pressed={isPublic}
              className="btn-ghost"
            >
              {isPublic ? (
                <>
                  <Globe className="h-4 w-4 text-ember" aria-hidden />
                  Public link active · revoke
                </>
              ) : (
                <>
                  <Lock className="h-4 w-4 text-bone-400" aria-hidden />
                  Private · publish share link
                </>
              )}
            </button>
            <Link
              href="/dashboard"
              className="text-[13px] text-bone-400 underline-offset-4 transition-colors duration-300 hover:text-bone-50 hover:underline"
            >
              Back to dashboard
            </Link>
          </div>
        </div>
      }
    />
  );
}
