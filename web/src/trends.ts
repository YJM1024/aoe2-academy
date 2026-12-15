import { bound, type Reading, type Match } from "./data";
import type { SeriesRow } from "./ui/series";
export const measures = [
  ["pop", "总人口"],
  ["eco", "经济人口"],
  ["army", "军事人口"],
  ["food", "食物"],
  ["wood", "木材"],
  ["gold", "黄金"],
  ["stone", "石料"],
  ["maxPopRaw", "maxPop 原值"],
] as const;
export type Measure = (typeof measures)[number][0];
export type Trends = {
  match: string;
  source: "demo" | "sage";
  rows: { atMs: number; gap?: boolean; players: Reading[] }[];
};
export type ClipWindow = readonly [number, number];
export function validTrends(input: unknown, m: Match): input is Trends {
  const page = input as Trends;
  if (
    !page ||
    page.match !== m.id ||
    page.source !== m.source ||
    !["sage", "demo"].includes(page.source) ||
    !Array.isArray(page.rows) ||
    page.rows[0]?.atMs !== m.firstMs ||
    page.rows.at(-1)?.atMs !== m.lastMs
  )
    return false;
  const sides = new Set(m.players.map((v) => v.id));
  return page.rows.every((row, i) => {
    if (
      !row ||
      !Number.isSafeInteger(row.atMs) ||
      (i && row.atMs <= page.rows[i - 1].atMs) ||
      !Array.isArray(row.players) ||
      (row.gap != null && typeof row.gap !== "boolean")
    )
      return false;
    const seen = new Set<number>();
    for (const p of row.players) {
      if (
        !p ||
        !sides.has(p.id) ||
        seen.has(p.id) ||
        measures.some(
          ([key]) => p[key] !== undefined && !Number.isFinite(p[key]),
        )
      )
        return false;
      seen.add(p.id);
    }
    return true;
  });
}
export function trendRows(page: Trends, m: Match, key: Measure): SeriesRow[] {
  return page.rows.map((row) => ({
    atMs: row.atMs,
    gap: row.gap,
    values: m.players.map((p) => row.players.find((r) => r.id === p.id)?.[key]),
  }));
}
export function atOrBefore(rows: { atMs: number }[], ms: number) {
  let lo = 0,
    hi = rows.length;
  while (lo < hi) {
    const mid = Math.floor((lo + hi) / 2);
    if (rows[mid].atMs <= ms) lo = mid + 1;
    else hi = mid;
  }
  return lo - 1;
}
export function advance(
  m: Match,
  ms: number,
  elapsed: number,
  loop?: ClipWindow,
) {
  const next = Math.round(ms + elapsed);
  if (!loop || loop[1] <= loop[0]) return bound(m, next);
  const [a, b] = loop;
  if (ms < a || ms >= b) return a;
  return a + ((next - a) % (b - a));
}
