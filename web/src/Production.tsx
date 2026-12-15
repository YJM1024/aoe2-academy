import { useEffect, useMemo, useState } from "react";
import { preciseClock, read, type Match } from "./data";
import { inReplay, reviewSide, sourceRow, type ReviewRef } from "./review";
import {
  productionDetail,
  productionKinds,
  productionPageMatches,
  stages,
  type ProductionPage,
  type ProductionQuery,
} from "./productionData";
import {
  Button,
  Chip,
  Panel,
  Row,
  Scroll,
  Space,
  Stack,
  Text,
  Select,
} from "./ui";

type Props = { match: Match; time: number; jump: (ms: number) => void };

export function Production({ match, time, jump }: Props) {
  const [filter, update] = useState<ProductionQuery>({
    ms: time,
    side: "all",
    kind: "all",
    offset: 0,
  });
  const query = useMemo(
    () => ({
      ...filter,
      ms: time,
      offset: filter.ms === time ? filter.offset : 0,
    }),
    [filter, time, match],
  );
  const [result, setResult] = useState<{
    query: ProductionQuery;
    page?: ProductionPage;
  }>();
  useEffect(() => {
    const ac = new AbortController();
    const params = new URLSearchParams({
      ms: String(query.ms),
      offset: String(query.offset),
      kind: query.kind,
      side: query.side,
    });
    read<ProductionPage>("production?" + params, ac.signal)
      .then((page) => {
        if (!productionPageMatches(page, match, query))
          throw Error("生产记录不匹配");
        if (!ac.signal.aborted) setResult({ query, page });
      })
      .catch(() => {
        if (!ac.signal.aborted) setResult({ query });
      });
    return () => ac.abort();
  }, [query, match]);

  const pending = result?.query !== query;
  // While playing forward keep only the previous, explicitly dated first
  // page. Rewinding or changing scope removes it before the next fetch.
  const previous = result?.page;
  const page =
    !pending ||
    (previous &&
      previous.match === match.id &&
      previous.source === match.source &&
      previous.ms < time &&
      previous.side === query.side &&
      previous.kind === query.kind &&
      !query.offset &&
      !previous.offset)
      ? previous
      : undefined;

  const locate = (r: ReviewRef, earlier: boolean) => {
    // A cancellation's start is an ordinary construction event.
    const kind =
      earlier && query.kind === "cancel" && r.Source === "events"
        ? "building"
        : query.kind;
    if (query.offset || kind !== query.kind)
      update({ ...query, kind, offset: 0 });
    jump(r.At);
  };
  const evidence = (r: ReviewRef, earlier = false) => (
    <Row wrap key={r.Source + "/" + r.Row} gap={6}>
      <Text size="sm" tone="quiet">
        {earlier && (r.Source === "events" ? "动工 · " : "取消指令 · ")}
        {sourceRow(r)}
      </Text>
      <Space />
      {inReplay(match, r) ? (
        <Button
          size="sm"
          variant="frame"
          label={"定位生产记录 " + sourceRow(r) + " " + preciseClock(r.At)}
          onClick={() => locate(r, earlier)}
        >
          {preciseClock(r.At)}
        </Button>
      ) : (
        <Text tone="gold" size="sm">
          {preciseClock(r.At)} · 超出回放范围
        </Text>
      )}
    </Row>
  );

  return (
    <>
      <Stack pad={12} gap={8}>
        <Row wrap gap={8}>
          <Select
            label="筛选生产玩家"
            value={query.side}
            onChange={(side) => update({ ...query, side, offset: 0 })}
            items={[
              ["all", "全部玩家"],
              ...match.players.map((p) => [String(p.id), p.name] as const),
              ["unknown", "未归属"],
            ]}
          />
          <Select
            label="筛选生产类型"
            value={query.kind}
            onChange={(kind) =>
              update({
                ...query,
                kind: kind as ProductionQuery["kind"],
                offset: 0,
              })
            }
            items={Object.entries(productionKinds).filter(
              ([k]) =>
                match.source === "sage" || (k !== "progress" && k !== "cancel"),
            )}
          />
        </Row>
        <Text tone="quiet" size="sm">
          {match.source === "commands"
            ? "仅有下令记录，执行结果与队列内容未知。"
            : "指令仅证实下令。进度为原始读数，产出与完整队列未知。同刻跨轨无先后。"}
        </Text>
        {page && (
          <>
            {!!page.missing.length && (
              <Text tone="gold" size="sm">
                缺少记录的轨道 · {page.missing.join("、")}
              </Text>
            )}
            <Row wrap gap={6}>
              <Text size="sm" mono>
                截至 {preciseClock(page.ms)}
              </Text>
              <Space />
              <Text size="sm" tone="quiet">
                最新在前 · {page.total} 条
              </Text>
            </Row>
            {page.total > page.limit && (
              <Row wrap gap={6}>
                <Text size="sm" mono>
                  {page.offset + 1}–{page.offset + page.items.length}
                </Text>
                <Space />
                <Button
                  size="sm"
                  label="上一页"
                  variant="frame"
                  disabled={!page.offset || pending}
                  onClick={() =>
                    update({
                      ...query,
                      offset: Math.max(0, page.offset - page.limit),
                    })
                  }
                />
                <Button
                  size="sm"
                  label="下一页"
                  variant="frame"
                  disabled={page.offset + page.limit >= page.total || pending}
                  onClick={() =>
                    update({ ...query, offset: page.offset + page.limit })
                  }
                />
              </Row>
            )}
          </>
        )}
      </Stack>
      <Scroll key={[query.side, query.kind, query.offset].join("/")}>
        <Stack pad={12} gap={8}>
          {!page ? (
            pending ? (
              <Text tone="quiet">正在读取生产记录…</Text>
            ) : (
              <Row wrap>
                <Text tone="red">无法核对本局生产记录。</Text>
                <Button
                  label="重试"
                  variant="frame"
                  onClick={() => update({ ...query })}
                />
              </Row>
            )
          ) : page.items.length ? (
            page.items.map((r) => {
              const detail = productionDetail(r);
              return (
                <Panel
                  key={r.Source + "/" + r.Row}
                  active={r.At === time}
                  pad={11}
                >
                  <Stack gap={6}>
                    <Row wrap gap={6}>
                      <Chip
                        tone={
                          r.Side === 1 ? "blue" : r.Side === 2 ? "red" : "quiet"
                        }
                      >
                        {reviewSide(r.Side)}
                      </Chip>
                      <Text bold>{stages[r.Kind][0]}</Text>
                    </Row>
                    {detail && <Text size="sm">{detail}</Text>}
                    {r.Prior?.map((ref) => evidence(ref, true))}
                    {evidence(r)}
                  </Stack>
                </Panel>
              );
            })
          ) : (
            <Text tone="quiet">截至此刻没有符合条件的记录。</Text>
          )}
        </Stack>
      </Scroll>
    </>
  );
}
