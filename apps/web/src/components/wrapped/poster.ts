import type { WrappedSlide } from "@/types/analytics";

/**
 * The shareable year-in-review poster.
 *
 * Drawn from scratch on a 1080×1350 canvas (4:5) from the real slide data —
 * it is a purpose-composed artwork, not a screenshot of a page section.
 */

export const POSTER_W = 1080;
export const POSTER_H = 1350;

export interface PosterModel {
  year: number;
  handle: string;
  personality: string | null;
  stats: { label: string; value: number }[];
  languages: { name: string; pct: number }[];
  peakMonth: { label: string; count: number | null } | null;
  achievementCount: number;
  coverage: number;
}

const STAT_LABELS: Record<string, string> = {
  total_contributions: "Contributions",
  problems_solved: "Problems solved",
  repositories_created: "Repositories",
  pull_requests_merged: "PRs merged",
  deployments: "Deployments",
  articles_published: "Articles",
};

const rec = (v: unknown): Record<string, unknown> =>
  v !== null && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, unknown>) : {};

export function buildPosterModel(
  slides: WrappedSlide[],
  year: number,
  dataCompleteness: number,
): PosterModel {
  const byType = (t: string) => slides.find((s) => s.type === t);

  const identity = rec(byType("identity")?.data);
  const final = rec(byType("final_recap")?.data);
  const summary = rec(final.summary);
  const langs = Array.isArray(rec(byType("languages")?.data).top_languages)
    ? (rec(byType("languages")?.data).top_languages as { language: string; percentage: number }[])
    : [];
  const peak = rec(rec(byType("contribution_calendar")?.data).most_active_month);
  const achievements = rec(byType("achievements")?.data).achievements;

  const stats = Object.entries(summary)
    .filter(([, v]) => typeof v === "number")
    .map(([k, v]) => ({ label: STAT_LABELS[k] ?? k.replace(/_/g, " "), value: v as number }))
    .sort((a, b) => b.value - a.value)
    .slice(0, 4);

  return {
    year,
    handle: typeof identity.handle === "string" ? identity.handle : "Developer",
    personality: typeof final.personality === "string" ? final.personality : null,
    stats,
    languages: langs.slice(0, 5).map((l) => ({ name: l.language, pct: l.percentage })),
    peakMonth:
      typeof peak.label === "string"
        ? { label: peak.label, count: typeof peak.count === "number" ? peak.count : null }
        : null,
    achievementCount: Array.isArray(achievements) ? achievements.length : 0,
    coverage: dataCompleteness,
  };
}

const LANG_COLORS = ["#1ed760", "#b3b3b3", "#7c7c7c", "#535353", "#383838"];

