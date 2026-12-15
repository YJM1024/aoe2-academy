import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Compass,
  BookOpen,
  MonitorPlay,
  CircleHelp,
  Eye,
  ChartNoAxesCombined,
} from "lucide-react";
import {
  Retained,
  Theme,
  Shell,
  Chip,
  Button,
  Dialog,
  Text,
  Empty,
  Stack,
} from "./ui";
import { read, type Match } from "./data";
import { Academy } from "./Academy";
import { Preparation } from "./Preparation";
import { Replay } from "./Replay";
const sources = {
  demo: "合成演示",
  sage: "SAGE 观测",
  commands: "指令录像",
  archive: "SAGE 观测包",
} satisfies Record<Match["source"], string>;
function App() {
  const [m, load] = useState<Match>(),
    [help, open] = useState(false),
    [error, fail] = useState(false);
  const [origin, setOrigin] = useState<string>();
  const [tab, select] = useState("replay");
  useEffect(() => {
    read<Match>("match")
      .then(load)
      .catch(() => fail(true));
  }, []);
  return (
    <Theme>
      <Shell
        nav={
          <>
            <Button
              label="比赛复盘"
              active={tab === "replay"}
              onClick={() => select("replay")}
            >
              <MonitorPlay size={17} />
              比赛复盘
            </Button>
            {m && m.source !== "archive" && (
              <>
                <Button
                  label="全局统计"
                  active={tab === "stats"}
                  onClick={() => select("stats")}
                >
                  <ChartNoAxesCombined size={17} />
                  全局统计
                </Button>
                <Button
                  label="知识学院"
                  active={tab === "academy"}
                  onClick={() => select("academy")}
                >
                  <BookOpen size={17} />
                  知识学院
                </Button>
                <Button
                  label="备战沙盘"
                  active={tab === "prep"}
                  onClick={() => select("prep")}
                >
                  <Compass size={17} />
                  备战沙盘
                </Button>
              </>
            )}
          </>
        }
        actions={
          <>
            {m && (
              <Chip tone={m.source === "demo" ? "gold" : "brand"}>
                {sources[m.source]}
              </Chip>
            )}
            <Chip>
              <Eye size={14} />
              {m?.source === "archive" ? "只读" : "观战"}
            </Chip>
            <Button label="数据说明" onClick={() => open(true)}>
              <CircleHelp size={18} />
            </Button>
          </>
        }
      >
        <Retained active={tab === "prep"}>
          <Preparation />
        </Retained>
        {m ? (
          tab === "prep" ? null : tab === "academy" ? (
            <Academy
              match={m}
              review={(point) => {
                setOrigin(point.id);
                select("replay");
              }}
            />
          ) : (
            <Replay
              match={m}
              origin={origin}
              statistics={tab === "stats"}
              onView={select}
            />
          )
        ) : (
          <Empty>
            {error ? "本地数据未能载入，请检查服务后刷新。" : "正在载入对局…"}
          </Empty>
        )}
        {help && (
          <Dialog title="数据说明与快捷键" close={() => open(false)}>
            <Text>
              空格播放或暂停，左右方向键跳转 10
              秒。拖动地图平移，滚轮缩放，点击小地图定位。按 Esc 退出专注。
            </Text>
            <Stack>
              {m?.limits.map((x, i) => (
                <Text key={i} tone="quiet">
                  {x}
                </Text>
              ))}
            </Stack>
            <Text size="sm" tone="brand">
              {m?.source === "archive"
                ? "赛后全图视角 · 不代表选手当时可见的信息"
                : "赛后全图视角 · 标注仅供复查 · 不推断选手意图"}
            </Text>
          </Dialog>
        )}
      </Shell>
    </Theme>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
