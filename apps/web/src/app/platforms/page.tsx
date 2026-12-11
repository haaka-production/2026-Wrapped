"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { CheckCircle2, ExternalLink, Info } from "lucide-react";

import { apiFetch } from "@/lib/api";
import type { MCPPlatformCatalogEntry } from "@/types/platform";

export default function SupportedPlatformsPage() {
  const [platforms, setPlatforms] = useState<MCPPlatformCatalogEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const res = await apiFetch<{ platforms: MCPPlatformCatalogEntry[] }>(
          "/api/v1/platforms",
        );
        setPlatforms(res.platforms);
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Failed to load platforms.",
        );
      } finally {
        setLoading(false);
      }
    }
    void load();
  }, []);

  return (
    <main className="mx-auto max-w-5xl px-6 py-14">
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">
            Supported Public Platforms
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            TechRap 2026 queries only publicly accessible developer data via the
            centralized TechRap MCP server.
          </p>
        </div>
        <Link
          href="/generate"
          className="rounded-xl bg-gradient-to-r from-violet-600 to-blue-600 px-4 py-2 text-xs font-semibold text-white hover:opacity-90"
        >
          Generate TechRap
        </Link>
      </div>

      {error && (
        <p className="mb-6 rounded-xl border border-red-500/30 bg-red-500/10 p-3.5 text-sm text-red-300">
          {error}
        </p>
      )}

      {loading ? (
        <p className="text-sm text-slate-400">Loading platform catalog...</p>
      ) : (
        <div className="grid gap-5 md:grid-cols-2">
          {platforms.map((platform) => (
            <div
              key={platform.id}
              className="flex flex-col justify-between rounded-3xl border border-white/10 bg-surface/90 p-6"
            >
              <div>
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <span className="text-xs font-semibold uppercase tracking-wider text-violet-300">
                      {platform.category}
                    </span>
                    <h2 className="mt-1 text-xl font-bold text-white">
                      {platform.name}
                    </h2>
                  </div>
                  <span className="inline-flex items-center gap-1 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-300">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    {platform.implementation_status}
                  </span>
                </div>

                <div className="mt-3 flex flex-wrap gap-1.5">
                  {platform.supported_metrics.map((m) => (
                    <span
                      key={m}
                      className="rounded-md border border-white/10 bg-white/5 px-2 py-0.5 text-[11px] text-slate-300"
                    >
                      {m.replace(/_/g, " ")}
                    </span>
                  ))}
                </div>

                {platform.limitations && (
                  <div className="mt-3 flex items-start gap-2 text-xs text-slate-400">
                    <Info className="mt-0.5 h-3.5 w-3.5 shrink-0 text-cyan-400" />
                    <span>{platform.limitations}</span>
                  </div>
                )}
              </div>

              <div className="mt-5 flex items-center justify-between border-t border-white/10 pt-4 text-xs text-slate-400">
                <span>
                  Coverage:{" "}
                  <strong className="text-slate-200">
                    {platform.historical_coverage.replace(/_/g, " ")}
                  </strong>
                </span>
                <a
                  href={platform.website}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 text-slate-300 hover:text-white"
                >
                  Website <ExternalLink className="h-3 w-3" />
                </a>
              </div>
            </div>
          ))}
        </div>
      )}
    </main>
  );
}
