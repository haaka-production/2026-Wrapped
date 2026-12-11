"use client";

import {
  Suspense,
  useCallback,
  useEffect,
  useState,
  type FormEvent,
} from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import {
  CheckCircle2,
  Compass,
  Loader2,
  Sparkles,
  Trash2,
} from "lucide-react";

import { useSession } from "@/hooks/useSession";
import { apiFetch } from "@/lib/api";
import type { SyncJob } from "@/types/analytics";
import type {
  DiscoveryResponse,
  MCPPlatformCatalogEntry,
  ProfileLink,
} from "@/types/platform";

const YEAR = 2026;

function GenerateContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { ensureSession } = useSession();

  const [platforms, setPlatforms] = useState<MCPPlatformCatalogEntry[]>([]);
  const [githubInput, setGithubInput] = useState(
    searchParams.get("github") ?? "",
  );
  const [handles, setHandles] = useState<Record<string, string>>({});
  const [linkedProfiles, setLinkedProfiles] = useState<ProfileLink[]>([]);
  const [syncJobs, setSyncJobs] = useState<SyncJob[]>([]);
  const [discovering, setDiscovering] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [discoveryNote, setDiscoveryNote] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadInitial = useCallback(async () => {
    try {
      const cat = await apiFetch<{ platforms: MCPPlatformCatalogEntry[] }>(
        "/api/v1/platforms",
      );
      setPlatforms(cat.platforms);
      await ensureSession();
      const existing = await apiFetch<ProfileLink[]>("/api/v1/profiles");
      setLinkedProfiles(existing);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to initialize session.",
      );
    }
  }, [ensureSession]);

  useEffect(() => {
    void loadInitial();
  }, [loadInitial]);

  async function handleDiscover(e?: FormEvent) {
    e?.preventDefault();
    const target = githubInput.trim();
    if (!target) {
      setError("Enter a GitHub username or profile URL to discover profiles.");
      return;
    }
    setDiscovering(true);
    setError(null);
    setDiscoveryNote(null);
    try {
      await ensureSession();
      const disc = await apiFetch<DiscoveryResponse>("/api/v1/discovery", {
        method: "POST",
        body: JSON.stringify({ platform: "github", username_or_url: target }),
      });
      const nextHandles: Record<string, string> = {
        ...handles,
        github: disc.source_username ?? target,
      };
      for (const found of disc.profiles) {
        if (!nextHandles[found.platform]) {
          nextHandles[found.platform] = found.username;
        }
      }
      setHandles(nextHandles);
      setDiscoveryNote(
        disc.profiles.length > 0
          ? `Discovered ${disc.profiles.length} linked public profile(s) from GitHub.`
          : "GitHub profile verified. Add any optional platform handles below.",
      );
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Public profile discovery failed.",
      );
    } finally {
      setDiscovering(false);
    }
  }

  async function handleFetchAndGenerate() {
    setSyncing(true);
    setError(null);
    try {
      await ensureSession();
      const entries = Object.entries(handles).filter(([, v]) => v.trim());
      if (githubInput.trim() && !handles.github) {
        entries.push(["github", githubInput.trim()]);
      }

      for (const [platform, value] of entries) {
        const cleaned = value.trim();
        const isUrl =
          cleaned.startsWith("http://") || cleaned.startsWith("https://");
        await apiFetch<ProfileLink>("/api/v1/profiles", {
          method: "POST",
          body: JSON.stringify({
            platform,
            username: isUrl ? undefined : cleaned,
            profile_url: isUrl ? cleaned : undefined,
          }),
        });
      }

      const updatedProfiles = await apiFetch<ProfileLink[]>("/api/v1/profiles");
      setLinkedProfiles(updatedProfiles);

      const jobs = await apiFetch<SyncJob[]>("/api/v1/sync", {
        method: "POST",
        body: JSON.stringify({ year: YEAR, run_inline: true }),
      });
      setSyncJobs(jobs);

      await apiFetch(`/api/v1/wrapped/${YEAR}/generate`, { method: "POST" });
      router.push(`/wrapped/${YEAR}`);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to sync and generate.",
      );
    } finally {
      setSyncing(false);
    }
  }

  async function handleRemoveProfile(id: string) {
    await apiFetch(`/api/v1/profiles/${id}`, { method: "DELETE" });
    setLinkedProfiles((prev) => prev.filter((p) => p.id !== id));
  }

  return (
    <main className="mx-auto max-w-4xl px-6 py-12">
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">
            Generate Your {YEAR} TechRap
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            Start with GitHub discovery or enter any public developer handles
            below. No account or OAuth required.
          </p>
        </div>
        <Link
          href="/dashboard"
          className="rounded-xl border border-white/10 px-4 py-2 text-xs font-medium text-slate-300 hover:bg-white/5"
        >
          View Analytics Dashboard
        </Link>
      </div>

      {error && (
        <p className="mb-6 rounded-xl border border-red-500/30 bg-red-500/10 p-3.5 text-sm text-red-300">
          {error}
        </p>
      )}
      {discoveryNote && (
        <p className="mb-6 rounded-xl border border-cyan-500/30 bg-cyan-500/10 p-3.5 text-sm text-cyan-200">
          {discoveryNote}
        </p>
      )}

      {/* Step 1: GitHub Public Discovery */}
      <section className="rounded-3xl border border-white/10 bg-surface/90 p-6">
        <h2 className="text-lg font-semibold text-white">
          1. Discover from GitHub (Optional)
        </h2>
        <form
          onSubmit={handleDiscover}
          className="mt-4 flex flex-col gap-3 sm:flex-row"
        >
          <input
            type="text"
            value={githubInput}
            onChange={(e) => setGithubInput(e.target.value)}
            placeholder="GitHub username or https://github.com/username"
            className="flex-1 rounded-xl border border-white/10 bg-background/80 px-4 py-2.5 text-sm text-white outline-none focus:border-violet-500"
          />
          <button
            type="submit"
            disabled={discovering}
            className="inline-flex items-center justify-center gap-2 rounded-xl border border-violet-500/40 bg-violet-500/15 px-4 py-2.5 text-xs font-semibold text-violet-200 hover:bg-violet-500/25 disabled:opacity-50"
          >
            {discovering ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Compass className="h-4 w-4" />
            )}
            <span>{discovering ? "Discovering..." : "Discover Linked Profiles"}</span>
          </button>
        </form>
      </section>

      {/* Step 2: Consolidated Public Handles Form */}
      <section className="mt-6 rounded-3xl border border-white/10 bg-surface/90 p-6">
        <h2 className="text-lg font-semibold text-white">
          2. Optional Public Platform Usernames or URLs
        </h2>
        <p className="mt-1 text-xs text-slate-400">
          Leave blank any platform you want to skip — partial recaps work with
          even one platform.
        </p>

        <div className="mt-5 grid gap-4 sm:grid-cols-2">
          {platforms.map((plat) => (
            <div key={plat.id}>
              <label className="block text-xs font-medium text-slate-300">
                {plat.name}{" "}
                <span className="text-[11px] text-slate-500">
                  ({plat.historical_coverage.replace(/_/g, " ")})
                </span>
              </label>
              <input
                type="text"
                value={handles[plat.id] ?? ""}
                onChange={(e) =>
                  setHandles((prev) => ({
                    ...prev,
                    [plat.id]: e.target.value,
                  }))
                }
                placeholder={`Username or ${plat.website}/...`}
                className="mt-1.5 w-full rounded-xl border border-white/10 bg-background/80 px-3.5 py-2 text-sm text-white outline-none focus:border-violet-500"
              />
            </div>
          ))}
        </div>

        <div className="mt-6 flex flex-wrap items-center justify-between gap-4 border-t border-white/10 pt-5">
          <span className="text-xs text-slate-400">
            Fetches public data via TechRap MCP
          </span>
          <button
            type="button"
            disabled={syncing}
            onClick={handleFetchAndGenerate}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:opacity-90 disabled:opacity-50"
          >
            {syncing ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Sparkles className="h-4 w-4" />
            )}
            <span>
              {syncing
                ? "Fetching Public Data..."
                : `Fetch & Generate ${YEAR} Wrapped`}
            </span>
          </button>
        </div>
      </section>

      {/* Linked Profiles & Sync Status */}
      {(linkedProfiles.length > 0 || syncJobs.length > 0) && (
        <section className="mt-6 rounded-3xl border border-white/10 bg-surface/90 p-6">
          <h2 className="text-lg font-semibold text-white">
            Active Session Profiles &amp; Sync Status
          </h2>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            {linkedProfiles.map((p) => {
              const job = syncJobs.find((j) => j.connection_id === p.id);
              return (
                <div
                  key={p.id}
                  className="flex items-center justify-between rounded-2xl border border-white/10 bg-background/60 p-4"
                >
                  <div>
                    <p className="text-sm font-semibold capitalize text-white">
                      {p.platform} — {p.username}
                    </p>
                    <p className="mt-0.5 inline-flex items-center gap-1 text-xs text-slate-400">
                      <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                      {job ? `Sync: ${job.status}` : "Linked"}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => handleRemoveProfile(p.id)}
                    className="rounded-lg border border-red-500/30 p-1.5 text-red-300 hover:bg-red-500/10"
                    aria-label={`Remove ${p.platform}`}
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              );
            })}
          </div>
        </section>
      )}
    </main>
  );
}

export default function GeneratePage() {
  return (
    <Suspense
      fallback={
        <main className="flex min-h-screen items-center justify-center text-slate-400">
          Loading generator...
        </main>
      }
    >
      <GenerateContent />
    </Suspense>
  );
}
