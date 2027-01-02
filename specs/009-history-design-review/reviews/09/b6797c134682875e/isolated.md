# 09 隔离复算

b6797c134682875e60f4b3ebc00b2f805a131f6b2094d3f63c87c94d7200fddf

Python 3.12.16 · 逐件比对 118 件 · 新编正文 677 处本地引用 · 仓外内容未载入。

## ../proof/pack.py 09 b6797c134682875e60f4b3ebc00b2f805a131f6b2094d3f63c87c94d7200fddf

返回码 0

```text
09 118 b6797c134682875e60f4b3ebc00b2f805a131f6b2094d3f63c87c94d7200fddf

```

## coverage.py

返回码 0

```text
rows 10 source tasks 12 obligations and professional checks 12 12
functions 32 capabilities 41 bidirectional edges 64
units, keys, uses, sentences 33 316 528 109
ops with both outcomes 12

```

## 09C-audit.py

返回码 0

```text
M from M/L, union, L union 260 232 266 151
direct outside r20 (key:unit) 27 anomaly.codes:03a army.population:05d build.cancel_rate:05b build.closed:05b build.pending:05b effort.common:05a fight.unassigned:05d gather.mean:05a input.order_lag_ms:05e input.unknown:05e match.capability:01a opportunity.rate:05f/05j/06b outcome.supersedes:07c phase.labels:02a pop.block_bound:05b pop.blocked_ms:05b pop.full_bound:05b pop.full_ms:05b prod.gap_ms:05b prod.idle_ms:05b prod.waiting:05b sample.error:05j sample.retained:05j sample.saved:05j sight.explored:05f space.path_tiles:05g tempo.quantiles:05c
M outside r20 requests 28 anomaly.codes army.population build.cancel_rate build.closed build.pending effort.common fight.unassigned gather.mean input.order_lag_ms input.unknown match.capability obs.holes opportunity.rate outcome.supersedes phase.labels pop.block_bound pop.blocked_ms pop.full_bound pop.full_ms prod.gap_ms prod.idle_ms prod.waiting sample.error sample.retained sample.saved sight.explored space.path_tiles tempo.quantiles
external ctx.facts ctx.plan ctx.proof ctx.receipt ctx.review ctx.rules ctx.scope src.clock src.context src.events src.extra src.package src.query src.rules src.ruling src.samples src.static
r14.1 9 providers 30 units 33 edges 528 questions/keys/edges {'r7': [79, 182, 283], 'r8': [74, 134, 245]}
r20 requests Counter({'r8': 115, '间接': 27, '报告另需': 27, '侧增': 13})
units M/L 01a=12/5 01b=10/5 01c=4/6 02a=10/3 02b=9/5 02c=8/10 02d=7/11 03a=9/7 03b=11/7 03c=7/9 03d=8/11 04a=11/13 04b=7/16 04c=8/11 04d=6/8 04e=12/12 04f=7/10 05a=12/6 05b=19/6 05c=10/4 05d=9/6 05e=10/5 05f=10/6 05g=13/5 05h=7/8 05i=9/6 05j=7/6 06a=5/8 06b=6/6 06c=3/4 07a=7/6 07b=5/6 07c=5/8
producer, reverse and type mutations refused 5/5. No production receipt.
现场进度有变化，历史结果保留，接入前重新核实 specs/003-design-pyramids/tasks.md
现场进度有变化，历史结果保留，接入前重新核实 specs/003-design-pyramids/tactical-redesign/reviews.md
现场进度有变化，历史结果保留，接入前重新核实 specs/003-design-pyramids/tactical-redesign/L0-complete/reviews.md
现场进度有变化，历史结果保留，接入前重新核实 specs/003-design-pyramids/tactical-redesign/metamodel-A/reviews.md
现场进度有变化，历史结果保留，接入前重新核实 specs/003-design-pyramids/spec.md

```

## 09C-replay.py

返回码 0

