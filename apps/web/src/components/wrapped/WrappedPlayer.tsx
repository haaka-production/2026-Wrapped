"use client";

import { ChevronLeft, ChevronRight, Pause, Play } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";

import { MotionPrefProvider, useMotionPref } from "@/components/ui/motion";
import { StatePanel } from "@/components/ui/StatePanel";
import type { WrappedSlide } from "@/types/analytics";
import { FinalSlide } from "./story/FinalSlide";
import {
  AchievementsSlide,
  CalendarSlide,
  CommunitySlide,
  CompetitiveSlide,
  ContributionsSlide,
  DeploymentsSlide,
  IdentitySlide,
  IntroSlide,
  LanguagesSlide,
  PersonalitySlide,
  ProjectsSlide,
  StatementSlide,
  type SlideProps,
} from "./story/slides";
import { toneFor } from "./story/theme";
import { asNum, asRec } from "./story/utils";

interface WrappedPlayerProps {
  year: number;
  story: WrappedSlide[];
  dataCompleteness: number;
  shareUrl?: string | null;
  /** Page-level controls (e.g. share toggle) rendered on the last slide. */
  toolbar?: ReactNode;
}

/** How long each slide stays before the story moves on by itself. */
const SLIDE_MS = 7000;
const HOLD_MS = 280;

export function WrappedPlayer(props: WrappedPlayerProps) {
  return (
    <MotionPrefProvider>
      <Story {...props} />
    </MotionPrefProvider>
  );
}

function renderSlide(slide: WrappedSlide, p: SlideProps) {
  const d = asRec(slide.data);
  switch (slide.type) {
    case "intro":
      return <IntroSlide {...p} />;
    case "identity":
      return <IdentitySlide {...p} />;
    case "coding_activity":
      return <ContributionsSlide {...p} value={asNum(d.total_contributions)} />;
    case "contribution_calendar":
      return <CalendarSlide {...p} />;
    case "languages":
      return <LanguagesSlide {...p} />;
    case "competitive":
      return <CompetitiveSlide {...p} />;
    case "projects":
      return <ProjectsSlide {...p} />;
    case "deployments":
      return <DeploymentsSlide {...p} value={asNum(d.deployments)} />;
    case "community":
      return <CommunitySlide {...p} value={asNum(d.articles_published)} />;
    case "achievements":
      return <AchievementsSlide {...p} />;
    case "personality":
      return <PersonalitySlide {...p} />;
    default:
      return <StatementSlide {...p} />;
  }
}

