"use client";

import { use, useEffect, useState } from "react";
import Link from "next/link";

import { StatePanel } from "@/components/ui/StatePanel";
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
      <StatePanel
        busy
        eyebrow="Shared recap"
        title="Opening the story…"
        body="Loading a shared TechRap."
      />
    );
  }

  if (notFound || !recap) {
    return (
      <StatePanel
        tone="error"
        eyebrow="Link unavailable"
        title="This recap isn't available."
        body="The share link has expired, been revoked, or never existed."
        action={{ href: "/", label: "Make your own TechRap" }}
      />
    );
  }

  return (
    <WrappedPlayer
      year={recap.year}
      story={recap.story}
      dataCompleteness={recap.data_completeness}
      shareUrl={typeof window !== "undefined" ? window.location.href : null}
      toolbar={
        <div>
          <p className="t-meta">Shared public developer recap</p>
          <Link href="/generate" className="btn-primary mt-4">
            Create your TechRap
          </Link>
        </div>
      }
    />
  );
}
