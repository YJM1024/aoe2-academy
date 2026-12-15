import { useEffect, useState } from "react";
import { preciseClock, read, type Match } from "./data";
import {
  Button,
  Chip,
  Disclosure,
  Grid,
  Panel,
  Row,
  Select,
  Space,
  Stack,
  Text,
} from "./ui";
import {
  inReplay,
  reasons,
  reviewPageMatches,
  reviewSide,
  sourceRow,
  type ReviewItem,
  type ReviewPage,
  type ReviewQuery,
  type ReviewRef,
  type ReviewTarget,
} from "./review";

type EntryProps = {
  match: Match;
  item: ReviewItem;
  locate: (target: ReviewTarget) => void;
  selected?: ReviewRef;
};

const kinds: Record<string, string> = {
  repeat_move: "连续移动类指令",
  task_progress: "生产进度变化",
  production: "生产任务",
  construction: "建造",
  research: "研究",
  garrison: "驻扎",
  move_order: "移动指令",
  build_order: "建造指令",
  queue_order: "排队指令",
  multiqueue_order: "批量排队指令",
  research_order: "研究指令",
  gather_point_order: "设置集结点",
  setgatherpoint_order: "设置集结点",
};

export function ReviewEntry({ match, item, locate, selected }: EntryProps) {
  const first = selected ?? item.Evidence[0];
  const rest = item.Evidence.filter((ref) => ref !== first);
  const evidence = (ref: ReviewRef) => (
    <Row wrap gap={6} key={ref.Source + "/" + ref.Row}>
      <Stack gap={0}>
        <Text size="sm">{sourceRow(ref)}</Text>
        <Text mono tone="brand">
          {preciseClock(ref.At)}
        </Text>
      </Stack>
      <Space />
      {selected === ref ? (
        <Chip tone="brand">已定位</Chip>
      ) : inReplay(match, ref) ? (
        <Button
          size="sm"
          variant="frame"
          label={"定位 " + sourceRow(ref)}
          onClick={() => locate({ item, ref })}
        >
          定位复盘
        </Button>
      ) : (
        <Text tone="gold" size="sm">
          超出回放范围
        </Text>
      )}
    </Row>
  );
  return (
    <Stack gap={8}>
      <Row wrap gap={6}>
        <Chip tone={item.Reason === "unresolved_pattern" ? "gold" : "quiet"}>
          {reasons[item.Reason]}
        </Chip>
        <Text bold>{reviewSide(item.Side)}</Text>
        <Space />
        <Text tone="quiet" size="sm">
          {item.Status === "ordered"
            ? "仅下令"
            : item.Status === "unresolved"
              ? "待核实"
              : item.Status}
        </Text>
      </Row>
      <Text mono>
        {kinds[item.Kind] && kinds[item.Kind] + " · "}
        {item.Kind}
        {item.CommandKind && " · " + item.CommandKind}
      </Text>
      {item.Start !== item.End && (
        <Text mono tone="quiet">
          {preciseClock(item.Start)} – {preciseClock(item.End)}
        </Text>
      )}
      {evidence(first)}
      {!!rest.length && (
        <Disclosure title={"其余证据 · " + rest.length + " 行"}>
          <Stack gap={8}>{rest.map(evidence)}</Stack>
        </Disclosure>
      )}
    </Stack>
  );
}

export function ReviewQueue({
  match,
  query,
  update,
  locate,
}: {
  match: Match;
  query: ReviewQuery;
  update: (query: ReviewQuery) => void;
  locate: EntryProps["locate"];
}) {
  const [result, setResult] = useState<{
    query: ReviewQuery;
    page?: ReviewPage;
  }>();
  useEffect(() => {
    const ac = new AbortController();
    const params = new URLSearchParams({
      offset: String(query.offset),
      reason: query.reason,
    });
    read<ReviewPage>("review-queue?" + params, ac.signal)
      .then((page) => {
        if (!reviewPageMatches(page, match.id, query))
          throw Error("待查页不匹配");
        if (!ac.signal.aborted) setResult({ query, page });
      })
      .catch(() => {
        if (!ac.signal.aborted) setResult({ query });
      });
    return () => ac.abort();
  }, [match.id, query]);
  const pending = result?.query !== query;
  const page = pending ? undefined : result.page;
  return (
    <Stack>
      <Row wrap gap={8}>
        <Select
          label="筛选待查原因"
          value={query.reason}
          items={Object.entries(reasons)}
          onChange={(value) =>
            update({ reason: value as ReviewQuery["reason"], offset: 0 })
          }
        />
        {page && (
          <>
            <Text mono>
              {page.total > 0 && (
                <>
                  {page.offset + 1}–{page.offset + page.items.length} /{" "}
                </>
              )}
              共 {page.total} 条
            </Text>
            <Space />
            <Button
              label="上一页"
              variant="frame"
              disabled={!page.offset}
              onClick={() =>
                update({
                  ...query,
                  offset: Math.max(0, page.offset - page.limit),
                })
              }
            />
            <Button
              label="下一页"
              variant="frame"
              disabled={page.offset + page.limit >= page.total}
              onClick={() =>
                update({ ...query, offset: page.offset + page.limit })
              }
            />
          </>
        )}
      </Row>
      {pending ? (
        <Text tone="quiet">正在读取待查线索…</Text>
      ) : !page ? (
        <Row wrap>
          <Text tone="red">无法核对本局待查线索。</Text>
          <Button
            label="重试"
            variant="frame"
            onClick={() => update({ ...query })}
          />
        </Row>
      ) : (
        <>
          <Text tone="quiet">
            本局未关联行为 {page.counts.UnlinkedActions} 条，含待分类指令{" "}
            {page.counts.UnknownCommands} 条。未决模式{" "}
            {page.counts.UnresolvedPatterns}{" "}
            条。离线初筛的待查数量不代表战术漏检数。
          </Text>
          {match.map && (
            <Text mono tone="quiet">
              回放范围 {preciseClock(match.firstMs)} –{" "}
              {preciseClock(match.lastMs)}
            </Text>
          )}
          {page.items.length ? (
            <Grid min={275}>
              {page.items.map((item) => (
                <Panel key={item.ID} pad={12}>
                  <ReviewEntry match={match} item={item} locate={locate} />
                </Panel>
              ))}
            </Grid>
          ) : (
            <Text tone="quiet">当前条件下没有待查线索。</Text>
          )}
        </>
      )}
    </Stack>
  );
}
