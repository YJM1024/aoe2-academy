// Tile centres are (x + .5, y + .5). Positions in the replay are already
// continuous world coordinates. Elevation affects the light, not hit testing.
export type Landscape = {
  width: number;
  height: number;
  terrain: number[];
  elevation: number[];
};
export type Piece = {
  id: number;
  masterId: number;
  refMasterId?: number;
  ownerId: number;
  model: string;
  x: number;
  y: number;
  state: number;
};
export type Camera = { x: number; y: number; zoom: number };
type Point = [number, number];
type Canvas = CanvasRenderingContext2D;

export function project(
  x: number,
  y: number,
  w: number,
  h: number,
  map: Landscape,
  cam: Camera,
): Point {
  const s = (w * cam.zoom) / map.width;
  return [
    w / 2 + (x - cam.x - (y - cam.y)) * s,
    h / 2 + ((x - cam.x + y - cam.y) * s) / 2,
  ];
}

export function unproject(
  x: number,
  y: number,
  w: number,
  h: number,
  map: Landscape,
  cam: Camera,
): Point {
  const s = map.width / (w * cam.zoom);
  return [
    cam.x + ((x - w / 2) / 2 + y - h / 2) * s,
    cam.y + ((w / 2 - x) / 2 + y - h / 2) * s,
  ];
}

function surface(width: number, height: number) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  return canvas.getContext("2d")!;
}

function random(seed: number) {
  let n = seed;
  return () => {
    n = (Math.imul(n, 1664525) + 1013904223) >>> 0;
    return n / 4294967296;
  };
}

function oval(
  c: Canvas,
  color: string,
  x: number,
  y: number,
  rx: number,
  ry: number,
  angle = 0,
) {
  c.beginPath();
  c.ellipse(x, y, rx, ry, angle, 0, Math.PI * 2);
  c.fillStyle = color;
  c.fill();
}

function path(c: Canvas, points: number[]) {
  c.beginPath();
  c.moveTo(points[0], points[1]);
  for (let i = 2; i < points.length; i += 2) c.lineTo(points[i], points[i + 1]);
}

function poly(c: Canvas, color: string, ...points: number[]) {
  path(c, points);
  c.closePath();
  c.fillStyle = color;
  c.fill();
}

function line(c: Canvas, color: string, width: number, ...points: number[]) {
  path(c, points);
  c.strokeStyle = color;
  c.lineWidth = width;
  c.stroke();
}

const noise = Float32Array.from({ length: 65536 }, random(30289));
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const clamp = (v: number, limit = 1) => Math.max(0, Math.min(limit, v));

function cloud(x: number, y: number) {
  const i = Math.floor(x),
    j = Math.floor(y);
  const a = (j & 255) * 256,
    b = ((j + 1) & 255) * 256;
  const p = i & 255,
    q = (i + 1) & 255;
  return (
    mix(
      mix(noise[a + p], noise[a + q], x - i),
      mix(noise[b + p], noise[b + q], x - i),
      y - j,
    ) - 0.5
  );
}

// [red, green, blue, water]. Interpolate colours instead of terrain codes,
// with a little domain distortion so the banks don't follow a square lattice.
const grass = [91, 119, 65, 0];
const land: Record<number, number[]> = {
  1: [33, 104, 117, 1],
  2: [177, 167, 114, 0],
  3: [148, 132, 83, 0],
  12: [58, 92, 57, 0],
  13: [55, 80, 50, 0],
  14: [112, 130, 69, 0],
  15: [23, 81, 105, 1],
  16: [38, 115, 119, 1],
  22: [30, 87, 109, 1],
  23: [24, 70, 91, 1],
  24: [193, 161, 103, 0],
  48: [96, 105, 60, 0],
  110: [69, 97, 56, 0],
};

