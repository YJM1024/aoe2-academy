import { useEffect, useState } from "react";
import { ArrowRight, GraduationCap, BookOpenCheck } from "lucide-react";
import {
  Button,
  Panel,
  Chip,
  Text,
  Row,
  Stack,
  Grid,
  Space,
  Rule,
  Field,
  Select,
  Disclosure,
  Dialog,
  Empty,
} from "./ui";
import { clock, read, type Match, type EventPoint } from "./data";
import {
  restore,
  practiceURL,
  progressKey,
  type Catalog,
  type Attempt,
  type Question,
  type Feedback,
} from "./learning";

export function Academy({
  match,
  review,
}: {
  match: Match;
  review: (event: EventPoint) => void;
}) {
  const [catalog, load] = useState<Catalog>(),
    [id, choose] = useState("order-state"),
    [query, search] = useState(""),
    [kind, filter] = useState("");
  const [q, ask] = useState<Question>(),
    [feedback, grade] = useState<Feedback>(),
    [choice, answer] = useState("");
  const [attempts, update] = useState<Attempt[]>([]),
    [persist, save] = useState(false),
    [confirm, erase] = useState(false);
  const [busy, wait] = useState(false),
    [error, fail] = useState(""),
    [end, done] = useState(false);
  useEffect(() => {
    read<Catalog>("library")
      .then(load)
      .catch(() => fail("知识库暂不可用"));
    try {
      const raw = localStorage.getItem(progressKey);
      if (raw !== null) {
        save(true);
        update(restore(raw));
      }
    } catch {
      fail("当前浏览器无法保存进度");
    }
  }, []);
  if (!catalog) return <Empty>{error || "正在读取知识库…"}</Empty>;
  const c = catalog,
    node = c.nodes.find((n) => n.id === id) ?? c.nodes[0];
  const lookup = (id: string) => c.nodes.find((n) => n.id === id)!.title;
  const name = (id: string) => c.types.find((t) => t.id === id)!.name;
  const list = c.nodes.filter(
    (n) =>
      (!kind || n.type_id === kind) &&
      [n.claim, n.title, n.scope, n.signal, name(n.type_id)]
        .join(" ")
        .includes(query.trim()),
  );
  const history = attempts.filter(
    (a) =>
      a.edition === c.version &&
      a.node === node.id &&
      a.revision === node.revision,
  );
  const open = (key: string) => {
    choose(key);
    ask(undefined);
    done(false);
    search("");
    filter("");
    fail("");
  };
  function remember(a: Attempt[], active: boolean) {
    try {
      if (active) localStorage.setItem(progressKey, JSON.stringify(a));
      else localStorage.removeItem(progressKey);
      save(active);
    } catch {
      fail("无法修改浏览器记录，请检查本地存储权限。");
    }
  }
  async function next() {
    wait(true);
    fail("");
    grade(undefined);
    answer("");
    ask(undefined);
    try {
      const r = await fetch(practiceURL(node, c.version, attempts));
      if (r.status === 204) {
        done(true);
        return;
      }
      if (!r.ok) throw Error();
      const item: Question = await r.json();
      if (item.node_id !== node.id) throw Error();
      ask(item);
    } catch {
      fail("加载练习失败，请重试");
    } finally {
      wait(false);
    }
  }
  async function submit() {
    if (!q || !choice || busy || feedback) return;
    wait(true);
    fail("");
    try {
      const f = await read<Feedback>(
        "grade?" + new URLSearchParams({ question: q.id, choice }),
      );
      if (f.question_id !== q.id) throw Error();
      grade(f);
      const a = attempts.concat({
        edition: c.version,
        node: node.id,
        revision: node.revision,
        match: q.match_id,
        choice,
        correct: f.correct,
      });
      update(a);
      if (persist) remember(a, true);
    } catch {
      fail("这道题无法核对，请重新出题。");
    } finally {
      wait(false);
    }
  }
  const link = match.events.find(
    (e) => node.id === "order-state" && e.kind === "build_order",
  );
  const top = (
    <Row wrap>
      <GraduationCap size={22} />
      <Text bold size="xl">
        知识学院
      </Text>
      <Chip tone="gold">合成教学</Chip>
      <Text tone="quiet" size="sm">
        {c.version} · {c.nodes.length} 篇词条 · {c.types.length} 类知识
      </Text>
      <Space />
      <Button
        label="在此设备记住进度"
        active={persist}
        onClick={() => remember(attempts, !persist)}
        size="sm"
      >
        {persist ? "已开启本地保存" : "在此设备记住进度"}
      </Button>
      <Button size="sm" label="学习记录" onClick={() => erase(true)} />
    </Row>
  );
  const head = (
    <Stack gap={16}>
      <Text tone="quiet">
        {name(node.type_id)} · {node.level.split(".").pop()} · 修订{" "}
        {node.revision}
      </Text>
      <Text size="xl" bold>
        {node.title}
      </Text>
    </Stack>
  );
  return (
    <Stack pad={14} gap={18}>
      {top}
      {error && <Text tone="red">{error}</Text>}
      {confirm && (
        <Dialog title="本地学习记录" close={() => erase(false)}>
          <Text tone="quiet">
            只保存版本、题目来源、选项与对错。关闭本地保存会移除设备记录，本次学习可继续。
          </Text>
          {attempts.map((a, i) => (
            <Text key={i}>
              {c.nodes.find((n) => n.id === a.node)?.title ?? a.node} ·{" "}
              {a.edition} · r{a.revision} · {a.correct ? "通过" : "待复习"}
            </Text>
          ))}
          {!attempts.length && <Text>暂无练习记录</Text>}
          <Button
            variant="frame"
            label="清空进度并关闭保存"
            onClick={() => {
              update([]);
              remember([], false);
              erase(false);
              open(id);
            }}
          />
        </Dialog>
      )}
      {q ? (
        <Panel pad={24}>
          <Stack gap={18}>
            <Row wrap>
              <Chip tone="brand">异局练习</Chip>
              <Chip>{q.perspective}</Chip>
              <Text mono>{clock(q.cutoff_ms)}</Text>
              <Space />
              <Button
                label="退出练习"
                onClick={() => open(id)}
                disabled={busy}
              />
            </Row>
            <Text size="xl" bold>
              {q.prompt}
            </Text>
            {q.choices.map((o) => (
              <Panel
                key={o.id}
                active={o.id === choice}
                onClick={() => {
                  if (!feedback && !busy) answer(o.id);
                }}
                label={"选项 " + o.id}
              >
                <Row>
                  <Chip
                    tone={
                      feedback && feedback.answer_id === o.id
                        ? "brand"
                        : "quiet"
                    }
                  >
                    {o.id}
                  </Chip>
                  <Text>{o.text}</Text>
                </Row>
              </Panel>
            ))}
            {feedback ? (
              <>
                <Rule />
                <Text tone={feedback.correct ? "brand" : "gold"} size="lg" bold>
                  {feedback.correct ? "判断正确" : "再看一次证据"} · 参考选择{" "}
                  {feedback.answer_id}
                </Text>
                <Text>{feedback.explanation}</Text>
                <Text tone="quiet">后续观测 · {feedback.afterward}</Text>
                <Button
                  label="换一局练习"
                  variant="solid"
                  disabled={busy}
                  onClick={next}
                />
              </>
            ) : (
              <Button
                label="提交判断"
                disabled={busy || !choice}
                onClick={submit}
                variant="solid"
              />
            )}
          </Stack>
        </Panel>
      ) : (
        <>
          <Row wrap>
            <Stack grow>
              <Field
                label="检索知识"
                placeholder="搜索词条、信号与适用条件"
                value={query}
                onChange={search}
              />
            </Stack>
            <Select
              label="知识类型"
              value={kind}
              onChange={filter}
              items={[
                ["", "全部知识类型"],
                ...c.types.map((t) => [t.id, t.name] as const),
              ]}
            />
          </Row>
          <Grid min={250}>
            {list.map((n) => (
              <Panel
                key={n.id}
                active={node.id === n.id}
                onClick={() => {
                  choose(n.id);
                  done(false);
                }}
                label={n.title}
              >
                <Stack gap={8}>
                  <Row>
                    <Text size="sm" tone="brand">
                      {name(n.type_id)}
                    </Text>
                    <Space />
                    <Text size="sm" tone="quiet">
                      {n.address}
                    </Text>
                  </Row>
                  <Text bold>{n.title}</Text>
                </Stack>
              </Panel>
            ))}
          </Grid>
          {!list.length && (
            <Empty>
              {c.gaps.find((g) => g.type_id === kind)?.reason ??
                "没有匹配的词条"}
            </Empty>
          )}
          {list.includes(node) ? (
            <Panel pad={22}>
              <Stack gap={18}>
                {head}
                <Text size="lg" tone="brand">
                  {node.claim}
                </Text>
                <Grid>
                  <Stack gap={5}>
                    <Text bold>适用条件</Text>
                    <Text tone="quiet">{node.scope}</Text>
                  </Stack>
                  <Stack gap={5}>
                    <Text bold>观察信号</Text>
                    <Text tone="quiet">{node.signal}</Text>
                  </Stack>
                </Grid>
                <Rule />
                <Grid>
                  {[node.positive, node.negative].map((e, i) => (
                    <Stack key={e.match_id}>
                      <Row>
                        <Chip tone={i ? "gold" : "brand"}>
                          {i ? "反例" : "正例"}
                        </Chip>
                        <Text bold>{e.observation}</Text>
                      </Row>
                      <Text tone="quiet">{e.explanation}</Text>
                    </Stack>
                  ))}
                </Grid>
                <Row wrap>
                  {node.prerequisites.map((k) => (
                    <Button
                      key={k}
                      label={"先修 · " + lookup(k)}
                      variant="frame"
                      onClick={() => open(k)}
                    />
                  ))}
                  {node.related.map((k) => (
                    <Button
                      key={k}
                      label={"关联 · " + lookup(k)}
                      variant="frame"
                      onClick={() => open(k)}
                    />
                  ))}
                  {link && (
                    <Button
                      label="回到本局建造指令"
                      onClick={() => review(link)}
                    >
                      <ArrowRight size={16} />
                      本局对照 · {clock(link.atMs)}
                    </Button>
                  )}
                </Row>
                <Rule />
                <Row wrap>
                  <Text tone="quiet">
                    本版已练 {history.length} / {node.practice_count} · 正确{" "}
                    {history.filter((a) => a.correct).length}
                  </Text>
                  <Space />
                  {end ? (
                    <Chip tone="brand">已完成全部异局练习</Chip>
                  ) : (
                    <Button
                      label="开始异局练习"
                      variant="solid"
                      onClick={next}
                      disabled={busy}
                    >
                      <BookOpenCheck size={16} />
                      开始异局练习
                    </Button>
                  )}
                </Row>
              </Stack>
            </Panel>
          ) : (
            !!list.length && (
              <Text tone="quiet">选择一篇词条查看判断依据。</Text>
            )
          )}
          <Disclosure title={"覆盖缺口 · " + c.gaps.length + " 类"}>
            <Stack>
              {c.gaps.map((g) => (
                <Text key={g.type_id} tone="quiet">
                  {g.reason}
                </Text>
              ))}
            </Stack>
          </Disclosure>
        </>
      )}
    </Stack>
  );
}
