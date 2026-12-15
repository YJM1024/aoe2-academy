import { useMemo } from "react";
import { plotSeries, type SeriesRow } from "./series";
import { Row, Space, Stack, Text } from "./index";
import "./timeplot.css";
type PlotProps = {
  label: string;
  rows: SeriesRow[];
  colors: readonly string[];
  time: number;
  onSeek: (ms: number) => void;
  formatTime: (ms: number) => string;
  height?: number;
};
export function TimePlot({
  label,
  rows,
  colors,
  time,
  onSeek,
  formatTime,
  height = 94,
}: PlotProps) {
  const chart = useMemo(
    () => plotSeries(rows, colors.length),
    [rows, colors.length],
  );
  if (!rows.length) return null;
  const first = rows[0].atMs,
    last = rows[rows.length - 1].atMs;
  const cursor = Math.min(last, Math.max(first, time));
  return (
    <Stack gap={3}>
      <div className="timeline-chart" style={{ height }}>
        <svg
          viewBox="0 0 1000 100"
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          {[2, 50, 98].map((y) => (
            <line
              key={y}
              x1={0}
              x2={1000}
              y1={y}
              y2={y}
              vectorEffect="non-scaling-stroke"
              stroke="var(--edge)"
              strokeDasharray={y === 50 ? "4 5" : ""}
            />
          ))}
          {chart.lines.map((path, i) => (
            <path
              key={i}
              d={path}
              stroke={colors[i]}
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.7}
              vectorEffect="non-scaling-stroke"
              fill="none"
            />
          ))}
          {time >= first && time <= last && (
            <line
              x1={chart.x(cursor)}
              x2={chart.x(cursor)}
              y1={0}
              y2={100}
              stroke="var(--brand)"
              strokeWidth={1.5}
              vectorEffect="non-scaling-stroke"
            />
          )}
        </svg>
        <span className="timeline-high">{+chart.high.toFixed(2)}</span>
        <span className="timeline-low">{+chart.low.toFixed(2)}</span>
        <input
          type="range"
          aria-label={label}
          aria-valuetext={formatTime(cursor)}
          disabled={first === last}
          min={first}
          max={last}
          value={cursor}
          onChange={(e) => onSeek(+e.target.value)}
        />
      </div>
      <Row>
        <Text tone="quiet" mono>
          {formatTime(first)}
        </Text>
        <Space />
        <Text tone="brand" mono>
          {time >= first && time <= last ? formatTime(cursor) : "—"}
        </Text>
        <Space />
        <Text tone="quiet" mono>
          {formatTime(last)}
        </Text>
      </Row>
    </Stack>
  );
}