function paintLand(map: Landscape) {
  const { width, height, terrain, elevation } = map;
  const span = width + height;
  const scale = Math.min(11, 1920 / span);
  // Use neighbouring heights for a continuous approximation of side lighting.
  const colours = terrain.map((code) => land[code] || grass);
  const shade = new Float32Array(width * height);
  for (let i = 0; i < shade.length; i++) {
    const h = elevation[i] || 0;
    const east = i % width === width - 1 ? h : (elevation[i + 1] ?? h);
    const west = i % width === 0 ? h : (elevation[i - 1] ?? h);
    const north = elevation[i - width] ?? h;
    const south = elevation[i + width] ?? h;
    shade[i] =
      Math.min(14, h * 4) +
      Math.max(-40, Math.min(40, 24 * (east - west) - 13 * (south - north)));
  }
  const c = surface(Math.ceil(span * scale), Math.ceil((span * scale) / 2));
  const pixels = c.createImageData(c.canvas.width, c.canvas.height);
  const rng = random(8731);
  for (let v = 0; v < pixels.height; v++) {
    for (let u = 0; u < pixels.width; u++) {
      const x = (v + u * 0.5) / scale - height * 0.5;
      const y = (v - u * 0.5) / scale + height * 0.5;
      const outside = Math.max(-x, -y, x - width, y - height);
      if (outside > 3) continue;
      const broad = cloud(x * 0.16, y * 0.16);
      const tufts = cloud(x * 1.6, y * 1.6);
      const fleck = rng() - 0.5;
      const a = clamp(x - 0.5 + tufts * 0.32 + fleck * 0.08, width - 1);
      const b = clamp(
        y - 0.5 + cloud(x * 2, y * 2) * 0.35 - fleck * 0.08,
        height - 1,
      );
      const i = Math.floor(a),
        j = Math.floor(b);
      const dx = a - i,
        dy = b - j;
      const nw = j * width + i,
        ne = i + 1 < width ? nw + 1 : nw;
      const sw = j + 1 < height ? nw + width : nw,
        se = sw + ne - nw;
      const A = colours[nw] || grass,
        B = colours[ne] || grass,
        C = colours[sw] || grass,
        D = colours[se] || grass;
      const light = mix(
        mix(shade[nw], shade[ne], dx),
        mix(shade[sw], shade[se], dx),
        dy,
      );
      const water = mix(mix(A[3], B[3], dx), mix(C[3], D[3], dx), dy);
      const mottle = broad * 53 + tufts * 24 + cloud(x * 0.54, y * 0.54) * 30;
      let value = mottle + fleck * 26 + light;
      if (water > 0) {
        const glint = cloud(u * 0.08, v * 0.9);
        value =
          mottle * 0.45 + glint * 31 + fleck * 11 + (glint > 0.4 ? 36 : 0);
        if (water > 0.42 && water < 0.59) value += 41;
        if (water < 0.34) value -= 18;
      }
      const dst = 4 * (v * pixels.width + u);
      for (let k = 0; k < 3; k++) {
        const colour = mix(mix(A[k], B[k], dx), mix(C[k], D[k], dx), dy);
        pixels.data[dst + k] =
          colour + value * (k === 0 ? 1.15 : k === 1 ? 1 : 0.55);
      }
      pixels.data[dst + 3] = 255 * clamp(1 - outside / 3);
    }
  }
  c.putImageData(pixels, 0, 0);
  c.scale(scale, scale);
  // Sparse clusters of blades, tiny flowers, stones and wave crests.
  for (let i = 0; i < Math.min(24000, width * height * 3); i++) {
    const x = rng() * width,
      y = rng() * height;
    const code = terrain[Math.floor(y) * width + Math.floor(x)];
    const u = height + x - y,
      v = (x + y) / 2;
    if (land[code]?.[3]) {
      line(c, "#dcffec7a", 0.06, u, v, u + rng() * 0.55, v - 0.02);
    } else if (code === 2 && rng() > 0.75) {
      oval(c, "#394c2580", u + 0.1, v, 0.44, 0.12);
      for (let blade = 0; blade < 12; blade++) {
        const dx = rng() * 0.6 - 0.3;
        line(
          c,
          ["#3f522a", "#839035", "#bcaf58"][blade % 3],
          0.08,
          u + dx,
          v,
          u + dx * 1.65,
          v - rng() * 0.73,
        );
      }
    } else if (code === 24 || code === 2 || code === 3) {
      oval(
        c,
        rng() > 0.4 ? "#65422663" : "#ffedbd8a",
        u,
        v,
        0.07 + rng() * 0.12,
        0.045,
      );
    } else {
      const pale = rng() > 0.89;
      for (let j = 0; j < 4; j++) {
        const px = u + rng() * 0.4,
          py = v + rng() * 0.2;
        line(
          c,
          j % 2 ? "#24371090" : "#edf19165",
          0.058,
          px,
          py,
          px + rng() * 0.18 - 0.09,
          py - rng() * 0.17,
        );
        if (pale) oval(c, "#ffe995c4", px, py - 0.1, 0.055, 0.045);
      }
    }
  }
  return { canvas: c.canvas, scale };
}

