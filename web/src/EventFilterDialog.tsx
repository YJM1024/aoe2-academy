import { useMemo, useState } from "react";
import { ListFilter } from "lucide-react";
import { preciseClock, type Match } from "./data";
import {
  emptyFilters,
  eventMap,
  evidenceSource,
  filterBounds,
  type EventCriteria,
} from "./eventFilters";
import {
  Button,
  Dialog,
  Field,
  Grid,
  Row,
  Select,
  Space,
  Stack,
  Text,
} from "./ui";

type Props = {
  match: Match;
  value: EventCriteria;
  onChange: (value: EventCriteria) => void;
};

export function EventFilters(props: Props) {
  const [open, setOpen] = useState(false);
  const count = Object.values(props.value).filter(Boolean).length;
  return (
    <Row gap={8}>
      <Button
        label="高级筛选"
        size="sm"
        variant="frame"
        active={count > 0}
        onClick={() => setOpen(true)}
      >
        <ListFilter size={15} />
        高级筛选{count > 0 && " · " + count}
      </Button>
      <Space />
      {count > 0 && (
        <Button
          label="清除高级筛选"
          size="sm"
          onClick={() => props.onChange(emptyFilters)}
        />
      )}
      {open && <FilterDialog {...props} close={() => setOpen(false)} />}
    </Row>
  );
}

const demoKinds: Record<string, string> = {
  build_order: "建造",
  economy: "经济",
  age: "时代升级",
  production: "生产",
  dual_range: "双靶场",
  scout: "侦察",
  advance: "推进",
  tower_observed: "立塔",
};
const evidenceLabels = {
  demo: "合成演示",
  report: "报告候选",
  pattern: "行为模式",
  unknown: "来源未知",
};
type Choice = readonly [string, string];

function options(match: Match) {
  const kinds = new Map<string, string>();
  const evidence = new Map<string, string>();
  const scores = new Set<number>();
  let unscored = false;
  for (const event of match.events) {
    const source = evidenceSource(match, event);
    evidence.set(source, evidenceLabels[source]);
    if (!kinds.has(event.kind)) {
      const title =
        match.source === "demo"
          ? demoKinds[event.kind]
          : event.title.split(" · ")[0];
      kinds.set(event.kind, title || event.kind);
    }
    if (Number.isFinite(event.priority)) scores.add(event.priority);
    else unscored = true;
  }
  const points = [...scores]
    .sort((a, b) => a - b)
    .map((p) => [String(p), p + " 分"] as const);
  const minimum: Choice[] = [["", "不限最低分"], ...points];
  if (unscored) minimum.push(["unknown", "仅看分值未知"]);
  return {
    kinds: [...kinds],
    evidence: [...evidence],
    minimum,
    maximum: points.reverse(),
  };
}

function FilterDialog({
  match,
  value,
  onChange,
  close,
}: Props & { close: () => void }) {
  const [draft, edit] = useState(value);
  const items = useMemo(() => options(match), [match]);
  const map = eventMap(match);
  const orders = match.source === "commands";
  const position: Choice = orders
    ? ["order", "玩家命令目标"]
    : match.source === "demo"
      ? ["demo", "合成坐标"]
      : ["observed", "已观测坐标"];
  const error = filterBounds(draft).error;
  const apply = () => {
    if (error) return;
    onChange({ ...draft, from: draft.from.trim(), to: draft.to.trim() });
    close();
  };
  const select = (
    key: keyof EventCriteria,
    label: string,
    choices: Choice[],
  ) => (
    <Stack gap={4}>
      <Text size="sm" tone="quiet">
        {label}
      </Text>
      <Select
        label={label}
        value={draft[key]}
        items={choices}
        onChange={(next) => {
          const update = { ...draft, [key]: next };
          if (update.position === "missing") update.region = "";
          if (update.minimum === "unknown") update.maximum = "";
          edit(update);
        }}
      />
    </Stack>
  );

  return (
    <Dialog title="筛选战术事件" close={close}>
      <Stack gap={6}>
        <Text bold>比赛时钟</Text>
        <Grid min={140}>
          <Field
            label="起始时刻"
            placeholder={"从 " + preciseClock(match.firstMs)}
            value={draft.from}
            onChange={(from) => edit({ ...draft, from })}
            onSubmit={apply}
          />
          <Field
            label="结束时刻"
            placeholder={"到 " + preciseClock(match.lastMs)}
            value={draft.to}
            onChange={(to) => edit({ ...draft, to })}
            onSubmit={apply}
          />
        </Grid>
        <Text size="sm" tone="quiet">
          输入分:秒.毫秒或整数毫秒，留空不限。事件与时段有交集即显示，含两端。
        </Text>
      </Stack>
      <Stack gap={6}>
        <Grid min={140}>
          {select("position", "位置来源", [
            ["", "全部位置"],
            position,
            ["missing", "无位置"],
          ])}
          {map &&
            draft.position !== "missing" &&
            select("region", "地图区域", [
              ["", "全部区域"],
              ["low-low", "X < " + map.width / 2 + " · Y < " + map.height / 2],
              ["high-low", "X ≥ " + map.width / 2 + " · Y < " + map.height / 2],
              ["low-high", "X < " + map.width / 2 + " · Y ≥ " + map.height / 2],
              [
                "high-high",
                "X ≥ " + map.width / 2 + " · Y ≥ " + map.height / 2,
              ],
              ...(orders ? [["outside", "图外指令"] as const] : []),
            ])}
        </Grid>
        {orders && (
          <Text size="sm" tone="quiet">
            命令目标仅表示下令位置，执行情况未知。
            {!map && "缺少地图尺寸，无法划分区域。"}
          </Text>
        )}
      </Stack>
      <Grid min={140}>
        {select("evidence", "证据来源", [["", "全部来源"], ...items.evidence])}
        {select("kind", "事件类型", [["", "全部类型"], ...items.kinds])}
      </Grid>
      <Stack gap={6}>
        <Text bold>重要度 · 复查优先级</Text>
        <Grid min={140}>
          {select("minimum", "最低分", items.minimum)}
          {draft.minimum !== "unknown" &&
            select("maximum", "最高分", [["", "不限最高分"], ...items.maximum])}
        </Grid>
        <Text size="sm" tone="quiet">
          分值用于安排复查顺序，不代表成功概率。
        </Text>
      </Stack>
      {error && <Text tone="red">{error}</Text>}
      <Row wrap gap={8}>
        <Button label="重置条件" onClick={() => edit(emptyFilters)} />
        <Space />
        <Button label="取消" onClick={close} />
        <Button
          label="应用筛选"
          variant="solid"
          disabled={!!error}
          onClick={apply}
        />
      </Row>
    </Dialog>
  );
}
