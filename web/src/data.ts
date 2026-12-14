import type { Landscape, Piece } from "./ui/terrain";
export type EventPoint = {
  id: string;
  atMs: number;
  endMs: number;
  side: number;
  kind: string;
  title: string;
  note: string;
  priority: number;
  x?: number;
  y?: number;
  orderX?: number;
  orderY?: number;
};
export type Match = {
  id: string;
  title: string;
  subtitle: string;
  source: "demo" | "sage" | "commands";
  firstMs: number;
  lastMs: number;
  map: Landscape | null;
  players: { id: number; name: string }[];
  events: EventPoint[];
  limits: string[];
};
export type Reading = {
  id: number;
  age?: number;
  pop?: number;
  eco?: number;
  army?: number;
  food?: number;
  wood?: number;
  stone?: number;
  gold?: number;
};
export type Frame = { atMs: number; entities: Piece[]; players: Reading[] };
export type Features = {
  Definitions: {
    Key: string;
    Label: string;
    Unit: string;
    Method: string;
    Precision: number;
    Priority: string;
  }[];
  Points: {
    Cutoff: number;
    Values: {
      Key: string;
      Value?: number;
      Reason?: string;
      Anchors?: { X: number; Y: number; Ref: { At: number } }[];
    }[];
  }[];
};
export type Domain = {
  Name: string;
  Gap: string;
  Status: string;
  Values:
    { Key: string; Side: number; Unit: string; Value: number | null }[] | null;
};
export function clock(t: number) {
  return [Math.floor(t / 60000), Math.floor(t / 1000) % 60]
    .map((x) => String(x).padStart(2, "0"))
    .join(":");
}
export function bound(m: Match, t: number) {
  return Math.round(Math.max(m.firstMs, Math.min(m.lastMs, t)));
}
export function preferred(events: EventPoint[]) {
  const anchored = events.filter((e) => e.x != null && e.y != null);
  return (anchored.length ? anchored : events)
    .slice()
    .sort((a, b) => b.priority - a.priority || a.atMs - b.atMs)[0];
}
export function visible(events: EventPoint[], side: string, query: string) {
  return events.filter(
    (e) =>
      (!side || String(e.side) === side) &&
      [e.title, e.kind, e.note, clock(e.atMs)]
        .join(" ")
        .toLowerCase()
        .includes(query.trim().toLowerCase()),
  );
}
export async function read<T>(path: string, signal?: AbortSignal): Promise<T> {
  const r = await fetch("/api/" + path, { signal });
  if (!r.ok) throw Error("读取失败 · " + r.status);
  return r.json();
}
