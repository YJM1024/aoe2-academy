import { describe, expect, it, vi } from "vitest";
import {
  draw,
  project,
  unproject,
  type Landscape,
  type Piece,
} from "./terrain";

const map: Landscape = { width: 80, height: 80, terrain: [], elevation: [] };
const cam = { x: 34, y: 32, zoom: 1 };

describe("isometric coordinates", () => {
  it("places the focus at the CSS-pixel centre with a 2:1 diamond", () => {
    expect(project(34, 32, 800, 500, map, cam)).toEqual([400, 250]);
    expect(project(35, 32, 800, 500, map, cam)).toEqual([410, 255]);
    expect(project(34, 33, 800, 500, map, cam)).toEqual([390, 255]);
    expect(project(35, 33, 800, 500, map, cam)).toEqual([400, 260]);
  });

  it("inverts fractional camera positions and zoom on rectangular maps, even offscreen", () => {
    const landscape = { ...map, width: 120, height: 100 };
    for (const zoom of [0.6, 1, 1.28, 3.75]) {
      const camera = { x: 74.15, y: 17.9, zoom };
      for (const [x, y] of [
        [0, 0],
        [34.125, 32.67],
        [119, 99],
      ]) {
        const point = project(x, y, 822, 383, landscape, camera);
        const world = unproject(...point, 822, 383, landscape, camera);
        expect(world[0]).toBeCloseTo(x, 9);
        expect(world[1]).toBeCloseTo(y, 9);
      }
    }
  });
});

// A recording canvas exercises the same painter order and caches as a DOM
// canvas, without depending on a browser or native rendering in unit tests.
function recorder() {
  const canvas = { width: 0, height: 0, getContext: () => ctx };
  const methods = {
    canvas,
    createImageData: (width: number, height: number) => ({
      width,
      height,
      data: new Uint8ClampedArray(width * height * 4),
    }),
    createRadialGradient: () => ({ addColorStop: vi.fn() }),
    drawImage: vi.fn(),
    save: vi.fn(),
    restore: vi.fn(),
  };
  const ctx: CanvasRenderingContext2D = new Proxy(methods, {
    get: (target, prop) => Reflect.get(target, prop) ?? (() => undefined),
  }) as unknown as CanvasRenderingContext2D;
  return methods;
}

it("reuses art across frames, draws farms below actors, and leaves replay data untouched", () => {
  const target = recorder();
  const surfaces: ReturnType<typeof recorder>[] = [];
  vi.stubGlobal("document", {
    createElement: () => {
      const data = recorder();
      surfaces.push(data);
      return data.canvas;
    },
  });
  try {
    const ground = {
      width: 4,
      height: 2,
      terrain: [0, 1, 2, 3, 12, 14, 24, 255],
      elevation: [0, 1, 1, 2, 3, 1, 1, 0],
    };
    const person: Piece = {
      id: 1,
      masterId: 118,
      refMasterId: 83,
      ownerId: 1,
      model: "CombatEntity",
      x: 1,
      y: 0.5,
      state: 2,
    };
    const field = {
      ...person,
      id: 2,
      masterId: 50,
      x: 3,
      y: 1,
      model: "BuildingEntity",
    };
    const part = { ...field, id: 3, masterId: 618 };
    const entities = [person, field, part];
    const before = structuredClone(entities);
    for (const x of [1, 2]) {
      draw(target.canvas.getContext(), 400, 200, ground, entities, {
        x,
        y: 1,
        zoom: 1,
      });
    }
    expect(surfaces).toHaveLength(3);
    expect(target.drawImage.mock.calls.map((args) => args[0])).toEqual(
      [...surfaces, ...surfaces].map((s) => s.canvas),
    );
    expect(surfaces[1].canvas.width).toBeGreaterThan(surfaces[2].canvas.width);
    // An overview should only blit the background. The reduced-scale actors
    // are solid team shapes and do not allocate additional full sprites.
    draw(target.canvas.getContext(), 8, 4, ground, entities, {
      x: 2,
      y: 1,
      zoom: 0.49,
    });
    expect(target.drawImage).toHaveBeenCalledTimes(7);
    expect(surfaces).toHaveLength(3);
    expect(target.save.mock.calls.length).toEqual(
      target.restore.mock.calls.length,
    );
    expect(entities).toEqual(before);
  } finally {
    vi.unstubAllGlobals();
  }
});
