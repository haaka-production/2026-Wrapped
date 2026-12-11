"use client";

import { use, useEffect, useState } from "react";
import Link from "next/link";

import { WrappedPlayer } from "@/components/wrapped/WrappedPlayer";
import { apiFetch } from "@/lib/api";
import type { PublicWrapped } from "@/types/analytics";

export default function SharedWrappedPage({
  params,
}: {
  params: Promise<{ token: string }>;
}) {
  const { token } = use(params);
  const [recap, setRecap] = useState<PublicWrapped | null>(null);
  const [loading, setLoading] = useState(true);
  const [notFound, setNotFound] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const data = await apiFetch<PublicWrapped>(
          `/api/v1/public/${encodeURIComponent(token)}`,
        );
        setRecap(data);
      } catch {
        setNotFound(true);
      } finally {
        setLoading(false);
      }
    }
    void load();
  }, [token]);

  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center text-slate-400">
        Loading shared TechRap...
      </main>
    );
  }

  if (notFound || !recap) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center px-6 text-center">
        <h1 className="text-2xl font-bold text-white">
          Shared TechRap not available
        </h1>
        <p className="mt-2 text-sm text-slate-400">
          This share link has expired, been revoked, or does not exist.
        </p>
        <Link
          href="/"
          className="mt-6 rounded-xl bg-white/10 px-4 py-2 text-xs font-medium text-white hover:bg-white/15"
        >
          Generate Your Own TechRap
        </Link>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-4xl px-4 py-10">
      <header className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white">
            TechRap {recap.year}
          </h1>
          <p className="text-xs text-slate-400">Shared public developer recap</p>
        </div>
        <Link
          href="/generate"
          className="rounded-xl border border-white/10 px-3.5 py-2 text-xs text-slate-300 hover:bg-white/5"
        >
          Create Your TechRap
        </Link>
      </header>

      <WrappedPlayer
        year={recap.year}
        story={recap.story}
        dataCompleteness={recap.data_completeness}
        shareUrl={typeof window !== "undefined" ? window.location.href : null}
      />
    </main>
  );
}
