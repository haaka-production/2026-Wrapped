"use client";

import { useEffect, useState, type CSSProperties, type ReactNode } from "react";

import type { WrappedSlide } from "@/types/analytics";
import { asArr, asNum, asRec, asStr } from "./utils";

export interface SlideProps {
  slide: WrappedSlide;
  year: number;
  /** True only for the slide on screen: drives count-ups and entrances. */
  active: boolean;
  reduce: boolean;
}

/* =====================================================================
   Hooks and small building blocks. Every slide below has its own
   composition and its own motion; these are only the parts they share.
   ===================================================================== */

/** Flips to true shortly after mount so CSS transitions have a start state. */
function useGo(reduce: boolean, delay = 60): boolean {
  const [go, setGo] = useState(reduce);
  useEffect(() => {
    if (reduce) {
      setGo(true);
      return;
    }
    const t = setTimeout(() => setGo(true), delay);
    return () => clearTimeout(t);
  }, [reduce, delay]);
  return go;
}

function useTypewriter(text: string, reduce: boolean, speed = 70, startDelay = 450): string {
  const [n, setN] = useState(reduce ? text.length : 0);
  useEffect(() => {
    if (reduce) {
      setN(text.length);
      return;
    }
    setN(0);
    let i = 0;
    let timer: ReturnType<typeof setTimeout>;
    const step = () => {
      i += 1;
      setN(i);
      if (i < text.length) timer = setTimeout(step, speed);
    };
    timer = setTimeout(step, startDelay);
    return () => clearTimeout(timer);
  }, [text, reduce, speed, startDelay]);
  return text.slice(0, n);
}

function useCountUp(target: number, reduce: boolean, ms = 1300): number {
  const [value, setValue] = useState(reduce ? target : 0);
  useEffect(() => {
    if (reduce) {
      setValue(target);
      return;
    }
    let raf = 0;
    const start = performance.now();
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / ms);
      setValue(Math.round(target * (1 - Math.pow(1 - t, 4))));
      if (t < 1) raf = requestAnimationFrame(tick);
    };
    setValue(0);
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [target, reduce, ms]);
  return value;
}

const accent: CSSProperties = { color: "var(--accent)" };

function Kicker({ children, delay = 0 }: { children: ReactNode; delay?: number }) {
  return (
    <p className="story-in text-xl font-bold sm:text-2xl" style={{ animationDelay: `${delay}s` }}>
      {children}
    </p>
  );
}

function Support({ children, delay = 0.35 }: { children: ReactNode; delay?: number }) {
  if (!children) return null;
  return (
    <p
      style={{ animationDelay: `${delay}s` }}
      className="story-in max-w-[28ch] text-lg font-medium leading-snug opacity-90 sm:text-xl"
    >
      {children}
    </p>
  );
}

const wordSize = (text: string) =>
  text.length <= 8
    ? "clamp(64px, 20vw, 104px)"
    : text.length <= 14
      ? "clamp(44px, 13vw, 68px)"
      : "clamp(34px, 10vw, 50px)";

const numSize = (text: string) =>
  text.length <= 3
    ? "clamp(110px, 38vw, 176px)"
    : text.length <= 5
      ? "clamp(84px, 27vw, 132px)"
      : "clamp(64px, 20vw, 100px)";

/** Digits roll up like an odometer, each column slightly later than the last. */
function Odometer({ value, size, reduce }: { value: number; size: string; reduce: boolean }) {
  const go = useGo(reduce, 120);
  const chars = value.toLocaleString().split("");
  return (
    <p
      aria-label={value.toLocaleString()}
      className="flex font-display font-extrabold tracking-[-0.04em] tabular-nums"
      style={{ fontSize: size, lineHeight: 1, ...accent }}
    >
      {chars.map((c, i) => {
        if (!/\d/.test(c)) {
          return (
            <span key={i} aria-hidden>
              {c}
            </span>
          );
        }
        const d = Number(c);
        return (
          <span key={i} aria-hidden className="inline-block overflow-hidden" style={{ height: "1em" }}>
            <span
              className="flex flex-col"
              style={{
                transform: go ? `translateY(-${d}em)` : "translateY(0)",
                transition: `transform ${1.1 + i * 0.18}s cubic-bezier(0.22, 1, 0.36, 1)`,
              }}
            >
              {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => (
                <span key={n} style={{ height: "1em" }}>
                  {n}
                </span>
              ))}
            </span>
          </span>
        );
      })}
    </p>
  );
}

