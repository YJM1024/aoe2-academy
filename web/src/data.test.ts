import ts from "typescript";
import { it, expect } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import { renderToStaticMarkup } from "react-dom/server";
import { createElement as el } from "react";
import {
  overviewMarks,
  clock,
  visible,
  preferred,
  bound,
  type Match,
} from "./data";
import { Button, Theme, Chip } from "./ui";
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
