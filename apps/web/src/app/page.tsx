"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { ArrowRight, Compass, Loader2 } from "lucide-react";

import { MotionPrefProvider } from "@/components/ui/motion";
import { InlineNotice } from "@/components/ui/StatePanel";
import { WrappedPreview } from "@/components/ui/WrappedPreview";
import { useSession } from "@/hooks/useSession";
import { apiFetch } from "@/lib/api";
import type {
  DiscoveryResponse,
  MCPPlatformCatalogEntry,
  ProfileLink,
} from "@/types/platform";

const YEAR = 2026;

const STAGES = [
  "Linking public profiles",
  "Syncing public activity",
  "Composing your story",
] as const;

const STEPS = [
  {
    n: "1",
    title: "Enter a GitHub username",
    body: "Discovery follows the links on your public GitHub profile to find your LeetCode, Dev.to and other handles. Add any it misses.",
  },
  {
    n: "2",
    title: "We read what is public",
    body: "Repositories, commits, solved problems, contests and articles from 2026. Each platform reports how much history it could return.",
  },
  {
    n: "3",
    title: "Scroll your year, then share it",
    body: "Your Wrapped is a story of chapters. Export a poster, or publish a link you can revoke at any time.",
  },
];

const PRINCIPLES = [
  {
    title: "No sign-up",
    body: "No login, no email, no OAuth tokens. Nothing private is ever requested.",
  },
  {
    title: "Public data only",
    body: "Only what anyone can already see on your public profiles.",
  },
  {
    title: "Delete it anytime",
    body: "Clear data removes your session. A shared link can be revoked in one click.",
  },
];

export default function HomePage() {
  return (
    <MotionPrefProvider>
      <Home />
    </MotionPrefProvider>
  );
}

