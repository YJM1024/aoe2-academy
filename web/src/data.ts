import type { Landscape, Piece } from "./ui/terrain";
export type EventPoint = {
  report?: boolean;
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
  source: "demo" | "sage" | "commands" | "archive";
  firstMs: number;
  lastMs: number;
  map: Landscape | null;
  initialTerrain?: Landscape;
  players: { id: number; name: string }[];
  events: EventPoint[];
  limits: string[];
  unlinked?: number;
  layers?: Record<string, number>;
  reviews?: {
    ID: string;
    Layer: string;
    Text: string;
    Side: number;
    Start: number;
    End: number;
  }[];
};
export type Reading = {
  maxPopRaw?: number;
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
    PointID: string;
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
export function preciseClock(ms: number) {
  return clock(ms) + "." + String(ms % 1000).padStart(3, "0");
}
export function parseTime(input: string) {
  const value = input.trim();
  if (/^\d+$/.test(value) && Number.isSafeInteger(+value)) return +value;
  const parts = /^(\d+):([0-5]\d)(?:\.(\d{1,3}))?$/.exec(value);
  if (!parts) return;
  const ms =
    +parts[1] * 60000 + +parts[2] * 1000 + +(parts[3] ?? "").padEnd(3, "0");
  if (Number.isSafeInteger(ms)) return ms;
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

// Limit visual collisions without dropping anything from the event index.
export function overviewMarks(
  events: EventPoint[],
  start: number,
  end: number,
) {
  const bins = new Map<number, EventPoint>();
  for (const e of events) {
    if (e.atMs < start || e.atMs > end) continue;
    const index = Math.floor(((e.atMs - start) * 32) / (end - start + 1));
    const old = bins.get(index);
    if (!old || e.priority > old.priority) bins.set(index, e);
  }
  return [...bins.values()];
}
