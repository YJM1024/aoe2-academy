import ts from "typescript";
import { it, expect } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import { renderToStaticMarkup } from "react-dom/server";
import { createElement as el } from "react";
import {
  overviewMarks,
  clock,
  parseTime,
  preciseClock,
  visible,
  preferred,
  bound,
  type Match,
} from "./data";
import { Button, Theme, Chip } from "./ui";
import { Replay } from "./Replay";
it("preserves millisecond precision for archive seeks", () => {
  expect(preciseClock(4946)).toBe("00:04.946");
  expect(parseTime(" 00:04.9 ")).toBe(4900);
  expect(parseTime("00:04.09")).toBe(4090);
  expect(parseTime("60:00")).toBe(3600000);
  for (const ms of [0, 1, 4946, 1909997, 4294967295]) {
    expect(parseTime(preciseClock(ms))).toBe(ms);
    expect(parseTime(String(ms))).toBe(ms);
  }
  for (const value of [
    "",
    "-1",
    "1e3",
    "0:60",
    "00:00.1234",
    "1.23",
    "9".repeat(25),
  ])
    expect(parseTime(value)).toBeUndefined();
});
it("shows a single observed frame without event, simulation or score controls", () => {
  const match: Match = {
    id: "archive-test",
    source: "archive",
    title: "全图观测回放",
    subtitle: "独立观测包",
    map: { width: 1, height: 1, elevation: [0], terrain: [0] },
    firstMs: 4999,
    lastMs: 4999,
    events: [],
    players: [],
    limits: ["不含指令与经济读数。"],
  };
  const html = renderToStaticMarkup(
    el(Replay, { match, statistics: true, onView: () => {} }),
  );
  expect(html).toContain("包内仅有一帧观测");
  expect(html).toContain("00:04.999");
  expect(html).toContain("不含指令与经济读数");
  expect(html).toContain("全图观测地图");
  expect(html).not.toMatch(
    /全局统计|教学脚本|战术事件|实时数据|上一条|下一条|AR 标注|定位时间|scoreline/,
  );
});
it("orders anchored points and never mutates the source", () => {
  const a = {
    id: "first",
    title: "记录",
    note: "",
    side: 1,
    kind: "queue",
    priority: 100,
    atMs: 20800,
    endMs: 20900,
  };
  const b = {
    ...a,
    id: "second",
    priority: 70,
    x: 0,
    y: 0,
    side: 2,
    atMs: 3600000,
  };
  const items = [a, b];
  expect(preferred(items)).toBe(b);
  expect(visible(items, "1", " QUEUE")).toEqual([a]);
  expect(visible(items, "", "60:00")).toEqual([b]);
  expect(items).toEqual([a, b]);
  expect(clock(2812250)).toBe("46:52");
  expect(bound({ firstMs: 500, lastMs: 1700 } as Match, 0)).toBe(500);
});
it("configures component tones, density and accessible pressed state", () => {
  const html = renderToStaticMarkup(
    el(
      Theme,
      { density: 1.2, accent: "#abf" },
      el(Button, { label: "切换", onClick: () => {}, active: true }),
      el(Chip, { tone: "gold" }, "02"),
    ),
  );
  expect(html).toContain("--density:1.2");
  expect(html).toContain('aria-pressed="true"');
  expect(html).toContain("chip gold");
});
it("pages compose the design system without page-only styling or DOM", () => {
  for (const file of readdirSync("src").filter((f) => f.endsWith(".tsx"))) {
    const text = readFileSync("src/" + file, "utf8");
    const src = ts.createSourceFile(
      file,
      text,
      ts.ScriptTarget.Latest,
      true,
      ts.ScriptKind.TSX,
    );
    function check(n: ts.Node) {
      if (ts.isJsxSelfClosingElement(n) || ts.isJsxOpeningElement(n)) {
        expect(n.tagName.getText(src), file).toMatch(/^[A-Z]/);
      }
      if (ts.isJsxAttribute(n))
        expect(n.name.getText(src), file).not.toMatch(/^(?:style|className)$/);
      if (ts.isImportDeclaration(n))
        expect(n.moduleSpecifier.getText(src), file).not.toMatch(/\.css['"]$/);
      ts.forEachChild(n, check);
    }
    check(src);
  }
});

it("covers the full time range and resolves dense periods by priority", () => {
  const many = Array.from({ length: 100 }, (_, i) => ({
    id: String(i),
    side: 1,
    kind: "build",
    atMs: i * 100,
    endMs: i * 100,
    priority: i % 2,
    title: "",
    note: "",
  }));
  const marks = overviewMarks(many, 0, 10000);
  expect(marks.length).toBe(32);
  expect(marks[0].id).toBe("1");
  expect(marks[31].atMs).toBeGreaterThan(9500);
  expect(many.length).toBe(100);
});