/** A ring that draws itself to `pct` (0 to 1). */
function Ring({
  pct,
  size,
  stroke,
  reduce,
  children,
}: {
  pct: number;
  size: number;
  stroke: number;
  reduce: boolean;
  children?: ReactNode;
}) {
  const go = useGo(reduce, 200);
  const r = (size - stroke) / 2;
  const c = 2 * Math.PI * r;
  return (
    <div className="relative grid place-items-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90" aria-hidden>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="currentColor" strokeOpacity={0.14} strokeWidth={stroke} />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke="var(--accent)"
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={c}
          strokeDashoffset={go ? c * (1 - Math.min(1, pct)) : c}
          style={{ transition: "stroke-dashoffset 1.6s cubic-bezier(0.22, 1, 0.36, 1)" }}
        />
      </svg>
      <div className="absolute inset-0 grid place-items-center">{children}</div>
    </div>
  );
}

/** Outlined type that scrolls sideways forever. */
function Marquee({ text, size }: { text: string; size: string }) {
  const unit = `${text} · `;
  return (
    <div aria-hidden className="-mx-6 overflow-hidden">
      <div className="flex w-max" style={{ animation: "marquee 16s linear infinite" }}>
        {[0, 1].map((k) => (
          <span
            key={k}
            className="whitespace-pre pr-4 font-display font-extrabold leading-none tracking-[-0.03em]"
            style={{ fontSize: size, color: "transparent", WebkitTextStroke: "2px var(--accent)" }}
          >
            {unit.repeat(3)}
          </span>
        ))}
      </div>
    </div>
  );
}

/* =====================================================================
   1. Intro: digits rise out of a mask; a text ring turns behind them.
   ===================================================================== */

export function IntroSlide({ slide, year, reduce }: SlideProps) {
  const completeness = asNum(asRec(slide.data).data_completeness);
  const digits = String(year).split("");
  return (
    <div className="relative flex h-full flex-col justify-between">
      <svg
        aria-hidden
        viewBox="0 0 300 300"
        className="absolute -right-28 top-[44%] h-[280px] w-[280px] opacity-40"
        style={{ animation: "spin-slow 28s linear infinite", ...accent }}
      >
        <defs>
          <path id="ring-text" d="M150,150 m-110,0 a110,110 0 1,1 220,0 a110,110 0 1,1 -220,0" />
        </defs>
        <text fill="currentColor" fontSize="21" fontWeight="700" letterSpacing="3.4">
          <textPath href="#ring-text">your year in code · public data only · </textPath>
        </text>
      </svg>

      <div className="relative">
        <Kicker>Your</Kicker>
        <p
          aria-label={String(year)}
          className="mt-2 flex font-display font-extrabold leading-[0.9] tracking-[-0.04em]"
          style={{ fontSize: "clamp(104px, 36vw, 168px)", ...accent }}
        >
          {digits.map((d, i) => (
            <span key={i} aria-hidden className="inline-block overflow-hidden pb-[0.08em]">
              <span
                className="inline-block"
                style={{ animation: reduce ? "none" : `digit-rise 0.9s cubic-bezier(0.22,1,0.36,1) ${0.15 + i * 0.12}s both` }}
              >
                {d}
              </span>
            </span>
          ))}
        </p>
        <p
          className="story-in font-display text-[clamp(52px,16vw,84px)] font-extrabold leading-[0.95] tracking-[-0.04em]"
          style={{ animationDelay: "0.7s" }}
        >
          Wrapped
        </p>
      </div>

      <div className="relative flex items-end justify-between gap-4">
        <Support delay={0.9}>{slide.title}</Support>
        {completeness !== null && (
          <div className="story-pop shrink-0" style={{ animationDelay: "1s" }}>
            <Ring pct={completeness} size={88} stroke={8} reduce={reduce}>
              <span className="text-lg font-extrabold tabular-nums">{Math.round(completeness * 100)}%</span>
            </Ring>
          </div>
        )}
      </div>
    </div>
  );
}

/* =====================================================================
   2. Identity: a terminal. The handle is typed; platforms are stickers.
   ===================================================================== */

