import type { Match } from "./data";

export const reasons = {
  all: "全部原因",
  unknown_command: "待分类指令",
  unlinked_action: "其他未关联行为",
  unresolved_pattern: "未决模式",
};
export type ReviewQuery = { reason: keyof typeof reasons; offset: number };
export type ReviewRef = {
  Source: "commands" | "events" | "entities";
  Row: number;
  At: number;
};
export type ReviewItem = {
  ID: string;
  Reason: Exclude<ReviewQuery["reason"], "all">;
  Kind: string;
  Status: string;
  Side: number;
  Start: number;
  End: number;
  CommandKind?: string;
  Evidence: ReviewRef[];
};
export type ReviewPage = {
  match: string;
  offset: number;
  limit: number;
  total: number;
  counts: {
    Items: number;
    UnlinkedActions: number;
    UnknownCommands: number;
    UnresolvedPatterns: number;
  };
  items: ReviewItem[];
};
export type ReviewTarget = { item: ReviewItem; ref: ReviewRef };

export function reviewPageMatches(
  page: ReviewPage,
  id: string,
  query: ReviewQuery,
) {
  const c = page.counts;
  const totals = {
    all: c.Items,
    unknown_command: c.UnknownCommands,
    unlinked_action: c.UnlinkedActions - c.UnknownCommands,
    unresolved_pattern: c.UnresolvedPatterns,
  };
  return (
    page.match === id &&
    page.offset === query.offset &&
    page.limit > 0 &&
    page.total === totals[query.reason] &&
    page.items.length === Math.min(page.limit, page.total - page.offset) &&
    page.items.every(
      (item) =>
        (query.reason === "all" || item.Reason === query.reason) &&
        item.Evidence.length > 0 &&
        item.Evidence.every(
          (r) => r.Row > 0 && r.At >= item.Start && r.At <= item.End,
        ),
    )
  );
}

export function inReplay(match: Match, ref: ReviewRef) {
  return ref.At >= match.firstMs && ref.At <= match.lastMs;
}

export function reviewSide(side: number) {
  return side >= 1 && side <= 8 ? "玩家 " + side : "未归属";
}

export function sourceRow(ref: ReviewRef) {
  return ref.Source + " 第 " + ref.Row + " 行";
}
