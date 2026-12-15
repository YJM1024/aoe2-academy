import { useState } from "react";
import { parseTime, preciseClock, type Frame, type Match } from "./data";
import { Button, Field, Row, Rule, Scroll, Space, Stack, Text } from "./ui";

export function ArchivePanel({
  match,
  frame,
  jump,
}: {
  match: Match;
  frame?: Frame;
  jump: (time: number) => void;
}) {
  const [input, setInput] = useState("");
  const { firstMs, lastMs } = match;
  const ms = parseTime(input);
  const inRange = ms != null && ms >= firstMs && ms <= lastMs;
  const submit = () => {
    if (inRange) jump(ms);
  };
  const counts = new Map<number, number>();
  for (const e of frame?.entities ?? [])
    counts.set(e.ownerId, (counts.get(e.ownerId) ?? 0) + 1);
  return (
    <Scroll>
      <Stack pad={16} gap={16}>
        <Stack gap={8}>
          <Text bold size="lg">
            观测范围
          </Text>
          <Text mono tone="brand">
            {preciseClock(firstMs)} – {preciseClock(lastMs)}
          </Text>
          {lastMs > firstMs ? (
            <>
              <Row gap={8}>
                <Field
                  label="定位时间"
                  placeholder="分:秒.毫秒 或 毫秒数"
                  value={input}
                  onChange={setInput}
                  onSubmit={submit}
                />
                <Button
                  label="定位"
                  variant="solid"
                  disabled={!inRange}
                  onClick={submit}
                />
              </Row>
              {input && !inRange && (
                <Text tone="gold" size="sm">
                  {ms == null
                    ? "请输入分:秒.毫秒或整数毫秒。"
                    : "时间超出观测范围。"}
                </Text>
              )}
              <Row gap={8}>
                <Button
                  label="首帧"
                  variant="frame"
                  onClick={() => jump(firstMs)}
                />
                <Button
                  label="末帧"
                  variant="frame"
                  onClick={() => jump(lastMs)}
                />
              </Row>
            </>
          ) : (
            <Text tone="quiet">包内仅有一帧观测。</Text>
          )}
        </Stack>
        {frame && (
          <>
            <Rule />
            <Stack gap={8}>
              <Row>
                <Text bold>本帧实体记录</Text>
                <Space />
                <Text mono tone="brand">
                  {frame.entities.length}
                </Text>
              </Row>
              {[...counts]
                .sort(([a], [b]) => a - b)
                .map(([owner, n]) => (
                  <Row key={owner}>
                    <Text tone="quiet">
                      {owner === 0 ? "中立" : "归属 ID " + owner}
                    </Text>
                    <Space />
                    <Text mono>{n}</Text>
                  </Row>
                ))}
              <Text tone="quiet" size="sm">
                按归属统计实体记录，包含建筑、资源等，不能换算为人口。
              </Text>
            </Stack>
          </>
        )}
        <Rule />
        <Stack gap={8}>
          <Text bold>数据范围</Text>
          {match.map && (
            <Text mono>
              地图 {match.map.width} × {match.map.height}
            </Text>
          )}
          {match.limits.map((limit, i) => (
            <Text key={i} tone="quiet">
              {limit}
            </Text>
          ))}
        </Stack>
      </Stack>
    </Scroll>
  );
}
