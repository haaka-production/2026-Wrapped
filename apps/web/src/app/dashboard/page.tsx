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
import { ArrowUpRight, RefreshCw } from "lucide-react";

import { Counter, DrawBar, MotionPrefProvider, Reveal } from "@/components/ui/motion";
import { InlineNotice, StatePanel } from "@/components/ui/StatePanel";
import { useSession } from "@/hooks/useSession";
import { apiFetch } from "@/lib/api";
import type { SyncJob, YearlyAnalytics } from "@/types/analytics";
import type { ProfileLink } from "@/types/platform";
import { useRouter } from "next/navigation";

const YEAR = 2026;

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
      <StatePanel
        busy
        eyebrow="Session"
        title="Loading your dashboard…"
        body="Restoring your anonymous session."
      />
    );
  }

  const summary = analytics?.summary;
  const metrics: { label: string; value: number | null | undefined }[] = [
    { label: "Public contributions", value: summary?.total_contributions },
    { label: `Problems solved (${YEAR})`, value: summary?.problems_solved },
    { label: "Public repositories", value: summary?.repositories_created },
    { label: "Pull requests merged", value: summary?.pull_requests_merged },
    { label: "Articles published", value: summary?.articles_published },
  ];

  return (
    <MotionPrefProvider>
      <main className="mx-auto max-w-[1400px] px-5 pb-24 pt-28 sm:px-8">
        <header className="flex flex-wrap items-end justify-between gap-8">
          <div>
            <p className="t-meta">Dashboard · {YEAR}</p>
            <h1 className="t-display mt-4 text-display-md text-bone-50">
              The numbers <em className="not-italic text-ember">behind</em> the story.
            </h1>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <Link href="/" className="btn-ghost">
              Add public profiles
            </Link>
            <button
              type="button"
              disabled={generating}
              onClick={handleGenerateWrapped}
              className="btn-ember"
            >
              {generating ? "Generating…" : `Generate ${YEAR} Wrapped`}
              <ArrowUpRight className="h-4 w-4" aria-hidden />
            </button>
          </div>
        </header>

        <div className="mt-6 flex items-center gap-4">
          <span className="t-meta shrink-0">
            Data completeness{" "}
            <span className="text-bone-50">
              {analytics ? `${Math.round(analytics.data_completeness * 100)}%` : "—"}
            </span>
          </span>
          <div className="max-w-xs flex-1">
            <DrawBar percent={analytics ? analytics.data_completeness * 100 : 0} />
          </div>
        </div>

        {error && (
          <div className="mt-8">
            <InlineNotice tone="error">{error}</InlineNotice>
          </div>
        )}

        {/* Metrics — a ruled strip, not a grid of cards */}
        <section aria-label="Summary" className="mt-14 grid border-t border-[color:var(--line)] sm:grid-cols-2 lg:grid-cols-5">
          {metrics.map((m, i) => (
            <Reveal
              key={m.label}
              delay={i * 0.06}
              className="border-b border-[color:var(--line)] py-6 sm:pr-6 lg:border-b-0 lg:border-r lg:px-6 lg:first:pl-0 lg:last:border-r-0"
            >
              <p className="t-meta">{m.label}</p>
              <p className="mt-3 font-display text-5xl text-bone-50">
                {typeof m.value === "number" ? <Counter value={m.value} duration={1.4} /> : (
                  <span className="hatch px-2 font-mono text-xs text-bone-400">
                    unavailable
                  </span>
                )}
              </p>
            </Reveal>
          ))}
        </section>

        {analytics?.developer_personality && (
          <Reveal className="mt-10 grid gap-3 border-t border-[color:var(--line)] pt-6 sm:grid-cols-12">
            <p className="t-meta sm:col-span-3">Developer personality</p>
            <p className="font-display text-3xl text-ember sm:col-span-4">
              {analytics.developer_personality.title}
            </p>
            <p className="text-sm leading-relaxed text-bone-400 sm:col-span-5">
              {analytics.developer_personality.reason}
            </p>
          </Reveal>
        )}

        <div className="mt-16 grid gap-14 lg:grid-cols-12">
          <section className="lg:col-span-8" aria-label="Monthly activity">
            <div className="flex items-baseline justify-between">
              <h2 className="font-display text-3xl text-bone-50">Monthly activity</h2>
              <span className="t-meta">{YEAR}</span>
            </div>
            <div className="rule mt-4" />
            <div className="mt-6 h-72 w-full">
              {analytics &&
              analytics.monthly_activity.some((m) => m.count !== null) ? (
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={analytics.monthly_activity.map((m) => ({
                      label: m.label,
                      count: m.count ?? 0,
                    }))}
                    margin={{ top: 8, right: 0, left: -18, bottom: 0 }}
                  >
                    <XAxis
                      dataKey="label"
                      stroke="#6e6e6e"
                      fontSize={11}
                      tickLine={false}
                      axisLine={{ stroke: "rgba(255,255,255,0.12)" }}
                      fontFamily="var(--font-mono)"
                    />
                    <YAxis
                      stroke="#6e6e6e"
                      fontSize={11}
                      tickLine={false}
                      axisLine={false}
                      fontFamily="var(--font-mono)"
                    />
                    <Tooltip
                      cursor={{ fill: "rgba(255,255,255,0.04)" }}
                      contentStyle={{
                        backgroundColor: "#1f1f1f",
                        border: "1px solid rgba(255,255,255,0.18)",
                        borderRadius: 2,
                        fontSize: 12,
                        color: "#ffffff",
                      }}
                      labelStyle={{ color: "#9a9a9a", fontFamily: "var(--font-mono)", fontSize: 10 }}
                      itemStyle={{ color: "#ffffff" }}
                    />
                    <Bar
                      dataKey="count"
                      fill="#ffffff"
                      fillOpacity={0.85}
                      radius={[1, 1, 0, 0]}
                      isAnimationActive
                      animationDuration={900}
                      animationEasing="ease-out"
                      activeBar={{ fill: "#1ed760", fillOpacity: 1 }}
                    />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div className="hatch flex h-full items-center justify-center px-6 text-center text-sm text-bone-400">
                  Monthly breakdown unavailable until a public profile is synced.
                </div>
              )}
            </div>
          </section>

          <section className="lg:col-span-4" aria-label="Top languages">
            <h2 className="font-display text-3xl text-bone-50">Top languages</h2>
            <div className="rule mt-4" />
            <ol className="mt-4">
              {analytics && analytics.top_languages.length > 0 ? (
                analytics.top_languages.map((lang, i) => (
                  <Reveal as="li" key={lang.language} delay={i * 0.05} className="py-3">
                    <div className="flex items-baseline justify-between text-sm">
                      <span className="text-bone-50">{lang.language}</span>
                      <span className="font-mono text-xs tabular-nums text-bone-400">
                        {lang.percentage}%
                      </span>
                    </div>
                    <div className="mt-2">
                      <DrawBar
                        percent={lang.percentage}
                        delay={i * 0.05}
                        className={i === 0 ? "bg-ember" : "bg-bone-200/70"}
                      />
                    </div>
                  </Reveal>
                ))
              ) : (
                <li className="py-4 text-sm text-bone-400">Language distribution unavailable.</li>
              )}
            </ol>
          </section>
        </div>

        <section className="mt-16" aria-label="Linked profiles">
          <div className="flex items-baseline justify-between">
            <h2 className="font-display text-3xl text-bone-50">Linked profiles &amp; coverage</h2>
            <span className="t-meta">{profiles.length} linked</span>
          </div>
          <div className="rule mt-4" />
          {profiles.length === 0 ? (
            <p className="mt-6 text-sm text-bone-400">
              No public profiles linked yet.{" "}
              <Link href="/" className="text-ember underline-offset-4 hover:underline">
                Add a public profile
              </Link>{" "}
              to start syncing via MCP.
            </p>
          ) : (
            <ul>
              {profiles.map((prof) => (
                <li
                  key={prof.id}
                  className="group flex flex-wrap items-center justify-between gap-4 border-b border-[color:var(--line)] py-5 transition-colors duration-300 hover:border-bone-400"
                >
                  <div>
                    <p className="text-lg capitalize text-bone-50">
                      {prof.platform}
                      <span className="text-bone-600"> / </span>
                      <span className="normal-case">{prof.username}</span>
                    </p>
                    <p className="mt-1 font-mono text-[13px] text-bone-400">
                      Last sync{" "}
                      {prof.last_synced_at
                        ? new Date(prof.last_synced_at).toLocaleString()
                        : "never"}
                    </p>
                  </div>
                  <button
                    type="button"
                    disabled={syncingId === prof.id}
                    onClick={() => handleSync(prof.id)}
                    className="btn-ghost !px-4 !py-2"
                  >
                    <RefreshCw
                      className={`h-3.5 w-3.5 ${syncingId === prof.id ? "animate-spin" : ""}`}
                      aria-hidden
                    />
                    {syncingId === prof.id ? "Syncing" : "Sync"}
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>
      </main>
    </MotionPrefProvider>
  );
}