// Sprite coordinates use a 40 × 20 diamond for each map tile.
const teams = [
  ["#41493f", "#83897a", "#e9dfc7"],
  ["#122e68", "#2066cb", "#72c6ff"],
  ["#6a2029", "#cf3029", "#ff966e"],
  ["#215136", "#36a458", "#b3f791"],
  ["#815921", "#e5af31", "#fff2a3"],
  ["#185757", "#36bec6", "#afffff"],
  ["#532151", "#b550af", "#ffc5ff"],
  ["#49484a", "#a9aaad", "#fff"],
  ["#8b3613", "#f9781d", "#ffd687"],
];

function shadow(c: Canvas, x: number, y: number, r: number) {
  oval(c, "#1425224d", x + r * 0.43, y + r * 0.08, r * 1.23, r * 0.46, 0.22);
  oval(c, "#11231869", x + r * 0.18, y, r, r * 0.41);
  oval(c, "#10180880", x, y, r * 0.75, r * 0.27);
}

function tree(c: Canvas, variant: number) {
  const rng = random(31 + 8621 * variant);
  shadow(c, 4, 1, 18);
  poly(c, "#322619", -4, 2, -2, -33, 3, -33, 3, -2, 7, 1);
  line(c, "#a18746", 1.8, -2, 0, -1, -19, -8, -26);
  line(c, "#372618", 2.4, 1, -9, 9, -22);
  const palettes = [
    ["#112b23", "#1a4530", "#346132", "#66853a", "#9cae51", "#d2ca65"],
    ["#102c28", "#194130", "#226047", "#388355", "#76a14f", "#b5c964"],
    ["#1e3321", "#334723", "#5e7229", "#869639", "#b7b447", "#e8cf6a"],
    ["#122921", "#1d3e2b", "#315a39", "#517941", "#85a954", "#bbce70"],
  ];
  const palette = palettes[variant % palettes.length];
  const pine = variant % 4 === 1;
  const size = 0.83 + rng() * 0.42;
  c.scale(size, size);
  for (let k = 0; k < 5; k++) {
    const z = -16 - k * (pine ? 9 : 6);
    const radius = pine ? 16 - k * 2.7 : [12, 17, 16, 12, 7][k];
    const offset = (rng() - 0.5) * 5;
    if (pine) poly(c, palette[0], -radius, z, 0, z - 18, radius, z, 0, z + 5);
    else oval(c, palette[0], offset, z, radius, radius * 0.7);
    for (let j = 0; j < 15; j++) {
      const t = rng() * Math.PI * 2,
        d = Math.sqrt(rng());
      const x = offset + Math.cos(t) * d * radius,
        y = z + Math.sin(t) * d * radius * 0.47;
      const light = (x < -2 ? 1 : 0) + (k > 2 || rng() > 0.6 ? 1 : 0);
      const r = 2 + rng() * (pine ? 3 : 5);
      oval(c, palette[light], x, y, r, r * 0.89);
      oval(c, palette[light + 1], x - 1, y - 1, r * 0.9, r * 0.72);
      for (let l = 0; l < 4; l++) {
        const tx = x + (rng() - 0.65) * r * 1.8,
          ty = y - rng() * r * 0.94;
        oval(
          c,
          palette[light + (l === 0 ? 3 : 2)],
          tx,
          ty,
          rng() * 1.75 + 0.45,
          0.95,
          rng() - 0.65,
        );
      }
    }
  }
}

