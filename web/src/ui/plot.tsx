import { useMemo, useState } from "react";
import { tilePaths, inspectCell } from "./initial";
import type { Landscape } from "./terrain";
import type { EventPoint } from "../data";
import { clock } from "../data";
import { Row, Stack, Chip, Text, Space, Select } from "./index";
export function Plot({
  initial,
  points,
  time,
  selected,
  pick,
}: {
  initial?: Landscape;
  points: EventPoint[];
  time: number;
  selected?: EventPoint;
  pick: (p: EventPoint) => void;
}) {
  const [layer, setLayer] = useState("base");
  const [cursor, inspect] = useState<ReturnType<typeof inspectCell>>();
  const paths = useMemo(
    () =>
      initial && layer !== "plain"
        ? tilePaths(initial, layer === "height")
        : [],
    [initial, layer],
  );
  const coords = useMemo(
    () => points.filter((e) => e.orderX != null && e.orderY != null),
    [points],
  );
  const measured = useMemo(
    () => coords.reduce((v, p) => Math.max(v, p.orderX!, p.orderY!), 1),
    [coords],
  );
  const extent = initial
    ? Math.max(initial.width, initial.height)
    : Math.ceil(measured / 10) * 10;
  const scale = 360 / extent;
  const maxX = (initial?.width ?? extent) * scale,
    maxY = (initial?.height ?? extent) * scale;
  const known = coords.filter((p) => p.atMs <= time);
  const shown = initial
    ? known.filter((p) => inspectCell(initial, p.orderX!, p.orderY!))
    : known;
  const cell =
    cursor ??
    (initial && selected?.orderX != null && selected.orderY != null
      ? inspectCell(initial, selected.orderX, selected.orderY)
      : undefined);
  return (
    <Stack grow pad={15}>
      <Row wrap>
        <Chip tone="brand">指令坐标图</Chip>
        <Text tone="quiet" size="sm">
          {initial
            ? "开局 " +
              initial.width +
              " × " +
              initial.height +
              " · 仅下令，未确认执行"
            : "仅下令位置 · 无地形与执行状态"}
        </Text>
        <Space />
        {initial && (
          <Select
            label="开局底图"
            items={[
              ["base", "开局地形"],
              ["height", "高度分层"],
              ["plain", "只看网格"],
            ]}
            value={layer}
            onChange={setLayer}
          />
        )}
        <Text mono>
          {shown.length} / {coords.length}
        </Text>
      </Row>
      <div style={{ flex: 1, minHeight: 245, position: "relative" }}>
        <svg
          viewBox="0 0 620 422"
          aria-label="建造指令落点"
          style={{ position: "absolute", width: "100%", height: "100%" }}
        >
          <defs>
            <pattern
              id="grid"
              width="36"
              height="36"
              patternUnits="userSpaceOnUse"
            >
              <path
                d="M 36 0 H 0 V 36"
                fill="none"
                stroke="#43516a"
                strokeWidth="1"
              />
            </pattern>
          </defs>
          <g
            transform="translate(130 30)"
            onPointerLeave={() => inspect(undefined)}
            onPointerMove={(e) => {
              if (!initial) return;
              const t = e.currentTarget.getScreenCTM();
              if (!t) return;
              const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(
                t.inverse(),
              );
              inspect(inspectCell(initial, p.x / scale, p.y / scale));
            }}
          >
            <g
              transform={"scale(" + scale + ")"}
              aria-label="开局静态地形"
              shapeRendering="crispEdges"
            >
              {paths.map(({ color, d }) => (
                <path key={color} fill={color} d={d} />
              ))}
            </g>
            <rect
              width={maxX}
              height={maxY}
              opacity={paths.length ? 0.4 : 1}
              fill="url(#grid)"
              stroke="#50617c"
            />
            {[0, 1, 2, 3, 4, 5].map((k) => (
              <g key={k} fontSize={11} fill="#9ba9bd">
                <text x={k * 72} y={-10} textAnchor="middle">
                  {+((k * 72) / scale).toFixed(1)}
                </text>
                <text x={-12} y={k * 72 + 4} textAnchor="end">
                  {+((k * 72) / scale).toFixed(1)}
                </text>
              </g>
            ))}
            {shown.map((p) => (
              <g
                key={p.id}
                transform={`translate(${p.orderX! * scale} ${p.orderY! * scale})`}
                style={{ cursor: "pointer" }}
                onClick={() => pick(p)}
              >
                <title>{clock(p.atMs) + " " + p.title}</title>
                <circle
                  stroke={paths.length ? "#0b1726" : "none"}
                  strokeWidth={0.8}
                  r={p === selected ? 6 : 4}
                  fill={
                    p.side === 1
                      ? "var(--blue)"
                      : p.side === 2
                        ? "var(--red)"
                        : "var(--gold)"
                  }
                  opacity={time - p.atMs > 120000 ? 0.65 : 1}
                />
                {p === selected && <circle r={11} fill="none" stroke="white" />}
              </g>
            ))}
          </g>
        </svg>
      </div>
      <Row wrap>
        {initial && (
          <Text tone="quiet" size="sm">
            {cell
              ? "格 (" +
                cell.col +
                ", " +
                cell.row +
                ") · 地形 ID " +
                cell.terrain +
                " · 高度 " +
                cell.elevation
              : "指向地图查看地形编号和高度"}
          </Text>
        )}
        {known.length > shown.length && (
          <Text tone="gold" size="sm">
            图外指令 {known.length - shown.length} 条
          </Text>
        )}
        <Text tone="blue">● 玩家 1</Text>
        <Text tone="red">● 玩家 2</Text>
        <Space />
        <Text size="sm" tone="quiet">
          {selected?.orderX != null
            ? "X " + selected.orderX + " · Y " + selected.orderY
            : "所选指令无坐标"}
        </Text>
      </Row>
    </Stack>
  );
}
