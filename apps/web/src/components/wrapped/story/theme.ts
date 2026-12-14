/**
 * Story colours: deep, low-saturation grounds that are easy on the eyes in a
 * dark editor-lit room. One ground per slide, cycled by position so two
 * neighbouring slides never match. No violet. `fg` is the body ink (about 12:1
 * on every ground); `accent` is a muted tint used only for the big type.
 */
export interface Tone {
  bg: string;
  fg: string;
  accent: string;
}

const FG = "#e8e8e6";

export const TONES: Tone[] = [
  { bg: "#14301f", fg: FG, accent: "#8fcfa4" }, // forest
  { bg: "#172a45", fg: FG, accent: "#93b4e0" }, // slate blue
  { bg: "#3b2a16", fg: FG, accent: "#e0b887" }, // umber
  { bg: "#0f3a3c", fg: FG, accent: "#8ccfcf" }, // deep teal
  { bg: "#3c1b25", fg: FG, accent: "#e0a3b3" }, // wine
  { bg: "#2b3317", fg: FG, accent: "#bccf86" }, // olive
  { bg: "#153240", fg: FG, accent: "#8dc3d8" }, // petrol
  { bg: "#43251a", fg: FG, accent: "#e0a98f" }, // rust
  { bg: "#262a2e", fg: FG, accent: "#b4c0cc" }, // graphite
];

export const FINAL_TONE: Tone = { bg: "#121212", fg: "#ffffff", accent: "#1ed760" };

export function toneFor(index: number, isFinal: boolean): Tone {
  return isFinal ? FINAL_TONE : (TONES[index % TONES.length] ?? FINAL_TONE);
}
