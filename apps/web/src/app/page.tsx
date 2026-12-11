"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import {
  ArrowRight,
  Compass,
  Layers,
  Loader2,
  ShieldCheck,
  Sparkles,
  Terminal,
} from "lucide-react";

import { useSession } from "@/hooks/useSession";
import { apiFetch } from "@/lib/api";
import type {
  DiscoveryResponse,
  MCPPlatformCatalogEntry,
  ProfileLink,
} from "@/types/platform";

const YEAR = 2026;

export default function HomePage() {
  const router = useRouter();
  const { ensureSession } = useSession();

  const [platforms, setPlatforms] = useState<MCPPlatformCatalogEntry[]>([]);
  const [githubInput, setGithubInput] = useState("");
  const [optionalHandles, setOptionalHandles] = useState<
    Record<string, string>
  >({});
  const [discovering, setDiscovering] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [discoveryNote, setDiscoveryNote] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadPlatforms = useCallback(async () => {
    try {
      const res = await apiFetch<{ platforms: MCPPlatformCatalogEntry[] }>(
        "/api/v1/platforms",
      );
      setPlatforms(res.platforms);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load platform catalog.",
      );
    }
  }, []);

  useEffect(() => {
    void loadPlatforms();
  }, [loadPlatforms]);

  async function handleDiscover() {
    const target = githubInput.trim();
    if (!target) {
      setError("Please enter your GitHub username or profile URL first.");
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
      if (disc.source_username) {
        setGithubInput(disc.source_username);
      }
      const updated = { ...optionalHandles };
      for (const found of disc.profiles) {
        if (found.platform !== "github" && !updated[found.platform]) {
          updated[found.platform] = found.username;
        }
      }
      setOptionalHandles(updated);
      setDiscoveryNote(
        disc.profiles.length > 0
          ? `Discovered ${disc.profiles.length} linked public profile(s) from GitHub.`
          : "GitHub profile verified. You can optionally add any other handles below.",
      );
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Public profile discovery failed.",
      );
    } finally {
      setDiscovering(false);
    }
  }

  async function handleGenerate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const gh = githubInput.trim();
    if (!gh) {
      setError("GitHub username or profile URL is required.");
      return;
    }

    setSubmitting(true);
    setError(null);
    try {
      await ensureSession();

      const toLink: Array<[string, string]> = [["github", gh]];
      for (const [platform, value] of Object.entries(optionalHandles)) {
        if (value.trim()) {
          toLink.push([platform, value.trim()]);
        }
      }

      for (const [platform, value] of toLink) {
        const isUrl =
          value.startsWith("http://") || value.startsWith("https://");
        await apiFetch<ProfileLink>("/api/v1/profiles", {
          method: "POST",
          body: JSON.stringify({
            platform,
            username: isUrl ? undefined : value,
            profile_url: isUrl ? value : undefined,
          }),
        });
      }

      await apiFetch("/api/v1/sync", {
        method: "POST",
        body: JSON.stringify({ year: YEAR, run_inline: true }),
      });

      await apiFetch(`/api/v1/wrapped/${YEAR}/generate`, { method: "POST" });
      router.push(`/wrapped/${YEAR}`);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Failed to fetch public data and generate Wrapped.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  const optionalPlatforms = platforms.filter((p) => p.id !== "github");

  return (
    <main className="relative min-h-[calc(100vh-57px)] overflow-hidden px-6 py-14">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top,_rgba(124,58,237,0.24),_transparent_55%)]" />
      <div className="relative z-10 mx-auto max-w-4xl">
        <div className="text-center">
          <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-violet-500/30 bg-violet-500/10 px-4 py-1.5 text-xs font-medium text-violet-300">
            <Sparkles className="h-3.5 w-3.5" />
            <span>TechRap 2026 — Anonymous &amp; Public-Data Only</span>
          </div>

          <h1 className="bg-gradient-to-r from-white via-blue-100 to-cyan-300 bg-clip-text text-4xl font-bold tracking-tight text-transparent sm:text-5xl">
            Your year. Your code. Your story.
          </h1>

          <p className="mx-auto mt-4 max-w-2xl text-sm text-slate-400 sm:text-base">
            Enter your GitHub username or profile URL once below, optionally add
            any other public developer handles, and generate your 2026 Wrapped.
          </p>
        </div>

        <form
          onSubmit={handleGenerate}
          className="mt-10 rounded-3xl border border-white/10 bg-surface/90 p-6 shadow-2xl backdrop-blur sm:p-8"
        >
          {error && (
            <p className="mb-5 rounded-xl border border-red-500/30 bg-red-500/10 p-3.5 text-sm text-red-300">
              {error}
            </p>
          )}
          {discoveryNote && (
            <p className="mb-5 rounded-xl border border-cyan-500/30 bg-cyan-500/10 p-3.5 text-sm text-cyan-200">
              {discoveryNote}
            </p>
          )}

          {/* Required GitHub Field */}
          <div>
            <div className="flex items-center justify-between">
              <label
                htmlFor="github-input"
                className="text-sm font-semibold text-white"
              >
                GitHub <span className="text-xs font-medium text-violet-300">(Required)</span>
              </label>
              <span className="text-xs text-slate-400">
                Public repos, languages &amp; recent events
              </span>
            </div>
            <div className="mt-2 flex flex-col gap-3 sm:flex-row">
              <input
                id="github-input"
                type="text"
                required
                value={githubInput}
                onChange={(e) => setGithubInput(e.target.value)}
                placeholder="GitHub username or https://github.com/username"
                className="flex-1 rounded-xl border border-white/15 bg-background/80 px-4 py-3 text-sm text-white placeholder-slate-500 outline-none focus:border-violet-500"
              />
              <button
                type="button"
                disabled={discovering}
                onClick={handleDiscover}
                className="inline-flex items-center justify-center gap-2 rounded-xl border border-violet-500/40 bg-violet-500/15 px-4 py-3 text-xs font-semibold text-violet-200 transition hover:bg-violet-500/25 disabled:opacity-50"
              >
                {discovering ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Compass className="h-4 w-4" />
                )}
                <span>{discovering ? "Discovering..." : "Discover Linked"}</span>
              </button>
            </div>
          </div>

          {/* All Optional Platforms */}
          <div className="mt-7 border-t border-white/10 pt-6">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-sm font-semibold text-white">
                Other Developer Platforms{" "}
                <span className="text-xs font-normal text-slate-400">
                  (Optional)
                </span>
              </h2>
              <Link
                href="/platforms"
                className="text-xs text-slate-400 underline-offset-4 hover:text-white hover:underline"
              >
                Platform capabilities
              </Link>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              {optionalPlatforms.map((plat) => (
                <div key={plat.id}>
                  <label className="block text-xs font-medium text-slate-300">
                    {plat.name}{" "}
                    <span className="text-[11px] text-slate-500">
                      (optional · {plat.historical_coverage.replace(/_/g, " ")})
                    </span>
                  </label>
                  <input
                    type="text"
                    value={optionalHandles[plat.id] ?? ""}
                    onChange={(e) =>
                      setOptionalHandles((prev) => ({
                        ...prev,
                        [plat.id]: e.target.value,
                      }))
                    }
                    placeholder={`Username or ${plat.website}/...`}
                    className="mt-1.5 w-full rounded-xl border border-white/10 bg-background/80 px-3.5 py-2 text-sm text-white placeholder-slate-500 outline-none focus:border-violet-500"
                  />
                </div>
              ))}
            </div>
          </div>

          <div className="mt-8 flex flex-wrap items-center justify-between gap-4 border-t border-white/10 pt-5">
            <span className="text-xs text-slate-400">
              No sign-up or OAuth required · Public data fetched via TechRap MCP
            </span>
            <button
              type="submit"
              disabled={submitting}
              className="inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-violet-600 to-blue-600 px-6 py-3 text-sm font-semibold text-white transition hover:opacity-90 disabled:opacity-50"
            >
              {submitting ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <ArrowRight className="h-4 w-4" />
              )}
              <span>
                {submitting
                  ? "Fetching & Generating..."
                  : `Generate ${YEAR} Wrapped`}
              </span>
            </button>
          </div>
        </form>

        <div className="mt-10 grid gap-4 text-left sm:grid-cols-3">
          <div className="rounded-2xl border border-white/10 bg-surface/80 p-5 backdrop-blur">
            <ShieldCheck className="mb-3 h-5 w-5 text-emerald-400" />
            <h3 className="font-semibold text-white">Zero Sign-Up</h3>
            <p className="mt-1 text-xs text-slate-400">
              No Google login, no email, no OAuth tokens, and no private data.
            </p>
          </div>
          <div className="rounded-2xl border border-white/10 bg-surface/80 p-5 backdrop-blur">
            <Terminal className="mb-3 h-5 w-5 text-cyan-400" />
            <h3 className="font-semibold text-white">MCP-Powered Sync</h3>
            <p className="mt-1 text-xs text-slate-400">
              Standardized public profile discovery and honest coverage tracking.
            </p>
          </div>
          <div className="rounded-2xl border border-white/10 bg-surface/80 p-5 backdrop-blur">
            <Layers className="mb-3 h-5 w-5 text-violet-400" />
            <h3 className="font-semibold text-white">Shareable Story</h3>
            <p className="mt-1 text-xs text-slate-400">
              Animated 2026 Wrapped slides with optional random share-token URLs.
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}