```text
FG-01 23 slots; ready/latest/slack 1512000 1518000 6000 arrival vs plan/breach 22000 12000
Rejected arrival shortcuts 5; search states 7 withdrawals 9 reply variants 17 transaction steps 22
C5 downstream {'C5': ['outside', [0, 1], 1540000], 'C5.1': ['unknown', [0, 0], 1540000], 'C5.2': ['unknown', [0, 0], 1540000], 'C5.3': ['unknown', [0, 0], 1540000], 'C5.4': ['unknown', [0, 0], 1540000], 'C5.5': ['in_window', [1, 1], 1518000], 'C5.6': ['in_window', [1, 1], 1517000]} rights 5

```

## 09CD-check.py

返回码 0

```text
C1–5 to D, matching A/B fields 44 11
3 independent hits preserved, 5 invalid point proofs rejected
C scan to D response {'C5.1': 'unknown', 'C5.2': 'unknown', 'C5.3': 'unknown', 'C5.4': 'unknown', 'C5.5': 'in_window', 'C5.6': 'in_window'}
7 observed probes, 1 conflicting point, 5 simulation refusals, 5 projections and original recheck OK
B {'overlap_ms': 20000, 'lead_ms': 16000, 'diverted': 3} A guard difference (rider ms) 112000
B passage and target evidence: 7 exercises OK
D cases 76 boundary combinations 1458
FG-01 tri-state combinations {'yes': 1, 'no': 4118, 'unknown': 255}
17 cross-fixture mismatches caught, no production data or service calls

```

## 09D-replay.py

返回码 0

```text
base yes outside 6000 22000 12000 None None
proposed yes outside 6000 None None 4000 None
release no na -4000 None None 4000 None
late_signal no na -4000 None None 4000 None
equal_proposed yes in_window 6000 None None 0 None
missing_delivery unknown na None 22000 12000 None None
drop_signal unknown na None 22000 12000 None None
after_cut unknown na None 22000 12000 None None
expired unknown na None 22000 12000 None None
time_veto no na None 22000 12000 None None
missing_plan unknown na None None 12000 None None
missing_release unknown na None 22000 12000 None None
unordered unknown na None 22000 12000 None None
unknown_path unknown na 6000 22000 12000 None None
missing_travel unknown na None 22000 12000 None None
blocked_and_unknown no na None 22000 12000 None None
boundary yes in_window 6000 0 -10000 None None
strict no na 0 22000 12000 None None
one_ms_late yes outside 6000 1 -9999 None None
late_start yes outside 6000 22000 12000 None None
slow_trip yes in_window 6000 22000 12000 None None
other_route yes none 6000 -29000 -39000 None None
partial_team yes none 6000 None None None None
order_only yes unknown 6000 None None None None
no_start yes none 6000 None None None None
no_order yes none 6000 None None None None
missing_order yes unknown 6000 22000 12000 None None
only_start yes in_window 6000 -1000 -11000 None None
no_breach yes outside 6000 22000 None None None
no_arrival yes outside 6000 None None None None
wrong_parent None None None None None None VERSION_CONFLICT
before_ready None None None None None None INVALID_PROPOSAL
reverse_order None None None None None None INVALID_SEQUENCE
gap yes unknown 6000 22000 12000 None None
unscanned yes unknown 6000 22000 12000 None None
interrupted yes unknown 6000 22000 12000 None None
ambiguous yes unknown 6000 22000 12000 None None
no_scan yes unknown 6000 22000 12000 None None
wrong_reason yes unknown 6000 22000 12000 None None
wrong_span yes unknown 6000 22000 12000 None None
subset_coverage yes unknown 6000 22000 12000 None None
lost_witness yes unknown 6000 22000 12000 None None
point_conflict yes unknown 6000 22000 12000 None None
positive_in_gap yes in_window 6000 None None None None
late_plan no na -4000 22000 12000 None None
late_by_one no na -1 22000 12000 None None
plan_tie unknown na None None 12000 None None
plan_ordered yes outside 0 22000 12000 None None
plan_earlier_scan yes unknown 1000 22000 12000 None None
plan_after_cut unknown na None None 12000 None None
unknown_endpoint_late no na -4000 22000 12000 None None
unknown_endpoint_tie unknown na 0 22000 12000 None None
unknown_endpoint_early yes outside 6000 22000 12000 None None
endpoint_action yes unknown 6000 22000 12000 None None
endpoint_partial_scan yes unknown 6000 22000 12000 None None
strict_veto_missing_signal no na None 22000 12000 None None
late_veto_missing_signal no na None 22000 12000 None None
exclusive no na None 22000 12000 None None
route_later unknown na None 22000 12000 None None
route_tie unknown na None 22000 12000 None None
route_reanchored no na -1 22000 12000 None None
short_guarantee unknown na 6000 22000 12000 None None
guarantee_at_start yes outside 6000 22000 12000 None None
guarantee_unproved_start yes unknown 6000 22000 12000 None None
short_guarantee_late no na -4000 22000 12000 None None
missing_guarantee unknown na 6000 22000 12000 None None
early_signal None None None None None None PREFIX_UNAVAILABLE
early_by_one None None None None None None PREFIX_UNAVAILABLE
sim_deadline yes in_window 6000 None None -6000 None
assume_strict no na 0 None None 0 None
deadline_incomplete None None None None None None INVALID_DIFF
wrong_goal_parent None None None None None None INVALID_DIFF
missing_goal_proposed None None None None None None INVALID_DIFF
bool_deadline None None None None None None INVALID_DIFF
mixed_diff None None None None None None INVALID_DIFF
sim_null None None None None None None INVALID_DIFF
B {'overlap_ms': 20000, 'lead_ms': 16000, 'diverted': 3} A guard difference (rider ms) 112000
B passage and target evidence: 7 exercises OK
G and assistance: wood, deadlines, cover, post-effect, missing receipt OK
synthetic read, revoke, deny old token, regrant and recompute: 5 channels
76 vectors, 3 intervals OK

```

