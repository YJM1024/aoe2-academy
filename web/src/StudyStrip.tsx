import { useEffect, useMemo, useState } from "react";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { preciseClock, read, type Match } from "./data";
import {
  measures,
  atOrBefore,
  validTrends,
  trendRows,
  type Measure,
  type Trends,
  type ClipWindow,
} from "./trends";
import { TimePlot } from "./ui/TimePlot";
import { Button, Chip, Row, Stack, Text, Select, Space, Rule } from "./ui";

const colors = [
  "var(--blue)",
  "var(--red)",
  "var(--gold)",
  "var(--brand)",
  "#db9dff",
  "#fbba8f",
  "#d9ec82",
  "#c0c8df",
];
const fmt = (n?: number) => (n == null ? "—" : String(+n.toFixed(1)));

type Props = {
  match: Match;
  time: number;
  jump: (ms: number) => void;
  clip?: ClipWindow;
  setClip: (range?: ClipWindow) => void;
  loop: boolean;
  repeat: (on: boolean) => void;
};
export function StudyStrip({
  match: m,
  time,
  jump,
  clip,
  setClip,
  loop,
  repeat,
}: Props) {
  const available = m.source === "sage" || m.source === "demo";
  const [page, set] = useState<Trends | null>();
  const [retry, request] = useState(0);
  const [metric, show] = useState<Measure>("pop");
  const [zoom, setZoom] = useState(false);
  const [a, mark] = useState<number>();
  useEffect(() => {
    if (!available) return;
    const ac = new AbortController();
    set(undefined);
    read<Trends>("trends", ac.signal)
      .then((data) => {
        if (!ac.signal.aborted) set(validTrends(data, m) ? data : null);
      })
      .catch(() => {
        if (!ac.signal.aborted) set(null);
      });
    return () => ac.abort();
  }, [available, m, retry]);
  const rows = useMemo(
    () => (page ? trendRows(page, m, metric) : []),
    [page, m, metric],
  );
  const selected = useMemo(() => {
    if (!clip || !zoom) return rows;
    return rows.filter((r) => r.atMs >= clip[0] && r.atMs <= clip[1]);
  }, [clip, rows, zoom]);
  const i = atOrBefore(rows, time);
  const start = clip ? rows[atOrBefore(rows, clip[0])] : undefined;
  const end = clip ? rows[atOrBefore(rows, clip[1])] : undefined;
  const current = rows[i];
  const previous = i < 0 ? undefined : rows[current?.atMs === time ? i - 1 : i];
  const next = rows[i + 1];
  const b = clip?.[1];
  const activeA = a ?? clip?.[0];
  const inScope =
    !!selected.length &&
    time >= selected[0].atMs &&
    time <= selected[selected.length - 1].atMs;
  const choose = (ms: number) => {
    const at = atOrBefore(selected, ms);
    if (at >= 0) jump(selected[at].atMs);
  };
  const reset = () => {
    setClip();
    mark(undefined);
    setZoom(false);
    repeat(false);
  };
  return (
    <>
      <Rule />
      <Stack gap={9} pad={12}>
        {available &&
          (page === null ? (
            <Row>
              <Text tone="red">未取得可核对的曲线。</Text>
              <Button
                label="重新读取曲线"
                onClick={() => request((n) => n + 1)}
              />
            </Row>
          ) : !page ? (
            <Text>正在读取曲线…</Text>
          ) : (
            <>
              <Row gap={8} wrap>
                <Select
                  label="曲线指标"
                  value={metric}
                  items={measures}
                  onChange={(value) => show(value as Measure)}
                />
                {m.players.map((p, j) => {
                  const u = start?.values[j],
                    v = end?.values[j];
                  return (
                    <Row gap={5} key={p.id}>
                      <Chip tone={j === 0 ? "blue" : j === 1 ? "red" : "gold"}>
                        {p.name} · {fmt(current?.values[j])}
                      </Chip>
                      {clip && (
                        <Text mono size="sm">
                          {fmt(u)} → {fmt(v)}
                        </Text>
                      )}
                    </Row>
                  );
                })}
                <Space />
                <Text mono size="sm" tone="quiet">
                  {current ? "观测 " + preciseClock(current.atMs) : "缺失"}
                </Text>
                <Button
                  label="上一观测"
                  variant="frame"
                  size="sm"
                  disabled={!previous}
                  onClick={() => previous && jump(previous.atMs)}
                >
                  <ArrowLeft size={14} />
                </Button>
                <Button
                  label="下一观测"
                  variant="frame"
                  size="sm"
                  disabled={!next}
                  onClick={() => next && jump(next.atMs)}
                >
                  <ArrowRight size={14} />
                </Button>
              </Row>
              {selected.length ? (
                <TimePlot
                  label="按曲线定位"
                  rows={selected}
                  colors={colors}
                  time={time}
                  onSeek={choose}
                  formatTime={preciseClock}
                />
              ) : (
                <Text tone="gold">片段内没有观测。</Text>
              )}
              {metric === "maxPopRaw" && (
                <Text tone="gold" size="sm">
                  maxPop 字段的含义未核实，不能据此判断卡人口。
                </Text>
              )}
              {zoom && !inScope && (
                <Text tone="gold" size="sm">
                  当前时刻超出曲线范围。
                </Text>
              )}
              {clip &&
                start &&
                end &&
                (start.atMs !== clip[0] || end.atMs !== clip[1]) && (
                  <Text tone="quiet" size="sm">
                    端点取最近的先前观测 {preciseClock(start.atMs)} /{" "}
                    {preciseClock(end.atMs)}
                  </Text>
                )}
            </>
          ))}
        <Row gap={6} wrap>
          <Button
            label="设为起点"
            variant="frame"
            size="sm"
            onClick={() => {
              reset();
              mark(time);
              jump(time);
            }}
          >
            设为 A
          </Button>
          <Button
            label="设为终点"
            variant="frame"
            size="sm"
            disabled={activeA == null || time <= activeA}
            onClick={() => {
              if (activeA != null) {
                setClip([activeA, time]);
                mark(undefined);
                repeat(false);
                jump(time);
              }
            }}
          >
            设为 B
          </Button>
          {activeA != null ? (
            <Button
              size="sm"
              label="跳至片段起点"
              onClick={() => jump(activeA)}
            >
              A {preciseClock(activeA)}
            </Button>
          ) : (
            <Text size="sm" tone="quiet">
              选择 A、B 两个时刻对照或循环
            </Text>
          )}
          {b != null && (
            <Button size="sm" label="跳至片段终点" onClick={() => jump(b)}>
              B {preciseClock(b)}
            </Button>
          )}
          {clip && available && (
            <Button
              size="sm"
              label={zoom ? "显示全局" : "放大片段"}
              onClick={() => setZoom(!zoom)}
            />
          )}
          {clip && (
            <Button
              size="sm"
              label="循环片段"
              variant="frame"
              active={loop}
              onClick={() => repeat(!loop)}
            />
          )}
          {activeA != null && (
            <Button label="清除片段" size="sm" onClick={reset} />
          )}
        </Row>
      </Stack>
    </>
  );
}
