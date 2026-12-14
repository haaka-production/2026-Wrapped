"use client";

import { Check, Download, Link2, RotateCcw } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";

import type { WrappedSlide } from "@/types/analytics";
import {
  buildPosterModel,
  canvasToBlob,
  drawPoster,
  loadPosterFonts,
  type PosterModel,
} from "../poster";

export function FinalSlide({
  slide,
  slides,
  year,
  dataCompleteness,
  shareUrl,
  toolbar,
  onReplay,
}: {
  slide: WrappedSlide;
  slides: WrappedSlide[];
  year: number;
  dataCompleteness: number;
  shareUrl?: string | null;
  toolbar?: ReactNode;
  onReplay: () => void;
}) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [copied, setCopied] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const model: PosterModel = useMemo(
    () => buildPosterModel(slides, year, dataCompleteness),
    [slides, year, dataCompleteness],
  );

  useEffect(() => {
    let cancelled = false;
    void loadPosterFonts().then(() => {
      if (!cancelled && canvasRef.current) drawPoster(canvasRef.current, model);
    });
    return () => {
      cancelled = true;
    };
  }, [model]);

  const download = useCallback(async () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    setExporting(true);
    setError(null);
    try {
      await loadPosterFonts();
      drawPoster(canvas, model);
      const blob = await canvasToBlob(canvas);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `techrap-${year}.png`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 2000);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Export failed.");
    } finally {
      setExporting(false);
    }
  }, [model, year]);

  async function copy() {
    if (!shareUrl) return;
    try {
      await navigator.clipboard.writeText(shareUrl);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setError("Clipboard unavailable. Copy the link from the address bar.");
    }
  }

  return (
    <div className="pointer-events-auto flex h-full flex-col gap-4 overflow-y-auto pb-2">
      <h2 className="font-display text-3xl font-extrabold leading-none tracking-tight">
        {slide.title}
      </h2>

      <canvas
        ref={canvasRef}
        role="img"
        aria-label={`Your ${year} TechRap poster for ${model.handle}`}
        className="mx-auto block aspect-[4/5] max-h-[46svh] w-auto max-w-full rounded-lg bg-ink-900"
      />

      <div className="flex flex-wrap gap-2">
        <button type="button" onClick={download} disabled={exporting} className="btn-primary !h-10 !px-5 !text-[15px]">
          <Download className="h-4 w-4" aria-hidden />
          {exporting ? "Rendering…" : "Download poster"}
        </button>
        {shareUrl && (
          <button type="button" onClick={copy} className="btn-ghost !h-10 !px-5 !text-[15px]">
            {copied ? <Check className="h-4 w-4 text-ember" aria-hidden /> : <Link2 className="h-4 w-4" aria-hidden />}
            {copied ? "Copied" : "Copy link"}
          </button>
        )}
        <button type="button" onClick={onReplay} className="btn-ghost !h-10 !px-5 !text-[15px]">
          <RotateCcw className="h-4 w-4" aria-hidden />
          Replay
        </button>
      </div>

      {error && (
        <p role="alert" className="text-base font-medium text-ember">
          {error}
        </p>
      )}
      {toolbar && <div className="border-t border-white/15 pt-4">{toolbar}</div>}
    </div>
  );
}
