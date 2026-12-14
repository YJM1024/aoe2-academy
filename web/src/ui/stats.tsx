import {
  Apple,
  Trees,
  Coins,
  Mountain,
  Users,
  Pickaxe,
  Swords,
} from "lucide-react";
import { Chip, Text, Row, Stack, Space } from "./index";
import type { Match, Reading } from "../data";
export function Scores({
  players,
  values,
  detail = false,
}: {
  players: Match["players"];
  values: Reading[];
  detail?: boolean;
}) {
  return (
    <div
      className={detail ? "" : "scoreline"}
      style={{ overflowX: "auto", flexShrink: 0 }}
    >
      <Stack gap={6} pad={12}>
        {players.map(({ name, id }) => {
          const v = values.find((z) => z.id === id),
            tone = id === 1 ? "blue" : id === 2 ? "red" : "gold";
          const metrics = [
            ["pop", "人口", Users, "#d2dae4"],
            ["eco", "村民", Pickaxe, "#a7ccff"],
            ["army", "军事", Swords, "#d2dae4"],
            ["food", "食物", Apple, "#ff907d"],
            ["wood", "木材", Trees, "#81d8a4"],
            ["gold", "黄金", Coins, "#eec277"],
            ["stone", "石料", Mountain, "#c3ced9"],
          ] as const;
          return (
            <Row key={id} wrap={detail} gap={detail ? 16 : 12}>
              <Chip tone={tone}>◆ {name}</Chip>
              <span style={{ whiteSpace: "nowrap", flexShrink: 0 }}>
                <Text size="sm" tone="quiet">
                  {["黑暗时代", "封建时代", "城堡时代", "帝王时代"][
                    v?.age ?? -1
                  ] ?? "时代未知"}
                </Text>
              </span>
              {!detail && <Space />}
              {metrics.map(([k, title, Icon, color]) => (
                <span
                  className={
                    ["food", "wood", "gold", "stone"].includes(k)
                      ? "stock"
                      : "total"
                  }
                  title={title}
                  aria-label={title}
                  key={k}
                  style={{
                    display: "flex",
                    flexShrink: 0,
                    alignItems: "center",
                    gap: 5,
                    minWidth: detail ? 94 : 47,
                  }}
                >
                  <Icon size={15} color={color} />
                  {detail && title}
                  <Text mono>{v?.[k] == null ? "—" : Math.floor(v[k]!)}</Text>
                </span>
              ))}
            </Row>
          );
        })}
      </Stack>
    </div>
  );
}