function cssVar(name: string): string {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

/** Make sure the poster's fonts are decoded before drawing. */
export async function loadPosterFonts(): Promise<void> {
  if (typeof document === "undefined" || !document.fonts) return;
  const display = cssVar("--font-display");
  const sans = cssVar("--font-sans");
  const mono = cssVar("--font-mono");
  await Promise.all([
    document.fonts.load(`400 100px ${display}`),
    document.fonts.load(`500 100px ${display}`),
    document.fonts.load(`500 40px ${sans}`),
    document.fonts.load(`400 20px ${mono}`),
  ]).catch(() => undefined);
}

function fitText(ctx: CanvasRenderingContext2D, text: string, maxWidth: number): string {
  if (ctx.measureText(text).width <= maxWidth) return text;
  let t = text;
  while (t.length > 1 && ctx.measureText(`${t}…`).width > maxWidth) t = t.slice(0, -1);
  return `${t}…`;
}

function roundRect(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number): void {
  const rr = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.arcTo(x + w, y, x + w, y + h, rr);
  ctx.arcTo(x + w, y + h, x, y + h, rr);
  ctx.arcTo(x, y + h, x, y, rr);
  ctx.arcTo(x, y, x + w, y, rr);
  ctx.closePath();
}

/**
 * Poster in the site's own language: charcoal ground, one green accent, flat
 * rounded panels, extra-bold display type, sentence-case labels. No gradients.
 */
export function drawPoster(canvas: HTMLCanvasElement, m: PosterModel): void {
  canvas.width = POSTER_W;
  canvas.height = POSTER_H;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  const display = cssVar("--font-display") || "system-ui, sans-serif";
  const sans = cssVar("--font-sans") || "system-ui, sans-serif";
  const PAD = 80;
  const W = POSTER_W;
  const H = POSTER_H;
  const GREEN = "#1ed760";
  const MUTED = "#b3b3b3";
  const setSpacing = (v: string) => {
    (ctx as CanvasRenderingContext2D & { letterSpacing?: string }).letterSpacing = v;
  };

  // ground
  ctx.fillStyle = "#121212";
  ctx.fillRect(0, 0, W, H);
  ctx.textBaseline = "alphabetic";

  // header: round green mark, name, right-aligned note
  ctx.fillStyle = GREEN;
  ctx.beginPath();
  ctx.arc(PAD + 28, 104, 28, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#000000";
  ctx.font = `800 30px ${display}`;
  ctx.textAlign = "center";
  ctx.fillText("T", PAD + 28, 115);
  ctx.textAlign = "left";
  ctx.fillStyle = "#ffffff";
  ctx.font = `700 32px ${sans}`;
  ctx.fillText(`TechRap ${m.year}`, PAD + 72, 115);
  ctx.fillStyle = MUTED;
  ctx.font = `600 26px ${sans}`;
  ctx.textAlign = "right";
  ctx.fillText("Public data only", W - PAD, 114);
  ctx.textAlign = "left";

  // year + wrapped
  ctx.fillStyle = GREEN;
  ctx.font = `800 360px ${display}`;
  setSpacing("-14px");
  ctx.fillText(String(m.year), PAD - 12, 470);
  ctx.fillStyle = "#ffffff";
  ctx.font = `800 128px ${display}`;
  setSpacing("-5px");
  ctx.fillText("Wrapped", PAD - 4, 586);
  setSpacing("0px");

  // identity
  ctx.fillStyle = "#ffffff";
  ctx.font = `700 52px ${sans}`;
  ctx.fillText(fitText(ctx, m.handle, W - PAD * 2), PAD, 672);

  if (m.personality) {
    ctx.font = `800 40px ${display}`;
    const label = fitText(ctx, m.personality, W - PAD * 2 - 64);
    const w = ctx.measureText(label).width + 56;
    ctx.fillStyle = GREEN;
    roundRect(ctx, PAD, 700, w, 72, 36);
    ctx.fill();
    ctx.fillStyle = "#000000";
    ctx.fillText(label, PAD + 28, 750);
  }

  // stats: 2 x 2 flat panels, real numbers only
  const gap = 24;
  const cw = (W - PAD * 2 - gap) / 2;
  const ch = 148;
  m.stats.slice(0, 4).forEach((s, i) => {
    const x = PAD + (i % 2) * (cw + gap);
    const y = 812 + Math.floor(i / 2) * (ch + gap);
    ctx.fillStyle = "#1f1f1f";
    roundRect(ctx, x, y, cw, ch, 22);
    ctx.fill();
    ctx.fillStyle = MUTED;
    ctx.font = `600 24px ${sans}`;
    ctx.fillText(s.label, x + 28, y + 44);
    ctx.fillStyle = "#ffffff";
    ctx.font = `800 70px ${display}`;
    setSpacing("-2px");
    ctx.fillText(s.value.toLocaleString("en-US"), x + 28, y + 118);
    setSpacing("0px");
  });

  // languages: one rounded segmented bar
  const barY = 1196;
  if (m.languages.length > 0) {
    ctx.fillStyle = MUTED;
    ctx.font = `600 24px ${sans}`;
    ctx.fillText("Top languages", PAD, barY - 20);

    const barW = W - PAD * 2;
    ctx.save();
    roundRect(ctx, PAD, barY, barW, 20, 10);
    ctx.clip();
    let x = PAD;
    m.languages.forEach((l, i) => {
      const w = Math.max(4, (l.pct / 100) * barW);
      ctx.fillStyle = LANG_COLORS[i % LANG_COLORS.length] ?? "#7c7c7c";
      ctx.fillRect(x, barY, w - 3, 20);
      x += w;
    });
    ctx.restore();

    let lx = PAD;
    m.languages.slice(0, 3).forEach((l, i) => {
      ctx.fillStyle = LANG_COLORS[i % LANG_COLORS.length] ?? "#7c7c7c";
      ctx.beginPath();
      ctx.arc(lx + 8, barY + 54, 8, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.font = `700 26px ${sans}`;
      ctx.fillText(l.name, lx + 26, barY + 63);
      const lw = ctx.measureText(l.name).width;
      ctx.fillStyle = MUTED;
      ctx.font = `600 24px ${sans}`;
      const pct = `${Math.round(l.pct)}%`;
      ctx.fillText(pct, lx + 26 + lw + 10, barY + 63);
      lx += 26 + lw + 10 + ctx.measureText(pct).width + 36;
    });
  }

  // footer
  const foot: string[] = [];
  if (m.peakMonth) foot.push(`Peak month ${m.peakMonth.label}`);
  if (m.achievementCount > 0) foot.push(`${m.achievementCount} milestones`);
  foot.push(`${Math.round(m.coverage * 100)}% coverage`);
  ctx.fillStyle = MUTED;
  ctx.font = `600 24px ${sans}`;
  ctx.fillText(foot.join("  ·  "), PAD, H - 56);
}

export function canvasToBlob(canvas: HTMLCanvasElement): Promise<Blob> {
  return new Promise((resolve, reject) => {
    canvas.toBlob((b) => (b ? resolve(b) : reject(new Error("Could not export image."))), "image/png");
  });
}