export function IdentitySlide({ slide, reduce }: SlideProps) {
  const d = asRec(slide.data);
  const handle = asStr(d.handle) ?? slide.title;
  const platforms = asArr<unknown>(d.connected_platforms)
    .map((p) => (typeof p === "string" ? p : (asStr(asRec(p).platform) ?? asStr(asRec(p).name) ?? "")))
    .filter(Boolean);
  const typed = useTypewriter(handle, reduce);
  const rot = ["-4deg", "3deg", "-2deg", "5deg", "-3deg", "2deg"];
  return (
    <div className="flex h-full flex-col justify-between">
      <div className="story-in overflow-hidden rounded-xl border-2 border-current/25 bg-black/25">
        <div className="flex items-center gap-1.5 border-b border-current/20 px-4 py-2.5" aria-hidden>
          <span className="h-2.5 w-2.5 rounded-full bg-current opacity-30" />
          <span className="h-2.5 w-2.5 rounded-full bg-current opacity-30" />
          <span className="h-2.5 w-2.5 rounded-full bg-current opacity-30" />
          <span className="ml-3 font-mono text-[13px] opacity-70">~/techrap</span>
        </div>
        <div className="space-y-1 px-4 py-5 font-mono">
          <p className="text-base opacity-75">$ whoami</p>
          <p
            aria-label={handle}
            className="whitespace-nowrap font-display font-extrabold leading-none tracking-[-0.03em]"
            style={{ fontSize: handle.length <= 8 ? "clamp(40px, 12vw, 60px)" : handle.length <= 12 ? "clamp(32px, 9.5vw, 46px)" : "clamp(24px, 7vw, 34px)", ...accent }}
          >
            <span aria-hidden>{typed}</span>
            <span
              aria-hidden
              className="ml-1 inline-block h-[0.85em] w-[0.1em] translate-y-[0.08em] bg-current"
              style={{ animation: "caret 1s steps(1) infinite" }}
            />
          </p>
        </div>
      </div>

      <div>
        <Kicker delay={0.3}>This one is for you.</Kicker>
        {platforms.length > 0 && (
          <ul className="mt-4 flex flex-wrap gap-3" aria-label="Included platforms">
            {platforms.map((p, i) => (
              <li
                key={p}
                className="rounded-full px-5 py-2.5 text-lg font-extrabold capitalize"
                style={
                  {
                    background: "var(--accent)",
                    color: "var(--ground)",
                    "--r": rot[i % rot.length],
                    animation: `sticker-in 0.7s cubic-bezier(0.22,1,0.36,1) ${1.1 + i * 0.12}s both`,
                  } as CSSProperties
                }
              >
                {p}
              </li>
            ))}
          </ul>
        )}
        <div className="mt-4">
          <Support delay={0.5}>{slide.subtitle}</Support>
        </div>
      </div>
    </div>
  );
}

/* =====================================================================
   3. Contributions: a dot field that lights up in a wave.
   ===================================================================== */

export function ContributionsSlide({ slide, reduce, value }: SlideProps & { value: number | null }) {
  const n = useCountUp(value ?? 0, reduce);
  const cols = 12;
  const rows = 9;
  // Deterministic fill so server and client match.
  const lit = (i: number) => {
    const v = Math.abs((Math.sin(i * 91.7) * 10000) % 1);
    return v > 0.28;
  };
  return (
    <div className="flex h-full flex-col">
      <Kicker>You made your mark with</Kicker>
      <p
        className="story-pop mt-3 font-display font-extrabold leading-[0.9] tracking-[-0.04em] tabular-nums"
        style={{ fontSize: numSize((value ?? 0).toLocaleString()), ...accent }}
      >
        {value === null ? "—" : n.toLocaleString()}
      </p>
      <p className="story-in mt-2 text-3xl font-extrabold tracking-tight" style={{ animationDelay: "0.3s" }}>
        public contributions
      </p>

      <div
        aria-hidden
        className="mt-auto grid gap-2.5"
        style={{ gridTemplateColumns: `repeat(${cols}, 1fr)` }}
      >
        {Array.from({ length: cols * rows }, (_, i) => {
          const r = Math.floor(i / cols);
          const c = i % cols;
          const on = lit(i);
          return (
            <span
              key={i}
              className="aspect-square rounded-full"
              style={
                {
                  background: on ? "var(--accent)" : "currentColor",
                  "--o": on ? 1 : 0.18,
                  opacity: on ? 1 : 0.18,
                  animation: reduce
                    ? "none"
                    : `dot-in 0.5s cubic-bezier(0.22,1,0.36,1) ${0.3 + (r + c) * 0.045}s both${
                        on ? `, dot-wave 3.4s ease-in-out ${1.6 + (r + c) * 0.12}s infinite` : ""
                      }`,
                } as CSSProperties
              }
            />
          );
        })}
      </div>
      <div className="mt-5">
        <Support delay={0.5}>{slide.subtitle}</Support>
      </div>
    </div>
  );
}