## 09E-check.py

返回码 0

```text
向量倒序、空信心弃答与延后期限保证窗符合
合成报文 76 有正反例的操作 12 无实调
拒绝 leak
拒绝 status:READ_NEW
拒绝 status:SUBMIT
拒绝 status:ABSTAIN
拒绝 value:SIM_START.breach_ms
拒绝 retired
拒绝 replay:REPLAY_SUBMIT
拒绝 replay:REPLAY_WITHDRAW
拒绝 replay:REPLAY_RESTORE
拒绝 cold replay
拒绝 value:LATE_PROOF.ready_ms
拒绝 blind question
拒绝 status:ABSTAIN
拒绝 semantic premise
拒绝 issue view
拒绝 B prefix
拒绝 B effect
拒绝 metric
拒绝 cancel
拒绝 value:SCAN_AMBIGUOUS.response
拒绝 goal source
拒绝 value:LATE_GOAL.opportunity
拒绝 value:MISSING_ENDPOINT.opportunity
拒绝 future
拒绝 receipt
拒绝 ledger
拒绝 unknown retry
拒答留空，账例、延迟和已知接收状态重试核对完成

```

## 09F-check.py

返回码 0

```text
历史双向边 50 新增 18 原子 64 问题 33 句 109 分句 349
E08.accept 重审句 1 重审分句 2
E08.scan 重审句 2 重审分句 4
E07.receipt 重审句 8 重审分句 10
E06.b 重审句 34 重审分句 68
E03.pop 重审句 1 重审分句 6
E03.a3 重审句 5 重审分句 15
E03.a4 重审句 5 重审分句 14
E08.journey 重审句 7 重审分句 8
E06.d 重审句 21 重审分句 43
E06.seen 重审句 1 重审分句 1
E06.a 重审句 28 重审分句 49
E06.c 重审句 28 重审分句 59
E07.free 重审句 15 重审分句 26
E08.arrive 重审句 19 重审分句 29
E08.start 重审句 20 重审分句 40
E09.breach 重审句 13 重审分句 21
E11.end 重审句 4 重审分句 6
全程、升代、停采、木账、产能、控制、续投、两路与撤岗复算一致
独立重建 72 个分句，逐一撤 31 项，比较 2232 对
目标变更、另增5秒准备、通过时界 8 例通过
撤途中、已中断、异根、单端、改道、轨迹缺段及变更抵达均已复核
满人口窗内忙、阻、闲及窗外空闲复核通过
C5 基线、缺端点、未扫描、中断、归属歧义、同窗冲突与独立正证对照通过
09E-v1 取用、复算、拒绝及恢复预期一致

```

## 09EF-check.py

返回码 0

