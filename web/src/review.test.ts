import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { expect, it } from "vitest";
import { type Match } from "./data";
import { ReviewEntry } from "./ReviewQueue";
import {
  reviewPageMatches,
  reviewSide,
  type ReviewPage,
  type ReviewItem,
} from "./review";

const item: ReviewItem = {
  ID: "pattern/move",
  Side: -1,
  Kind: "repeat_move",
  Status: "unresolved",
  Reason: "unresolved_pattern",
  Start: 4999,
  End: 9001,
  Evidence: [
    { Source: "commands", Row: 1, At: 4999 },
    { Source: "commands", Row: 2, At: 5000 },
    { Source: "commands", Row: 3, At: 9001 },
  ],
};

it("checks the match, selected page, reason and non-overlapping action totals", () => {
  const page: ReviewPage = {
    match: "test",
    offset: 0,
    limit: 20,
    total: 1,
    counts: {
      Items: 4,
      UnlinkedActions: 3,
      UnknownCommands: 2,
      UnresolvedPatterns: 1,
    },
    items: [item],
  };
  const query = { reason: "unresolved_pattern", offset: 0 } as const;
  expect(reviewPageMatches(page, "test", query)).toBe(true);
  expect(reviewPageMatches(page, "other", query)).toBe(false);
  expect(reviewPageMatches(page, "test", { ...query, offset: 20 })).toBe(false);
  const actions = { reason: "unlinked_action", offset: 0 } as const;
  expect(reviewPageMatches(page, "test", actions)).toBe(false);
  page.items = [{ ...item, Reason: "unlinked_action" }];
  expect(reviewPageMatches(page, "test", actions)).toBe(true);
  page.total = page.counts.UnlinkedActions;
  expect(reviewPageMatches(page, "test", actions)).toBe(false);
  page.items = [];
  page.total = page.counts.UnknownCommands = 0;
  page.counts.UnlinkedActions = 3;
  expect(
    reviewPageMatches(page, "test", { reason: "unknown_command", offset: 0 }),
  ).toBe(true);
});

it("retains exact source rows and avoids seeking outside the playable interval", () => {
  const html = renderToStaticMarkup(
    createElement(ReviewEntry, {
      match: { firstMs: 5000, lastMs: 9000 } as Match,
      item,
      locate: () => {},
    }),
  );
  for (const row of [1, 2, 3])
    expect(html).toContain("commands 第 " + row + " 行");
  expect(html).toContain("未归属");
  expect(html).not.toContain("玩家 0");
  expect(reviewSide(0)).toBe("未归属");
  expect(reviewSide(255)).toBe("未归属");
  expect(reviewSide(2)).toBe("玩家 2");
  expect(html).toContain("00:04.999");
  expect(html).toContain("00:09.001");
  expect(html.match(/超出回放范围/g)).toHaveLength(2);
  expect(html.match(/定位复盘/g)).toHaveLength(1);
  expect(html).toContain("定位 commands 第 2 行");
});