function resource(c: Canvas, id: number, variant: number) {
  const rng = random(variant * 153 + 77);
  const gold = id === 66;
  shadow(c, 0, 0, 18);
  for (let i = 0; i < 12; i++) {
    const x = (rng() - 0.5) * 28,
      y = i - 5 - rng() * 3;
    const r = 4 + rng() * 6;
    if (id === 59 || id === 1059) {
      oval(c, "#283c20", x, y - 6, r, r);
      oval(c, "#4c742a", x - 1, y - 8, r * 0.9, r * 0.82);
      oval(c, "#97ac42", x - 3, y - 10, r * 0.59, r * 0.39);
      for (let j = 0; j < 4; j++) {
        const bx = x + (rng() - 0.5) * 12,
          by = y - rng() * 8 - 3;
        oval(c, "#882732", bx, by, 1.8, 1.9);
        oval(c, "#ff6550", bx - 0.4, by - 0.7, 1.1, 1);
      }
    } else {
      const h = r * (1 + rng());
      poly(
        c,
        "#393a32",
        x - r,
        y,
        x - r * 0.7,
        y - h,
        x + r * 0.4,
        y - h,
        x + r,
        y,
        x,
        y + 3,
      );
      poly(
        c,
        gold ? "#936024" : "#626966",
        x,
        y + 1,
        x - 1,
        y - h * 0.69,
        x + r * 0.3,
        y - h,
        x + r,
        y - 1,
      );
      poly(
        c,
        gold ? "#d59f35" : "#a6a89f",
        x - r,
        y - 1,
        x - r * 0.7,
        y - h,
        x,
        y - h * 0.6,
        x,
        y + 1,
      );
      poly(
        c,
        gold ? "#ffe588" : "#e3dfcc",
        x - r,
        y - h * 0.8,
        x - r * 0.4,
        y - h - 2,
        x + r * 0.4,
        y - h,
        x,
        y - h * 0.57,
      );
    }
  }
}

type Paint = string[];
const timber = "#482e22";
const straw = ["#724627", "#b47a39", "#ffda77"];

function flag(c: Canvas, paint: Paint, x: number, y: number) {
  line(c, timber, 2, x, y, x, y - 27);
  oval(c, "#ffd66e", x, y - 27, 2, 2);
  poly(
    c,
    paint[0],
    x,
    y - 24,
    x + 10,
    y - 25,
    x + 24,
    y - 21,
    x + 16,
    y - 18,
    x + 22,
    y - 12,
    x + 4,
    y - 15,
    x,
    y - 13,
  );
  poly(
    c,
    paint[1],
    x,
    y - 24,
    x + 8,
    y - 26,
    x + 24,
    y - 22,
    x + 16,
    y - 19,
    x + 18,
    y - 16,
    x + 6,
    y - 18,
    x,
    y - 15,
  );
  line(c, paint[2], 2, x, y - 24, x + 8, y - 26, x + 19, y - 23);
  poly(
    c,
    "#ffe6ae",
    x + 7,
    y - 24,
    x + 10,
    y - 22,
    x + 7,
    y - 19,
    x + 4,
    y - 21,
  );
}

// Carved wooden lintels, lime plaster and a pitched roof. The ridge and
// horizontal beams follow the same 2:1 projection as the ground.
function hall(c: Canvas, x: number, y: number, size: number, paint: Paint) {
  c.save();
  c.translate(x, y);
  c.scale(size, size);
  poly(c, timber, -32, -11, -32, -32, 5, -53, 32, -35, 32, -15, -1, 3);
  poly(c, "#e2c68f", -30, -13, -30, -34, -2, -20, -2, 0);
  poly(c, "#9e7c52", 1, 0, 1, -20, 16, -46, 30, -33, 30, -14);
  for (let i = 0; i < 4; i++) {
    const a = i * 8;
    line(c, "#754936", 2, -29 + a, -33 + a / 2, -29 + a, -13 + a / 2);
    line(c, "#503020", 2, 4 + a, -24 - a / 2, 4 + a, -2 - a / 2);
    if (i < 3)
      line(c, "#412d1f", 3, -25 + a, -26 + a / 2, -25 + a, -20 + a / 2);
  }
  line(c, "#ffe5a0", 2, -31, -15, -1, 0);
  line(c, timber, 3, -33, -30, -1, -14, 30, -30);
  poly(c, "#231c18", 10, -4, 10, -20, 15, -26, 23, -26, 23, -11);
  line(c, "#b8884b", 2, 10, -4, 10, -21, 15, -26, 23, -26, 23, -11);
  poly(
    c,
    "#301c16",
    -37,
    -33,
    -21,
    -64,
    16,
    -48,
    36,
    -36,
    36,
    -31,
    16,
    -42,
    -1,
    -15,
  );
  poly(c, paint[0], -37, -36, -19, -66, 17, -48, 36, -36, 16, -43, -1, -18);
  poly(c, paint[1], -37, -36, -20, -66, 16, -48, -1, -18);
  for (let i = 0; i < 6; i++) {
    const a = 2.8 * i,
      b = i * 5;
    line(c, "#371e2259", 1.4, -36 + a, -36 - b, -1 + a, -19 - b);
    line(c, "#ffefc94d", 0.9, -36 + a, -37 - b, -1 + a, -20 - b);
  }
  const rng = random(893);
  for (let i = 0; i < 84; i++) {
    const a = rng() * 30,
      b = rng() * 29;
    const x = -36 + 0.56 * a + b,
      y = -36 - a + 0.5 * b;
    line(c, i % 2 ? "#ffd58255" : "#371d1952", 0.9, x, y, x + 3.2, y + 1.6);
  }
  poly(c, "#331c1455", -31, -31, -1, -16, -1, -9, -31, -24);
  line(c, "#fedc9f", 2.7, -37, -36, -1, -18, 16, -48, 36, -36);
  line(c, paint[2], 3.5, -21, -66, 16, -48);
  line(c, "#fff0b6", 1.3, -21, -68, 17, -49);
  c.restore();
}

