"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  Bar,
  BarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { RefreshCw, Sparkles } from "lucide-react";

import { useSession } from "@/hooks/useSession";
import { apiFetch } from "@/lib/api";
import type { SyncJob, YearlyAnalytics } from "@/types/analytics";
import type { ProfileLink } from "@/types/platform";
import { useRouter } from "next/navigation";

const YEAR = 2026;

function formatMetric(value: number | null): string {
  return value === null ? "Unavailable" : value.toLocaleString();
}

export default function DashboardPage() {
  const router = useRouter();
  const { session, loading, ensureSession } = useSession();
  const [profiles, setProfiles] = useState<ProfileLink[]>([]);
  const [analytics, setAnalytics] = useState<YearlyAnalytics | null>(null);
  const [syncingId, setSyncingId] = useState<string | null>(null);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadDashboard = useCallback(async () => {
    try {
      await ensureSession();
      const [profs, yearly] = await Promise.all([
        apiFetch<ProfileLink[]>("/api/v1/profiles"),
        apiFetch<YearlyAnalytics>(`/api/v1/analytics/${YEAR}`),
      ]);
      setProfiles(profs);
      setAnalytics(yearly);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load dashboard.",
      );
    }
  }, [ensureSession]);

  useEffect(() => {
    if (!loading) {
      void loadDashboard();
    }
  }, [loading, loadDashboard]);

  async function handleSync(profileId: string) {
    setSyncingId(profileId);
    setError(null);
    try {
      await apiFetch<SyncJob>(`/api/v1/sync/${profileId}`, {
        method: "POST",
        body: JSON.stringify({ year: YEAR, run_inline: true }),
      });
      await loadDashboard();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sync failed.");
    } finally {
      setSyncingId(null);
    }
  }

  async function handleGenerateWrapped() {
    setGenerating(true);
    setError(null);
    try {
      await apiFetch(`/api/v1/wrapped/${YEAR}/generate`, { method: "POST" });
      router.push(`/wrapped/${YEAR}`);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to generate Wrapped.",
      );
      setGenerating(false);
    }
  }

  if (loading && !session) {
    return (
      <main className="flex min-h-screen items-center justify-center text-slate-400">
        Loading anonymous session dashboard...
      </main>
    );
  }

  const summary = analytics?.summary;

  return (
    <main className="mx-auto max-w-6xl px-6 py-14">
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">
            {YEAR} Developer Analytics
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            Data completeness:{" "}
            {analytics ? `${Math.round(analytics.data_completeness * 100)}%` : "—"}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <Link
            href="/generate"
            className="rounded-xl border border-white/10 px-4 py-2 text-xs font-medium text-slate-300 hover:bg-white/5"
          >
            Add Public Profiles
          </Link>
          <button
            type="button"
            disabled={generating}
            onClick={handleGenerateWrapped}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-blue-600 px-4 py-2 text-xs font-semibold text-white hover:opacity-90 disabled:opacity-50"
          >
            <Sparkles className="h-4 w-4" />
            {generating ? "Generating..." : `Generate ${YEAR} Wrapped`}
          </button>
        </div>
      </div>

      {error && (
        <p className="mb-6 rounded-xl border border-red-500/30 bg-red-500/10 p-3.5 text-sm text-red-300">
          {error}
        </p>
      )}

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {[
          {
            label: "Public Contributions",
            value: summary ? formatMetric(summary.total_contributions) : "Unavailable",
          },
          {
            label: "Problems Solved (2026)",
            value: summary ? formatMetric(summary.problems_solved) : "Unavailable",
          },
          {
            label: "Public Repositories",
            value: summary ? formatMetric(summary.repositories_created) : "Unavailable",
          },
          {
            label: "Pull Requests Merged",
            value: summary ? formatMetric(summary.pull_requests_merged) : "Unavailable",
          },
          {
            label: "Articles Published",
            value: summary ? formatMetric(summary.articles_published) : "Unavailable",
          },
          {
            label: "Developer Personality",
            value: analytics?.developer_personality.title ?? "Unavailable",
          },
        ].map((card) => (
          <div
            key={card.label}
            className="rounded-2xl border border-white/10 bg-surface/90 p-5"
          >
            <p className="text-xs font-medium text-slate-400">{card.label}</p>
            <p className="mt-2 text-2xl font-bold text-white">{card.value}</p>
          </div>
        ))}
      </section>

      <div className="mt-8 grid gap-6 lg:grid-cols-3">
        <section className="rounded-3xl border border-white/10 bg-surface/90 p-6 lg:col-span-2">
          <h2 className="text-lg font-semibold text-white">
            Monthly Activity ({YEAR})
          </h2>
          <div className="mt-4 h-64 w-full">
            {analytics &&
            analytics.monthly_activity.some((m) => m.count !== null) ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={analytics.monthly_activity.map((m) => ({
                    label: m.label,
                    count: m.count ?? 0,
                  }))}
                >
                  <XAxis dataKey="label" stroke="#94a3b8" fontSize={12} />
                  <YAxis stroke="#94a3b8" fontSize={12} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#0b1026",
                      borderColor: "rgba(255,255,255,0.1)",
                      borderRadius: "12px",
                    }}
                  />
                  <Bar dataKey="count" fill="#7c3aed" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-sm text-slate-400">
                Monthly breakdown unavailable until a public profile is synced.
              </div>
            )}
          </div>
        </section>

        <section className="rounded-3xl border border-white/10 bg-surface/90 p-6">
          <h2 className="text-lg font-semibold text-white">Top Languages</h2>
          <div className="mt-4 space-y-3">
            {analytics && analytics.top_languages.length > 0 ? (
              analytics.top_languages.map((lang) => (
                <div key={lang.language} className="space-y-1">
                  <div className="flex justify-between text-xs text-slate-300">
                    <span>{lang.language}</span>
                    <span>{lang.percentage}%</span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-white/10">
                    <div
                      className="h-full rounded-full bg-cyan-400"
                      style={{ width: `${lang.percentage}%` }}
                    />
                  </div>
                </div>
              ))
            ) : (
              <p className="text-sm text-slate-400">
                Language distribution unavailable.
              </p>
            )}
          </div>
        </section>
      </div>

      <section className="mt-8 rounded-3xl border border-white/10 bg-surface/90 p-6">
        <h2 className="text-lg font-semibold text-white">
          Linked Public Profiles &amp; Coverage
        </h2>
        {profiles.length === 0 ? (
          <p className="mt-3 text-sm text-slate-400">
            No public profiles linked yet.{" "}
            <Link href="/generate" className="text-violet-300 underline">
              Add a public profile
            </Link>{" "}
            to start syncing via MCP.
          </p>
        ) : (
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            {profiles.map((prof) => (
              <div
                key={prof.id}
                className="flex items-center justify-between rounded-2xl border border-white/10 bg-background/60 p-4"
              >
                <div>
                  <p className="text-sm font-semibold capitalize text-white">
                    {prof.platform} — {prof.username}
                  </p>
                  <p className="mt-0.5 text-xs text-slate-400">
                    Last sync:{" "}
                    {prof.last_synced_at
                      ? new Date(prof.last_synced_at).toLocaleString()
                      : "Never"}
                  </p>
                </div>
                <button
                  type="button"
                  disabled={syncingId === prof.id}
                  onClick={() => handleSync(prof.id)}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-white/15 px-3 py-1.5 text-xs font-medium text-white hover:bg-white/10 disabled:opacity-50"
                >
                  <RefreshCw
                    className={`h-3.5 w-3.5 ${
                      syncingId === prof.id ? "animate-spin" : ""
                    }`}
                  />
                  Sync
                </button>
              </div>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
