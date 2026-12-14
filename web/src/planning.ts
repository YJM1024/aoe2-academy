export type Seat = {
  name: string;
  civ: string;
  role: string;
  budget: number;
  spend: number;
};
export type Game = {
  map: string;
  us: Seat[];
  them: Seat[];
  strategy: string;
  observation: string;
  winner: string;
};
export type Plan = {
  size: number;
  bestOf: number;
  maps: string[];
  civs: string[];
  bannedMaps: string[];
  bannedCivs: string[];
  noRepeatMaps: boolean;
  noRepeatCivs: boolean;
  allowMirror: boolean;
  games: Game[];
};
export type Result = {
  usWins: number;
  themWins: number;
  finished: boolean;
  winner: string;
  next: Game | null;
  availableMaps: string[];
  availableUs: string[];
  availableThem: string[];
  goal: string;
  branch: string;
  stop: string;
  cards: { name: string; role: string; action: string; remaining: number }[];
  changes: string[];
  warnings: string[];
};
export type Scenario = {
  plan: Plan;
  result: Result;
  branches: Record<string, Result>;
};
export type Position = { x: number; y: number };
export const roles = [
  ["lead", "指挥"],
  ["support", "接应"],
  ["eco", "运营"],
  ["scout", "侦察"],
] as const;
export const signals = [
  ["unknown", "尚未确认"],
  ["pressure", "对方前压"],
  ["expansion", "对方外扩"],
  ["closed", "通路封闭"],
] as const;
export const strategies = [
  ["control", "控制通路"],
  ["economy", "经济发展"],
  ["pressure", "前线施压"],
] as const;
export async function evaluate(
  op: string,
  input: Plan | number,
  signal?: AbortSignal,
): Promise<Scenario> {
  const body =
    typeof input === "number" ? { op, size: input } : { op, plan: input };
  const res = await fetch("/api/plan", {
    method: "POST",
    signal,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok)
    throw Error(
      res.status === 422
        ? (await res.text()).trim()
        : "预案校验失败，请检查输入。",
    );
  return res.json();
}
export function revise(p: Plan, edit: (p: Plan, g: Game) => void) {
  const copy = structuredClone(p);
  const g = copy.games.at(-1)!;
  if (g.winner) throw Error("已结算");
  edit(copy, g);
  return copy;
}
export function toggle(values: string[], key: string) {
  return values.includes(key)
    ? values.filter((x) => x !== key)
    : [...values, key];
}
export function moves(g: Game, positions: Record<string, Position>) {
  const x =
    g.observation === "pressure"
      ? 30
      : g.strategy === "economy"
        ? 37
        : g.strategy === "pressure"
          ? 66
          : 50;
  const y = g.observation === "closed" ? 19 : 34;
  return g.us.map((s, i) => {
    const start = { x: 14, y: 12 + ((i + 0.5) * 46) / g.us.length };
    const target = positions[String(i)] ?? {
      x:
        s.role === "eco"
          ? 24
          : s.role === "scout"
            ? x + 10
            : s.role === "support"
              ? x - 10
              : x,
      y: Math.min(58, Math.max(10, y + (i - (g.us.length - 1) / 2) * 11)),
    };
    return { label: s.name, start, target };
  });
}
