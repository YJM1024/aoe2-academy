// 016 r1 · 离线演算。只摘取 contracts 下各例的合成输入，互相独立的场景不共用授权和预算。
(() => {
  "use strict";
  let data;
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const state = () => JSON.parse(JSON.stringify(data));

  // core.fixture、features.inputs 和 variants。源片段已规范化，区间左闭右开。
  const windows = { A17: [5000, 11000], A18: [8000, 14000], A19: [10000, 14000] };
  const R1 = [[0, 6000], [8000, 14000]];
  const R2 = [[4000, 10000], [13000, 17000]];
  const disjoint = [[6000, 8000], [14000, 17000]];
  const cases = {
    base: ["KNOWN", null], disjoint: ["KNOWN", null],
    point: ["UNKNOWN", "CONTINUITY_UNPROVEN"],
    same: ["NOT_APPLICABLE", "DISTINCT_REQUIRED"],
    caption: ["USE_DENIED", "USE_DENIED"], revoked: ["RESTRICTED", "RESTRICTED"]
  };
  const measure = spans => spans.reduce((sum, [a, b]) => sum + b - a, 0);
  function intersect(left, right) {
    const result = [];
    for (const [a, b] of left) for (const [c, d] of right) {
      const start = Math.max(a, c), end = Math.min(b, d);
      if (start < end) result.push([start, end]);
    }
    return result;
  }
  function crop(parallel, manifest) {
    const clipped = intersect(parallel, [windows[manifest]]);
    return { clipped, local_ms: measure(clipped) };
  }
  function define(manifest, source) {
    const [status, reason] = cases[source];
    const known = status === "KNOWN";
    const right = source === "disjoint" ? disjoint : R2;
    data.core = {
      manifest, source, status, reason, window: windows[manifest],
      R1: known ? R1 : null, R2: known ? right : null
    };
    if (!known) {
      data.features = {
        parallel: null, clipped: null, overlap_ms: null, busy_ms: null, facility_ms: null,
        local_ms: null, sameScalar: null, sameSupport: null
      };
      return;
    }
    const parallel = intersect(R1, right);
    const full = measure(parallel), spent = measure(R1) + measure(right);
    const local = crop(parallel, manifest), baseline = crop(parallel, "A17");
    data.features = {
      parallel, overlap_ms: full, busy_ms: spent - full, facility_ms: spent, ...local,
      sameScalar: local.local_ms === baseline.local_ms,
      sameSupport: same(windows[manifest], windows.A17) && same(local.clipped, baseline.clipped)
    };
  }

  // templates.pointRequests、runtime.D04。每次配置变更重新预检，不把预览值算作已交付。
  function plan(enabled, mode, budget) {
    const { status } = data.core;
    const denied = status === "RESTRICTED" || status === "USE_DENIED";
    let detector = "OFF";
    if (denied) detector = "RESTRICTED";
    else if (enabled && mode === "all") {
      if (status === "UNKNOWN") detector = "PENDING";
      else detector = data.features.overlap_ms > 0 ? "SUPPORT" : "REJECT";
    }
    const obligations = denied ? [] : mode === "all" ? ["full", "local"] : [mode];
    if (detector === "SUPPORT") obligations.push("why");
    data.templates = {
      enabled, detector, obligations, intent: denied ? null : "UNKNOWN",
      previewMissing: detector === "SUPPORT" ? ["NET_AND_PLAN", "LOSS_MATCH", "TARGET_AND_TIME"] : [],
      checked: false, basisComplete: null, missing: []
    };
    // 必答集合按登记顺序展示。执行时 F 先证正并行，随后 W 优先级 1 高于 L 的 0。
    const pending = ["full", "why", "local"].filter(q => obligations.includes(q))
      .map(question => ({ full: "F", local: "L", why: "W" })[question]);
    const logical = pending.reduce((n, branch) => n + (branch === "W" ? 1 : 5), 0);
    const shared = pending.includes("F") && pending.includes("L") ? 3 : 0;
    data.plan = {
      mode, budget, required: logical - shared, logical, computed: 0, reuse: 0,
      completed: [], pending, remaining: budget, resume: null, executed: false,
      status: status === "KNOWN" ? "READY" : "BLOCKED"
    };
  }
  function configure(action, value) {
    const { manifest, source } = data.core, { mode, budget, executed } = data.plan;
    const current = { manifest, source, mode, budget, template: data.templates.enabled };
    const options = {
      manifest: Object.keys(windows), source: Object.keys(cases),
      template: [true, false], mode: ["all", "full", "local"], budget: [5, 6, 7, 8]
    };
    if (!options[action].includes(value)) return "输入不在本例范围内，保留原配置。";
    if (current[action] === value) return "配置未改变，保留本次结果。";
    current[action] = value;
    define(current.manifest, current.source);
    plan(current.template, current.mode, current.budget);
    const hint = executed ? "旧计划的执行结果已清除。" : "";
    const message = {
      point: "仅在 5000 ms 同时可见，连续生产时长未知。",
      same: "同一设施不能重复计入，双设施问题不适用。",
      caption: "标题仅供展示，禁止作为计算输入。",
      revoked: "已撤权，停止 D04 读取和执行。",
      disjoint: "完整片段没有重叠，并行量确认为零。"
    };
    return hint + (message[current.source] || "已按新条件重新预检 D04。");
  }
  function compute() {
    const p = data.plan;
    if (p.status === "BLOCKED") return "不能执行 D04。请核查输入资格与连续性。";
    if (p.executed) return "同一计划已处理，未重复计费。";
    p.executed = true;
    while (p.pending.length) {
      const branch = p.pending[0];
      const shared = branch === "L" && p.completed.includes("F") ? 3 : 0;
      const work = (branch === "W" ? 1 : 5) - shared;
      if (work > p.remaining) {
        p.resume = branch === "W" ? "s7" : shared ? "s5" : "s1";
        p.status = "PARTIAL";
        return "预算不足，" + p.pending.join("、") + " 未运行。新计划须从 " + p.resume + " 重核。";
      }
      p.computed += work;
      p.reuse += shared;
      p.remaining -= work;
      p.completed.push(p.pending.shift());
      if (branch === "W") {
        const t = data.templates;
        t.checked = true;
        t.missing = t.previewMissing.slice();
        t.basisComplete = t.missing.length === 0;
      }
    }
    p.status = "COMPLETED";
    return p.completed.includes("W") ? "材料核查完成，三类解释都缺依据，动机仍未知。"
      : p.mode === "all" ? "已完成全窗和局部核算。" : "单问完成，未执行其他问题。";
  }

  // executors.M1 与 runtime.M1 的同一笔模拟调用。争议只影响账，不改已核业务读法。
  const charge = (ordinary, cached, output) => ordinary * 2 + cached + output * 4;
  const hold = charge(120, 40, 30);
  function meter(action) {
    const r = data.run;
    switch (action) {
      case "timeout":
        if (r.sends) return "sM 已发送，不重复派单。";
        r.event = "TIMEOUT_UNKNOWN";
        r.sends++;
        return "sM 超时，受理和费用均未知，保留原预占。";
      case "retry":
        return r.event === "TIMEOUT_UNKNOWN" ? "拒绝重发。先按 sM 查原回执，费用仍未知。"
          : "当前没有允许重发的尝试。";
      case "receipt":
        if (r.event !== "TIMEOUT_UNKNOWN") return "未找到待核的原发送，账目不变。";
        Object.assign(r, {
          event: "COMPLETED", held: 0, posted: charge(120 - 20, 20, 20),
          feeKnown: true, result: "VALIDATED_CANDIDATE", reading: "replace"
        });
        return "迟到回执 rM 与 bM 已核。补损可作候选解释，动机未知。";
      case "repeat":
        if (!r.posted) return "原账单尚未确认。";
        if (r.event === "COMPLETED") r.event = "REPEAT";
        return "原账单 bM 重复到达，未重复扣款。";
      case "dispute":
        if (!["COMPLETED", "REPEAT"].includes(r.event)) return "无新增争议，账目不变。";
        Object.assign(r, { event: "CONFLICT", held: hold - r.posted, feeKnown: false, domainFrozen: true });
        return "同号账单改报 350 MU。冻结新发，保留已结额，等候裁决。";
      case "settle":
        if (!r.domainFrozen) return "没有未结争议，未追加扣款。";
        Object.assign(r, { event: "SETTLED", held: 0, posted: 350, feeKnown: true, domainFrozen: false });
        return "cM 裁决生效，释放争议预占并补记 50 MU。";
    }
  }

  // evolution.monitor。两条反馈指向相同的 r0.why@1、同一问题和 J1。
  function feedback(id) {
    const m = data.monitor;
    if (id !== "e1" && id !== "e2") return "未登记的反馈。";
    m.received++;
    if (m.feedback.includes(id)) return "重复投递，沿用原回执。游标、问题和费用均不变。";
    if (id === "e2" && !m.cursor) return "缺序，先补 e1，再重收 e2。";
    m.feedback.push(id);
    m.cursor++;
    m.events++;
    if (m.findings) return "e2 归入同一问题，独立来源仍只有 J1。";
    Object.assign(m, { findings: 1, independent: 1, work: 1, trigger: "HARD" });
    return "已登记 N26.1，隔离无依据的抢攻解释，未改动生效清单。";
  }

  // release.GP1。计算臂只读正并行量和信号。参考票另按盲键映射，k6 采用裁决 T 的左票。
  const opportunities = [
    [600, ["target", "timing"]], [800, ["target", "timing", "loss"]],
    [1500, ["net", "plan", "target"]], [200, ["net", "plan"]],
    [3000, ["loss", "replacement"]], [700, ["loss", "replacement", "net"]],
    [1000, []], [900, ["target", "loss"]]
  ];
  const classes = ["A", "E", "R", "U"];
  const requires = { A: ["target", "timing"], E: ["net", "plan"], R: ["loss", "replacement"] };
  function answer(arm, [duration, signals]) {
    if (arm === "AT0") return duration > 0 ? "A" : "U";
    if (arm === "ATbad") return "U";
    return Object.keys(requires).filter(code => requires[code].every(s => signals.includes(s))).join("") || "U";
  }
  function score(arm, reference) {
    const answers = opportunities.map(item => answer(arm, item));
    const count = predicate => reference.filter((ref, i) => predicate(ref, answers[i])).length;
    return {
      answers, exact: count((ref, out) => ref === out),
      hits: classes.map(c => count((ref, out) => ref === c && out === c)),
      wrongA: count((ref, out) => !ref.includes("A") && out.includes("A")),
      namedOnU: count((ref, out) => ref === "U" && out !== "U"),
      work: answers.length * (arm === "AT1" ? 2 : 1),
      p95: arm === "AT1" ? 20 : 10 // 本例同一臂逐项耗时相同
    };
  }
  function blankEvaluation() {
    return {
      arm: null, status: "IDLE", exact: null, work: null, p95: null, wrongA: null,
      namedOnU: null, hits: [], answers: [], reference: [], baseline: null
    };
  }
  function evaluate(arm) {
    if (!["AT1", "ATbad", "polluted"].includes(arm)) return "未知比较方案。";
    if (data.evolution.arm === arm) return "同一方案沿用原评测，未重复计入样本或费用。";
    data.release = blankRelease();
    data.evolution = { ...blankEvaluation(), arm };
    if (arm === "polluted") {
      data.evolution.status = "BLOCK_BEFORE_OPEN";
      return "GH8 与发现集 J1 同源，开题前阻断。未开启留出答案。";
    }
    const blindKeys = [4, 7, 1, 5, 3, 8, 2, 6];
    const left = "EURAEUAR", right = "EURAE?AR", resolution = { 6: left[5] };
    const reference = blindKeys.map(k => left[k - 1] === right[k - 1] ? left[k - 1] : resolution[k]);
    const baseline = score("AT0", reference), candidate = score(arm, reference);
    const pass = candidate.exact >= 7 && candidate.exact - baseline.exact >= 2 &&
      candidate.hits.every((n, i) => n >= 1 && n >= baseline.hits[i]) &&
      !candidate.wrongA && !candidate.namedOnU && candidate.work <= 16 && candidate.p95 <= 25;
    data.evolution = { arm, reference, baseline, ...candidate, status: pass ? "SIM_PASS" : "REJECT" };
    return pass ? "AT1 仅在 GP1 合成范围达线，尚未批准重算或发布。"
      : "全部答未知漏掉六个有据机会，拒绝退化方案。";
  }

  // release.rebuild。增量从旧结果按依赖展开，全量只读原始输入，逐题比较依据与值。
  function row(index, arm) {
    const input = opportunities[index];
    return {
      key: "H" + (index + 1), label: answer(arm, input), arm, duration: input[0],
      reads: arm === "AT0" ? ["overlap_ms"] : ["overlap_ms", "inventory", ...input[1]],
      eligible: true, grant: "gH", water: "wH"
    };
  }
  function rebuild(fault) {
    const r = data.release;
    if (!r.approved) return "先由 W10-A 批准限定范围和两路预算。";
    if (!["clean", "skip", "edge", "window", "empty", "target"].includes(fault)) return "无此故障场景。";
    if (r.fault === fault) return "同一试件沿用原核差报告和审核状态，未重复重算。";
    r.reviewed = false;
    r.fault = fault;
    r.diff = [];
    if (fault === "window") {
      // 独立 compare 对照，不能把 D04 当前视图的输入带入 A17 → A18。
      const parallel = intersect(R1, R2);
      const old = crop(parallel, "A17"), next = crop(parallel, "A18");
      r.incremental = "A17 · " + old.local_ms + " ms";
      r.full = "A18 · " + next.local_ms + " ms";
      if (!same(old.clipped, next.clipped)) r.diff.push("local_ms 同值，区间和依据仍是旧版。");
    } else if (fault === "empty" || fault === "edge") {
      // features.queries，第一个补录。在原窗内且截止前已知。
      const rows = [{ id: "r1", at: 102000, knowableAt: 102000, qualifies: true, member: "P1" }];
      const query = source => source.filter(x => x.qualifies && x.member === "P1" &&
        x.at >= 100000 && x.at < 104000 && x.knowableAt <= 104000).map(x => x.id);
      const updated = fault === "empty" ? [] : query(rows), full = query(rows);
      const reads = ["response-search → no-response"];
      const reverse = fault === "edge" ? [] : reads.slice();
      r.incremental = updated.length ? "命中 r1 · 索引漏边" : "沿用旧空查";
      r.full = full.length ? "i2 · 命中 r1" : "i2 · 空查";
      if (!same(updated, full)) r.diff.push("漏触发重查，全量独有 r1。");
      if (!same(reads, reverse)) r.diff.push("命中相同，反向索引缺 response-search → no-response 一条边。");
    } else {
      const incremental = opportunities.map((_, i) => row(i, "AT0"));
      for (let i = 0; i < incremental.length; i++) {
        if (i === 0 && fault === "skip") continue;
        incremental[i] = row(i, "AT1");
      }
      const full = opportunities.map((_, i) => row(i, "AT1"));
      for (const [i, item] of full.entries()) {
        if (!same(incremental[i], item)) r.diff.push(item.key + " 仍判抢攻，缺少新依据。");
      }
      const describe = rows => rows.filter(x => x.arm === "AT1").length + "/8 换据";
      r.incremental = "69/i1 · " + describe(incremental);
      r.full = "69/f1 · " + describe(full);
      if (fault === "target") r.diff.push("69/f1 只供核验，不能替换待发件 69/i1。");
    }
    return r.diff.length ? "核差阻断，清除旧终审。修复后重做两路对照。"
      : "两路各用 16 WORK，八项依据已更新，H1 与 H2 同值换据。等待独立终审。";
  }

  function blankRelease() {
    return {
      approved: false, reviewed: false, fault: null, diff: [], incremental: null, full: null,
      sequence: 2, prior: 1, rollbackTo: null, manifest: "AT0", report: "69/i0",
      status: "OFF", revoked: false, failedIndex: false,
      history: ["1 · AT0 与 69/i0 已确认错误", "2 · 两槽停用"], delivery: [], read: false, used: false
    };
  }
  function commit(sequence, manifest, report, rollbackTo = null) {
    const r = data.release;
    const prior = r.sequence;
    Object.assign(r, { sequence, prior, rollbackTo, manifest, report, status: "ON" });
    const change = rollbackTo ? "回退至序 " + rollbackTo : sequence === 4 ? "共同恢复" : "限域切换";
    r.history.push(sequence + " · " + change + " · " + manifest + " 与 " + report + " · 前序 " + prior);
  }
  function release(action, value) {
    const r = data.release;
    if (action === "releaseReset") {
      data.release = blankRelease();
      return "已重开独立发布场景，回到序 2，保留评测。";
    }
    if (r.status === "RESTRICTED") return "已撤权，读取与切换均已封锁。";
    if (data.evolution.status !== "SIM_PASS") return "须先完成同版 GP1 合成评测并达线。";
    if (["approve", "rebuild", "review", "publish"].includes(action) && r.sequence !== 2)
      return "前序已改变，禁止重放旧计划。";
    switch (action) {
      case "approve":
        if (r.approved) return "已有同版批准，不重复预留。";
        r.approved = true;
        return "W10-A 限 H1～H8 试算，合计 32 WORK。尚无发布决定。";
      case "rebuild": return rebuild(value);
      case "review":
        if (!r.approved || r.fault !== "clean" || r.diff.length) return "缺合格核差报告，拒绝终审。";
        r.reviewed = true;
        return "W09-D 已分别审核 AT1 与增量件 69/i1。等待 W10-P 核验切换条件。";
      case "publish":
        if (!r.reviewed || !r.approved || r.fault !== "clean" || r.diff.length)
          return "拒绝切换。须有同版批准、两路核齐和独立终审。";
        if (typeof value !== "boolean") return "请指定索引是否就绪。";
        // 固定剧本。直接选择恢复时也先保留故障回执，失败序号不作成功前序。
        if (!r.failedIndex) {
          r.failedIndex = true;
          r.history.push("3 · 索引缺失，提交失败，仍停于序 2");
        }
        if (!value) return "序 3 索引缺失，两槽仍停用。修复索引后重验。";
        commit(4, "AT1", "69/i1");
        r.delivery = ["ACK", "FAILED"];
        return "序 4 共同恢复，仅限分析。甲已确认，乙待补，实读与采用均未证实。";
      case "retryDelivery":
      case "read":
      case "use":
        if (r.sequence !== 4) return "序 4 非当前向量，旧通知不能改变现版。";
        if (action === "retryDelivery") {
          if (r.delivery[1] === "ACK") return "双方已确认，无需补投。";
          r.delivery[1] = "ACK";
          return "仅向乙补投，未重复通知甲。";
        }
        if (action === "read") {
          r.read = true;
          return "甲冷开序 4，已记录实读凭证。";
        }
        if (!r.read) return "缺甲的实读凭证，不能登记采用。";
        r.used = true;
        return "甲引用报告字段，已关联实读与采用凭证。";
      case "next":
        if (r.sequence !== 4) return "先恢复序 4 才能切换后继版本。";
        commit(5, "AT2", "69/i2");
        return "另批独立合格的 AT2 已生效。序 4 的旧通知不能降版。";
      case "revoke":
        if (r.sequence === 5) {
          r.revoked = true;
          return "序 4 独有来源已撤权，拒绝退回。独立合法的序 5 继续生效。";
        }
        if (r.sequence !== 4 && r.sequence !== 6) return "当前没有生效的 AT1。";
        data.release = {
          ...blankRelease(), sequence: r.sequence, prior: null, manifest: null, report: null,
          revoked: true, status: "RESTRICTED", history: []
        };
        return "当前依据已撤权，立即封锁相关读写及投递。";
      case "rollback":
        if (r.sequence === 4) return "不能退回有已知错误的序 1。";
        if (r.sequence !== 5) return "当前没有可回退的序 5。";
        if (r.revoked) return "回退被拒。序 4 依据已撤权，保留独立合法的序 5。";
        commit(6, "AT1", "69/i1", 4);
        return "另批回退已核现权与新决定。序 6 的前序为 5，回退目标为 4。";
    }
  }

  function reset() {
    data = {
      notice: "",
      run: {
        event: "HOLD", sends: 0, held: hold, posted: 0, available: 600 - hold, feeKnown: false,
        domainFrozen: false, result: "PENDING", reading: null, intent: "UNKNOWN"
      },
      monitor: {
        cursor: 0, received: 0, events: 0, findings: 0, independent: 0, work: 0, trigger: null, feedback: []
      },
      evolution: blankEvaluation(), release: blankRelease()
    };
    define("A17", "base");
    plan(false, "all", 7);
    return state();
  }
  function act(action, value) {
    if (action === "reset") return reset();
    if (["manifest", "source", "template", "mode", "budget"].includes(action))
      data.notice = configure(action, value);
    else if (action === "compute") data.notice = compute();
    else if (["timeout", "retry", "receipt", "repeat", "dispute", "settle"].includes(action)) {
      data.notice = meter(action);
      data.run.available = 600 - data.run.held - data.run.posted;
    } else if (action === "feedback") data.notice = feedback(value);
    else if (action === "evaluate") data.notice = evaluate(value);
    else data.notice = release(action, value) || "未登记该操作。";
    return state();
  }
  reset();
  window.Sim19 = Object.freeze({ state, act, reset });
})();
