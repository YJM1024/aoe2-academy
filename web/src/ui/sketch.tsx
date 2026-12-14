import { useId } from "react";
type Point = { x: number; y: number };
type Route = { label: string; start: Point; target: Point };
type Props = {
  routes: Route[];
  other: string[];
  active: number;
  choose: (i: number) => void;
  place: (p: Point) => void;
  accent?: string;
};
export function Sketch({
  routes,
  other,
  active,
  choose,
  place,
  accent = "var(--brand)",
}: Props) {
  const id = useId();
  return (
    <svg
      viewBox="0 0 600 408"
      role="img"
      aria-label="分工路线示意图"
      style={{
        display: "block",
        width: "100%",
        borderRadius: 12,
        background: "#152932",
        cursor: "crosshair",
      }}
      onClick={(e) => {
        const m = e.currentTarget.getScreenCTM();
        if (!m) return;
        const pt = new DOMPoint(e.clientX, e.clientY).matrixTransform(
          m.inverse(),
        );
        place({
          x: Math.max(4, Math.min(96, Math.round(pt.x / 6))),
          y: Math.max(4, Math.min(64, Math.round(pt.y / 6))),
        });
      }}
    >
      <defs>
        <pattern
          id={id + "grid"}
          patternUnits="userSpaceOnUse"
          width="30"
          height="30"
        >
          <path d="M30 0H0V30" fill="none" stroke="#ffffff18" />
        </pattern>
        <marker
          id={id + "end"}
          viewBox="0 0 8 8"
          refX={7}
          refY={4}
          markerWidth={5}
          markerHeight={5}
          orient="auto"
        >
          <path d="M0 0 8 4 0 8Z" fill={accent} />
        </marker>
      </defs>
      {[0, 12, 24, 36, 48, 60, 72, 84, 96].map((k) => (
        <g key={k} fill="none" stroke="#45787160">
          <ellipse
            cx={125}
            cy={177}
            rx={66 + k}
            ry={41 + k}
            transform="rotate(-30 125 177)"
          />
          <ellipse
            cx={486}
            cy={220}
            rx={67 + k}
            ry={42 + k}
            transform="rotate(-20 486 220)"
          />
        </g>
      ))}
      <rect width="600" height="408" fill={"url(#" + id + "grid)"} />
      <path d="M301 0V408" stroke="#839f9d80" strokeDasharray="6 9" />
      {["我方", "争夺区", "对方"].map((label, i) => (
        <text
          key={label}
          x={84 + i * 216}
          y={32}
          fill="#bbd2da"
          fontSize={14}
          textAnchor="middle"
        >
          {label}
        </text>
      ))}
      {routes.map(({ label, start, target }, i) => {
        const color = i === active ? accent : "#7cb1ff";
        return (
          <g
            key={i}
            onClick={(e) => {
              e.stopPropagation();
              choose(i);
            }}
            style={{ cursor: "pointer" }}
          >
            <path
              d={`M${start.x * 6} ${start.y * 6} Q${(start.x + target.x) * 3} ${start.y * 6 - 23} ${target.x * 6} ${target.y * 6}`}
              stroke={color}
              strokeWidth={i === active ? 3 : 2}
              fill="none"
              strokeDasharray={i === active ? "" : "7 5"}
              markerEnd={"url(#" + id + "end)"}
            />
            <circle
              cx={target.x * 6}
              cy={target.y * 6}
              r={17}
              fill="#74ffc718"
              stroke={color}
              strokeDasharray="3 3"
            />
            <circle
              cx={start.x * 6}
              cy={start.y * 6}
              r={11}
              fill="#477eda"
              stroke={color}
              strokeWidth={2}
            />
            <text
              x={start.x * 6}
              y={start.y * 6 + 30}
              fill="white"
              fontSize={15}
              textAnchor="middle"
            >
              {label.slice(0, 9)}
            </text>
          </g>
        );
      })}
      {other.map((name, i) => (
        <g
          transform={
            "translate(516 " + (72 + ((i + 0.5) * 276) / other.length) + ")"
          }
          key={i}
        >
          <rect
            x={-9}
            y={-9}
            width={18}
            height={18}
            fill="#c04e59"
            stroke="#ff999d"
            strokeWidth={2}
            transform="rotate(45)"
          />
          <text y={30} fontSize={15} fill="#ffd6cf" textAnchor="middle">
            {name.slice(0, 9)}
          </text>
        </g>
      ))}
    </svg>
  );
}
