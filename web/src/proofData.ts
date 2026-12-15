import { preciseClock, type EventPoint, type Match } from "./data";
import { sourceRow, type ReviewRef } from "./review";

type ProofRef = ReviewRef | { Source: "frame"; Row: number; At: number };
type Coordinates = { X: number | null; Y: number | null };
type Site = Coordinates & {
  ID: number;
  Master: number;
  Row: number;
  Task: number;
  Work: number | null;
};
type Observation = {
  At: number;
  Side: number;
  Window: number;
  Wood: number | null;
  MaxPopRaw: number | null;
  Military: number | null;
  Sites?: Site[];
};
type SourceEvent = ReviewRef &
  Coordinates & {
    Side: number;
    Kind: string;
    Tag: string;
    Entity: number;
    Object: number;
    Tech: number;
    Units?: number[];
    BuildingID?: number;
    ByteOffset?: number;
    ByteLength?: number;
  };
export type ProofRow = {
  Ref: ProofRef;
  Frame?: Observation;
  Site?: Site;
  Life?: {
    ID: number;
    Row: number;
    Side: number;
    Created: number;
    Deleted: number;
  };
  Event?: SourceEvent;
};
export type ProofPage = {
  match: string;
  source: "commands" | "sage";
  rules: string;
  view: string;
  point: {
    ID: string;
    Side: number;
    Start: number;
    End: number;
    Kind: string;
    Priority: number;
    Evidence: ProofRef[];
  };
  evidence: ProofRow[];
  context: ProofRow[];
};

function sameRef(a: ProofRef, b: ProofRef) {
  return a.Source === b.Source && a.Row === b.Row && a.At === b.At;
}

function validRow(row: ProofRow, side: number) {
  const { Ref: r, Event: e, Site: s, Frame: f, Life: l } = row;
  if (
    !Number.isSafeInteger(r.At) ||
    r.At < 0 ||
    !Number.isSafeInteger(r.Row) ||
    r.Row < (r.Source === "frame" ? 0 : 1) ||
    [e, s, f, l].filter(Boolean).length !== 1
  )
    return false;
  switch (r.Source) {
    case "frame":
      return f && f.Window === r.Row && f.At === r.At && f.Side === side;
    case "entities":
      return s
        ? s.Row === r.Row
        : l &&
            l.Row === r.Row &&
            l.Deleted === r.At &&
            l.Created >= 0 &&
            l.Created <= l.Deleted &&
            l.Side === side;
    case "events":
    case "commands":
      return e && sameRef(e, r) && (r.Source === "events" || e.Side === side);
    default:
      return false;
  }
}

// Early construction rows can predate the candidate. Later observations
// belong only in the separately marked comparison window.
export function proofMatches(page: ProofPage, m: Match, p: EventPoint) {
  const c = page.point;
  const valid = (row: ProofRow) =>
    (page.source !== "commands" || row.Ref.Source === "commands") &&
    validRow(row, c.Side);
  return (
    p.report === true &&
    page.match === m.id &&
    page.source === m.source &&
    page.view === "spectator" &&
    page.rules === "de-observations-v4" &&
    c.ID === p.id &&
    c.Kind === p.kind &&
    c.Side === p.side &&
    c.Start === p.atMs &&
    c.End === p.endMs &&
    c.Priority === p.priority &&
    Array.isArray(page.evidence) &&
    Array.isArray(page.context) &&
    page.evidence.length > 0 &&
    page.evidence.length === c.Evidence.length &&
    page.evidence.every(
      (row, i) =>
        sameRef(row.Ref, c.Evidence[i]) &&
        row.Ref.At <= c.End &&
        (!row.Site || row.Ref.At === c.Start) &&
        valid(row),
    ) &&
    page.context.every((row) => {
      const t = row.Ref.At;
      return (
        (t < c.Start || t > c.End) &&
        t >= c.Start - 5000 &&
        t <= c.End + 5000 &&
        !c.Evidence.some((r) => sameRef(r, row.Ref)) &&
        (row.Frame || row.Event?.Side === c.Side) &&
        valid(row)
      );
    })
  );
}

export function proofAddress(ref: ProofRef) {
  return ref.Source === "frame" ? "观测窗口 " + ref.Row : sourceRow(ref);
}

// The report can include the immediately preceding observation, even if
// the candidate begins later. It bounds attempts to extend the claim.
export function earlierWindow(page: ProofPage) {
  if (page.point.Kind !== "dual_range") return;
  return page.evidence.find(
    ({ Frame: f }) =>
      f && f.At < page.point.Start && (f.Sites?.length ?? 0) < 2,
  );
}

function location({ X, Y }: Coordinates, label: string) {
  return X != null && Y != null ? " · " + label + " " + X + ", " + Y : "";
}