function Story({ year, story, dataCompleteness, shareUrl, toolbar }: WrappedPlayerProps) {
  const { reduce } = useMotionPref();
  const slides = useMemo(() => story.filter((s) => s.available), [story]);
  const total = slides.length;
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(true);
  const [holding, setHolding] = useState(false);
  const pressedAt = useRef(0);

  const lastIndex = total - 1;
  const isFinal = slides[index]?.type === "final_recap";
  const running = playing && !holding && !reduce && !isFinal;

  const go = useCallback((i: number) => setIndex(Math.max(0, Math.min(lastIndex, i))), [lastIndex]);
  const next = useCallback(() => go(index + 1), [go, index]);
  const prev = useCallback(() => go(index - 1), [go, index]);

  /* keyboard */
  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      const t = e.target as HTMLElement | null;
      if (t?.closest("input, textarea, select, [contenteditable]")) return;
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      if (e.key === "ArrowRight" || e.key === "ArrowDown" || e.key === "PageDown") {
        e.preventDefault();
        next();
      } else if (e.key === "ArrowLeft" || e.key === "ArrowUp" || e.key === "PageUp") {
        e.preventDefault();
        prev();
      } else if (e.key === " " && !t?.closest("button, a")) {
        e.preventDefault();
        setPlaying((v) => !v);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [next, prev]);

  if (total === 0) {
    return (
      <StatePanel
        eyebrow="Nothing to show yet"
        title="No slides available."
        body="Connect and sync at least one public platform, then generate your Wrapped."
        action={{ href: "/", label: "Connect a profile" }}
      />
    );
  }

  const slide = slides[index];
  if (!slide) return null;
  const tone = toneFor(index, isFinal);

  function onZoneDown() {
    pressedAt.current = Date.now();
    setHolding(true);
  }
  function onZoneUp() {
    setHolding(false);
  }
  function onZoneClick(dir: 1 | -1) {
    // A long press pauses the story; only a quick tap changes slide.
    if (Date.now() - pressedAt.current > HOLD_MS) return;
    go(index + dir);
  }

  const props: SlideProps = { slide, year, active: true, reduce };

  return (
    <div
      className="fixed inset-x-0 bottom-0 top-[var(--nav)] flex justify-center transition-colors duration-500"
      style={{ background: `color-mix(in srgb, ${tone.bg} 45%, #000)` }}
    >
      <section
        aria-roledescription="carousel"
        aria-label={`TechRap ${year} Wrapped`}
        className="relative h-full w-full max-w-[480px] overflow-hidden transition-colors duration-500 md:my-4 md:h-[calc(100%-32px)] md:rounded-[28px]"
        style={{ background: tone.bg, color: tone.fg, ["--accent" as string]: tone.accent, ["--ground" as string]: tone.bg }}
      >
        {/* progress: one segment per slide */}
        <ol className="absolute inset-x-4 top-4 z-30 flex gap-1.5" aria-hidden>
          {slides.map((s, i) => (
            <li
              key={s.id}
              className="h-1 flex-1 overflow-hidden rounded-full"
              style={{ background: `color-mix(in srgb, ${tone.fg} 28%, transparent)` }}
            >
              {i < index && <span className="block h-full w-full" style={{ background: tone.fg }} />}
              {i === index &&
                (reduce || isFinal ? (
                  <span className="block h-full w-full" style={{ background: tone.fg }} />
                ) : (
                  <span
                    key={index}
                    className="block h-full w-full origin-left"
                    style={{
                      background: tone.fg,
                      animation: `seg-fill ${SLIDE_MS}ms linear forwards`,
                      animationPlayState: running ? "running" : "paused",
                    }}
                    onAnimationEnd={() => {
                      if (index < lastIndex) go(index + 1);
                    }}
                  />
                ))}
            </li>
          ))}
        </ol>

        {/* top row */}
        <div className="absolute inset-x-4 top-9 z-30 flex items-center justify-between">
          <p className="flex items-center gap-2 text-base font-bold">
            <span
              aria-hidden
              className="grid h-6 w-6 place-items-center rounded-full text-[13px] font-extrabold"
              style={{ background: tone.accent, color: tone.bg }}
            >
              T
            </span>
            TechRap {year}
          </p>
          {!isFinal && (
            <button
              type="button"
              onClick={() => setPlaying((v) => !v)}
              aria-label={playing ? "Pause story" : "Play story"}
              className="grid h-11 w-11 place-items-center rounded-full transition-transform duration-200 hover:scale-105 active:scale-95"
              style={{ background: "rgba(255,255,255,0.1)" }}
            >
              {playing && !reduce ? <Pause className="h-5 w-5" aria-hidden /> : <Play className="h-5 w-5" aria-hidden />}
            </button>
          )}
        </div>

        {/* tap zones (not on the last slide, which has buttons) */}
        {!isFinal && (
          <>
            <button
              type="button"
              aria-label="Previous slide"
              disabled={index === 0}
              onPointerDown={onZoneDown}
              onPointerUp={onZoneUp}
              onPointerLeave={onZoneUp}
              onClick={() => onZoneClick(-1)}
              className="absolute bottom-0 left-0 top-24 z-20 w-1/3 cursor-w-resize"
            />
            <button
              type="button"
              aria-label="Next slide"
              onPointerDown={onZoneDown}
              onPointerUp={onZoneUp}
              onPointerLeave={onZoneUp}
              onClick={() => onZoneClick(1)}
              className="absolute bottom-0 right-0 top-24 z-20 w-2/3 cursor-e-resize"
            />
          </>
        )}

        {/* slide content */}
        <div
          key={slide.id}
          className="pointer-events-none relative z-10 h-full px-6 pb-8 pt-28 md:pb-20"
          aria-live="polite"
        >
          <h2 className="sr-only">{slide.title}</h2>
          {slide.type === "final_recap" ? (
            <FinalSlide
              slide={slide}
              slides={slides}
              year={year}
              dataCompleteness={dataCompleteness}
              shareUrl={shareUrl}
              toolbar={toolbar}
              onReplay={() => {
                setPlaying(true);
                go(0);
              }}
            />
          ) : (
            renderSlide(slide, props)
          )}
        </div>

        {/* step buttons, desktop only; swipe/tap handles touch */}
        <div className="pointer-events-none absolute inset-x-0 bottom-3 z-30 hidden items-center justify-between px-3 md:flex">
          <button
            type="button"
            onClick={prev}
            disabled={index === 0}
            aria-label="Previous slide"
            className="pointer-events-auto grid h-11 w-11 place-items-center rounded-full bg-white/10 transition-transform duration-200 hover:scale-105 disabled:opacity-30"
          >
            <ChevronLeft className="h-5 w-5" aria-hidden />
          </button>
          <span className="text-sm font-bold tabular-nums opacity-80">
            {index + 1} / {total}
          </span>
          <button
            type="button"
            onClick={next}
            disabled={index === lastIndex}
            aria-label="Next slide"
            className="pointer-events-auto grid h-11 w-11 place-items-center rounded-full bg-white/10 transition-transform duration-200 hover:scale-105 disabled:opacity-30"
          >
            <ChevronRight className="h-5 w-5" aria-hidden />
          </button>
        </div>
      </section>
    </div>
  );
}
