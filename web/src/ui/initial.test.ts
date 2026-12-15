import { expect, it } from "vitest";
import { inspectCell, tilePaths } from "./initial";

const map = {
  width: 3,
  height: 2,
  terrain: [1, 1, 3, 1, 3, 3],
  elevation: [0, 0, 1, 2, 3, 4],
};

it("keeps the opening terrain fixed and looks up order targets by row", () => {
  const original = structuredClone(map);
  expect(inspectCell(map, 2.9, 1.5)).toEqual({
    col: 2,
    row: 1,
    terrain: 3,
    elevation: 4,
  });
  for (const [x, y] of [
    [3, 1],
    [0, 2],
    [0, -0.1],
    [NaN, 1],
  ])
    expect(inspectCell(map, x, y)).toBeUndefined();
  const height = tilePaths(map, true);
  expect(height[0].d).toBe("M0 0h2v1H0Z");
  expect(tilePaths(map, false)).not.toEqual(height);
  expect(map).toEqual(original);
});

it("omits unverifiable or over-limit opening grids", () => {
  expect(tilePaths({ ...map, elevation: [] }, false)).toEqual([]);
  expect(tilePaths({ ...map, terrain: [] }, true)).toEqual([]);
  expect(tilePaths({ ...map, width: 1025 }, false)).toEqual([]);
});
