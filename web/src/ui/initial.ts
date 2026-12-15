import type { Landscape } from "./terrain";

// Analytical colours, not sprites or a build-specific terrain name dictionary.
// Each SVG path combines the horizontal spans of one colour.
export function tilePaths(map: Landscape, heightOnly: boolean) {
  const { width: w, height: h, terrain, elevation } = map;
  if (
    !Number.isInteger(w) ||
    !Number.isInteger(h) ||
    w <= 0 ||
    h <= 0 ||
    w > 1024 ||
    h > 1024 ||
    terrain.length !== w * h ||
    elevation.length !== w * h
  )
    return [];
  const fills = new Map<string, string[]>();
  const levels = elevation.reduce((max, v) => Math.max(max, v), 1);
  const palette: Record<number, [number, number, number]> = {
    1: [196, 55, 31],
    2: [42, 33, 55],
    6: [93, 21, 33],
    13: [133, 32, 21],
    48: [144, 29, 23],
    89: [49, 30, 42],
    110: [78, 31, 28],
  };
  const color = (i: number) => {
    const value = elevation[i];
    if (heightOnly)
      return (
        "hsl(" +
        (183 - Math.round((137 * value) / levels)) +
        " 36% " +
        (23 + Math.round((54 * value) / levels)) +
        "%)"
      );
    const [hue, sat, base] = palette[terrain[i]] ?? [
      (terrain[i] * 137) % 360,
      21,
      32,
    ];
    const x = i % w;
    const slope =
      (x ? elevation[i - 1] : value) -
      (x < w - 1 ? elevation[i + 1] : value) +
      (i >= w ? elevation[i - w] : value) -
      (i + w < w * h ? elevation[i + w] : value);
    const light = Math.max(
      13,
      Math.min(
        75,
        base + Math.min(19, value * 3) + Math.max(-12, Math.min(12, slope * 5)),
      ),
    );
    return "hsl(" + hue + " " + sat + "% " + light + "%)";
  };
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w;) {
      const c = color(y * w + x);
      let end = x + 1;
      while (end < w && color(y * w + end) === c) end++;
      const path = fills.get(c) ?? [];
      path.push("M" + x + " " + y + "h" + (end - x) + "v1H" + x + "Z");
      fills.set(c, path);
      x = end;
    }
  }
  return [...fills].map(([color, parts]) => ({ color, d: parts.join("") }));
}

export function inspectCell(m: Landscape, x: number, y: number) {
  const col = Math.floor(x),
    row = Math.floor(y);
  if (
    !Number.isFinite(col) ||
    !Number.isFinite(row) ||
    col < 0 ||
    row < 0 ||
    col >= m.width ||
    row >= m.height
  )
    return;
  const i = row * m.width + col;
  if (m.terrain[i] == null || m.elevation[i] == null) return;
  return { col, row, terrain: m.terrain[i], elevation: m.elevation[i] };
}
