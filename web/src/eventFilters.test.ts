import { describe, expect, it } from "vitest";
import { visible, type EventPoint, type Match } from "./data";
import {
  emptyFilters,
  filterBounds,
  filterEvents,
  type EventCriteria,
} from "./eventFilters";

const point: EventPoint = {
  id: "a",
  atMs: 2000,
  endMs: 3025,
  side: 1,
  kind: "build_order",
  title: "建造",
  note: "",
  priority: 45,
  report: true,
  orderX: 0,
  orderY: 0,
};
const map = { width: 100, height: 70, terrain: [], elevation: [] };
const match: Match = {
  id: "orders",
  title: "",
  subtitle: "",
  source: "commands",
  firstMs: 2000,
  lastMs: 5000,
  players: [],
  limits: [],
  map: null,
  initialTerrain: map,
  events: [
    point,
    {
      ...point,
      id: "b",
      side: 2,
      kind: "repeat_build",
      atMs: 3025,
      endMs: 3025,
      priority: 75,
      report: false,
      orderX: 50,
      orderY: 35,
    },
    {
      ...point,
      id: "c",
      side: -1,
      kind: "unclassified",
      atMs: 6000,
      endMs: 6000,
      priority: 0,
      report: undefined,
      orderY: undefined,
    },
  ],
};
function ids(criteria: Partial<EventCriteria>, source = match) {
  return filterEvents(source, source.events, {
    ...emptyFilters,
    ...criteria,
  }).map((e) => e.id);
}

describe("战术事件目录", () => {
  it("在玩家及文本结果内取交集，保留顺序、原对象和未归属项", () => {
    expect(ids({})).toEqual(["a", "b", "c"]);
    expect(ids({ kind: "unclassified" })).toEqual(["c"]);
    const subset = visible(match.events, "1", "建造");
    const found = filterEvents(match, subset, {
      ...emptyFilters,
      evidence: "report",
      kind: "build_order",
      minimum: "45",
      maximum: "45",
      from: "00:03.025",
      region: "low-low",
      position: "order",
    });
    expect(found).toHaveLength(1);
    expect(found[0]).toBe(point);
    expect(
      filterEvents(match, subset, { ...emptyFilters, evidence: "pattern" }),
    ).toEqual([]);
    expect(match.events.map((e) => e.id)).toEqual(["a", "b", "c"]);
  });

  it("按区间交集保留两端、同毫秒事件及回放范围外事件", () => {
    expect(ids({ to: "1999" })).toEqual([]);
    expect(ids({ from: "00:02.000", to: "00:02" })).toEqual(["a"]);
    expect(ids({ from: "3025", to: "00:03.025" })).toEqual(["a", "b"]);
    expect(ids({ from: " 00:03.026 ", to: " " })).toEqual(["c"]);
    for (const invalid of [
      { from: "1:60" },
      { to: "-1" },
      { from: "13:00", to: "12:59" },
      { minimum: "75", maximum: "45" },
    ]) {
      expect(filterBounds({ ...emptyFilters, ...invalid }).error).toBeTruthy();
      expect(ids(invalid)).toEqual([]);
    }
  });

  it("区分报告、模式和缺失来源，零分与未知分独立", () => {
    expect(ids({ evidence: "report" })).toEqual(["a"]);
    expect(ids({ evidence: "pattern" })).toEqual(["b"]);
    expect(ids({ evidence: "unknown" })).toEqual(["c"]);
    expect(ids({ maximum: "0" })).toEqual(["c"]);
    expect(ids({ minimum: "45", maximum: "75" })).toEqual(["a", "b"]);
    const missing = { ...match, events: [{ ...point, priority: NaN }] };
    expect(ids({ minimum: "unknown" }, missing)).toEqual(["a"]);
    expect(ids({ maximum: "75" }, missing)).toEqual([]);
  });

  it("按宽高各自二分，下令坐标零值有效，图外和缺坐标分开", () => {
    const orders = {
      ...match,
      events: [
        ...match.events,
        { ...point, id: "d", orderX: 49.999, orderY: 35 },
        { ...point, id: "e", orderX: 99.99, orderY: 34.999 },
        { ...point, id: "f", orderX: 100 },
        { ...point, id: "g", orderY: 70 },
        { ...point, id: "h", orderY: -1 },
        { ...point, id: "i", orderX: Infinity },
      ],
    };
    expect(ids({ region: "low-low" }, orders)).toEqual(["a"]);
    expect(ids({ region: "high-high" }, orders)).toEqual(["b"]);
    expect(ids({ region: "low-high" }, orders)).toEqual(["d"]);
    expect(ids({ region: "high-low" }, orders)).toEqual(["e"]);
    expect(ids({ position: "order", region: "outside" }, orders)).toEqual([
      "f",
      "g",
    ]);
    expect(ids({ position: "missing" }, orders)).toEqual(["c", "h", "i"]);
    expect(ids({ position: "observed" }, orders)).toEqual([]);
  });

  it("离开可靠底图只核对命令目标，不根据已有落点猜测地图边界", () => {
    for (const initialTerrain of [undefined, { ...map, height: 0 }]) {
      const noMap = { ...match, initialTerrain };
      expect(ids({ position: "order" }, noMap)).toEqual(["a", "b"]);
      expect(ids({ region: "low-low" }, noMap)).toEqual([]);
    }
  });

  it("区分已观测坐标和脚本位置，不拿下令坐标填充缺失观测", () => {
    const sage: Match = {
      ...match,
      source: "sage",
      map,
      events: [
        { ...point, x: 0, y: 35 },
        { ...point, id: "b", x: 100, y: 35 },
        { ...point, id: "c", x: 0 },
      ],
    };
    expect(ids({ position: "observed", region: "low-high" }, sage)).toEqual([
      "a",
    ]);
    expect(ids({ position: "missing" }, sage)).toEqual(["b", "c"]);
    expect(ids({ position: "order" }, sage)).toEqual([]);
    const demo: Match = { ...sage, source: "demo" };
    expect(ids({ evidence: "report" }, demo)).toEqual([]);
    expect(ids({ position: "observed" }, demo)).toEqual([]);
    expect(ids({ position: "demo", evidence: "demo" }, demo)).toEqual(["a"]);
  });
});
