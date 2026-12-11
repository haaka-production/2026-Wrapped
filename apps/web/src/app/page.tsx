"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { ArrowRight, Layers, ShieldCheck, Sparkles, Terminal } from "lucide-react";

export default function HomePage() {
  const router = useRouter();
  const [githubInput, setGithubInput] = useState("");

  function handleStart(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const cleaned = githubInput.trim();
    if (!cleaned) {
      router.push("/generate");
      return;
    }
    router.push(`/generate?github=${encodeURIComponent(cleaned)}`);
  }

  return (
    <main className="relative flex min-h-[calc(100vh-57px)] flex-col items-center justify-center overflow-hidden px-6 py-20">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top,_rgba(124,58,237,0.24),_transparent_55%)]" />
      <div className="relative z-10 max-w-3xl text-center">
        <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-violet-500/30 bg-violet-500/10 px-4 py-1.5 text-sm font-medium text-violet-300">
          <Sparkles className="h-4 w-4" />
          <span>TechRap 2026 — Anonymous &amp; Public-Data Only</span>
        </div>

        <h1 className="bg-gradient-to-r from-white via-blue-100 to-cyan-300 bg-clip-text text-5xl font-bold tracking-tight text-transparent sm:text-6xl">
          Your year. Your code. Your story.
        </h1>

        <p className="mt-6 text-lg text-slate-400">
          Enter a GitHub username or public developer profile URL to discover
          your public footprint across coding, competitive programming, and AI
          platforms — no sign-up or OAuth required.
        </p>

        <form
          onSubmit={handleStart}
          className="mx-auto mt-8 flex max-w-xl flex-col gap-3 sm:flex-row"
        >
          <input
            type="text"
            value={githubInput}
            onChange={(e) => setGithubInput(e.target.value)}
            placeholder="GitHub username or https://github.com/username"
            aria-label="GitHub username or public profile URL"
            className="flex-1 rounded-full border border-white/15 bg-surface/90 px-5 py-3.5 text-sm text-white placeholder-slate-500 outline-none focus:border-violet-500"
          />
          <button
            type="submit"
            className="inline-flex items-center justify-center gap-2 rounded-full bg-gradient-to-r from-violet-600 to-blue-600 px-6 py-3.5 text-sm font-semibold text-white transition hover:opacity-90"
          >
            <span>Generate TechRap</span>
            <ArrowRight className="h-4 w-4" />
          </button>
        </form>

        <div className="mt-4 flex flex-wrap items-center justify-center gap-4 text-xs text-slate-400">
          <Link href="/platforms" className="hover:text-white underline-offset-4 hover:underline">
            View Supported Platforms
          </Link>
          <span>•</span>
          <Link href="/wrapped/2026" className="hover:text-white underline-offset-4 hover:underline">
            Open Current 2026 Wrapped
          </Link>
        </div>

        <div className="mt-12 grid gap-4 text-left sm:grid-cols-3">
          <div className="rounded-2xl border border-white/10 bg-surface/80 p-5 backdrop-blur">
            <ShieldCheck className="mb-3 h-5 w-5 text-emerald-400" />
            <h2 className="font-semibold text-white">Zero Sign-Up</h2>
            <p className="mt-1 text-xs text-slate-400">
              No Google login, no email, no OAuth tokens, and no private data.
            </p>
          </div>
          <div className="rounded-2xl border border-white/10 bg-surface/80 p-5 backdrop-blur">
            <Terminal className="mb-3 h-5 w-5 text-cyan-400" />
            <h2 className="font-semibold text-white">MCP-Powered Sync</h2>
            <p className="mt-1 text-xs text-slate-400">
              Standardized public profile discovery and honest coverage tracking.
            </p>
          </div>
          <div className="rounded-2xl border border-white/10 bg-surface/80 p-5 backdrop-blur">
            <Layers className="mb-3 h-5 w-5 text-violet-400" />
            <h2 className="font-semibold text-white">Shareable Story</h2>
            <p className="mt-1 text-xs text-slate-400">
              Animated 2026 Wrapped slides with optional random share-token URLs.
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}
