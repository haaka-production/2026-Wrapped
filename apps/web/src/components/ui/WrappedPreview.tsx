/**
 * The product's own UI as live HTML: one window showing a finished Wrapped.
 * Figures are illustrative; the window is labelled for assistive tech only.
 */
const LANGS = [
  { name: "TypeScript", pct: 46, delay: "0s" },
  { name: "Python", pct: 31, delay: "0.25s" },
  { name: "Go", pct: 14, delay: "0.5s" },
  { name: "Rust", pct: 9, delay: "0.75s" },
];

// Deterministic 7 x 20 activity grid (no randomness, so server and client markup match).
const CELLS = Array.from({ length: 7 * 20 }, (_, i) => {
  const v = (Math.sin(i * 12.9898) * 43758.5453) % 1;
  const n = Math.abs(v);
  return n > 0.82 ? 4 : n > 0.62 ? 3 : n > 0.4 ? 2 : n > 0.22 ? 1 : 0;
});
const SHADE = ["bg-white/[0.06]", "bg-ember/25", "bg-ember/45", "bg-ember/70", "bg-ember"];

export function WrappedPreview() {
  return (
    <div
      className="preview overflow-hidden rounded-[var(--r-lg)] border border-[color:var(--line-strong)] bg-ink-900"
      role="img"
      aria-label="Example of a finished 2026 Wrapped: contributions, languages and an activity calendar"
    >
      <div className="flex h-11 items-center justify-between border-b border-[color:var(--line)] px-5">
        <span className="font-mono text-[13px] text-bone-400">techrap / wrapped / 2026</span>
        <span className="font-mono text-[13px] text-bone-400">@example-dev</span>
      </div>

      <div className="grid gap-px bg-[color:var(--line)] md:grid-cols-5">
        <div className="bg-ink-900 p-6 md:col-span-3 md:p-8">
          <p className="t-meta">Contributions in 2026</p>
          <p className="t-mono mt-2 text-[64px] font-medium leading-none tracking-tight text-bone-50 sm:text-[80px]">
            1,284
          </p>
          <p className="mt-3 text-base text-bone-200">Longest streak: 41 days, in March.</p>

          <div
            className="mt-8 grid grid-flow-col grid-rows-7 gap-[3px]"
            aria-hidden
          >
            {CELLS.map((level, i) => (
              <span key={i} className={`aspect-square rounded-[2px] ${SHADE[level]}`} />
            ))}
          </div>
        </div>

        <div className="bg-ink-900 p-6 md:col-span-2 md:p-8">
          <p className="t-meta">Languages</p>
          <ul className="mt-5 space-y-5">
            {LANGS.map((l) => (
              <li key={l.name}>
                <div className="flex items-baseline justify-between text-base">
                  <span className="text-bone-50">{l.name}</span>
                  <span className="t-mono text-bone-400">{l.pct}%</span>
                </div>
                <div className="mt-2 h-2 overflow-hidden rounded-full bg-white/[0.08]">
                  <div
                    className="loop-bar h-full rounded-full bg-ember"
                    style={{ width: `${l.pct * 2}%`, maxWidth: "100%", animationDelay: l.delay }}
                  />
                </div>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
