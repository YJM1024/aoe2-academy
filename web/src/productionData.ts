import type { Match } from "./data";
import type { ReviewRef } from "./review";

export const productionKinds = {
  all: "全部记录",
  building: "建造",
  queue: "排队指令",
  progress: "生产进度",
  research: "研究",
  cancel: "取消相关",
};

export type ProductionQuery = {
  ms: number;
  offset: number;
  side: string;
  kind: keyof typeof productionKinds;
};

// Each label identifies what the cited track can actually establish.
export const stages = {
  build_order: ["建造指令", "commands", "building"],
  buildwall_order: ["筑墙指令", "commands", "building"],
  cancelbuild_order: ["取消建造指令", "commands", "building"],
  queue_order: ["排队指令", "commands", "queue"],
  multiqueue_order: ["批量排队指令", "commands", "queue"],
  research_order: ["研究指令", "commands", "research"],
  construction_started: ["动工", "events", "building"],
  construction_completed: ["建筑完工", "events", "building"],
  construction_interrupted: ["施工中断", "events", "building"],
  building_removed: ["建筑移除", "entities", "building"],
  cancel_build: ["移除 · 取消候选", "entities", "building"],
  research_started: ["开始研究", "events", "research"],
  research_completed: ["研究完成", "events", "research"],
  research_canceled: ["研究取消", "events", "research"],
  progress: ["生产进度", "entities", "progress"],
} as const;

export type ProductionRecord = ReviewRef & {
  Side: number;
  Kind: keyof typeof stages;
  Entity?: number;
  Building?: number;
  Task?: number;
  Work?: number;
  Prior?: ReviewRef[];
};

export type ProductionPage = ProductionQuery & {
  match: string;
  source: "commands" | "sage";
  view: "spectator";
  queue: "unknown";
  missing: ReviewRef["Source"][];
  total: number;
  limit: number;
  items: ProductionRecord[];
};

export function productionDetail(r: ProductionRecord) {
  const detail: string[] = [];
  if (r.Entity != null) detail.push("对象 " + r.Entity);
  if (r.Building != null) detail.push("建筑类型 " + r.Building);
  if (r.Task != null)
    detail.push((r.Kind === "progress" ? "任务 " : "科技 ") + r.Task);
  if (r.Kind === "progress")
    detail.push(r.Work == null ? "进度未知" : "读数 " + r.Work);
  return detail.join(" · ");
}

function natural(n: number) {
  return Number.isSafeInteger(n) && n >= 0;
}

function validRef(r: ReviewRef, track: string, ms: number) {
  return (
    r.Source === track &&
    natural(r.Row) &&
    r.Row > 0 &&
    natural(r.At) &&
    r.At <= ms
  );
}

function validRecord(r: ProductionRecord, page: ProductionPage) {
  if (!Object.hasOwn(stages, r.Kind)) return false;
  const [, track, category] = stages[r.Kind];
  const prior = r.Prior ?? [];
  if (!Array.isArray(prior) || !validRef(r, track, page.ms)) return false;
  if (page.source === "commands" && track !== "commands") return false;
  if (
    !Number.isInteger(r.Side) ||
    (r.Side !== -1 && (r.Side < 1 || r.Side > 8))
  )
    return false;
  const side = r.Side === -1 ? "unknown" : String(r.Side);
  if (page.side !== "all" && side !== page.side) return false;
  if (page.kind === "cancel") {
    if (
      !["cancelbuild_order", "cancel_build", "research_canceled"].includes(
        r.Kind,
      )
    )
      return false;
  } else if (page.kind !== "all" && page.kind !== category) return false;
  if ([r.Entity, r.Building, r.Task].some((n) => n != null && !natural(n)))
    return false;
  if (r.Task != null && category !== "progress" && category !== "research")
    return false;
  if (r.Kind === "progress") {
    if (
      r.Entity == null ||
      r.Task == null ||
      (r.Work != null && (!Number.isFinite(r.Work) || r.Work < 0))
    )
      return false;
  } else if (r.Work != null) return false;
  if (r.Kind === "cancel_build")
    return (
      r.Side > 0 &&
      r.Entity != null &&
      prior.length === 2 &&
      validRef(prior[1], "commands", r.At - 1) &&
      validRef(prior[0], "events", prior[1].At - 1)
    );
  if (r.Kind === "construction_interrupted")
    return prior.length === 1 && validRef(prior[0], "events", r.At - 1);
  return prior.length === 0;
}

export function productionPageMatches(
  page: ProductionPage,
  match: Pick<Match, "id" | "source">,
  q: ProductionQuery,
) {
  return (
    page.match === match.id &&
    page.source === match.source &&
    page.view === "spectator" &&
    page.queue === "unknown" &&
    page.ms === q.ms &&
    page.side === q.side &&
    page.kind === q.kind &&
    page.offset === q.offset &&
    natural(page.limit) &&
    page.limit > 0 &&
    natural(page.total) &&
    Array.isArray(page.missing) &&
    page.missing.every((track) =>
      ["commands", "events", "entities"].includes(track),
    ) &&
    Array.isArray(page.items) &&
    page.items.length === Math.min(page.limit, page.total - page.offset) &&
    page.items.every(
      (r, i) =>
        validRecord(r, page) && (i === 0 || r.At <= page.items[i - 1].At),
    )
  );
}
