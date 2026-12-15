import {
  useEffect,
  useState,
  useRef,
  useLayoutEffect,
  type ReactNode,
} from "react";
import {
  Plus,
  Minus,
  LocateFixed,
  Scan,
  MapPin,
  Play,
  Pause,
  SkipBack,
  SkipForward,
  ArrowUpRight,
  Expand,
  Minimize,
} from "lucide-react";
import {
  Button,
  Chip,
  Row,
  Space,
  Select,
  Text,
  Stack,
  Empty,
  Panel,
  Scroll,
} from "./index";
import {
  draw,
  project,
  unproject,
  type Camera,
  type Landscape,
  type Piece,
} from "./terrain";
import { clock, type EventPoint } from "../data";
import "./view.css";

type Target = {
  x: number;
  y: number;
  label: string;
  link?: [number, number];
  tag?: string;
};
type BoardProps = {
  map: Landscape;
  pieces: Piece[];
  target?: Target;
  focus?: Target;
  focusId: string;
  onSelect?: (x: number, y: number) => void;
  overlay?: ReactNode;
};
function paint(
  c: HTMLCanvasElement,
  w: number,
  h: number,
  map: Landscape,
  pieces: Piece[],
  cam: Camera,
) {
  const d = Math.min(devicePixelRatio || 1, 2);
  if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) {
    c.width = Math.round(w * d);
    c.height = Math.round(h * d);
  }
  const ctx = c.getContext("2d")!;
  ctx.setTransform(d, 0, 0, d, 0, 0);
  ctx.clearRect(0, 0, w, h);
  draw(ctx, w, h, map, pieces, cam);
}
export function Board({
  map,
  pieces,
  target,
  focus,
  focusId,
  onSelect,
  overlay,
}: BoardProps) {
  const canvas = useRef<HTMLCanvasElement>(null),
    mini = useRef<HTMLCanvasElement>(null);
  const origin = {
    x: focus?.x ?? map.width / 2,
    y: focus?.y ?? map.height / 2,
    zoom: 1.27,
  };
  const [cam, set] = useState(origin),
    [ar, show] = useState(true);
  const [{ w, h }, size] = useState({ w: 0, h: 0 });
  const drag = useRef<{ x: number; y: number; cam: Camera } | null>(null);
  const clamp = (v: number, b: number) => Math.min(b, Math.max(0, v));
  const move = (x: number, y: number) =>
    set((c) => ({ ...c, x: clamp(x, map.width), y: clamp(y, map.height) }));
  const zoom = (factor: number) =>
    set((c) => ({
      ...c,
      zoom: Math.max(0.55, Math.min(3.8, c.zoom * factor)),
    }));
  useLayoutEffect(() => {
    move(origin.x, origin.y);
  }, [focusId]);
  useLayoutEffect(() => {
    const el = canvas.current!;
    size({ w: el.clientWidth, h: el.clientHeight });
    const resize = new ResizeObserver(([e]) =>
      size({ w: e.contentRect.width, h: e.contentRect.height }),
    );
    resize.observe(el);
    function wheel(e: WheelEvent) {
      e.preventDefault();
      zoom(e.deltaY < 0 ? 1.15 : 1 / 1.15);
    }
    el.addEventListener("wheel", wheel, { passive: false });
    return () => {
      resize.disconnect();
      el.removeEventListener("wheel", wheel);
    };
  }, []);
  const full = { x: map.width / 2, y: map.height / 2, zoom: 0.49 };
  useLayoutEffect(() => {
    if (w && h) paint(canvas.current!, w, h, map, pieces, cam);
  }, [cam, pieces, map, w, h]);
  useEffect(() => {
    if (!mini.current || !w || !h) return;
    paint(mini.current, 176, 88, map, pieces, full);
    const ctx = mini.current.getContext("2d")!;
    const [x, y] = project(cam.x, cam.y, 176, 88, map, full);
    ctx.strokeStyle = "white";
    ctx.lineWidth = 1.2;
    const rw = (176 * full.zoom) / cam.zoom,
      rh = (rw * h) / w;
    ctx.strokeRect(x - rw / 2, y - rh / 2, rw, rh);
  }, [cam, pieces, map, w, h]);
  const [x, y] = target ? project(target.x, target.y, w, h, map, cam) : [0, 0];
  const [bx, by] = target?.link
    ? project(...target.link, w, h, map, cam)
    : [0, 0];
  const lx = Math.max(8, Math.min(w - 193, x + 54)),
    ly = y < 175 ? y + 48 : y - 116;
  return (
    <div className="board">
      <canvas
        className="canvas"
        ref={canvas}
        aria-label="全图观测地图"
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId);
          drag.current = { x: e.clientX, y: e.clientY, cam };
        }}
        onPointerMove={(e) => {
          const d = drag.current;
          if (!d) return;
          move(
            ...unproject(
              w / 2 + d.x - e.clientX,
              h / 2 + d.y - e.clientY,
              w,
              h,
              map,
              d.cam,
            ),
          );
        }}
        onPointerCancel={() => (drag.current = null)}
        onPointerUp={(e) => {
          const d = drag.current;
          drag.current = null;
          if (!d || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 5) return;
          const r = e.currentTarget.getBoundingClientRect();
          const [a, b] = unproject(
            e.clientX - r.left,
            e.clientY - r.top,
            w,
            h,
            map,
            cam,
          );
          if (a >= 0 && a < map.width && b >= 0 && b < map.height)
            onSelect?.(a, b);
        }}
      />
      {ar &&
        target &&
        w > 0 &&
        h > 0 &&
        x >= 0 &&
        x <= w &&
        y >= 0 &&
        y <= h && (
          <div className="overlay">
            <svg
              width={w}
              height={h}
              fill="none"
              stroke="var(--brand)"
              strokeWidth={2}
            >
              <ellipse cx={x} cy={y} rx={34} ry={17} fill="#53ffbf22" />
              <ellipse cx={x} cy={y} rx={42} ry={21} strokeDasharray="4 5" />
              <path d={`M${x} ${y - 17} L${lx + 14} ${ly + 26}`} />
              {target.link && (
                <>
                  <line x1={x} y1={y} x2={bx} y2={by} strokeDasharray="6 4" />
                  <ellipse cx={bx} cy={by} rx={29} ry={14} />
                </>
              )}
            </svg>
            <div className="callout" style={{ left: lx, top: ly }}>
              <Row gap={6}>
                <MapPin size={15} />
                <Text size="sm" tone="brand" bold>
                  {target.tag ?? "战术标记"}
                </Text>
              </Row>
              <Text bold>{target.label}</Text>
            </div>
          </div>
        )}
      {(onSelect || target || overlay) && (
        <div className="maptools">
          <Button
            variant="glass"
            active={ar}
            label="AR 标注"
            onClick={() => show(!ar)}
          >
            <Scan size={16} />
            AR 标注
          </Button>
          {overlay}
        </div>
      )}
      <div className="zoom">
        <Stack gap={6}>
          <Button label="放大" variant="glass" onClick={() => zoom(1.2)}>
            <Plus size={18} />
          </Button>
          <Button label="缩小" variant="glass" onClick={() => zoom(1 / 1.2)}>
            <Minus size={18} />
          </Button>
          <Button label="重置视角" variant="glass" onClick={() => set(origin)}>
            <LocateFixed size={18} />
          </Button>
        </Stack>
      </div>
      <canvas
        className="mini"
        aria-label="小地图"
        ref={mini}
        onClick={(e) => {
          const r = e.currentTarget.getBoundingClientRect();
          move(
            ...unproject(
              ((e.clientX - r.left) * 176) / r.width,
              ((e.clientY - r.top) * 88) / r.height,
              176,
              88,
              map,
              full,
            ),
          );
        }}
      />
    </div>
  );
}
type TransportProps = {
  start: number;
  end: number;
  time: number;
  speed: number;
  playing: boolean;
  marks: EventPoint[];
  onJump: (v: number) => void;
  toggle: () => void;
  onStep?: (d: number) => void;
  onRate: (v: number) => void;
  onFocus: () => void;
  full: boolean;
};
export function Transport(p: TransportProps) {
  const span = Math.max(1, p.end - p.start);
  const percent = (v: number) => ((v - p.start) / span) * 100 + "%";
  return (
    <div className="transport">
      <div className="rail">
        <div className="elapsed" style={{ width: percent(p.time) }} />
        {p.marks.map((m) => (
          <i key={m.id} style={{ left: percent(m.atMs) }} />
        ))}
        <input
          disabled={p.end <= p.start}
          aria-label="比赛进度"
          type="range"
          min={p.start}
          max={p.end}
          value={p.time}
          onChange={(e) => p.onJump(+e.target.value)}
        />
      </div>
      <Row gap={5} wrap>
        {p.onStep && (
          <Button label="上一条" onClick={() => p.onStep?.(-1)}>
            <SkipBack size={17} />
          </Button>
        )}
        <Button
          variant="solid"
          label={p.playing ? "暂停" : "播放"}
          disabled={p.end <= p.start}
          onClick={p.toggle}
        >
          {p.playing ? (
            <Pause size={18} fill="currentColor" />
          ) : (
            <Play size={18} fill="currentColor" />
          )}
        </Button>
        {p.onStep && (
          <Button label="下一条" onClick={() => p.onStep?.(1)}>
            <SkipForward size={17} />
          </Button>
        )}
        <Text mono bold>
          {clock(p.time)}
        </Text>
        <Text mono tone="quiet">
          {" "}
          / {clock(p.end)}
        </Text>
        <Space />
        <Select
          label="播放速度"
          items={["0.5", "1", "2", "4", "8", "16"].map((i) => [i, i + "×"])}
          value={String(p.speed)}
          onChange={(v) => p.onRate(+v)}
        />
        <Button label={p.full ? "退出专注" : "专注模式"} onClick={p.onFocus}>
          {p.full ? <Minimize size={16} /> : <Expand size={16} />}
        </Button>
      </Row>
    </div>
  );
}
export function Ledger({
  events,
  current,
  pick,
}: {
  events: EventPoint[];
  current?: EventPoint;
  pick: (e: EventPoint) => void;
}) {
  if (!events.length)
    return <Empty>当前版本没有可读取的事件，请查看数据说明。</Empty>;
  const near = events.indexOf(current!);
  return (
    <Scroll focusKey={current?.id}>
      <Stack pad={20}>
        <Row>
          <Chip tone="brand">指令轨道</Chip>
          <Text tone="quiet">仅显示下令记录，缺少地图状态</Text>
        </Row>
        {events.slice(Math.max(0, near - 4), near + 15).map((e) => (
          <Panel key={e.id} onClick={() => pick(e)} active={e === current}>
            <Row>
              <Text mono tone="brand">
                {clock(e.atMs)}
              </Text>
              <Chip tone={e.side === 1 ? "blue" : "red"}>
                {e.side > 0 ? "玩家 " + e.side : "未归属"}
              </Chip>
              <Text bold>{e.title}</Text>
              <Space />
              <ArrowUpRight size={15} />
            </Row>
          </Panel>
        ))}
      </Stack>
    </Scroll>
  );
}