export function proofReading(row: ProofRow, kind: string): string {
  const { Event: e, Site: s, Life: l, Frame: f } = row;
  if (s) {
    const task =
      s.Task >= 0 ? " · 任务 " + s.Task + " · 进度原值 " + (s.Work ?? "—") : "";
    return (
      "已建成建筑 " + s.ID + " · 类型 " + s.Master + task + location(s, "位置")
    );
  }
  if (l)
    return (
      "对象 " +
      l.ID +
      " · 创建 " +
      preciseClock(l.Created) +
      " · 移除 " +
      preciseClock(l.Deleted)
    );
  if (f) {
    switch (kind) {
      case "wood_low":
        return "木材 " + (f.Wood ?? "—");
      case "maxpop_zero":
        return "maxPop 原值 " + (f.MaxPopRaw ?? "—");
      case "military_drop":
        return "军事人口 " + (f.Military ?? "—");
      case "dual_range":
        return (
          f.Sites?.map(
            (s) =>
              "靶场 " +
              s.ID +
              " · 任务 " +
              s.Task +
              " · 进度原值 " +
              (s.Work ?? "—") +
              " · entities 第 " +
              s.Row +
              " 行",
          ).join(" / ") ?? "未读到符合条件的靶场任务"
        );
      default:
        return "木材 " + (f.Wood ?? "—") + " · 军事人口 " + (f.Military ?? "—");
    }
  }
  if (!e) return "—";
  if (e.Source === "commands") {
    const fields = [e.Kind];
    if (e.BuildingID != null) fields.push("建筑类型 " + e.BuildingID);
    if (e.Kind === "research" && e.ByteLength) fields.push("科技 " + e.Tech);
    if (e.Units?.length) fields.push("对象 " + e.Units.join("、"));
    if (e.ByteLength)
      fields.push(
        "偏移 " + (e.ByteOffset ?? 0) + " · 长度 " + e.ByteLength + " 字节",
      );
    return fields.join(" · ") + location(e, "指令目标");
  }
  const fields = [e.Kind, e.Tag].filter(Boolean);
  if (e.Entity >= 0) fields.push("主体 " + e.Entity);
  if (e.Object >= 0) fields.push("对象 " + e.Object);
  if (e.Kind === "techStatus" && e.Tech >= 0) fields.push("科技 " + e.Tech);
  return fields.join(" · ") + location(e, "记录坐标");
}

// Interpret only the report rules checked above. Counterexamples describe
// conditions to test, never additional events attributed to this match.
type Boundary = {
  reason: string;
  attempt: string;
  execution: string;
  goal: string;
  result: string;
  counterexample: string;
};

export function proofBoundary(kind: string, priority: number): Boundary {
  switch (kind) {
    case "build_order":
    case "research_order": {
      const build = kind === "build_order";
      return {
        reason: build ? "单条建造指令触发复查。" : "单条研究指令触发复查。",
        attempt: build ? "已读到建造指令" : "已读到研究指令",
        execution: build ? "待核开工记录" : "待核研究是否开始",
        goal: build ? "待核建筑是否完工" : "待核科技是否完成",
        result: "缺少后续状态，影响未知",
        counterexample: build
          ? "下令后若取消施工，仅凭目标坐标仍会误判完工。"
          : "研究若被取消，指令仍在，科技却可能未生效。",
      };
    }
    case "cancel_build":
      return {
        reason: "开工、取消指令和短时对象移除三条记录可对读。",
        attempt: "有取消施工指令",
        execution: "有开工与移除记录",
        goal: "未证实建筑完工",
        result: "对象已移除，原因与代价待核",
        counterexample:
          "若同号对象曾重建，不能把不同代次的开工与移除连起来。请核对创建时刻。",
      };
    case "dual_range":
      return {
        reason:
          priority === 90
            ? "该方首次出现双靶场任务共现，优先复查。"
            : "该方后续再次出现双靶场任务共现。",
        attempt: "未核对生产指令",
        execution: "不同靶场同刻有生产任务",
        goal: "任务共现已观测，出兵待核",
        result: "到场和战果未知",
        counterexample:
          "若两条记录属于同一座靶场，就不能算双靶场。即使任务同时存在，也可能随后取消。",
      };
    case "garrison":
      return {
        reason: "同一单位和建筑的进出记录配对，动机待核。",
        attempt: "下令记录未核对",
        execution: "有驻扎与离开记录",
        goal: "已见进出，战术目标未知",
        result: "是否避损或恢复生产待核",
        counterexample: "若离开时建筑编号不同，两条记录不能组成这次进出。",
      };
    case "tower_observed":
      return {
        reason: "本方首次观测到该编号的已建成瞭望塔。",
        attempt: "建造指令待核",
        execution: "观测到已建成建筑",
        goal: "建筑已存在，完工时刻待核",
        result: "压制或防守效果未知",
        counterexample:
          "若更早观测缺失，第一次看到建筑的时间可能晚于实际完工。",
      };
    case "wood_low":
      return observation(
        "木材库存低于 25。",
        "木材偏低",
        "刚支付建造费用也可能使库存降低，需核对支出与采集。",
      );
    case "maxpop_zero":
      return observation(
        "maxPop 字段为零，语义待核。",
        "maxPop 原值为零",
        "若该字段没有记录剩余人口空间，零值便不能证明卡人口。",
      );
    case "military_drop":
      return observation(
        "相邻观测军事人口下降至少 3。",
        "观测到军事人口下降",
        "若单位归属改变，军事人口也可能下降。需核对对象变动与死亡记录。",
      );
    case "unclassified":
      return {
        reason: "30 秒内的剩余指令仅供检索，尚未命名为战术。",
        attempt: "保留原指令，意图待核",
        execution: "未核实",
        goal: "未识别目标",
        result: "未知",
        counterexample:
          "即使指令集中在同一窗口，也可能针对不同对象。需逐行核对归属与目标。",
      };
    default:
      return {
        reason: "该类型的复查依据待核。",
        attempt: "待核",
        execution: "待核",
        goal: "待核",
        result: "未知",
        counterexample: "该类型尚未整理反例，请先核对原始引用。",
      };
  }
}

function observation(
  reason: string,
  execution: string,
  counterexample: string,
): Boundary {
  return {
    reason,
    attempt: "未关联指令",
    execution: execution + "，具体行动待核",
    goal: "未识别战术目标",
    result: "成因与影响待核",
    counterexample,
  };
}