/* =====================================================================
   4. Calendar: a skyline of months; the peak bar carries a floating tag.
   ===================================================================== */

interface Month {
  month: number;
  label: string;
  count: number | null;
}

export function CalendarSlide({ slide }: SlideProps) {
  const d = asRec(slide.data);
  const months = asArr<Month>(d.monthly_activity);
  const peak = asRec(d.most_active_month) as Partial<Month>;
  const max = Math.max(1, ...months.map((m) => m.count ?? 0));
  return (
    <div className="flex h-full flex-col">
      <Kicker>Your busiest month was</Kicker>
      <p
        className="story-pop mt-2 font-display font-extrabold leading-[0.92] tracking-[-0.04em]"
        style={{ fontSize: wordSize(String(peak.label ?? "—")), ...accent }}
      >
        {peak.label ?? "—"}
      </p>

      <div className="mt-auto">
        <div className="flex h-[52svh] max-h-[360px] items-end gap-1.5" role="img" aria-label="Contributions per month">
          {months.map((m, i) => {
            const isPeak = m.month === peak.month;
            const h = m.count === null ? 3 : Math.max(5, Math.round(((m.count ?? 0) / max) * 100));
            return (
              <div key={m.month} className="relative flex h-full flex-1 flex-col justify-end">
                {isPeak && (
                  <span
                    className="story-in absolute left-1/2 z-10 -translate-x-1/2 whitespace-nowrap rounded-full px-3 py-1 text-sm font-extrabold"
                    style={{
                      bottom: `calc(${h}% + 10px)`,
                      background: "var(--accent)",
                      color: "var(--ground)",
                      animationDelay: "1.3s",
                    }}
                  >
                    <span className="inline-block" style={{ animation: "bob 2.4s ease-in-out infinite" }}>
                      {typeof m.count === "number" ? m.count.toLocaleString() : "peak"}
                    </span>
                  </span>
                )}
                <div
                  className="story-bar w-full rounded-t-md"
                  style={{
                    height: `${h}%`,
                    background: isPeak ? "var(--accent)" : "currentColor",
                    opacity: isPeak ? 1 : 0.28,
                    animationDelay: `${0.2 + i * 0.06}s`,
                  }}
                />
              </div>
            );
          })}
        </div>
        <div className="mt-2 flex gap-1.5 text-[13px] font-bold">
          {months.map((m) => (
            <span key={m.month} className="flex-1 text-center opacity-80">
              {m.label.slice(0, 1)}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}

/* =====================================================================
   5. Languages: the top one scrolls past as outlined type; ranks race in.
   ===================================================================== */

interface Lang {
  language: string;
  percentage: number;
}

export function LanguagesSlide({ slide }: SlideProps) {
  const langs = asArr<Lang>(asRec(slide.data).top_languages).slice(0, 5);
  const top = langs[0];
  return (
    <div className="flex h-full flex-col justify-between">
      <div>
        <Kicker>Your top language</Kicker>
        <p
          className="story-pop mt-3 break-words font-display font-extrabold leading-[0.92] tracking-[-0.04em]"
          style={{ fontSize: wordSize(top?.language ?? "—"), ...accent }}
        >
          {top?.language ?? "—"}
        </p>
      </div>

      {top && <Marquee text={top.language} size="clamp(64px, 20vw, 96px)" />}

      <ol className="space-y-3">
        {langs.map((l, i) => (
          <li key={l.language} className="flex items-center gap-3">
            <span className="w-6 text-2xl font-extrabold tabular-nums" style={i === 0 ? accent : undefined}>
              {i + 1}
            </span>
            <div className="min-w-0 flex-1">
              <div className="flex items-baseline justify-between gap-3 text-lg font-bold">
                <span className="truncate">{l.language}</span>
                <span className="tabular-nums">{Math.round(l.percentage)}%</span>
              </div>
              <div className="mt-1 h-2.5 rounded-full bg-white/10">
                <div
                  className="h-full origin-left rounded-full"
                  style={{
                    width: `${Math.max(4, Math.min(100, l.percentage))}%`,
                    background: i === 0 ? "var(--accent)" : "currentColor",
                    opacity: i === 0 ? 1 : 0.6,
                    animation: `bar-x 1s cubic-bezier(0.22,1,0.36,1) ${0.4 + i * 0.12}s both`,
                  }}
                />
              </div>
            </div>
          </li>
        ))}
      </ol>
    </div>
  );
}

/* =====================================================================
   6. Problem solving: a gauge fills toward the next round number.
   ===================================================================== */

interface LifetimeEntry {
  kind: string;
  period_key: string;
  metrics: Record<string, number | string | null>;
}

const TARGETS = [10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000];

export function CompetitiveSlide({ slide, year, reduce }: SlideProps) {
  const d = asRec(slide.data);
  const solved = asNum(d.problems_solved_in_year);
  const lifetime = Object.entries(asRec(d.lifetime_stats)) as [string, LifetimeEntry][];
  const n = useCountUp(solved ?? 0, reduce);
  const target = TARGETS.find((t) => t >= (solved ?? 0)) ?? (solved ?? 0);
  return (
    <div className="flex h-full flex-col justify-between">
      <Kicker>{solved !== null ? `Problems solved in ${year}` : "Problem solving"}</Kicker>

      {solved !== null ? (
        <div className="mx-auto">
          <Ring pct={target ? solved / target : 0} size={248} stroke={18} reduce={reduce}>
            <div className="text-center">
              <p
                className="font-display text-[64px] font-extrabold leading-none tracking-[-0.04em] tabular-nums"
                style={accent}
              >
                {n.toLocaleString()}
              </p>
              <p className="mt-1 text-base font-bold opacity-80">of {target.toLocaleString()}</p>
            </div>
          </Ring>
        </div>
      ) : (
        <p className="story-pop font-display text-[clamp(48px,15vw,76px)] font-extrabold leading-[0.95] tracking-[-0.04em]" style={accent}>
          Lifetime totals
        </p>
      )}

      <div>
        {lifetime.length > 0 ? (
          <>
            <p className="mb-2 text-base font-bold opacity-80">Lifetime, not annual</p>
            <dl className="space-y-2">
              {lifetime.slice(0, 3).map(([platform, entry], i) => {
                const metric = Object.entries(entry.metrics ?? {}).find(([, v]) => typeof v === "number");
                return (
                  <div
                    key={platform}
                    className="flex items-baseline justify-between rounded-xl bg-white/10 px-4 py-3"
                    style={{ animation: `card-from-left 0.6s cubic-bezier(0.22,1,0.36,1) ${0.7 + i * 0.12}s both` }}
                  >
                    <dt className="text-lg font-bold capitalize">{platform}</dt>
                    <dd className="text-lg font-extrabold tabular-nums">
                      {metric ? `${Number(metric[1]).toLocaleString()} ${metric[0].replace(/_/g, " ")}` : "—"}
                    </dd>
                  </div>
                );
              })}
            </dl>
          </>
        ) : (
          <Support>{slide.subtitle}</Support>
        )}
      </div>
    </div>
  );
}

/* =====================================================================
   7. Projects: two sticker badges, slightly tilted, drifting.
   ===================================================================== */

export function ProjectsSlide({ slide, reduce }: SlideProps) {
  const d = asRec(slide.data);
  const repos = asNum(d.repositories_created);
  const prs = asNum(d.pull_requests_merged);
  const r = useCountUp(repos ?? 0, reduce);
  const p = useCountUp(prs ?? 0, reduce);
  const badge = (value: number, label: string, rot: string, delay: number, shift: string) => (
    <div
      className="grid place-items-center rounded-full text-center"
      style={
        {
          width: "min(64vw, 250px)",
          aspectRatio: "1",
          background: "var(--accent)",
          color: "var(--ground)",
          "--r": rot,
          marginLeft: shift,
          animation: `sticker-in 0.9s cubic-bezier(0.22,1,0.36,1) ${delay}s both`,
        } as CSSProperties
      }
    >
      <div style={{ animation: reduce ? "none" : `bob 3.6s ease-in-out ${delay}s infinite` }}>
        <p className="font-display text-[clamp(56px,18vw,84px)] font-extrabold leading-none tracking-[-0.04em] tabular-nums">
          {value.toLocaleString()}
        </p>
        <p className="mt-1 text-lg font-extrabold">{label}</p>
      </div>
    </div>
  );
  return (
    <div className="flex h-full flex-col justify-between">
      <Kicker>You built in public</Kicker>
      <div className="relative">
        {repos !== null && badge(r, "repositories", "-6deg", 0.2, "0")}
        {prs !== null && <div className="-mt-10">{badge(p, "pull requests", "5deg", 0.5, "min(26vw, 100px)")}</div>}
      </div>
      <Support delay={0.9}>{slide.subtitle}</Support>
    </div>
  );
}

/* =====================================================================
   8. Deployments: odometer, with chevrons rising off the right edge.
   ===================================================================== */

export function DeploymentsSlide({ slide, reduce, value }: SlideProps & { value: number | null }) {
  return (
    <div className="relative flex h-full flex-col justify-between">
      <div aria-hidden className="pointer-events-none absolute -right-2 bottom-0 top-24 flex w-16 justify-between overflow-hidden">
        {[0, 1, 2].map((c) => (
          <div key={c} className="relative h-full w-4">
            {[0, 1, 2, 3].map((k) => (
              <svg
                key={k}
                viewBox="0 0 24 24"
                className="absolute bottom-0 left-0 h-4 w-4"
                style={{ animation: `chevron-up 3s linear ${c * 0.7 + k * 0.75}s infinite`, ...accent }}
              >
                <path d="M4 15l8-8 8 8" fill="none" stroke="currentColor" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            ))}
          </div>
        ))}
      </div>
      <div>
        <Kicker>You shipped</Kicker>
        <div className="mt-4">
          {value === null ? (
            <p className="font-display text-7xl font-extrabold" style={accent}>
              —
            </p>
          ) : (
            <Odometer value={value} size={numSize(value.toLocaleString())} reduce={reduce} />
          )}
        </div>
        <p className="story-in mt-3 text-3xl font-extrabold tracking-tight" style={{ animationDelay: "0.5s" }}>
          tracked deployments
        </p>
      </div>
      <Support delay={0.7}>{slide.subtitle}</Support>
    </div>
  );
}

/* =====================================================================
   9. Community: odometer, with speech bubbles popping in.
   ===================================================================== */

export function CommunitySlide({ slide, reduce, value }: SlideProps & { value: number | null }) {
  return (
    <div className="flex h-full flex-col justify-between">
      <div>
        <Kicker>You wrote</Kicker>
        <div className="mt-4">
          {value === null ? (
            <p className="font-display text-7xl font-extrabold" style={accent}>
              —
            </p>
          ) : (
            <Odometer value={value} size={numSize(value.toLocaleString())} reduce={reduce} />
          )}
        </div>
        <p className="story-in mt-3 text-3xl font-extrabold tracking-tight" style={{ animationDelay: "0.5s" }}>
          technical articles
        </p>
      </div>

      <div aria-hidden className="space-y-3">
        <div
          className="w-[78%] rounded-2xl rounded-bl-sm px-5 py-4"
          style={{ background: "var(--accent)", color: "var(--ground)", animation: "bubble-in 0.6s cubic-bezier(0.22,1,0.36,1) 1s both", transformOrigin: "left bottom" }}
        >
          <span className="block h-2.5 w-[90%] rounded-full bg-current opacity-60" />
          <span className="mt-2 block h-2.5 w-[60%] rounded-full bg-current opacity-40" />
        </div>
        <div
          className="ml-auto w-[62%] rounded-2xl rounded-br-sm bg-white/15 px-5 py-4"
          style={{ animation: "bubble-in 0.6s cubic-bezier(0.22,1,0.36,1) 1.5s both", transformOrigin: "right bottom" }}
        >
          <span className="block h-2.5 w-[80%] rounded-full bg-current opacity-60" />
          <span className="mt-2 block h-2.5 w-[45%] rounded-full bg-current opacity-40" />
        </div>
      </div>
      <Support delay={0.8}>{slide.subtitle}</Support>
    </div>
  );
}

/* =====================================================================
   10. Achievements: cards fly in from alternating sides, each a little off-axis.
   ===================================================================== */

interface Achievement {
  id: string;
  title: string;
  description: string;
}

export function AchievementsSlide({ slide }: SlideProps) {
  const items = asArr<Achievement>(asRec(slide.data).achievements).slice(0, 4);
  const tilt = ["-2deg", "1.5deg", "-1deg", "2deg"];
  return (
    <div className="flex h-full flex-col justify-between">
      <div>
        <Kicker>{slide.subtitle}</Kicker>
        <p
          className="story-pop mt-3 font-display text-[clamp(44px,13vw,72px)] font-extrabold leading-[0.95] tracking-[-0.04em]"
          style={accent}
        >
          {slide.title}
        </p>
      </div>
      <ul className="space-y-3">
        {items.map((a, i) => (
          <li
            key={a.id}
            className="flex items-center gap-4 rounded-2xl bg-white/10 px-4 py-3.5"
            style={
              {
                "--r": tilt[i % tilt.length],
                animation: `${i % 2 === 0 ? "card-from-right" : "card-from-left"} 0.7s cubic-bezier(0.22,1,0.36,1) ${0.3 + i * 0.18}s both`,
              } as CSSProperties
            }
          >
            <span
              aria-hidden
              className="grid h-12 w-12 shrink-0 place-items-center rounded-full text-xl font-extrabold"
              style={{ background: "var(--accent)", color: "var(--ground)" }}
            >
              {i + 1}
            </span>
            <span className="min-w-0">
              <span className="block text-lg font-extrabold leading-tight">{a.title}</span>
              <span className="mt-0.5 block text-base font-medium leading-snug opacity-85">{a.description}</span>
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

/* =====================================================================
   11. Personality: a spotlight. Rings pulse, dots orbit, words come into focus.
   ===================================================================== */

export function PersonalitySlide({ slide }: SlideProps) {
  const p = asRec(asRec(slide.data).personality);
  const title = asStr(p.title) ?? slide.title;
  const reason = asStr(p.reason) ?? slide.subtitle;
  const words = title.split(" ");
  return (
    <div className="relative flex h-full flex-col justify-between">
      <Kicker>Your developer type is</Kicker>

      <div className="relative grid flex-1 place-items-center">
        <div aria-hidden className="pointer-events-none absolute inset-0 grid place-items-center">
          {[0, 1, 2].map((i) => (
            <span
              key={i}
              className="absolute h-64 w-64 rounded-full border-2"
              style={{
                borderColor: "var(--accent)",
                animation: `ring-pulse 4.5s ease-out ${i * 1.5}s infinite`,
              }}
            />
          ))}
          <div className="absolute h-72 w-72" style={{ animation: "orbit 14s linear infinite" }}>
            <span className="absolute left-1/2 top-0 h-3.5 w-3.5 -translate-x-1/2 rounded-full" style={{ background: "var(--accent)" }} />
            <span className="absolute bottom-6 left-3 h-2.5 w-2.5 rounded-full opacity-70" style={{ background: "var(--accent)" }} />
          </div>
        </div>
        <p
          aria-label={title}
          className="relative text-center font-display font-extrabold leading-[0.98] tracking-[-0.04em]"
          style={{ fontSize: wordSize(title), ...accent }}
        >
          {words.map((w, i) => (
            <span
              key={i}
              aria-hidden
              className="inline-block pr-[0.22em]"
              style={{ animation: `blur-in 0.9s cubic-bezier(0.22,1,0.36,1) ${0.2 + i * 0.22}s both` }}
            >
              {w}
            </span>
          ))}
        </p>
      </div>

      {reason && <Support delay={1}>{reason}</Support>}
    </div>
  );
}

/* =====================================================================
   Fallback for slide types added later: a marquee statement.
   ===================================================================== */

export function StatementSlide({ slide }: SlideProps) {
  return (
    <div className="flex h-full flex-col justify-between">
      <Kicker>{slide.subtitle ?? "From your public activity"}</Kicker>
      <p
        className="story-pop font-display text-[clamp(40px,12vw,64px)] font-extrabold leading-[0.95] tracking-[-0.04em]"
        style={accent}
      >
        {slide.title}
      </p>
      <Marquee text="TechRap" size="clamp(56px, 18vw, 88px)" />
    </div>
  );
}
