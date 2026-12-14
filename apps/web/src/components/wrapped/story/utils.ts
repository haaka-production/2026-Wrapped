/* Typed accessors for loosely-typed slide data. */
export const asNum = (v: unknown): number | null =>
  typeof v === "number" && Number.isFinite(v) ? v : null;

export const asStr = (v: unknown): string | null =>
  typeof v === "string" && v.length > 0 ? v : null;

export const asArr = <T,>(v: unknown): T[] => (Array.isArray(v) ? (v as T[]) : []);

export const asRec = (v: unknown): Record<string, unknown> =>
  v !== null && typeof v === "object" && !Array.isArray(v)
    ? (v as Record<string, unknown>)
    : {};
