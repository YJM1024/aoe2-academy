import { useEffect, useMemo, useState } from "react";
import { preciseClock, read, type EventPoint, type Match } from "./data";
import { reviewSide } from "./review";
import {
  Button,
  Chip,
  Disclosure,
  Panel,
  Row,
  Select,
  Space,
  Stack,
  Text,
} from "./ui";
import {
  earlierWindow,
  proofAddress,
  proofBoundary,
  proofMatches,
  proofReading,
  type ProofPage,
  type ProofRow,
} from "./proofData";

type Props = {
  match: Match;
  point: EventPoint;
  jump: (ms: number) => void;
  pick?: (point: EventPoint) => void;
};

export function Proof(props: Props) {
  const { match, point } = props;
  if (match.source !== "commands" && match.source !== "sage") return null;
  if (!point.report) {
    return (
      <Text size="sm" tone="quiet">
        离线初筛模式，尚无独立报告候选。执行与效果待核。
      </Text>
    );
  }
  return <ProofPanel key={match.id + "/" + point.id} {...props} />;
}

function ProofPanel({ match, point, jump, pick }: Props) {
  const [open, setOpen] = useState(false);
  const [page, setPage] = useState<ProofPage | null>();
  const [limit, more] = useState(10);
  useEffect(() => {
    if (!open || page !== undefined) return;
    const ac = new AbortController();
    read<ProofPage>("proof?id=" + encodeURIComponent(point.id), ac.signal)
      .then((next) => {
        if (!proofMatches(next, match, point)) throw Error("证据不匹配");
        if (!ac.signal.aborted) setPage(next);
      })
      .catch(() => {
        if (!ac.signal.aborted) setPage(null);
      });
    return () => ac.abort();
  }, [match, point, open, page]);

  const lower = useMemo(
    () =>
      open
        ? match.events
            .filter(
              (p) =>
                p.report &&
                p.priority < point.priority &&
                p.atMs >= match.firstMs &&
                p.atMs <= match.lastMs,
            )
            .sort((a, b) => a.priority - b.priority || a.atMs - b.atMs)
        : [],
    [open, match, point],
  );
  const toggle = (
    <Button
      label={open ? "收起原始证据" : "核对原始证据"}
      variant="frame"
      active={open}
      onClick={() => setOpen(!open)}
    />
  );
  if (!open) return toggle;
  if (!page)
    return (
      <Stack gap={8}>
        {toggle}
        {page === null ? (
          <Row wrap>
            <Text tone="red">未能核对本局原始证据。</Text>
            <Button
              label="重试查证"
              variant="frame"
              onClick={() => setPage(undefined)}
            />
          </Row>
        ) : (
          <Text tone="quiet">正在核对原始行…</Text>
        )}
      </Stack>
    );
  const b = proofBoundary(point.kind, point.priority);
  const before = earlierWindow(page);
  const row = (entry: ProofRow) => (
    <ProofEntry
      key={proofAddress(entry.Ref)}
      entry={entry}
      match={match}
      point={point}
      jump={jump}
    />
  );
  return (
    <Stack gap={10}>
      {toggle}
      <Row gap={6} wrap>
        <Chip tone="brand">
          {match.source === "sage" ? "SAGE 全图观测" : "DE 录像指令"}
        </Chip>
        <Text size="sm" tone="quiet">
          赛后观战 · {reviewSide(point.side)}
        </Text>
      </Row>
      <Text mono>
        {preciseClock(point.atMs)} – {preciseClock(point.endMs)}
      </Text>
      <Text size="sm" tone="quiet">
        {match.source === "sage"
          ? "逐行定位到游戏毫秒。画面取此前最近观测，可能与事件不同刻。"
          : "指令行按解析顺序编号，偏移从录像起点算起。目标坐标仅表示下令位置。"}
      </Text>
      <Text bold>原始引用 · {page.evidence.length} 条</Text>
      {page.evidence.slice(0, limit).map(row)}
      {limit < page.evidence.length && (
        <Button
          label="显示更多原始行"
          variant="frame"
          onClick={() => more(limit + 20)}
        />
      )}
      {!!page.point.Evidence.some(
        (r) => r.Source === "entities" || r.Source === "events",
      ) && (
        <Text tone="quiet" size="sm">
          同一对象编号可能复用。请按创建、移除时间和归属核对代次，缺少记录时保留疑问。
        </Text>
      )}
      <Disclosure title={"附近上下文 · " + page.context.length + " 条"}>
        <Stack gap={8}>
          <Text tone="quiet" size="sm">
            片段前后各 5
            秒内，同方各轨最近的未引用记录。仅供对照，后续记录不参与当前判断。
          </Text>
          {page.context.length ? (
            page.context.map(row)
          ) : (
            <Text>没有可核对的同方邻近记录。</Text>
          )}
        </Stack>
      </Disclosure>
      <Text bold>判断边界</Text>
      {[
        ["尝试", b.attempt],
        ["执行", b.execution],
        ["达标", b.goal],
        ["结果", b.result],
      ].map(([label, value]) => (
        <Row gap={8} key={label}>
          <Chip>{label}</Chip>
          <Text>{value}</Text>
        </Row>
      ))}
      <Panel pad={10}>
        <Stack gap={6}>
          {before && (
            <>
              <Text bold>本局对照 · {proofAddress(before.Ref)}</Text>
              <Text>
                前一窗口只读到 {before.Frame?.Sites?.length ?? 0}{" "}
                座符合条件的靶场，无法将双靶场共现时间提前到这里。
              </Text>
              {before.Ref.At >= match.firstMs &&
                before.Ref.At <= match.lastMs && (
                  <Button
                    label="定位前一窗口"
                    variant="frame"
                    onClick={() => jump(before.Ref.At)}
                  >
                    查看 {preciseClock(before.Ref.At)}
                  </Button>
                )}
            </>
          )}
          <Text tone="gold" bold>
            反例假设 · 待核
          </Text>
          <Text>{b.counterexample}</Text>
        </Stack>
      </Panel>
      <Text bold>复查优先级 · {point.priority}</Text>
      <Text>{b.reason}分值只用于安排复查顺序，不能衡量胜率或战术效果。</Text>
      {pick && lower.length > 0 && (
        <Select
          label="打开低分片段"
          value=""
          items={[
            ["", "打开低分片段 · " + lower.length + " 条"],
            ...lower.map(
              (p) =>
                [
                  p.id,
                  [
                    p.priority,
                    preciseClock(p.atMs),
                    reviewSide(p.side),
                    p.title,
                  ].join(" · "),
                ] as const,
            ),
          ]}
          onChange={(id) => {
            const next = lower.find((p) => p.id === id);
            if (next) pick(next);
          }}
        />
      )}
      <Text size="sm" tone="quiet">
        规则版本 · {page.rules}
      </Text>
    </Stack>
  );
}

export function ProofEntry({
  entry,
  match,
  point,
  jump,
}: Omit<Props, "pick"> & { entry: ProofRow }) {
  const { Ref: ref } = entry;
  const address = proofAddress(ref);
  const available = ref.At >= match.firstMs && ref.At <= match.lastMs;
  return (
    <Panel
      pad={10}
      label={"定位 " + address}
      onClick={available ? () => jump(ref.At) : undefined}
    >
      <Stack gap={5}>
        <Row gap={6} wrap>
          <Text mono bold tone="brand">
            {preciseClock(ref.At)}
          </Text>
          <Space />
          {available ? (
            <Text size="sm" tone="brand">
              定位
            </Text>
          ) : (
            <Text size="sm" tone="gold">
              超出回放范围
            </Text>
          )}
        </Row>
        <Text size="sm" tone="quiet">
          {address} · {reviewSide(entry.Event?.Side ?? point.side)}
        </Text>
        <Text>{proofReading(entry, point.kind)}</Text>
      </Stack>
    </Panel>
  );
}
