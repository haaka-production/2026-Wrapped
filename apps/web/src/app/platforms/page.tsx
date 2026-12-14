"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowUpRight } from "lucide-react";

import { MotionPrefProvider, Reveal } from "@/components/ui/motion";
import { InlineNotice } from "@/components/ui/StatePanel";
import { apiFetch } from "@/lib/api";
import type { MCPPlatformCatalogEntry } from "@/types/platform";

const STATUS_STYLE: Record<string, string> = {
  working: "text-ember",
  partial: "text-frost",
  unsupported: "text-bone-600",
};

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
    <MotionPrefProvider>
      <main className="mx-auto max-w-[1400px] px-5 pb-24 pt-28 sm:px-8">
        <header className="grid gap-8 lg:grid-cols-12 lg:items-end">
          <div className="lg:col-span-8">
            <p className="t-meta">Coverage · public platforms</p>
            <h1 className="t-display mt-4 text-display-md text-bone-50">
              What we can <em className="not-italic text-ember">actually</em> read.
            </h1>
          </div>
          <div className="lg:col-span-4">
            <p className="text-[15px] leading-relaxed text-bone-400">
              TechRap queries only publicly accessible developer data via the centralized
              MCP server — and tells you plainly where coverage is partial.
            </p>
            <Link href="/" className="btn-primary mt-5">
              Generate TechRap
            </Link>
          </div>
        </header>

        {error && (
          <div className="mt-8">
            <InlineNotice tone="error">{error}</InlineNotice>
          </div>
        )}

        <div className="rule mt-14" />

        {loading ? (
          <ul aria-busy="true" aria-label="Loading platforms">
            {Array.from({ length: 5 }).map((_, i) => (
              <li key={i} className="border-b border-[color:var(--line)] py-8">
                <div className="skeleton h-7 w-48" />
                <div className="skeleton mt-4 h-4 w-2/3" />
              </li>
            ))}
          </ul>
        ) : platforms.length === 0 && !error ? (
          <p className="py-10 text-sm text-bone-400">No platforms are registered.</p>
        ) : (
          <ul>
            {platforms.map((platform, i) => (
              <Reveal as="li" key={platform.id} delay={Math.min(i, 6) * 0.04}>
                <div className="group grid gap-6 border-b border-[color:var(--line)] py-8 transition-colors duration-300 hover:border-bone-400 lg:grid-cols-12">
                  <div className="lg:col-span-4">
                    <p className="font-mono text-[13px] text-bone-600">
                      {String(i + 1).padStart(2, "0")} · {platform.category}
                    </p>
                    <h2 className="mt-2 font-display text-4xl text-bone-50 transition-transform duration-500 ease-out group-hover:translate-x-1">
                      {platform.name}
                    </h2>
                    <p
                      className={`mt-2 font-mono text-[13px] ${
                        STATUS_STYLE[platform.implementation_status] ?? "text-bone-400"
                      }`}
                    >
                      ● {platform.implementation_status}
                    </p>
                  </div>

                  <div className="lg:col-span-5">
                    <ul className="flex flex-wrap gap-x-4 gap-y-1.5">
                      {platform.supported_metrics.map((m) => (
                        <li key={m} className="font-mono text-[13px] text-bone-200">
                          {m.replace(/_/g, " ")}
                        </li>
                      ))}
                    </ul>
                    {platform.limitations && (
                      <p className="mt-4 max-w-md text-sm leading-relaxed text-bone-400">
                        {platform.limitations}
                      </p>
                    )}
                  </div>

                  <div className="flex items-start justify-between gap-4 lg:col-span-3 lg:flex-col lg:items-end">
                    <p className="font-mono text-[13px] text-bone-400">
                      History{" "}
                      <span className="text-bone-50">
                        {platform.historical_coverage.replace(/_/g, " ")}
                      </span>
                    </p>
                    <a
                      href={platform.website}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-[13px] text-bone-200 transition-colors duration-300 hover:text-ember"
                    >
                      Website <ArrowUpRight className="h-3.5 w-3.5" aria-hidden />
                    </a>
                  </div>
                </div>
              </Reveal>
            ))}
          </ul>
        )}
      </main>
    </MotionPrefProvider>
  );
}
