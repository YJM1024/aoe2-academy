import { describe, expect, it } from "vitest";
import {
  productionDetail,
  productionPageMatches,
  type ProductionPage,
  type ProductionQuery,
  type ProductionRecord,
} from "./productionData";

const match = { id: "sample", source: "sage" } as const;
const query: ProductionQuery = {
  ms: 500,
  offset: 0,
  side: "2",
  kind: "progress",
};
const reading: ProductionRecord = {
  Side: 2,
  Source: "entities",
  Row: 1,
  At: 500,
  Kind: "progress",
  Entity: 2737,
  Building: 87,
  Task: 4,
  Work: 0,
};
const page: ProductionPage = {
  ...query,
  match: match.id,
  source: match.source,
  view: "spectator",
  queue: "unknown",
  missing: [],
  total: 1,
  limit: 20,
  items: [reading],
};

describe("生产记录", () => {
  it("按局号、时刻、归属和分页核对响应", () => {
    expect(productionPageMatches(page, match, query)).toBe(true);
    for (const patch of [
      { match: "other" },
      { ms: 501 },
      { offset: 1 },
      { side: "all" },
      { total: 2 },
      { limit: 0 },
      { items: [] },
    ])
      expect(productionPageMatches({ ...page, ...patch }, match, query)).toBe(
        false,
      );
    for (const patch of [
      { At: 501 },
      { Side: -1 },
      { Row: 0 },
      { Task: -1 },
      { Work: -1 },
      { Work: NaN },
    ])
      expect(
        productionPageMatches(
          { ...page, items: [{ ...reading, ...patch }] },
          match,
          query,
        ),
      ).toBe(false);
    const earlier = { ...reading, At: 450, Row: 2 };
    expect(
      productionPageMatches(
        { ...page, total: 2, items: [earlier, reading] },
        match,
        query,
      ),
    ).toBe(false);
  });

  it("原始进度保留零，缺失时标未知", () => {
    expect(productionDetail(reading)).toBe(
      "对象 2737 · 建筑类型 87 · 任务 4 · 读数 0",
    );
    expect(productionDetail({ ...reading, Work: undefined })).toContain(
      "进度未知",
    );
  });

  it("普通录像只接受指令轨，未归属不分配给玩家", () => {
    const orders = { ...query, kind: "queue", side: "unknown" } as const;
    const recording = { ...match, source: "commands" } as const;
    const order: ProductionRecord = {
      Kind: "queue_order",
      Source: "commands",
      Side: -1,
      Row: 9,
      At: 500,
    };
    const p = { ...page, ...orders, source: recording.source, items: [order] };
    expect(productionPageMatches(p, recording, orders)).toBe(true);
    for (const item of [
      reading,
      { ...order, Side: 1 },
      { ...order, Work: 0 },
      { ...order, Kind: "construction_completed", Source: "events" } as const,
    ])
      expect(
        productionPageMatches({ ...p, kind: "all", items: [item] }, recording, {
          ...orders,
          kind: "all",
        }),
      ).toBe(false);
  });

  it("取消候选必须包括早于移除时刻的动工和下令行", () => {
    const filter = { ...query, kind: "cancel" } as const;
    const start = { Source: "events", At: 440, Row: 2 } as const;
    const order = { Source: "commands", At: 450, Row: 8 } as const;
    const row: ProductionRecord = {
      Source: "entities",
      At: 500,
      Row: 18,
      Entity: 6,
      Kind: "cancel_build",
      Side: 2,
      Prior: [start, order],
    };
    const p = { ...page, ...filter, items: [row] };
    expect(productionPageMatches(p, match, filter)).toBe(true);
    for (const Prior of [
      [],
      [order],
      [order, start],
      [start, { ...order, At: 500 }],
      [start, { ...order, At: 501 }],
    ])
      expect(
        productionPageMatches(
          { ...p, items: [{ ...row, Prior }] },
          match,
          filter,
        ),
      ).toBe(false);
  });
});
