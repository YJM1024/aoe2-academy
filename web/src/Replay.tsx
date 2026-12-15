import { useEffect, useState, useMemo, useRef } from "react";
import {
  Crosshair,
  Map,
  Rows3,
  Clock3,
  ChevronRight,
  Layers3,
} from "lucide-react";
import {
  Row,
  Stack,
  Button,
  Select,
  Text,
  Chip,
  Space,
  Field,
  Panel,
  Split,
  Scroll,
  Rule,
  Grid,
  Empty,
  Disclosure,
} from "./ui";
import { Board, Ledger, Transport } from "./ui/view";
import { Scores } from "./ui/stats";
import { Plot } from "./ui/plot";
import { Production } from "./Production";
import { Proof } from "./Proof";
import { StudyStrip } from "./StudyStrip";
import { advance, type ClipWindow } from "./trends";
import { emptyFilters, filterEvents } from "./eventFilters";
import { EventFilters } from "./EventFilterDialog";
import { ArchivePanel } from "./ArchivePanel";
import { ReviewQueue, ReviewEntry } from "./ReviewQueue";
import {
  inReplay,
  reviewSide,
  sourceRow,
  type ReviewTarget,
  type ReviewQuery,
} from "./review";
import {
  clock,
  preciseClock,
  read,
  bound,
  preferred,
  overviewMarks,
  visible,
  type Match,
  type EventPoint,
  type Frame,
  type Domain,
  type Features,
} from "./data";
export function Replay({
  match: m,
  origin,
  statistics: showStatistics,
  onView,
}: {
  match: Match;
  origin?: string;
  statistics: boolean;
  onView: (view: "stats" | "replay") => void;
}) {
  const archive = m.source === "archive";
  const statistics = showStatistics && !archive;
  const initial = useMemo(
    () =>
      m.events.find((e) => e.id === origin) ??
      (m.source === "commands"
        ? (m.events.find(
            (e) => e.orderX != null && e.atMs >= m.lastMs * 0.55,
          ) ?? preferred(m.events))
        : preferred(m.events)),
    [m, origin],
  );
  const [selected, select] = useState<EventPoint | undefined>(initial),
    [time, seek] = useState(bound(m, initial?.atMs ?? m.firstMs));
  const [playing, play] = useState(false),
    [speed, rate] = useState(1),
    [full, focus] = useState(false);
  const [frame, load] = useState<Frame & { requested: number }>(),
    [error, fail] = useState(false),
    [attempt, retry] = useState(0);
  const reload = () => {
    fail(false);
    retry((n) => n + 1);
  };
  const [tab, change] = useState("events"),
    [query, search] = useState(""),
    [side, filter] = useState(""),
    [limit, more] = useState(50);
  const [metrics, update] = useState<Domain[]>([]),
    [features, inspect] = useState<Features>();
  const [queue, setQueue] = useState<ReviewQuery>();
  const [trace, setTrace] = useState<ReviewTarget>();
  const [pin, place] = useState<{ x: number; y: number }>(),
    [plot, chart] = useState(true);
  const [strip, openStrip] = useState(false);
  const [clip, setClip] = useState<ClipWindow>();
  const [loop, repeat] = useState(false);
  const [criteria, filterBy] = useState(emptyFilters);
  const elapsed = useRef(0);
  const [jumpId, setJump] = useState(0);
  const list = useMemo(
    () => filterEvents(m, visible(m.events, side, query), criteria),
    [side, query, m, criteria],
  );
  const evidenceJump = (ms: number, keep = false) => {
    if (ms < m.firstMs || ms > m.lastMs) return;
    play(false);
    setTrace(undefined);
    place(undefined);
    if (!keep) select(undefined);
    if (clip && (ms < clip[0] || ms > clip[1])) repeat(false);
    seek(ms);
  };
  const index = selected ? list.indexOf(selected) : -1;
  const markers = useMemo(
    () => overviewMarks(list, m.firstMs, m.lastMs),
    [list, m],
  );
  const jump = (t: number) => {
    if (clip && (t < clip[0] || t > clip[1])) repeat(false);
    setTrace(undefined);
    if (archive && error) reload();
    select(
      list
        .slice()
        .reverse()
        .find((e) => e.atMs <= t),
    );
    play(false);
    seek(bound(m, t));
    place(undefined);
  };
  const locate = (target: ReviewTarget) => {
    if (!inReplay(m, target.ref)) return;
    // The cue addresses a source row, not the nearest tactical event.
    play(false);
    select(undefined);
    place(undefined);
    focus(false);
    chart(true);
    change("events");
    repeat(false);
    setTrace(target);
    seek(target.ref.At);
    onView("replay");
    window.scrollTo(0, 0);
  };
  const pick = (e: EventPoint) => {
    jump(e.atMs);
    select(e);
    setJump((i) => i + 1);
  };
  const step = (d: number) => {
    const n =
      d > 0
        ? list.find((e) => e.atMs > time)
        : list
            .slice()
            .reverse()
            .find((e) => e.atMs < time);
    if (n) pick(n);
  };
  const toggle = () => {
    setTrace(undefined);
    if (archive && error) reload();
    if (!playing && loop && clip && (time >= clip[1] || time < clip[0]))
      seek(clip[0]);
    else if (time >= m.lastMs) seek(m.firstMs);
    if (m.lastMs > m.firstMs) play(!playing);
  };
  useEffect(() => {
    if (statistics) {
      play(false);
      read<Domain[]>("metrics")
        .then((d) => update(d ?? []))
        .catch(() => fail(true));
    }
  }, [statistics]);
  useEffect(() => {
    elapsed.current = performance.now();
  }, [playing, speed]);
  useEffect(() => {
    if (!playing || (m.map && frame?.requested !== time)) return;
    const id = setTimeout(
      () => {
        const now = performance.now(),
          delta = now - elapsed.current;
        elapsed.current = now;
        seek((t) => advance(m, t, delta * speed, loop ? clip : undefined));
      },
      Math.max(0, 120 - (performance.now() - elapsed.current)),
    );
    return () => clearTimeout(id);
  }, [playing, speed, m, time, frame?.requested, clip, loop]);
  useEffect(() => {
    if (playing) {
      const event = list
        .slice()
        .reverse()
        .find((e) => e.atMs <= time);
      if (
        !selected ||
        selected.atMs > time ||
        (event && event.atMs > selected.atMs)
      )
        select(event);
    }
    if (time >= m.lastMs && !loop) play(false);
  }, [time, m]);
  useEffect(() => {
    if (statistics) return;
    const hot = (e: KeyboardEvent) => {
      if (document.querySelector("dialog[open]")) return;
      if (e.key === "Escape") focus(false);
      if (
        e.target instanceof Element &&
        e.target.closest("input,button,select,summary,textarea")
      )
        return;

      if (e.key === " ") {
        e.preventDefault();
        toggle();
      }
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        e.preventDefault();
        jump(time + (e.key === "ArrowRight" ? 10000 : -10000));
      }
    };
    document.addEventListener("keydown", hot);
    return () => document.removeEventListener("keydown", hot);
  });
  useEffect(() => {
    if (!m.map) return;
    const ac = new AbortController();
    read<Frame>("frame?ms=" + time, ac.signal)
      .then((v) => {
        if (
          archive &&
          (!Number.isInteger(v.atMs) ||
            v.atMs < m.firstMs ||
            v.atMs > time ||
            !Array.isArray(v.entities) ||
            !v.entities.length)
        )
          throw Error("无有效观测");
        if (!ac.signal.aborted && v.atMs <= time) {
          load({ ...v, requested: time });
          fail(false);
        }
      })
      .catch(() => {
        if (!ac.signal.aborted) {
          if (archive) load(undefined);
          fail(true);
          play(false);
        }
      });
    return () => ac.abort();
  }, [time, m, attempt]);
  useEffect(() => {
    inspect(undefined);
    if (!selected || m.source === "demo") return;
    const ac = new AbortController();
    read<Features>("features?id=" + encodeURIComponent(selected.id), ac.signal)
      .then((d) => {
        if (!ac.signal.aborted) inspect(d);
      })
      .catch(() => {
        if (!ac.signal.aborted) fail(true);
      });
    return () => ac.abort();
  }, [selected, m]);
  const current =
    selected &&
    time >= selected.atMs &&
    time <= Math.max(selected.endMs, selected.atMs + 12000)
      ? selected
      : undefined;
  const spot =
    selected?.x != null && selected.y != null
      ? { x: selected.x, y: selected.y, label: selected.title }
      : undefined;
  const point = features?.Points.find((p) => p.PointID === selected?.id);
  const distance = point?.Values.find(
    (v) => v.Key === "space.site_distance" && v.Value != null,
  );
  const other = distance?.Anchors?.find(
    (a) => a.Ref.At === time && (a.X !== spot?.x || a.Y !== spot?.y),
  );
  const target = pin
    ? {
        ...pin,
        tag: "个人标记",
        label: "X " + pin.x.toFixed(1) + " · Y " + pin.y.toFixed(1),
      }
    : spot && current
      ? {
          ...spot,
          tag: other
            ? "间距 " + distance!.Value!.toFixed(1) + " 格"
            : clock(current.atMs) + " · 事件位置",
          link: other ? ([other.X, other.Y] as [number, number]) : undefined,
        }
      : undefined;
  const valid =
    frame && frame.atMs <= time && (playing || frame.requested === time)
      ? frame
      : undefined;
  // During playback, keep the clock and canvas on the same completed request.
  const shownTime = valid ? valid.requested : time;
  const header = (
    <Stack pad={12}>
      <Row gap={9} wrap>
        <Map size={18} />
        <Text size="lg" bold>
          {m.title}
        </Text>
        <Text size="sm" tone="quiet">
          {m.subtitle}
        </Text>
        <Space />
        {!statistics && m.lastMs > m.firstMs && (
          <Button
            size="sm"
            label={m.map && !archive ? "趋势与片段" : "片段回看"}
            variant="frame"
            active={strip}
            onClick={() => {
              if (strip && loop) {
                repeat(false);
                play(false);
              }
              openStrip(!strip);
            }}
          />
        )}
        {error && !archive ? (
          <Text tone="red">部分数据加载失败，请刷新</Text>
        ) : (
          <Chip>
            <Clock3 size={13} />
            {clock(m.lastMs)}
          </Chip>
        )}
      </Row>
    </Stack>
  );
  if (statistics)
    return (
      <Stack>
        {header}
        <Text size="xl" bold>
          全局统计
        </Text>
        <Text tone="quiet">
          赛后汇总 · 缺失值用 — 标明。不同指标使用各自的观测分母。
        </Text>
        {m.layers && (
          <Panel>
            <Stack>
              <Row wrap>
                <Text bold>战术金字塔</Text>
                <Chip tone="gold">离线模拟 · 不代表胜因</Chip>
                <Space />
                {!queue && <Text tone="quiet">未关联行为 {m.unlinked}</Text>}
                {(m.source === "commands" || m.source === "sage") && (
                  <Button
                    label="待查线索"
                    variant="frame"
                    active={!!queue}
                    onClick={() =>
                      setQueue(queue ? undefined : { reason: "all", offset: 0 })
                    }
                  >
                    <Rows3 size={16} />
                    待查线索
                  </Button>
                )}
              </Row>
              <Row wrap>
                {[
                  "事件",
                  "行为",
                  "模式",
                  "初筛",
                  "组合",
                  "重复组合",
                  "分期",
                  "全局",
                ].map((label, i) => (
                  <Chip key={i}>
                    L{i} {label} · {m.layers!["L" + i]}
                  </Chip>
                ))}
              </Row>
              {queue && (
                <ReviewQueue
                  match={m}
                  query={queue}
                  update={setQueue}
                  locate={locate}
                />
              )}
              <Grid>
                {m.reviews
                  ?.filter((n) => n.Layer === "L7")
                  .map((n) => (
                    <Stack key={n.ID}>
                      <Text bold>{reviewSide(n.Side)}</Text>
                      <Text>{n.Text}</Text>
                      <Disclosure title="逐阶段查看">
                        <Stack>
                          {m.reviews
                            ?.filter(
                              (stage) =>
                                stage.Layer === "L6" && stage.Side === n.Side,
                            )
                            .map((stage) => (
                              <Stack gap={4} key={stage.ID}>
                                <Text tone="brand" mono>
                                  {clock(stage.Start)} – {clock(stage.End)}
                                </Text>
                                <Text>{stage.Text}</Text>
                              </Stack>
                            ))}
                        </Stack>
                      </Disclosure>
                    </Stack>
                  ))}
              </Grid>
            </Stack>
          </Panel>
        )}
        {metrics.length ? (
          <Grid min={320}>
            {metrics.map((d) => (
              <Panel key={d.Name}>
                <Stack>
                  <Row>
                    <Text size="lg" bold>
                      {d.Name}
                    </Text>
                    <Space />
                    <Chip tone={d.Status === "unknown" ? "quiet" : "brand"}>
                      {d.Status === "unknown" ? "未知" : "部分可测"}
                    </Chip>
                  </Row>
                  <Text tone="quiet" size="sm">
                    {d.Gap}
                  </Text>
                  {!!d.Values?.length && (
                    <Disclosure title={"查看 " + d.Values.length + " 项读数"}>
                      {d.Values.map((v, i) => (
                        <Row key={i}>
                          <Text size="sm">
                            {v.Side > 0 ? "P" + v.Side + " " : ""}
                            {v.Key}
                          </Text>
                          <Space />
                          <Text mono tone="brand">
                            {v.Value == null ? "—" : +v.Value.toFixed(2)}{" "}
                            {v.Unit}
                          </Text>
                        </Row>
                      ))}
                    </Disclosure>
                  )}
                </Stack>
              </Panel>
            ))}
          </Grid>
        ) : (
          <Grid>
            {m.players.map((p) => (
              <Panel key={p.id}>
                <Stack>
                  <Text bold size="lg">
                    {p.name}
                  </Text>
                  <Text tone="quiet">教学脚本 · 各类事件数量</Text>
                  {[
                    ...new Set(
                      m.events
                        .filter((e) => e.side === p.id)
                        .map((e) => e.kind),
                    ),
                  ].map((k) => (
                    <Row key={k}>
                      <Text>{k}</Text>
                      <Space />
                      <Chip>
                        {
                          m.events.filter(
                            (e) => e.side === p.id && e.kind === k,
                          ).length
                        }
                      </Chip>
                    </Row>
                  ))}
                </Stack>
              </Panel>
            ))}
          </Grid>
        )}
      </Stack>
    );
  const details = (
    <Stack pad={16} gap={16}>
      {selected ? (
        <>
          <Chip tone="brand">已选 · {clock(selected.atMs)}</Chip>
          <Text size="lg" bold>
            {selected.title}
          </Text>
          <Text>{selected.note}</Text>
          <Button
            label="回到事件"
            onClick={() => pick(selected)}
            variant="frame"
          />
          <Rule />
          <Text tone="quiet" size="sm">
            {selected.kind} · {selected.id}
          </Text>
          <Proof
            match={m}
            point={selected}
            jump={(ms) => evidenceJump(ms, true)}
            pick={pick}
          />
          {point && (
            <>
              <Text tone="quiet">
                证据截止 {clock(point.Cutoff)} · 赛后观战
              </Text>
              {point.Values.map((v) => {
                const d = features!.Definitions.find((d) => d.Key === v.Key)!;
                return (
                  <Stack key={v.Key} gap={4}>
                    <Row>
                      <Text>{d.Label}</Text>
                      <Space />
                      <Text mono tone="brand">
                        {v.Value == null
                          ? "—"
                          : +v.Value.toFixed(d.Precision) + " " + d.Unit}
                      </Text>
                    </Row>
                    <Text size="sm" tone="quiet">
                      {v.Reason ?? d.Method}
                    </Text>
                  </Stack>
                );
              })}
            </>
          )}
          {!point && (
            <Text tone="quiet">
              {m.source === "demo"
                ? "合成案例，不计入真实统计。"
                : "未提供独立特征卡。"}
            </Text>
          )}
        </>
      ) : (
        <Empty>尚无事件</Empty>
      )}
    </Stack>
  );
  const panel = archive ? (
    <ArchivePanel match={m} frame={valid} jump={jump} />
  ) : trace ? (
    <Scroll>
      <Stack pad={16} gap={16}>
        <Text bold size="lg">
          待查线索
        </Text>
        <ReviewEntry
          match={m}
          item={trace.item}
          locate={locate}
          selected={trace.ref}
        />
        <Rule />
        <Text tone="quiet" size="sm">
          仅按原始行的时间定位，附近事件与本条的关系尚未核实。
        </Text>
        <Button
          label="返回待查线索"
          variant="frame"
          onClick={() => onView("stats")}
        />
        <Button label="查看战术事件" onClick={() => setTrace(undefined)} />
      </Stack>
    </Scroll>
  ) : (
    <>
      <Stack pad={12} gap={8}>
        <Row gap={3} wrap>
          <Button
            size="sm"
            active={tab === "events"}
            label="战术事件"
            onClick={() => change("events")}
          >
            <Rows3 size={16} />
            战术事件
          </Button>
          <Button
            size="sm"
            label="详情"
            active={tab === "details"}
            onClick={() => change("details")}
          >
            详情
          </Button>
          {m.map && (
            <Button
              size="sm"
              label="实时数据"
              active={tab === "live"}
              onClick={() => change("live")}
            >
              实时数据
            </Button>
          )}
          {(m.source === "sage" || m.source === "commands") && (
            <Button
              label="生产记录"
              size="sm"
              active={tab === "production"}
              onClick={() => change("production")}
            />
          )}
        </Row>
        {tab === "events" && (
          <>
            <Row gap={8}>
              <Field
                label="搜索事件"
                placeholder="搜索战术、时间…"
                value={query}
                onChange={(v) => {
                  search(v);
                  more(50);
                }}
              />
              <Select
                label="筛选玩家"
                value={side}
                onChange={(v) => {
                  filter(v);
                  more(50);
                }}
                items={[
                  ["", "全部玩家"],
                  ...m.players.map((p) => [String(p.id), p.name] as const),
                  ...Array.from(
                    new Set(
                      m.events
                        .filter((e) => !m.players.some((p) => p.id === e.side))
                        .map((e) => e.side),
                    ),
                    (v) => [String(v), "未归属 (" + v + ")"] as const,
                  ),
                ]}
              />
            </Row>
            <EventFilters
              match={m}
              value={criteria}
              onChange={(v) => {
                filterBy(v);
                more(50);
              }}
            />
          </>
        )}
      </Stack>
      <Rule />
      {tab === "production" ? (
        <Production
          match={m}
          time={shownTime}
          jump={(ms) => evidenceJump(ms)}
        />
      ) : tab === "events" ? (
        <Scroll focusKey={selected?.id}>
          <Stack pad={13} gap={9}>
            <Row>
              <Text tone="quiet" size="sm">
                按时间排序 · {list.length} 条
              </Text>
              <Space />
              <Chip tone="gold">◆ 重点时刻</Chip>
            </Row>
            {list.slice(0, Math.max(limit, index + 15)).map((e) => (
              <Panel
                key={e.id}
                active={e === selected}
                onClick={() => pick(e)}
                pad={13}
                label={clock(e.atMs) + " " + e.title}
              >
                <Stack gap={8}>
                  <Row gap={9}>
                    <Text mono bold tone={e === selected ? "brand" : "quiet"}>
                      {clock(e.atMs)}
                    </Text>
                    <Text bold>{e.title}</Text>
                    <Space />
                    {markers.includes(e) && <Text tone="gold">◆</Text>}
                  </Row>
                  {selected === e && (
                    <Text tone="quiet" size="md">
                      {e.note}
                    </Text>
                  )}
                  <Row>
                    <Chip
                      tone={
                        e.side === 1 ? "blue" : e.side === 2 ? "red" : "quiet"
                      }
                    >
                      {m.players.find((p) => p.id === e.side)?.name ?? "未归属"}
                    </Chip>
                    {e.x != null && (
                      <Text tone="quiet" size="sm">
                        <Crosshair size={12} /> {e.x}, {e.y}
                      </Text>
                    )}
                    <Space />
                    {e === selected && (
                      <Text tone="brand" size="sm">
                        已选中
                      </Text>
                    )}
                    <ChevronRight size={14} />
                  </Row>
                </Stack>
              </Panel>
            ))}
            {!list.length && <Empty>没有匹配的事件</Empty>}
            {list.length > Math.max(limit, index + 15) && (
              <Button
                label="加载更多"
                onClick={() => more(Math.max(limit, index + 15) + 50)}
              />
            )}
          </Stack>
        </Scroll>
      ) : (
        <Scroll>
          {tab === "details" ? (
            details
          ) : (
            <Stack pad={12}>
              <Text tone="quiet">
                最近观测 {valid ? clock(valid.atMs) : "—"}
              </Text>
              <Scores
                detail
                players={m.players}
                values={valid?.players ?? []}
              />
            </Stack>
          )}
        </Scroll>
      )}
      <Rule />
      <Stack pad={10}>
        <Button
          variant="frame"
          label={tab === "details" ? "返回战术事件" : "查看事件详情"}
          onClick={() => change(tab === "details" ? "events" : "details")}
        >
          <Layers3 size={16} />
          {tab === "details" ? "返回战术事件" : "查看事件详情"}
        </Button>
      </Stack>
    </>
  );
  const track = (
    <>
      {trace && (
        <Row pad={10} wrap gap={8}>
          <Chip tone="gold">待查定位</Chip>
          <Text mono>
            {sourceRow(trace.ref)} · {preciseClock(trace.ref.At)}
          </Text>
          <Text size="sm" tone="quiet">
            {!m.map
              ? "无实体观测，指令落点仅供对照。"
              : valid
                ? valid.atMs === time
                  ? "同刻全图观测，未定位具体实体。"
                  : "没有同刻观测。画面取自 " +
                    preciseClock(valid.atMs) +
                    "，仅供对照。"
                : error
                  ? "未取得观测。"
                  : "正在读取观测…"}
          </Text>
        </Row>
      )}
      {m.map ? (
        <>
          {archive ? (
            <Row wrap pad={12} gap={10}>
              <Text mono>请求 {preciseClock(shownTime)}</Text>
              {error ? (
                <>
                  <Text tone="red">
                    观测读取失败，仅显示地形。可重试或跳至其他时刻。
                  </Text>
                  <Button
                    size="sm"
                    label="重试"
                    variant="frame"
                    onClick={reload}
                  />
                </>
              ) : valid ? (
                <>
                  <Text mono bold tone="brand">
                    实际观测 {preciseClock(valid.atMs)}
                  </Text>
                  {shownTime > valid.atMs && (
                    <Chip tone="gold">
                      沿用 {shownTime - valid.atMs} 毫秒前的位置
                    </Chip>
                  )}
                </>
              ) : (
                <Text tone="quiet">正在读取观测…</Text>
              )}
            </Row>
          ) : (
            <Scores players={m.players} values={valid?.players ?? []} />
          )}
          <Board
            map={m.map}
            pieces={valid?.entities ?? []}
            target={valid?.requested === time ? target : undefined}
            focus={spot}
            focusId={String(jumpId)}
            onSelect={archive || trace ? undefined : (x, y) => place({ x, y })}
            overlay={
              pin && (
                <Button
                  label="清除标记"
                  variant="glass"
                  onClick={() => place(undefined)}
                />
              )
            }
          />
        </>
      ) : (
        <>
          {!trace && (
            <Row pad={10}>
              <Button
                label="指令分布"
                active={plot}
                onClick={() => chart(true)}
              />
              <Button
                label="指令列表"
                active={!plot}
                onClick={() => chart(false)}
              />
            </Row>
          )}
          <Rule />
          {plot && m.events.some((e) => e.orderX != null) ? (
            <Plot
              initial={m.initialTerrain}
              points={m.events}
              time={time}
              selected={current}
              pick={pick}
            />
          ) : trace ? (
            <Empty>该条线索未提供可核对的指令落点。</Empty>
          ) : (
            <Ledger
              events={m.events}
              current={
                current ??
                m.events
                  .slice()
                  .reverse()
                  .find((e) => e.atMs <= time)
              }
              pick={pick}
            />
          )}
        </>
      )}
      {strip && (
        <StudyStrip
          match={m}
          time={shownTime}
          jump={(ms) => {
            if (error && archive) reload();
            evidenceJump(ms);
          }}
          clip={clip}
          setClip={setClip}
          loop={loop}
          repeat={(on) => {
            repeat(on);
            if (on && clip) {
              play(true);
              setTrace(undefined);
              place(undefined);
              select(undefined);
              seek(clip[0]);
              elapsed.current = performance.now();
            } else play(false);
          }}
        />
      )}
      <Transport
        time={shownTime}
        start={m.firstMs}
        end={m.lastMs}
        playing={playing}
        speed={speed}
        marks={markers}
        onRate={rate}
        onJump={jump}
        toggle={toggle}
        onStep={archive || trace ? undefined : step}
        full={full}
        onFocus={() => focus(!full)}
      />
    </>
  );
  return (
    <>
      {header}
      <Split expanded={strip} aside={full ? null : panel}>
        {track}
      </Split>
    </>
  );
}
