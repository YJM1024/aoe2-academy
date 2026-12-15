import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { expect, it } from "vitest";
import type { EventPoint, Match } from "./data";
import { Proof, ProofEntry } from "./Proof";
import {
  earlierWindow,
  proofAddress,
  proofBoundary,
  proofMatches,
  proofReading,
  type ProofPage,
  type ProofRow,
} from "./proofData";

const match: Match = {
  id: "fixture",
  title: "",
  subtitle: "",
  source: "sage",
  map: null,
  firstMs: 9000,
  lastMs: 15000,
  players: [],
  events: [],
  limits: [],
};
const point: EventPoint = {
  report: true,
  id: "range",
  atMs: 10000,
  endMs: 10000,
  side: 2,
  kind: "dual_range",
  title: "",
  note: "",
  priority: 90,
};

function windowAt(index: number): ProofRow {
  const At = 9000 + index * 1000;
  return {
    Ref: { Source: "frame", Row: index, At },
    Frame: {
      At,
      Window: index,
      Side: 2,
      Wood: 0,
      MaxPopRaw: null,
      Military: null,
    },
  };
}

const construction: ProofRow = {
  Ref: { Source: "events", Row: 1, At: 111 },
  Event: {
    Source: "events",
    Row: 1,
    At: 111,
    Side: 2,
    Entity: 42,
    Kind: "lifeCycle",
    Tag: "constructed",
    Object: -1,
    Tech: -1,
    X: 0,
    Y: 31,
  },
};
const site = {
  ID: 42,
  Row: 3,
  Master: 87,
  Task: 4,
  Work: 0,
  X: 0,
  Y: 31,
};
const start = windowAt(1);
start.Frame!.Sites = [site, { ...site, ID: 43, Row: 5 }];
const rows: ProofRow[] = [
  start,
  { Ref: { Source: "entities", Row: 3, At: 10000 }, Site: site },
  construction,
  windowAt(0),
];
const page: ProofPage = {
  match: "fixture",
  view: "spectator",
  source: "sage",
  rules: "de-observations-v4",
  point: {
    ID: "range",
    Kind: "dual_range",
    Side: 2,
    Start: 10000,
    End: 10000,
    Priority: 90,
    Evidence: rows.map((r) => r.Ref),
  },
  evidence: rows,
  context: [windowAt(2)],
};

it("checks the candidate, view, rule, cited rows and cutoff without losing prior construction", () => {
  expect(proofMatches(page, match, point)).toBe(true);
  expect(proofMatches(page, { ...match, id: "other" }, point)).toBe(false);
  for (const change of [
    { id: "same-clock" },
    { report: false },
    { side: 1 },
    { priority: 65 },
    { endMs: 11000 },
  ]) {
    expect(proofMatches(page, match, { ...point, ...change })).toBe(false);
  }
  for (const change of [
    { view: "player" },
    { rules: "old" },
    { context: [windowAt(0)] },
    { context: [windowAt(7)] },
    { evidence: rows.slice(1) },
    { evidence: [...rows].reverse() },
  ]) {
    expect(proofMatches({ ...page, ...change }, match, point)).toBe(false);
  }
  const future = [...rows, windowAt(2)];
  expect(
    proofMatches(
      {
        ...page,
        context: [],
        evidence: future,
        point: {
          ...page.point,
          Evidence: future.map((r) => r.Ref),
        },
      },
      match,
      point,
    ),
  ).toBe(false);
  const wrong = structuredClone(page);
  wrong.evidence[0].Frame!.Side = 1;
  expect(proofMatches(wrong, match, point)).toBe(false);
  expect(
    proofMatches(
      { ...page, source: "commands" },
      { ...match, source: "commands" },
      point,
    ),
  ).toBe(false);
});

it("displays zero readings and zero-based windows, separates missing values and earlier counterevidence", () => {
  const earlier = earlierWindow(page)!;
  expect(proofAddress(earlier.Ref)).toBe("观测窗口 0");
  expect(proofReading(earlier, "wood_low")).toBe("木材 0");
  expect(proofReading(earlier, "maxpop_zero")).toBe("maxPop 原值 —");
  expect(proofReading(rows[1], point.kind)).toContain(
    "进度原值 0 · 位置 0, 31",
  );
  expect(proofReading(start, point.kind)).toContain("entities 第 5 行");
  expect(earlierWindow({ ...page, evidence: [start] })).toBeUndefined();
  const both = structuredClone(page);
  both.evidence[3].Frame!.Sites = start.Frame!.Sites;
  expect(earlierWindow(both)).toBeUndefined();
});

it("links exact source times only within the playable range", () => {
  const html = (entry: ProofRow) =>
    renderToStaticMarkup(
      createElement(ProofEntry, { entry, match, point, jump: () => {} }),
    );
  expect(html(construction)).toContain("超出回放范围");
  expect(html(construction)).toContain("00:00.111");
  expect(html(construction)).not.toContain("<button");
  expect(html(rows[1])).toContain("定位 entities 第 3 行");
  expect(html(windowAt(0))).toContain("定位 观测窗口 0");
  expect(
    html({
      Ref: { Source: "entities", Row: 8, At: 10000 },
      Life: { ID: 18, Side: 2, Row: 8, Created: 9111, Deleted: 10000 },
    }),
  ).toContain("创建 00:09.111 · 移除 00:10.000");
});

it("keeps attempts, execution, goals and outcomes separate", () => {
  for (const kind of ["build_order", "research_order"]) {
    const b = proofBoundary(kind, 45);
    expect(b.attempt).toContain("指令");
    expect(b.execution).toContain("待核");
    expect(b.goal).toContain("待核");
    expect(b.result).toContain("未知");
    expect(b.counterexample).toContain("取消");
  }
  const cancel = proofBoundary("cancel_build", 80);
  expect(cancel.result).toContain("移除");
  expect(cancel.goal).toContain("未证实");
  expect(proofBoundary("dual_range", 90).reason).toContain("首次");
  expect(proofBoundary("dual_range", 65).reason).toContain("再次");
  expect(proofBoundary("unclassified", 10).execution).toBe("未核实");
});

it("offers proof only for a report candidate from an actual source", () => {
  const html = (source: Match["source"], report: boolean) =>
    renderToStaticMarkup(
      createElement(Proof, {
        match: { ...match, source },
        point: { ...point, report },
        jump: () => {},
      }),
    );
  expect(html("demo", true)).toBe("");
  expect(html("archive", true)).toBe("");
  expect(html("sage", false)).toContain("离线初筛模式");
  expect(html("commands", false)).not.toContain("核对原始证据");
  expect(html("sage", true)).toContain("核对原始证据");
});
