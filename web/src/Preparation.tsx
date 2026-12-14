import { useEffect, useState, useRef } from "react";
import { GitBranch, Users, Compass, Undo2, Target, Flag } from "lucide-react";
import {
  Row,
  Stack,
  Button,
  Panel,
  Text,
  Chip,
  Grid,
  Rule,
  Select,
  Space,
  Empty,
  Field,
  Disclosure,
  Dialog,
} from "./ui";
import { Sketch } from "./ui/sketch";
import {
  evaluate,
  revise,
  toggle,
  moves,
  roles,
  signals,
  strategies,
  type Plan,
  type Game,
  type Scenario,
  type Position,
} from "./planning";

const items = (options: string[]) => options.map((x) => [x, x] as const);
export function Preparation() {
  const [s, accept] = useState<Scenario>(),
    [draft, set] = useState<Plan>(),
    [error, fail] = useState("");
  const [busy, wait] = useState(true),
    [active, choose] = useState(0),
    [reset, confirm] = useState<number>();
  const [notes, note] = useState<Record<string, string>>({});
  const [points, position] = useState<Record<string, Record<string, Position>>>(
    {},
  );
  const pending = useRef<AbortController | null>(null);
  async function run(op: string, input: Plan | number) {
    pending.current?.abort();
    const ac = new AbortController();
    pending.current = ac;
    wait(true);
    fail("");
    try {
      const data = await evaluate(op, input, ac.signal);
      if (!ac.signal.aborted) {
        accept(data);
        set(data.plan);
        if (op === "new") {
          position({});
          note({});
          choose(0);
        }
        if (op === "undo") {
          const n = data.plan.games.length;
          position((old) =>
            Object.fromEntries(
              Object.entries(old).filter(([k]) => +k.split("/")[0] <= n),
            ),
          );
        }
      }
    } catch (e) {
      if (!ac.signal.aborted) fail(e instanceof Error ? e.message : "校验失败");
    } finally {
      if (!ac.signal.aborted) wait(false);
    }
  }
  useEffect(() => {
    run("new", 3);
    return () => pending.current?.abort();
  }, []);
  if (!draft || !s)
    return (
      <Empty>
        {error || "准备对局…"}
        {error && <Button label="重试" onClick={() => run("new", 3)} />}
      </Empty>
    );
  const p = draft,
    r = s.result,
    g = p.games.at(-1)!,
    locked = p.games.length > 1 || r.finished;
  const dirty = draft !== s.plan;
  const edit = (change: (p: Plan, g: Game) => void, instant = false) => {
    if (r.finished || busy) return;
    const q = revise(p, change);
    set(q);
    fail("");
    if (instant) run("evaluate", q);
  };
  const score = r.usWins + r.themWins;
  const branchKey = [p.games.length, g.map, g.strategy, g.observation].join(
    "/",
  );
  const pos = points[branchKey] ?? {};
  const params = [
    ["noRepeatMaps", "地图禁重"],
    ["noRepeatCivs", "队内文明跨局禁重"],
    ["allowMirror", "允许镜像"],
  ] as const;
  return (
    <Stack pad={12} gap={16}>
      <Row wrap>
        <Compass size={21} />
        <Text bold size="xl">
          备战沙盘
        </Text>
        <Chip tone="gold">假设推演</Chip>
        <Space />
        <Chip tone="blue">我方 {r.usWins}</Chip>
        <Text bold>对</Text>
        <Chip tone="red">{r.themWins} 对方</Chip>
        <Button
          label="撤销上一局"
          variant="frame"
          disabled={!score || busy || dirty}
          onClick={() => run("undo", p)}
        >
          <Undo2 size={16} />
          撤销上一局
        </Button>
      </Row>
      <Panel>
        <Stack>
          <Row wrap>
            <Users size={17} />
            {[1, 2, 3, 4].map((n) => (
              <Button
                key={n}
                active={p.size === n}
                label={n + "v" + n}
                disabled={busy}
                onClick={() => confirm(n)}
              />
            ))}
            <Space />
            <Chip>{"BO" + p.bestOf}</Chip>
            {!locked && (
              <Select
                label="系列赛局制"
                items={["1", "3", "5", "7"].map((x) => [x, "BO" + x])}
                value={String(p.bestOf)}
                onChange={(v) =>
                  edit((p) => {
                    p.bestOf = +v;
                  }, true)
                }
              />
            )}
            <Button
              label="新建系列赛"
              variant="frame"
              onClick={() => confirm(p.size)}
            />
          </Row>
          {!locked && (
            <Disclosure title="赛制选项与禁选池">
              <Stack>
                <Row wrap>
                  {params.map(([key, label]) => (
                    <Button
                      key={key}
                      variant="frame"
                      active={p[key]}
                      label={label}
                      onClick={() =>
                        edit((p) => {
                          p[key] = !p[key];
                        })
                      }
                    />
                  ))}
                </Row>
                {(["bannedMaps", "bannedCivs"] as const).map((key) => (
                  <Stack key={key}>
                    <Text tone="quiet">
                      {key === "bannedMaps" ? "禁用地图" : "禁用文明"} ·
                      选中即禁用
                    </Text>
                    <Row wrap gap={6}>
                      {(key === "bannedMaps" ? p.maps : p.civs).map((x) => (
                        <Button
                          key={x}
                          size="sm"
                          label={x}
                          active={p[key].includes(x)}
                          onClick={() =>
                            edit((p) => {
                              p[key] = toggle(p[key], x);
                            })
                          }
                        />
                      ))}
                    </Row>
                  </Stack>
                ))}
              </Stack>
            </Disclosure>
          )}
          {score > 0 && (
            <Row wrap>
              {p.games
                .filter((game) => game.winner)
                .map((game, i) => (
                  <Chip key={i} tone={game.winner === "us" ? "blue" : "red"}>
                    第 {i + 1} 局 · {game.map} ·{" "}
                    {game.winner === "us" ? "我方" : "对方"}胜
                  </Chip>
                ))}
            </Row>
          )}
        </Stack>
      </Panel>
      {reset && (
        <Dialog title="新建系列赛" close={() => confirm(undefined)}>
          <Text>
            切换为 {reset}v{reset}{" "}
            并清空当前比分、路线和手写观察。原始录像不受影响。
          </Text>
          <Button
            variant="solid"
            label="确认新建"
            onClick={() => {
              run("new", reset);
              confirm(undefined);
            }}
          />
        </Dialog>
      )}
      {r.finished ? (
        <Panel pad={28}>
          <Stack>
            <Flag />
            <Text size="xl" bold>
              系列赛已结束 · {r.winner === "us" ? "我方" : "对方"}获胜
            </Text>
            <Text tone="quiet">比分来自手工记录，可以撤销上一局重新推演。</Text>
          </Stack>
        </Panel>
      ) : (
        <>
          <Row wrap>
            <Text bold size="lg">
              第 {p.games.length} 局
            </Text>
            <Select
              label="本局地图"
              value={g.map}
              items={items(p.maps)}
              onChange={(v) =>
                edit((_, g) => {
                  g.map = v;
                }, true)
              }
            />
            <Select
              label="我方战略"
              value={g.strategy}
              items={strategies}
              onChange={(v) =>
                edit((_, g) => {
                  g.strategy = v;
                }, true)
              }
            />
            <Select
              label="对方动向"
              value={g.observation}
              items={signals}
              onChange={(v) =>
                edit((_, g) => {
                  g.observation = v;
                }, true)
              }
            />
            <Space />
            <Text size="sm" tone="quiet">
              分支互斥 · 路线示意 · 未计算胜率
            </Text>
          </Row>
          {error && (
            <Panel>
              <Text tone="red" bold>
                {error}
              </Text>
            </Panel>
          )}
          <Disclosure title="双方阵容、文明、职责与资源预算">
            <Stack gap={16}>
              <Text tone="quiet">
                每方指定一名指挥。预算与投入使用抽象点数，每人独立结算。对方阵容只用于规则校验。
              </Text>
              {(["us", "them"] as const).map((team) => (
                <Stack key={team}>
                  <Text tone={team === "us" ? "blue" : "red"} bold>
                    {team === "us" ? "我方" : "对方假设"}
                  </Text>
                  <Grid min={260}>
                    {g[team].map((seat, i) => {
                      const label = (team === "us" ? "我方" : "对方") + (i + 1);
                      return (
                        <Panel key={i}>
                          <Stack>
                            <Text tone="quiet" size="sm">
                              {label} · 代号
                            </Text>
                            <Field
                              label={label + "代号"}
                              value={seat.name}
                              onChange={(v) =>
                                edit((_, g) => {
                                  g[team][i].name = v;
                                })
                              }
                            />
                            <Row wrap>
                              <Select
                                label={label + "文明"}
                                value={seat.civ}
                                items={items(p.civs)}
                                onChange={(v) =>
                                  edit((_, g) => {
                                    g[team][i].civ = v;
                                  })
                                }
                              />
                              <Select
                                label={label + "角色"}
                                value={seat.role}
                                items={roles}
                                onChange={(v) =>
                                  edit((_, g) => {
                                    g[team][i].role = v;
                                  })
                                }
                              />
                            </Row>
                            <Row>
                              {(["budget", "spend"] as const).map((key) => (
                                <Stack grow gap={5} key={key}>
                                  <Text size="sm" tone="quiet">
                                    {key === "budget" ? "预算" : "投入"}
                                  </Text>
                                  <Field
                                    label={
                                      label +
                                      (key === "budget" ? "预算" : "投入")
                                    }
                                    value={String(seat[key] || "")}
                                    onChange={(v) => {
                                      if (/^\d{0,6}$/.test(v))
                                        edit((_, g) => {
                                          g[team][i][key] = Number(v);
                                        });
                                    }}
                                  />
                                </Stack>
                              ))}
                            </Row>
                            <Text tone="quiet" size="sm">
                              观察记录 · 仅留在当前页面
                            </Text>
                            <Field
                              label={label + "观察"}
                              value={notes[seat.name] ?? ""}
                              placeholder="对局、时间、风格与反例"
                              onChange={(v) =>
                                note({ ...notes, [seat.name]: v })
                              }
                            />
                          </Stack>
                        </Panel>
                      );
                    })}
                  </Grid>
                </Stack>
              ))}
            </Stack>
          </Disclosure>
          {dirty && (
            <Row wrap>
              <Text tone="gold">更改尚未通过校验，战术卡已暂停显示。</Text>
              <Space />
              <Button
                label="放弃更改"
                disabled={busy}
                onClick={() => {
                  set(s.plan);
                  fail("");
                }}
              />
              <Button
                label="校验预案"
                variant="solid"
                onClick={() => run("evaluate", p)}
                disabled={busy}
              />
            </Row>
          )}
          {!dirty && (
            <>
              <Grid min={440}>
                <Panel>
                  <Stack>
                    <Row wrap>
                      <Target size={17} />
                      <Text bold>协同路线</Text>
                      <Space />
                      <Button
                        size="sm"
                        label="重置路线"
                        onClick={() => position({ ...points, [branchKey]: {} })}
                      />
                    </Row>
                    <Sketch
                      routes={moves(g, pos)}
                      other={g.them.map((a) => a.name)}
                      active={active}
                      choose={choose}
                      place={(target) =>
                        position({
                          ...points,
                          [branchKey]: { ...pos, [String(active)]: target },
                        })
                      }
                    />
                    <Row wrap gap={5}>
                      {g.us.map((seat, i) => (
                        <Button
                          key={i}
                          label={seat.name}
                          active={active === i}
                          onClick={() => choose(i)}
                        />
                      ))}
                    </Row>
                    <Text tone="quiet" size="sm">
                      选人后点图调整本分支目标。站位为示意，不代表地图实况或可达性。
                    </Text>
                  </Stack>
                </Panel>
                <Panel>
                  <Stack gap={14}>
                    <Row>
                      <GitBranch size={17} />
                      <Text bold>观察到什么，就走哪条分支</Text>
                    </Row>
                    <Text tone="quiet">{r.goal}</Text>
                    {signals.map(([key, label]) => (
                      <Panel
                        pad={12}
                        active={key === g.observation}
                        key={key}
                        onClick={() =>
                          edit((_, g) => {
                            g.observation = key;
                          }, true)
                        }
                        label={label}
                      >
                        <Stack gap={5}>
                          <Row>
                            <Text
                              bold
                              tone={key === g.observation ? "brand" : "normal"}
                            >
                              {label}
                            </Text>
                            <Space />
                            {key === g.observation && (
                              <Chip tone="brand">当前预案</Chip>
                            )}
                          </Row>
                          <Text>{s.branches[key].branch}</Text>
                          {key === g.observation && (
                            <Text tone="gold" size="sm">
                              停止条件 · {s.branches[key].stop}
                            </Text>
                          )}
                        </Stack>
                      </Panel>
                    ))}
                  </Stack>
                </Panel>
              </Grid>
              <Text bold size="lg">
                赛前分工
              </Text>
              <Grid min={240}>
                {r.cards.map((c, i) => (
                  <Panel key={c.name}>
                    <Stack>
                      <Row>
                        <Chip tone="blue">{c.name}</Chip>
                        <Text bold>{g.us[i].civ}</Text>
                        <Space />
                        <Text tone="quiet">
                          {roles.find((x) => x[0] === c.role)?.[1]}
                        </Text>
                      </Row>
                      <Text>{c.action}</Text>
                      <Rule />
                      <Text tone="brand" size="sm">
                        预留 {c.remaining} 点 · 已分配 {g.us[i].spend} 点
                      </Text>
                    </Stack>
                  </Panel>
                ))}
              </Grid>
              {r.changes.map((x, i) => (
                <Text tone="quiet" key={i}>
                  {x}
                </Text>
              ))}
              {r.warnings.map((x, i) => (
                <Text tone="gold" key={i}>
                  {x}
                </Text>
              ))}
              <Row wrap>
                <Text tone="quiet">
                  局间调整会保留比分，撤销会丢弃当前未开局的草稿。
                </Text>
                <Space />
                <Button
                  label="记录我方胜"
                  variant="solid"
                  disabled={busy}
                  onClick={() => run("us", p)}
                />
                <Button
                  label="记录对方胜"
                  variant="frame"
                  disabled={busy}
                  onClick={() => run("them", p)}
                />
              </Row>
            </>
          )}
        </>
      )}
    </Stack>
  );
}