function tower(c: Canvas, paint: Paint, x: number, y: number) {
  c.save();
  c.translate(x, y);
  poly(c, "#4a3d35", -20, -8, -17, -57, 17, -57, 20, -8, 0, 3);
  poly(c, "#dcc79e", -18, -9, -15, -57, 0, -50, 0, 0);
  poly(c, "#897358", 0, 0, 0, -50, 15, -57, 18, -9);
  for (let i = 0; i < 7; i++) {
    line(c, "#5b46364d", 1.5, -17, -9 - i * 6, 0, -i * 6, 17, -9 - i * 6);
    const a = i % 2 ? 7 : 12;
    line(c, "#72533e88", 1.2, -a, -a / 2 - i * 6, -a, -a / 2 - i * 6 - 6);
  }
  for (const side of [-1, 1])
    line(c, "#271f1b", 4, side * 9, -37, side * 9, -26);
  poly(c, "#42271e", -21, -52, -21, -70, 20, -70, 21, -52, 0, -42);
  for (let i = -3; i <= 3; i++)
    line(c, "#b29362", 2, i * 6, -70, i * 6, -44 - Math.abs(i * 3));
  line(c, "#d8b879", 4, -23, -56, 0, -45, 23, -56);
  poly(c, paint[0], -25, -69, 0, -100, 25, -69, 0, -56);
  poly(c, paint[1], -25, -69, 0, -100, 0, -56);
  poly(c, paint[2], -25, -69, 0, -100, -14, -64);
  for (let i = 0; i < 4; i++) {
    const a = 24 - i * 5;
    line(c, "#11244188", 2, -a, -69 - i * 6, 0, -57 - i * 9, a, -69 - i * 6);
  }
  line(c, "#fdd593", 2, -25, -69, 0, -56, 25, -69);
  flag(c, paint, 0, -98);
  c.restore();
}

function field(c: Canvas) {
  poly(c, "#603a24", -59, 0, 0, -30, 59, 0, 0, 30);
  for (let i = -6; i <= 6; i++) {
    const a = i * 4.3;
    line(c, "#b98741", 4, -28 + a, -14 - a / 2, 28 + a, 14 - a / 2);
    line(c, "#e4b95f", 2, -28 + a, -15 - a / 2, 28 + a, 13 - a / 2);
    for (let t = -27; t <= 27; t += 4) {
      line(c, "#75812e", 2, t + a, (t - a) / 2, t + a - 1, (t - a) / 2 - 4);
      line(c, "#c6c34a", 1.3, t + a, (t - a) / 2, t + a + 2, (t - a) / 2 - 5);
    }
  }
}

