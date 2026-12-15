import { parseTime, type EventPoint, type Match } from "./data";

export const emptyFilters = {
  from: "",
  to: "",
  position: "",
  region: "",
  evidence: "",
  kind: "",
  minimum: "",
  maximum: "",
};
export type EventCriteria = typeof emptyFilters;

// Keep an open end unbounded. Observations can cover less time than the
// original event index, so limiting it to the replay slider would hide rows.
export function filterBounds(value: EventCriteria) {
  const from = value.from.trim() ? parseTime(value.from) : -Infinity;
  const to = value.to.trim() ? parseTime(value.to) : Infinity;
  if (from == null || to == null)
    return { error: "请用分:秒、分:秒.毫秒或整数毫秒填写比赛时钟。" };
  if (from > to) return { error: "起始时刻不能晚于结束时刻。" };
  const minimum =
    value.minimum && value.minimum !== "unknown"
      ? Number(value.minimum)
      : -Infinity;
  const maximum = value.maximum ? Number(value.maximum) : Infinity;
  if (minimum > maximum) return { error: "最低分不能高于最高分。" };
  return { from, to, minimum, maximum };
}

export function eventMap(match: Match) {
  const map = match.source === "commands" ? match.initialTerrain : match.map;
  if (
    map &&
    Number.isSafeInteger(map.width) &&
    map.width > 0 &&
    Number.isSafeInteger(map.height) &&
    map.height > 0
  )
    return map;
}

function location(match: Match, event: EventPoint) {
  const orders = match.source === "commands";
  const x = orders ? event.orderX : event.x;
  const y = orders ? event.orderY : event.y;
  if (
    x == null ||
    y == null ||
    !Number.isFinite(x) ||
    !Number.isFinite(y) ||
    x < 0 ||
    y < 0
  )
    return { position: "missing" };
  const position = orders
    ? "order"
    : match.source === "demo"
      ? "demo"
      : "observed";
  const map = eventMap(match);
  if (!map) return { position };
  if (x >= map.width || y >= map.height)
    return orders ? { position, region: "outside" } : { position: "missing" };
  const region =
    (x < map.width / 2 ? "low" : "high") +
    "-" +
    (y < map.height / 2 ? "low" : "high");
  return { position, region };
}

export function evidenceSource(match: Match, event: EventPoint) {
  if (match.source === "demo") return "demo";
  if (event.report === true) return "report";
  if (event.report === false) return "pattern";
  return "unknown";
}

export function filterEvents(
  match: Match,
  events: EventPoint[],
  value: EventCriteria,
) {
  const bounds = filterBounds(value);
  if ("error" in bounds) return [];
  const checkTime = bounds.from !== -Infinity || bounds.to !== Infinity;
  return events.filter((event) => {
    if (checkTime) {
      // Both boundaries are inclusive, even for a single instantaneous point.
      if (!(event.atMs <= bounds.to && event.endMs >= bounds.from))
        return false;
    }
    if (value.kind && event.kind !== value.kind) return false;
    if (value.evidence && evidenceSource(match, event) !== value.evidence)
      return false;
    if (value.position || value.region) {
      const { position, region } = location(match, event);
      if (value.position && position !== value.position) return false;
      if (value.region && region !== value.region) return false;
    }
    if (value.minimum === "unknown") return !Number.isFinite(event.priority);
    if (!value.minimum && !value.maximum) return true;
    return (
      Number.isFinite(event.priority) &&
      event.priority >= bounds.minimum &&
      event.priority <= bounds.maximum
    );
  });
}
