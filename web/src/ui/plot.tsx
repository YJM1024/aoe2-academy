import type { EventPoint } from "../data";
import { clock } from "../data";
import { Row, Stack, Chip, Text, Space } from "./index";
export function Plot({
  points,
  time,
  selected,
  pick,
}: {
  points: EventPoint[];
  time: number;
  selected?: EventPoint;
  pick: (p: EventPoint) => void;
}) {
  const coords = points.filter((p) => p.orderX != null && p.orderY != null);
  const max = Math.max(1, ...coords.map((p) => Math.max(p.orderX!, p.orderY!)));
  const scale = 360 / (Math.ceil(max / 10) * 10);
  const shown = coords.filter((p) => p.atMs <= time);
  return (
    <Stack grow pad={15}>
      <Row wrap>
        <Chip tone="brand">指令坐标图</Chip>
        <Text tone="quiet" size="sm">
          仅下令位置 · 无地形与执行状态
        </Text>
        <Space />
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
          <g transform="translate(130 30)">
            <rect width={360} height={360} fill="url(#grid)" stroke="#50617c" />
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