function building(c: Canvas, id: number, paint: Paint, foundation: boolean) {
  if (id === 50 && !foundation) return field(c);
  if (id === 72) {
    shadow(c, 0, 0, 18);
    for (let i = -2; i < 3; i++) {
      const x = i * 6,
        y = 6 - Math.abs(x) / 2;
      line(c, "#543824", 6, x, y, x, y - 31);
      line(c, "#aa7343", 3, x - 1, y, x - 1, y - 31);
      poly(c, "#f3c780", x - 3, y - 31, x, y - 36, x + 3, y - 31);
    }
    return;
  }
  const r = id === 109 ? 78 : [87, 12, 101, 50, 84].includes(id) ? 56 : 36;
  shadow(c, 1, 0, r * 0.87);
  poly(c, "#83613dcc", -r, 0, 0, -r / 2, r, 0, 0, r / 2);
  line(c, "#d6ad6e", 2, -r, 0, 0, r / 2, r, 0);
  if (foundation) {
    for (let i = -3; i <= 3; i++) {
      const a = (i * r) / 6;
      line(
        c,
        "#e0b678",
        3,
        a - r / 2,
        -r / 4 - a / 2,
        a + r / 2,
        r / 4 - a / 2,
      );
    }
    for (const x of [-r, 0, r])
      line(
        c,
        timber,
        4,
        x,
        (r - Math.abs(x)) / 2,
        x,
        (r - Math.abs(x)) / 2 - 32,
      );
    flag(c, paint, 0, r / 2 - 32);
  } else if (id === 109) {
    hall(c, -37, 1, 1.13, paint);
    hall(c, 37, 1, 1.13, paint);
    tower(c, paint, 0, -7);
    hall(c, 0, 32, 1.23, paint);
    for (const x of [-39, 39]) {
      poly(c, paint[0], x - 6, 9, x - 6, -14, x + 7, -14, x + 7, 9, x, 15);
      poly(c, paint[1], x - 5, 7, x - 5, -14, x + 4, -14, x + 4, 7, x, 11);
      line(c, "#ffdfa3", 2, x - 9, -14, x + 9, -14);
      oval(c, "#ffdfa3", x, -3, 3, 4);
    }
  } else if (id === 79) {
    tower(c, paint, 0, 10);
  } else if (id === 68) {
    hall(c, -3, 12, 1.1, straw);
    c.translate(16, -38);
    c.rotate(0.38);
    for (let i = 0; i < 4; i++) {
      c.rotate(Math.PI / 2);
      line(c, timber, 3, 0, 0, 0, -44);
      poly(c, "#fff4d2", 2, -44, 12, -44, 8, -10, 2, -10);
      for (let j = 2; j < 8; j++)
        line(c, "#a57d54", 1.4, 1, -j * 6, 10, -j * 6);
    }
    oval(c, paint[0], 0, 0, 5, 5);
    oval(c, "#ebc989", -1, -1, 3, 3);
  } else if (id === 562 || id === 584) {
    hall(c, 0, 2, 0.86, straw);
    flag(c, paint, 9, -40);
    if (id === 584) resource(c, 102, 1);
    else
      for (let i = 0; i < 6; i++) {
        const x = -21 + (i % 3) * 7,
          y = 8 + (i % 3) * 3 - Math.floor(i / 3) * 7;
        line(c, timber, 8, x, y, x + 24, y - 12);
        oval(c, "#edbf77", x, y, 3.5, 3.5);
      }
  } else if (r === 56) {
    hall(c, -16, -1, 1.02, id === 101 ? straw : paint);
    hall(c, 22, 3, 0.86, paint);
    if (id === 12) {
      c.save();
      c.translate(-21, -4);
      c.scale(0.73, 0.73);
      tower(c, paint, 0, 0);
      c.restore();
    } else {
      flag(c, paint, -21, -59);
    }
    if (id === 87) {
      for (const x of [-15, 12]) {
        line(c, timber, 3, x - 7, 18, x, -1, x + 6, 19);
        for (let i = 0; i < 5; i++)
          oval(
            c,
            [timber, "#f4dea5", "#ac3124", "#fff0b9", "#b22b1f"][i],
            x,
            -2,
            11 - i * 2.2,
            13 - i * 2.5,
          );
      }
    } else {
      if (id === 101) {
        for (const x of [-13, 12]) {
          oval(c, "#cd993d", x, 4, 14, 9);
          oval(c, "#f2ce63", x - 3, 1, 9, 6);
          line(c, "#755536", 2.3, x - 2, -5, x - 6, 0, x - 6, 11);
        }
      }
      for (let i = -3; i <= 3; i++)
        line(
          c,
          timber,
          3,
          i * 11,
          23 - Math.abs(i) * 5,
          i * 11,
          5 - Math.abs(i) * 5,
        );
      line(c, "#e0b779", 3, -34, -5, 0, 12, 34, -5);
    }
  } else {
    hall(c, 0, 11, 0.94, id === 70 ? straw : paint);
    flag(c, paint, 9, -37);
  }
}