function Home() {
  const router = useRouter();
  const { ensureSession } = useSession();

  const [platforms, setPlatforms] = useState<MCPPlatformCatalogEntry[]>([]);
  const [githubInput, setGithubInput] = useState("");
  const [optionalHandles, setOptionalHandles] = useState<Record<string, string>>({});
  const [discovering, setDiscovering] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [stage, setStage] = useState(0);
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
    setStage(0);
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

      setStage(1);
      await apiFetch("/api/v1/sync", {
        method: "POST",
        body: JSON.stringify({ year: YEAR, run_inline: true }),
      });

      setStage(2);
      await apiFetch(`/api/v1/wrapped/${YEAR}/generate`, { method: "POST" });
      router.push(`/wrapped/${YEAR}`);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Failed to fetch public data and generate Wrapped.",
      );
      setSubmitting(false);
    }
  }

  const optionalPlatforms = platforms.filter((p) => p.id !== "github");

  return (
    <main>
      {/* ---------------- Hero: the first screen, alone ---------------- */}
      <section className="screen flex flex-col justify-center">
        <div className="wrap grid items-center gap-12 lg:grid-cols-12">
          <div className="lg:col-span-5" data-enter>
            <p className="t-meta">{YEAR} · Anonymous · Public data only</p>
            <h1 className="t-display mt-4 text-[40px] leading-[1.02] text-bone-50 sm:text-[56px] lg:text-[72px]">
              Your {YEAR} in code, as a story.
            </h1>
            <p className="mt-6 max-w-[42ch] text-lg leading-relaxed text-bone-200 sm:text-xl">
              Enter a GitHub username. TechRap reads your public activity and builds a
              scrollable recap with a poster to share. No sign-up.
            </p>

            <form
              id="generate"
              onSubmit={handleGenerate}
              aria-busy={submitting}
              className="mt-8"
            >
              <label htmlFor="github-input" className="t-meta">
                GitHub username or profile URL
              </label>
              <div className="mt-2 flex flex-col gap-3 sm:flex-row">
                <input
                  id="github-input"
                  type="text"
                  required
                  autoComplete="off"
                  spellCheck={false}
                  value={githubInput}
                  onChange={(e) => setGithubInput(e.target.value)}
                  placeholder="octocat"
                  className="field sm:flex-1"
                  disabled={submitting}
                />
                <button type="submit" disabled={submitting} className="btn-primary">
                  {submitting ? (
                    <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
                  ) : (
                    <ArrowRight className="h-4 w-4" aria-hidden />
                  )}
                  {submitting ? "Generating…" : `Generate ${YEAR} Wrapped`}
                </button>
              </div>

              <div className="mt-4 flex flex-wrap items-center gap-x-6 gap-y-2">
                <button
                  type="button"
                  disabled={discovering || submitting}
                  onClick={handleDiscover}
                  className="link inline-flex min-h-11 items-center gap-2 text-base disabled:opacity-40"
                >
                  {discovering ? (
                    <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
                  ) : (
                    <Compass className="h-4 w-4" aria-hidden />
                  )}
                  {discovering ? "Looking for linked profiles" : "Find my other profiles"}
                </button>
                <Link href="/platforms" className="link inline-flex min-h-11 items-center text-base">
                  See supported platforms
                </Link>
              </div>

              <div className="mt-2 space-y-3" aria-live="polite">
                {error && <InlineNotice tone="error">{error}</InlineNotice>}
                {discoveryNote && <InlineNotice tone="info">{discoveryNote}</InlineNotice>}
              </div>

              {submitting && (
                <ol className="mt-6 space-y-2" aria-live="polite">
                  {STAGES.map((label, i) => (
                    <li
                      key={label}
                      className={`flex items-center gap-3 text-base ${
                        i < stage ? "text-bone-400" : i === stage ? "text-bone-50" : "text-bone-600"
                      }`}
                    >
                      <span
                        aria-hidden
                        className={`h-2 w-2 rounded-full ${
                          i < stage ? "bg-bone-600" : i === stage ? "animate-pulse bg-ember" : "bg-bone-600/40"
                        }`}
                      />
                      {label}
                    </li>
                  ))}
                </ol>
              )}
            </form>
          </div>

          <div className="lg:col-span-7">
            <WrappedPreview />
          </div>
        </div>
      </section>

      {/* ---------------- How it works ---------------- */}
      <section id="how" className="screen screen--section">
        <div className="wrap">
          <h2 className="t-h2 measure">
            From a username to a shareable year in three steps. <span className="text-bone-400">Nothing private is ever read.</span>
          </h2>
          <ol className="mt-12 grid gap-6 md:grid-cols-3">
            {STEPS.map((step) => (
              <li key={step.n} className="panel p-8">
                <span className="t-mono grid h-9 w-9 place-items-center rounded-[var(--r-sm)] bg-ember text-base font-medium text-ink-950">
                  {step.n}
                </span>
                <h3 className="mt-6 text-2xl font-medium tracking-tight text-bone-50">
                  {step.title}
                </h3>
                <p className="mt-3 text-base leading-relaxed text-bone-200">{step.body}</p>
              </li>
            ))}
          </ol>
          <div className="mt-16 grid gap-6 md:grid-cols-3">
            {PRINCIPLES.map((p) => (
              <div key={p.title} className="border-t border-[color:var(--line-strong)] pt-6">
                <h3 className="text-2xl font-medium tracking-tight text-bone-50">{p.title}</h3>
                <p className="mt-3 max-w-[36ch] text-base leading-relaxed text-bone-200">{p.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ---------------- Other platforms ---------------- */}
      <section id="platforms" className="screen screen--section">
        <div className="wrap">
          <h2 className="t-h2 measure">
            Add the handles GitHub does not link.{" "}
            <span className="text-bone-400">Each one is optional.</span>
          </h2>
          <div className="mt-12 grid gap-x-8 gap-y-6 sm:grid-cols-2 lg:grid-cols-3">
            {optionalPlatforms.map((plat) => (
              <div key={plat.id}>
                <label htmlFor={`opt-${plat.id}`} className="flex items-baseline justify-between text-base text-bone-50">
                  {plat.name}
                  <span className="text-[13px] text-bone-400">
                    {plat.historical_coverage.replace(/_/g, " ")}
                  </span>
                </label>
                <input
                  id={`opt-${plat.id}`}
                  form="generate"
                  type="text"
                  value={optionalHandles[plat.id] ?? ""}
                  onChange={(e) =>
                    setOptionalHandles((prev) => ({ ...prev, [plat.id]: e.target.value }))
                  }
                  placeholder="username"
                  className="field mt-2"
                  disabled={submitting}
                />
              </div>
            ))}
            {optionalPlatforms.length === 0 && (
              <p className="text-base text-bone-400 sm:col-span-2">
                The platform list is not available right now. Start the API and refresh.
              </p>
            )}
          </div>
          <div className="mt-12">
            <button type="submit" form="generate" disabled={submitting} className="btn-primary">
              <ArrowRight className="h-4 w-4" aria-hidden />
              {submitting ? "Generating…" : `Generate ${YEAR} Wrapped`}
            </button>
          </div>
        </div>
      </section>

      <footer className="border-t border-[color:var(--line)]">
        <div className="wrap flex flex-col justify-between gap-6 py-12 sm:flex-row sm:items-center">
          <p className="text-base text-bone-400">TechRap {YEAR}. Made from public data.</p>
          <div className="flex gap-6">
            <Link href="/platforms" className="link text-base">
              Platforms
            </Link>
            <Link href="/dashboard" className="link text-base">
              Dashboard
            </Link>
          </div>
        </div>
      </footer>
    </main>
  );
}
