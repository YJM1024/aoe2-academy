import { describe, expect, it } from "vitest";
import {
  validTrends,
  trendRows,
  atOrBefore,
  advance,
  type Trends,
} from "./trends";
import { plotSeries } from "./ui/series";
import type { Match } from "./data";
const m = {
  id: "x",
  source: "sage",
  firstMs: 500,
  lastMs: 9000,
  players: [
    { id: 1, name: "A" },
    { id: 2, name: "B" },
  ],
} as Match;
const t: Trends = {
  match: "x",
  source: "sage",
  rows: [
    {
      atMs: 500,
      players: [
        { id: 2, pop: 12 },
        { id: 1, pop: 0 },
      ],
    },
    {
      atMs: 1500,
      players: [
        { id: 2, pop: 15 },
        { id: 1, pop: 5 },
      ],
    },
    { atMs: 2500, players: [] },
    { atMs: 3500, players: [{ id: 1, pop: 20 }] },
    { atMs: 9000, gap: true, players: [{ id: 1, pop: 21 }] },
  ],
};
describe("observation timeline", () => {
  it("requires a complete ordered clock and keeps the player identity", () => {
    expect(validTrends(t, m)).toBe(true);
    for (const patch of [
      { match: "other" },
      { source: "demo" },
      { rows: t.rows.slice(1) },
      { rows: t.rows.slice(0, -1) },
      { rows: [...t.rows, t.rows[4]] },
      { rows: [{ atMs: 500, players: [{ id: 1 }, { id: 1 }] }, t.rows[4]] },
      { rows: [{ atMs: 500, players: [{ id: 1, wood: "zero" }] }, t.rows[4]] },
    ]) {
      expect(validTrends({ ...t, ...patch }, m)).toBe(false);
    }
    expect(validTrends(t, { ...m, source: "commands" })).toBe(false);
    expect(atOrBefore(t.rows, 499)).toBe(-1);
    expect(atOrBefore(t.rows, 1499)).toBe(0);
    expect(atOrBefore(t.rows, 1500)).toBe(1);
    expect(atOrBefore(t.rows, 9000)).toBe(4);
  });
  it("keeps zeroes, isolates missing values and discontinuities", () => {
    const rows = trendRows(t, m, "pop");
    expect(rows.map((r) => r.values)).toEqual([
      [0, 12],
      [5, 15],
      [undefined, undefined],
      [20, undefined],
      [21, undefined],
    ]);
    const chart = plotSeries(rows, 2);
    expect(chart.lines[0].split("M")).toHaveLength(4);
    expect(chart.lines[1].split("M")).toHaveLength(2);
    expect(chart.lines.join("")).not.toMatch(/NaN|Infinity/);
    expect(plotSeries(rows.slice(2, 3), 2).lines).toEqual(["", ""]);
    expect(plotSeries(rows.slice(-1), 2).lines[0]).not.toMatch(/NaN|Infinity/);
  });
  it("loops without skipping the selected range or wrapping the normal end", () => {
    expect(advance(m, 8999, 80)).toBe(9000);
    expect(advance(m, 1590, 50, [1000, 1600])).toBe(1040);
    expect(advance(m, 1400, 6000, [1000, 1600])).toBe(1400);
    expect(advance(m, 1800, 50, [1000, 1600])).toBe(1000);
    expect(advance(m, 1600, 50, [1600, 1600])).toBe(1650);
  });
});