function actor(c: Canvas, id: number, team: number, variant: number) {
  const paint = teams[team] || teams[0];
  const animal = team === 0 || id === 1060;
  const mounted = id === 448 || id === 38 || id === 546;
  const villager = id === 83 || id === 293;
  shadow(c, 0, 1, mounted ? 16 : 9);
  if (variant % 2) c.scale(-1, 1);
  if (mounted || animal) {
    if (animal) c.scale(0.74, 0.74);
    const coat = animal ? "#e0d1ad" : "#904828";
    for (const x of [-10, -6, 7, 10]) {
      line(c, "#36251d", 3.5, x, -10, x + (x % 3), -0.5);
    }
    line(c, "#31241b", 4, -10, -13, -17, -9, -17, -4);
    oval(c, "#492719", 0, -10, 14, 7);
    oval(c, coat, -1, -12, 13, 6);
    poly(
      c,
      coat,
      5,
      -11,
      10,
      -24,
      12,
      -27,
      13,
      -23,
      20,
      -18,
      19,
      -14,
      13,
      -15,
      11,
      -6,
    );
    line(c, "#261911", 3, 7, -14, 10, -23, 14, -24);
    oval(c, "#fff7dd", 14, -21, 1, 1);
    if (animal) return;
    line(c, "#eac785", 1.5, 18, -15, 3, -12);
    poly(c, paint[1], -8, -17, 3, -16, 3, -7, -3, -5, -9, -8);
    c.translate(-2, -11);
  }
  const skin = "#f6bd74";
  const foot = variant === 2 ? 5 : 3;
  line(c, "#30251f", 4, -foot, 0, -2, -9, 2, -9, foot, 0);
  const shirt = villager ? "#f5dea0" : paint[2];
  poly(c, "#151f28", -8, -4, -6, -18, 1, -21, 6, -17, 7, -4);
  poly(c, paint[0], -7, -5, -5, -18, 4, -18, 5, -5);
  poly(c, paint[1], -7, -6, -5, -18, 2, -19, 3, -7);
  poly(c, shirt, -6, -14, -3, -18, 3, -17, 4, -10, -4, -10);
  line(c, paint[1], 3, -6, -17, 2, -15);
  line(c, skin, 2.6, -4, -14, 0, -10, 7, -13);
  oval(c, "#4c2b1b", 0, -21, 5, 5.5);
  oval(c, skin, 1, -21, 3.6, 4);
  oval(c, villager ? "#8f5428" : paint[0], 0, -24, 5.2, 3.5);
  line(
    c,
    villager ? "#ffdc89" : "#d0eaff",
    2,
    -4,
    -25,
    -2,
    -27,
    2,
    -27,
    4,
    -24,
  );
  if (id === 4) {
    line(c, "#3c210e", 2.5, 5, -24, 11, -19, 12, -12, 10, -6, 4, -2);
    line(c, "#f9d384", 1, 5, -24, 10, -19, 11, -12, 9, -6, 4, -2);
    line(c, "#f1e8c9", 1, 5, -24, 4, -2);
  } else if (!villager && id !== 0) {
    line(c, "#4b2d17", 2.3, 5, -3, 12, -34);
    poly(c, "#ffefe0", 9, -32, 14, -40, 14, -31);
    poly(c, paint[1], 12, -31, 20, -28, 11, -26);
    if (id === 7) oval(c, paint[2], 4, -10, 5, 7);
  }
}

// The terrain is immutable for the duration of a match. Cache by object,
// not by the current camera, so seeking and panning don't regenerate it.
const backgrounds = new WeakMap<Landscape, ReturnType<typeof paintLand>>();
const sprites = new Map<
  string,
  { canvas: HTMLCanvasElement; x: number; y: number; height: number }
>();
const parts = new Set([618, 619, 620, 1649]);
const trees = new Set([349, 350, 351, 352, 353, 1717]);

