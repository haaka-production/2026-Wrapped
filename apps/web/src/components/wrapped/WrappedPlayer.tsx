"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import {
  ChevronLeft,
  ChevronRight,
  Download,
  Pause,
  Play,
  RotateCcw,
  Share2,
  Sparkles,
} from "lucide-react";

import type { WrappedSlide } from "@/types/analytics";

interface WrappedPlayerProps {
  year: number;
  story: WrappedSlide[];
  dataCompleteness: number;
  shareUrl?: string | null;
}

export function WrappedPlayer({
  year,
  story,
  dataCompleteness,
  shareUrl,
}: WrappedPlayerProps) {
  const prefersReducedMotion = useReducedMotion();
  const slides = useMemo(
    () => story.filter((slide) => slide.available),
    [story],
  );
  const [index, setIndex] = useState(0);
  const [paused, setPaused] = useState(false);
  const [skipAnimations, setSkipAnimations] = useState(false);
  const [copied, setCopied] = useState(false);

  const current = slides[index];
  const reduceMotion = Boolean(prefersReducedMotion || skipAnimations);

  const goNext = useCallback(() => {
    setIndex((prev) => (prev < slides.length - 1 ? prev + 1 : prev));
  }, [slides.length]);

  const goPrev = useCallback(() => {
    setIndex((prev) => (prev > 0 ? prev - 1 : prev));
  }, []);

  const replay = useCallback(() => {
    setIndex(0);
    setPaused(false);
  }, []);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (e.key === "ArrowRight") {
        goNext();
      } else if (e.key === "ArrowLeft") {
        goPrev();
      } else if (e.key === " ") {
        e.preventDefault();
        setPaused((p) => !p);
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [goNext, goPrev]);

  useEffect(() => {
    if (paused || index >= slides.length - 1) {
      return;
    }
    const timer = setTimeout(goNext, 6000);
    return () => clearTimeout(timer);
  }, [paused, index, slides.length, goNext]);

  async function handleCopyShare() {
    if (!shareUrl) return;
    await navigator.clipboard.writeText(shareUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  function handleDownloadImage() {
    const finalSlide = slides.find((s) => s.type === "final_recap") ?? current;
    if (!finalSlide) return;

    const canvas = document.createElement("canvas");
    canvas.width = 1080;
    canvas.height = 1350;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const grad = ctx.createLinearGradient(0, 0, 1080, 1350);
    grad.addColorStop(0, "#050714");
    grad.addColorStop(0.5, "#0f172a");
    grad.addColorStop(1, "#1e1b4b");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 1080, 1350);

    ctx.fillStyle = "#a78bfa";
    ctx.font = "bold 36px sans-serif";
    ctx.fillText(`TECHRAP ${year}`, 80, 120);

    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 64px sans-serif";
    ctx.fillText(finalSlide.title.slice(0, 34), 80, 240);

    const data = finalSlide.data as {
      personality?: string;
      top_language?: string | null;
      summary?: Record<string, number | null>;
    };

    ctx.fillStyle = "#38bdf8";
    ctx.font = "bold 40px sans-serif";
    ctx.fillText(
      `Personality: ${data.personality ?? "Developer"}`,
      80,
      360,
    );

    if (data.top_language) {
      ctx.fillStyle = "#e2e8f0";
      ctx.font = "34px sans-serif";
      ctx.fillText(`Top Language: ${data.top_language}`, 80, 440);
    }

    const summaryEntries = Object.entries(data.summary ?? {});
    let yPos = 560;
    for (const [key, val] of summaryEntries) {
      const label = key.replace(/_/g, " ").toUpperCase();
      const displayVal = val === null ? "Unavailable" : String(val);
      ctx.fillStyle = "#94a3b8";
      ctx.font = "28px sans-serif";
      ctx.fillText(label, 80, yPos);
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 42px sans-serif";
      ctx.fillText(displayVal, 80, yPos + 48);
      yPos += 115;
    }

    ctx.fillStyle = "#64748b";
    ctx.font = "24px sans-serif";
    ctx.fillText(
      `Coverage: ${Math.round(dataCompleteness * 100)}% synced platforms`,
      80,
      1270,
    );

    const link = document.createElement("a");
    link.download = `techrap-${year}.png`;
    link.href = canvas.toDataURL("image/png");
    link.click();
  }

  if (!current) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center text-slate-400">
        No Wrapped slides available yet. Connect and sync a platform first.
      </div>
    );
  }

  return (
    <div className="relative mx-auto flex min-h-[82vh] max-w-2xl flex-col justify-between overflow-hidden rounded-3xl border border-white/15 bg-gradient-to-br from-[#0b1026] via-[#050714] to-[#171132] p-6 shadow-2xl sm:p-10">
      {/* Top progress bars */}
      <div>
        <div className="flex gap-1.5" role="progressbar" aria-valuenow={index + 1} aria-valuemax={slides.length}>
          {slides.map((s, idx) => (
            <button
              key={s.id}
              type="button"
              onClick={() => setIndex(idx)}
              aria-label={`Go to slide ${idx + 1}: ${s.type}`}
              className="h-1.5 flex-1 overflow-hidden rounded-full bg-white/15"
            >
              <div
                className={`h-full transition-all duration-300 ${
                  idx <= index
                    ? "bg-gradient-to-r from-violet-400 to-cyan-400"
                    : "bg-transparent"
                }`}
              />
            </button>
          ))}
        </div>

        <div className="mt-4 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400">
          <span className="inline-flex items-center gap-1.5 font-medium text-violet-300">
            <Sparkles className="h-3.5 w-3.5" />
            TechRap {year} ({index + 1}/{slides.length})
          </span>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setPaused((p) => !p)}
              className="rounded-lg border border-white/10 px-2.5 py-1 hover:bg-white/5"
              aria-label={paused ? "Resume slideshow" : "Pause slideshow"}
            >
              {paused ? <Play className="h-3.5 w-3.5" /> : <Pause className="h-3.5 w-3.5" />}
            </button>
            <button
              type="button"
              onClick={replay}
              className="rounded-lg border border-white/10 px-2.5 py-1 hover:bg-white/5"
              aria-label="Replay slideshow"
            >
              <RotateCcw className="h-3.5 w-3.5" />
            </button>
            <button
              type="button"
              onClick={() => setSkipAnimations((s) => !s)}
              className="rounded-lg border border-white/10 px-2.5 py-1 text-[11px] hover:bg-white/5"
            >
              {skipAnimations ? "Animations Off" : "Skip Anim"}
            </button>
          </div>
        </div>
      </div>

      {/* Main animated slide */}
      <AnimatePresence mode="wait">
        <motion.div
          key={current.id}
          initial={reduceMotion ? false : { opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          exit={reduceMotion ? undefined : { opacity: 0, y: -20 }}
          transition={{ duration: reduceMotion ? 0 : 0.35 }}
          drag={reduceMotion ? false : "x"}
          dragConstraints={{ left: 0, right: 0 }}
          onDragEnd={(_e, info) => {
            if (info.offset.x < -50) goNext();
            if (info.offset.x > 50) goPrev();
          }}
          className="my-10 flex flex-col justify-center"
        >
          <span className="text-xs font-semibold uppercase tracking-widest text-cyan-400">
            {current.type.replace(/_/g, " ")}
          </span>
          <h2 className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-5xl">
            {current.title}
          </h2>
          {current.subtitle && (
            <p className="mt-4 text-base text-slate-300">{current.subtitle}</p>
          )}

          {/* Contextual slide details */}
          {current.type === "languages" &&
            Array.isArray(current.data.top_languages) && (
              <div className="mt-6 space-y-2.5">
                {(
                  current.data.top_languages as {
                    language: string;
                    percentage: number;
                  }[]
                ).map((lang) => (
                  <div key={lang.language} className="space-y-1">
                    <div className="flex justify-between text-xs text-slate-300">
                      <span>{lang.language}</span>
                      <span>{lang.percentage}%</span>
                    </div>
                    <div className="h-2 overflow-hidden rounded-full bg-white/10">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-violet-500 to-cyan-400"
                        style={{ width: `${lang.percentage}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}

          {current.type === "achievements" &&
            Array.isArray(current.data.achievements) && (
              <div className="mt-6 grid gap-3 sm:grid-cols-2">
                {(
                  current.data.achievements as {
                    id: string;
                    title: string;
                    description: string;
                  }[]
                ).map((ach) => (
                  <div
                    key={ach.id}
                    className="rounded-2xl border border-white/10 bg-white/5 p-4"
                  >
                    <p className="text-sm font-semibold text-white">
                      {ach.title}
                    </p>
                    <p className="mt-1 text-xs text-slate-400">
                      {ach.description}
                    </p>
                  </div>
                ))}
              </div>
            )}
        </motion.div>
      </AnimatePresence>

      {/* Bottom controls */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-4">
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={goPrev}
            disabled={index === 0}
            className="inline-flex items-center gap-1 rounded-xl border border-white/10 px-3 py-2 text-xs text-slate-200 hover:bg-white/5 disabled:opacity-40"
          >
            <ChevronLeft className="h-4 w-4" />
            Prev
          </button>
          <button
            type="button"
            onClick={goNext}
            disabled={index === slides.length - 1}
            className="inline-flex items-center gap-1 rounded-xl bg-white/10 px-3 py-2 text-xs font-medium text-white hover:bg-white/15 disabled:opacity-40"
          >
            Next
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>

        <div className="flex items-center gap-2">
          {shareUrl && (
            <button
              type="button"
              onClick={handleCopyShare}
              className="inline-flex items-center gap-1.5 rounded-xl border border-violet-500/40 bg-violet-500/10 px-3 py-2 text-xs font-medium text-violet-200 hover:bg-violet-500/20"
            >
              <Share2 className="h-3.5 w-3.5" />
              {copied ? "Link Copied!" : "Copy Share Link"}
            </button>
          )}
          <button
            type="button"
            onClick={handleDownloadImage}
            className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-violet-600 to-blue-600 px-3.5 py-2 text-xs font-semibold text-white hover:opacity-90"
          >
            <Download className="h-3.5 w-3.5" />
            Download PNG
          </button>
        </div>
      </div>
    </div>
  );
}