```text
D E opportunity response latest_ms slack_ms arrival_delta_ms breach_delta_ms projected_delta_ms
base BASE yes outside 1518000 6000 22000 12000 None
proposed SIM_START yes outside 1518000 6000 None None 4000
release SIM_RELEASE no na 1518000 -4000 None None 4000
late_signal SIM_SIGNAL no na 1518000 -4000 None None 4000
missing_delivery WITHDRAW unknown na 1518000 None 22000 12000 None
missing_plan NO_PLAN unknown na None None None 12000 None
替换揭晓通道后直接复核 F103 F215 F313 F611
追加跨表复核 C5.1～4 late_plan unknown_endpoint_late exclusive early_signal sim_deadline
原子、需重核、独立保留 64 508 240
拒绝 prior.future D.inclusive E.fact F.actors F.release_ms B.known_opponent_deadline_ms B.block_span_ms C5.closed_ms WITHDRAW.opportunity E.SIM_START.slack_ms BASE.anchor E.SIM_SIGNAL.cut_ms E.w.diff RESTORE.revision TRACE.source READ_NEW.arrived_ms OLD_AFTER_GRANT.status model.receipt.semantic_complete DENY.data E03.a3.F216.1 E03.a4.F315.3 E05.goal.F315.1 E06.b.F602.1 E08.scan.F516.2 E08.scan.F518.1 E08.journey.F414.2 E08.journey.F414.3 E08.journey.F310.6 E08.journey.F510.1 E08.journey.F513.2 E08.journey.F611.2 E08.journey.F612.2 E08.journey.F414.1 E08.journey.F612.3 E03.pop.F504.3 E03.pop.F504.5 E08.query.F414.2 march.route.selected_route_at_start march.evidence.uninterrupted march.path ASK_B_EFFECT.projection NO_PLAN.projection measure.portions F313.1.unit F611.3.phase F509.1.support F409.2.support C5.proof C5.hits E.l.earliest_verified blind.question ABSTAIN.challenge REPLAY_SUBMIT.response REPLAY_WITHDRAW.response REPLAY_RESTORE.response WITHDRAW.after ISSUE_VIEW.issue CANCEL.publication B.prefix B.effect.interception measure.denominator E.SIM_DEADLINE.window_counts EARLY.status E.SCAN_GAP.response E.SCAN_AMBIGUOUS.outside_start_ms E.LATE_GOAL.slack_ms E.MISSING_ENDPOINT.latest_ms blind.c.text

```

## cases.py

返回码 0

```text
FG-01 field match 15 fields
delivered_ms None pending eligibility
started_ms 1540001 keep precise ms or missing
release_ms 1522000 ineligible
started_ms None keep precise ms or missing
9 identity and semantic mismatches rejected
2 null coverage gaps, 4 incompatible search responses rejected
4 incomplete scans with independent observations and 2 stale roots refused
12 missing, wrongly typed or negative readings refused
EC-01 (10, 140000, True, 'yes', True)
EC-02 (-20, 140000, False, 'na', None)
EC-03 (10, 160000, False, 'na', None)
EC-04 (None, 140000, None, 'na', None)
EC-05 (10, 140000, True, 'unknown', True)
EC-06 (10, 140000, True, 'no', False)
comparison only, first and sustained s 10 30
boundary, separate veto and ER2 OK

```

## transfer.py

返回码 0

```text
s1 q1 prefix OK
s1 q1 prefix OK
s1 q2 action OK
s1 q8 result OK
s1 q9 global OK
s1 q1 action KEY_CONFLICT
s1 q3 prefix VERSION_CONFLICT
s1 q4 prefix AMBIGUOUS
s1 q5 prefix BAD_REQUEST
s2 q1 prefix DENIED
s2 q1 prefix DENIED
s3 q2 action DENIED
s3 q6 prefix OK
s3 q7 prefix PARTIAL
s4 q2 action OK
s4 q1 prefix DENIED
s4 q8 result DENIED
s4 q9 global DENIED
s5 q8 result OK
s5 q9 global DENIED
s6 q10 global OK
stale replay after withdrawal refused
16 permission sets x 4 parts OK
22 malformed envelopes refused
4 authority, 3 source, 1 extra-field test OK

```