function sprite(p: Piece) {
  const buildingModel = p.model === "BuildingEntity";
  const base = p.masterId < 0 ? (p.refMasterId ?? p.masterId) : p.masterId;
  let id = base;
  let variant = 0;
  const foundation = buildingModel && p.state === 0;
  const kind = buildingModel
    ? "building"
    : p.model === "CombatEntity"
      ? "unit"
      : "nature";
  if (buildingModel) {
    if (parts.has(id)) return;
    if (![109, 72, 50, 87, 101, 12, 562, 584, 68, 79, 84].includes(id)) id = 70;
  } else if (kind === "unit") {
    if (p.refMasterId === 83 || p.refMasterId === 293) id = 83;
    if (![83, 293, 4, 448, 38, 546, 7, 93, 1060].includes(id)) id = 0;
    variant = Math.abs(p.id % 4);
  } else {
    if (trees.has(id)) id = 349;
    else if (![66, 102, 59, 1059].includes(id)) return;
    variant = Math.abs(p.id % 12);
  }
  const key = [kind, id, variant, p.ownerId, foundation].join("/");
  const hit = sprites.get(key);
  if (hit) return hit;
  const [x, y, lower] = buildingModel
    ? [124, 150, 54]
    : kind === "unit"
      ? [32, 58, 13]
      : [42, 78, 24];
  const resolution = kind === "unit" ? 2 : 1;
  const c = surface(x * 2 * resolution, (y + lower) * resolution);
  c.scale(resolution, resolution);
  c.translate(x, y);
  c.lineCap = "round";
  c.lineJoin = "round";
  if (buildingModel) building(c, id, teams[p.ownerId] || teams[0], foundation);
  else if (kind === "unit") actor(c, id, p.ownerId, variant);
  else if (id === 349) tree(c, variant);
  else resource(c, id, variant);
  const result = { canvas: c.canvas, x, y, height: y + lower };
  sprites.set(key, result);
  return result;
}

// At overview scale a villager is about one pixel high. Replace the fine
// sprites with team colours and broad land cover so these remain legible.
function overview(c: Canvas, p: Piece) {
  const x = (p.x - p.y) * 20,
    y = (p.x + p.y) * 10;
  const id = p.masterId < 0 ? (p.refMasterId ?? p.masterId) : p.masterId;
  if (p.ownerId === 0) {
    if (trees.has(id)) oval(c, "#163f2bd9", x, y, 27, 15);
    if (id === 66 || id === 102)
      oval(c, id === 66 ? "#ffdf72" : "#d0cdc1", x, y, 23, 14);
  } else if (!parts.has(id)) {
    const team = teams[p.ownerId] || teams[0];
    const r = id === 109 ? 76 : p.model === "BuildingEntity" ? 42 : 16;
    oval(c, team[0], x, y, r + 6, r * 0.66 + 6);
    oval(c, id === 109 ? team[2] : team[1], x, y, r, r * 0.66);
  }
}

export function draw(
  ctx: Canvas,
  w: number,
  h: number,
  map: Landscape,
  entities: Piece[],
  cam: Camera,
): void {
  if (!(w > 0 && h > 0 && cam.zoom > 0 && map.width > 0 && map.height > 0))
    return;
  let ground = backgrounds.get(map);
  if (!ground) {
    ground = paintLand(map);
    backgrounds.set(map, ground);
  }
  ctx.save();
  ctx.imageSmoothingEnabled = true;
  ctx.fillStyle = "#101f20";
  ctx.fillRect(0, 0, w, h);
  const s = (w * cam.zoom) / map.width;
  const [ox, oy] = project(0, 0, w, h, map, cam);
  ctx.translate(ox, oy);
  ctx.scale(s / 20, s / 20);
  ctx.drawImage(
    ground.canvas,
    -20 * map.height,
    0,
    (20 * ground.canvas.width) / ground.scale,
    (20 * ground.canvas.height) / ground.scale,
  );
  const visible = entities.filter((p) => {
    const x = ox + (p.x - p.y) * s,
      y = oy + ((p.x + p.y) * s) / 2;
    return x > -7 * s && x < w + 7 * s && y > -3 * s && y < h + 8 * s;
  });
  // Farms are flat. All other entities occlude each other in depth order.
  visible.sort(
    (a, b) =>
      Number(b.masterId === 50) - Number(a.masterId === 50) ||
      a.x + a.y - (b.x + b.y) ||
      a.id - b.id,
  );
  for (const p of visible) {
    if (s < 2.2) {
      overview(ctx, p);
      continue;
    }
    const art = sprite(p);
    if (art)
      ctx.drawImage(
        art.canvas,
        (p.x - p.y) * 20 - art.x,
        (p.x + p.y) * 10 - art.y,
        art.x * 2,
        art.height,
      );
  }
  ctx.restore();
  ctx.save();
  const light = ctx.createRadialGradient(
    w * 0.43,
    h * 0.4,
    0,
    w * 0.5,
    h * 0.5,
    0.55 * Math.hypot(w, h),
  );
  light.addColorStop(0, "#f9d77908");
  light.addColorStop(0.45, "#14292807");
  light.addColorStop(1, "#071623a0");
  ctx.fillStyle = light;
  ctx.fillRect(0, 0, w, h);
  ctx.restore();
}
