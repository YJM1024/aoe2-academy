import { test, expect } from "vitest";
import { moves, revise, toggle, type Plan, type Game } from "./planning";
test("分支坐标调整保持输入独立", () => {
  const g = {
    winner: "",
    us: [{ name: "A", role: "lead" }],
    observation: "unknown",
    strategy: "control",
  } as Game;
  const plan = { games: [g] } as Plan;
  const next = revise(plan, (_, game) => {
    game.observation = "pressure";
  });
  expect(moves(g, {})[0].target.x).toBeGreaterThan(
    moves(next.games[0], {})[0].target.x,
  );
  expect(moves(g, { "0": { x: 5, y: 6 } })[0].target).toEqual({ x: 5, y: 6 });
  expect(toggle(toggle(["b"], "a"), "a")).toEqual(["b"]);
  g.winner = "us";
  expect(() => revise(plan, () => {})).toThrow();
});
