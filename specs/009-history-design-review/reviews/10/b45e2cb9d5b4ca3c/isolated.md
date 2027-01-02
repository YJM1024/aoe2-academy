# 10 隔离复算

b45e2cb9d5b4ca3c0b3908de7ed1bc9d532638eea4681ca61cc20977a4ce5765

Python 3.12.16 · 逐件比对 204 件 · 新编正文 406 处本地引用 · 仓外内容未载入。

## ../proof/pack.py 10 b45e2cb9d5b4ca3c0b3908de7ed1bc9d532638eea4681ca61cc20977a4ce5765

返回码 0

```text
10 204 b45e2cb9d5b4ca3c0b3908de7ed1bc9d532638eea4681ca61cc20977a4ce5765

```

## relations.py

返回码 0

```text
P2 56 两向关系 65 / 67，去重 82，P2 功能直接使用技术 38

```

## 10A-index.py

返回码 0

```text
A1 names=3 same seat=R2,R3 unknown rank=R3 ambiguity=U,U2 wrong source=0
A2 [('1', 'target'), ('10', 'validation'), ('11', 'calibration'), ('12', 'calibration'), ('2', 'target'), ('3', 'target'), ('4', 'discovery'), ('5', 'holdout'), ('6', 'holdout'), ('7', 'quarantine'), ('8', 'quarantine'), ('9', 'discovery')] later cross-purpose merge quarantined 4 5
A3 pages=4/4/1 → 4/4, replay, drift, revocation, invalid cursor, rejected commit, restore
[{"wire":"study/1","key":"base1","op":"search","study":"R-FERRY","rev":"V1","snapshot":null,"body":{"source":"ladder","map":"渡口","view":"p1","unit":"match","take":4,"cursor":null}},{"wire":"study/1","key":"base1","status":200,"code":"OK","snapshot":"Ferry-1","data":{"total":9,"matches":[{"match":"FG-01","copies":2,"build":"G1"},{"match":"FG-02","copies":1,"build":"G1"},{"match":"FG-03","copies":1,"build":"G1"},{"match":"FG-04","copies":1,"build":"G1"}],"next":"ac389ce834d563259f5f5688d26228aac762fa486c1ce7ecd6c2c57039ad68f6","selection":"eb3b1095cc8240a279694093d3a6e8245d5fb0112f8c4cd4b2ff02255a252dd8"}}]
[{"wire":"study/1","key":"base2","op":"search","study":"R-FERRY","rev":"V1","snapshot":"Ferry-1","body":{"source":"ladder","map":"渡口","view":"p1","unit":"match","take":4,"cursor":"ac389ce834d563259f5f5688d26228aac762fa486c1ce7ecd6c2c57039ad68f6"}},{"wire":"study/1","key":"base2","status":200,"code":"OK","snapshot":"Ferry-1","data":{"total":9,"matches":[{"match":"FG-05","copies":1,"build":"G1"},{"match":"FG-06","copies":1,"build":"G1"},{"match":"FG-07","copies":1,"build":"G2"},{"match":"FG-08","copies":1,"build":"G1"}],"next":"8d77e4e1dad4e28de6813160fc9ffb7ceae1a796bae3825a4a5aa57943cd2128","selection":"eb3b1095cc8240a279694093d3a6e8245d5fb0112f8c4cd4b2ff02255a252dd8"}}]
[{"wire":"study/1","key":"base3","op":"search","study":"R-FERRY","rev":"V1","snapshot":"Ferry-1","body":{"source":"ladder","map":"渡口","view":"p1","unit":"match","take":4,"cursor":"8d77e4e1dad4e28de6813160fc9ffb7ceae1a796bae3825a4a5aa57943cd2128"}},{"wire":"study/1","key":"base3","status":200,"code":"OK","snapshot":"Ferry-1","data":{"total":9,"matches":[{"match":"FG-09","copies":1,"build":"G1"}],"next":null,"selection":"eb3b1095cc8240a279694093d3a6e8245d5fb0112f8c4cd4b2ff02255a252dd8"}}]
[{"wire":"study/1","key":"af","op":"freeze","study":"R-FERRY","rev":"V1","snapshot":"Ferry-1","body":{"selection":"eb3b1095cc8240a279694093d3a6e8245d5fb0112f8c4cd4b2ff02255a252dd8","purpose":"discovery"}},{"wire":"study/1","key":"af","status":200,"code":"PARTIAL","snapshot":"Ferry-1","data":{"n20":"Ferry-1","purpose":"discovery","freeze":"a7bcb16d3a187c07544e6f421bfd2c884f0127c78779c11ce03dcf2fcca546e3","fingerprint":"3a28e760c6693a8c2718f0fb1680916be45c83cfdafe254a8ebe374e73dd6487","matches":["FG-01","FG-02","FG-03","FG-04","FG-05","FG-06"],"opportunities":[["FG-01","U",1,"a",1],["FG-02","U",1,"b",1],["FG-02","U",1,"c",2],["FG-03","U",1,"d",1],["FG-04","U",1,"e",1],["FG-05","U",1,"f",1],["FG-06","U",1,"g",1]],"review":[["FG-07","BUILD"],["FG-08","GOAL_UNKNOWN"],["FG-09","NO_TIME_SUMMARY"]]}}]

```

## 10A-check.py

返回码 0

```text
A1 names=3 same seat=R2,R3 unknown rank=R3 ambiguity=U,U2 wrong source=0
A2 [('1', 'target'), ('10', 'validation'), ('11', 'calibration'), ('12', 'calibration'), ('2', 'target'), ('3', 'target'), ('4', 'discovery'), ('5', 'holdout'), ('6', 'holdout'), ('7', 'quarantine'), ('8', 'quarantine'), ('9', 'discovery')] later cross-purpose merge quarantined 4 5
A3 pages=4/4/1 → 4/4, replay, drift, revocation, invalid cursor, rejected commit, restore
A4 copies=10/9, missing, same-key/digest conflicts, wrong view, unknown build, b− c+ retained
A5 equality, straddling, veto, wrong goal and pre-route evidence checked
A6 role, grant, point, coverage checked. Old C5 physically unreadable in withdrawal probe
A7 18 variants including baseline, 125 point rebuilds matched full documents
A8 observation 54905d33992fd2a25df1809974b06c83f02a6fb04fdb93efb41f0dc1a7117b4a rebuilt once more True
A9 original vs 3 column projections, 6 rows x 15 columns, 5 drifts detected
A10 b,c 9 joint cases. V02 unknown/no/null, c missing/late/wrong identity, fGap checked
A3 pages=4/4/1 → 4/4, replay, drift, revocation, invalid cursor, rejected commit, restore
A11 denied future reads, invalid seal blocked, 7+2 decisions before results, changed result isolated
A12 b-g: 36 timestamp gaps, 6 missing summaries, hard vetoes, conflicts, invalid cells
A13 160 cross-scope attempts denied before format/retirement, new authorized keys accepted
A14 swapped windows, 20 time cases, missing/changed registry, typed values, incremental recovery
A15 190 invalid grants refused; 160 prefix-only and sufficient replays unchanged
A16 q1/q2/q8 denied in 3 editions, no search receipt at send revocation, all-reused whatif blocked
A17 supplemental ticket scope in 28 cases, fresh and reused reads, provider denied or wrong epoch
A18 pinned originals, duplicate and conflicting copies, all-reused rows, p2 and independent c
A19 16 final-read and 4 mid-freeze changes blocked; 4 stale keys retired; new stale selection conflicted
A20 384 time combinations, 24 revision changes, missing goal binding, zero, malformed and prior veto
A21 transient source swap, 410 stale prefix, 409 conflicting source, 422 invalid request
A22 58 same-value replacements, source-bound seals, full reuse rejected, one-window repair
A23 12 transient swaps refused, q1 registration and q2 omitted/null isolated, q8 in A14
A24 directory-only search, transient and durable replacement, stale/fresh keys and permission first
A25 30 task revision changes, unread e ignored, wrong-window isolation, a proof tampering refused
A26 108 root collisions, 72 point refusals before result index, reissue, inactive overrides, other game
A27 108 timing, route, order and coverage cases; independent c outcome retained
A28 invalid tokens, parent chains and cross-window alias blocked, equivalent reparenting retired
A29 fixed scope, sibling orders only, inactive grant isolation, 10 forged actions before results
A30 24 reused labels, false order clocks and overrides rejected; post-seal change blocked
A31 seven clocks, handover, no arrival, independent result revision, reuse and widened eligibility
A32 scoped live transfer sequence 2/9/9/8/8/0; seven incomplete shells stopped before reads
A33 82 handoffs: actual 09, C5, intake, goals, clocks, CSV, parent, revocation and unused column
A34 six amendments and restorations, separate what-if identity
A35 160 study changes at four checkpoints, 18 original stale replies blocked, current reads restored
A36 19 independent and simultaneous receipts; 5 changes before an unsuccessful handoff
A37 36 issuer editions and actual amendments, unused studies or later stages, suspension and recovery
A38 18 complete studies, directory only and two q1 calls per freeze or replay; 8 protocol revisions
A39 192 N19 changes and omissions x 7 paths, five type/schema and five envelope cases, separate V2
A40 32 cold-start pages and freezes across eight registration states; no V1 report
A41 36 actual delivery boundaries and 26 transient variants; no later stage or stale result
A42 32 new and previously accepted freezes conflict on active edition mismatch; retirement and restoration

```

## 10B.py

返回码 0

```text
B1 cross [-11, 50] [1, 10] missing / changed / restored None [1, 18] [1, 10]
B2 independent draws, diagnostics only {'groups': 200, 'valid': 1000, 'invalid': 0, 'audit': [[-21124039, 185404800], [1434401, 4848800]], 'degenerate': False}
B3 opportunities / occurrence / equal matches {'base': ([4, 6], [3, 5], [3, 5]), 'once': ([3, 6], [3, 5], [1, 2]), 'mixed': ([2, 5], [2, 4], [2, 5]), 'partial': ([3, 5], [3, 5], [3, 5])}
B4 target [1, 0, 2] score None synthetic interval {'groups': 12, 'valid': 1000, 'invalid': 0, 'audit': [[13500, 1], [19500, 1]], 'degenerate': False} {'groups': 2, 'valid': 495, 'invalid': 505, 'audit': [[0, 1], [0, 1]], 'degenerate': True}
B5 schedule ['R2'] restored ['R1-R2', 'R2-R3', 'Q1-Q2'] control also_without
B6 study/1 replay, 403 / 410 / 409 / 422, authorized reload
B7 player vs party, forced direction, exact closed window, propagated gaps, restored
B8 measure isolation 72 variants, unrelated evidence and restoration
B9 admission before replay 290 denied, default and isolated ledgers, fresh recovery OK
B10 independent registration, stale, denied and restored {'b3.CONFLICT': 51, 'b4.PARTIAL': 9, 'b5.PARTIAL': 37, 'b5.CONFLICT': 7, 'b4.CONFLICT': 1, 'b1.CONFLICT': 1, 'b2.CONFLICT': 1}
B11 missing keys 200, original/observed support 1 16 of 256, swapped cells held, recovery and whole-source replay OK

```

## 10C.py

返回码 0

```text
Early-1S: 24 orders, 6 distances, totals 19/11/10 over 250, representative 04, edge 01, counter 02, member outcome 04 unknown; 6 endpoint orders, 43 field omissions rejected
R-EARLY: {'EY-01': {'eligible': 'YES', 'early': 'YES', 'block': 'NO'}, 'EY-02': {'eligible': 'YES', 'early': 'YES', 'block': 'NO'}, 'EY-03': {'eligible': 'NO', 'early': 'NO', 'block': 'NO'}, 'EY-04': {'eligible': 'UNKNOWN', 'early': 'UNKNOWN', 'block': 'NO'}} D: 1/25 33/100 29/100 24 permutations
Model fixture: c1 projection stable, 9 mutations rejected; zero live calls
Read fixture: {"wire":"study/1","key":"read-1","status":200,"code":"PARTIAL","snapshot":"Early-1","data":{"cluster":["EY-01","EY-02"],"missing":["EY-04"],"reasons":{"EY-01":{"eligible":"YES","early":"YES","block":"NO"},"EY-02":{"eligible":"YES","early":"YES","block":"NO"},"EY-03":{"eligible":"NO","early":"NO","block":"NO"},"EY-04":{"eligible":"UNKNOWN","early":"UNKNOWN","block":"NO"}},"distances":{"EY-01/EY-02":"1/25","EY-01/EY-03":"33/100","EY-02/EY-03":"29/100"},"unscanned":[],"resume":null,"status":"PROPOSE_ONLY","name":null,"representative":"EY-01","edge":"EY-02","outlier":"EY-03","refs":{"EY-01":["EY-01.c0","EY-01.c1","EY-01.c2"],"EY-02":["EY-02.c0","EY-02.c1","EY-02.c2"],"EY-03":["EY-03.c0","EY-03.c1","EY-03.c2"],"EY-04":["EY-04.c0","EY-04.c1","EY-04.c2"]},"counter":"EY-02"}}
R-AUDIT weighted TP FN FP unjudged-windows pending-calls unscanned-windows FN-rate FP-share: 4 8 4 1 1 2 2/3 1/2
R-AUDIT: 2 designs, 240 orders; 62 incomplete frames denied; 1/3 only from explicit projection, restored FULL 2/3 and unscanned 2
T035.1: 8 execution endpoints retain 1/25; using active would give 19/100
T035.2: 7 conflicts isolated and original evidence restored
T035.3: duplicate stable 2/3; explicit resample 5/9; 14 bad windows and 2 bad paths rejected
T035.4: original packet verified; changed evidence, prompt or reply held
T035 round 2: 9999/10000/10001 and 11999/12000/12001, ties, gaps and restoration verified
closure4: physical, receipt, projection, c0 and missing points; 70 bound checks
T037: 252 revoked requests denied; 30 receipt mutations; 4 recovered outcomes checked
closure4: 6 authorized previous receipts retired, revoked first denied, fresh reads recomputed
H E-H: prefix 0 / full 1/5; garrison 1/4 1/2 2/5 0 distance 9/50 6 permutations / 18 missing pairs; overlap 10 / 0; weighted FN 22/40

```

## 10D-check.py

返回码 0

```text
base [4, 6] [3, 5] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
bothGap [4, 6] [3, 5] [5, 5] [3, 5] [1, 6] [[-1, 6], [5, 12]]
extra [4, 6] [3, 5] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
gap [4, 5] [3, 4] [5, 5] [3, 6] [-1, 3] [[-2, 3], [5, 12]]
late [4, 5] [3, 4] [5, 5] [3, 5] [-1, 3] [[-3, 5], [1, 4]]
lateReceipt [4, 5] [3, 4] [5, 5] [3, 5] [-1, 3] [[-3, 5], [1, 4]]
mixed [2, 5] [2, 4] [3, 3] [3, 6] [1, 3] [[-5, 12], [3, 5]]
omit5 [4, 5] [3, 4] [5, 5] [2, 5] [2, 3] [[2, 5], [3, 4]]
once [3, 6] [3, 5] [4, 4] [3, 6] [2, 3] [[1, 6], [3, 4]]
outcomeGap [4, 6] [3, 5] [5, 5] [3, 5] [1, 2] [[-1, 10], [2, 3]]
partial [3, 5] [3, 5] [4, 4] [3, 6] [1, 2] [[-1, 10], [3, 4]]
positive [4, 6] [3, 5] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
recover [4, 6] [3, 5] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
silent [4, 7] [3, 6] [5, 5] [3, 6] [1, 3] [[1, 6], [5, 12]]
surveyGap [4, 6] [3, 4] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
unscanned [4, 5] [3, 4] [5, 5] [3, 6] [-1, 3] [[-2, 3], [5, 12]]
whatif [4, 6] [3, 5] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
withdraw [4, 5] [3, 4] [5, 5] [3, 5] [-1, 3] [[-3, 5], [1, 4]]
rejected 10 corruptions locally and at intake, 6 coverage faults, duplicate; empty arm, roots OK
goalUY IN [3, 5] [3, 5] [2, 5] [0, 1] [[-1, 4], [1, 3]]
goalYU IN [3, 5] [3, 5] [3, 5] [1, 2] [[0, 1], [2, 3]]
goalUU PENDING [2, 4] [2, 4] [2, 4] [1, 2] [[-1, 6], [2, 3]]
goalNN OUT [2, 4] [2, 4] [2, 4] [1, 2] [[-1, 6], [2, 3]]
fGap IN [4, 5] [3, 4] [3, 6] [2, 3] [[-1, 10], [4, 5]]
independent window goals 9/9, f gap, unknown vs disqualified and forged references OK
qualification without post data, sealed choices before both result reads, local replay OK
before outcome: 648 root collisions; malformed tokens, parent binding, old and revoked reads OK
d route x clock x order x coverage {False: 26, None: 76, True: 24} cancellation, lost tracking and duplicate proofs OK
action ownership 24 millisecond boundaries, 23 source changes, reuse and 5 variants OK
12 deadline and activation combinations: all feasible deltas, original ledger and restore OK
576 choice cells twice; exact milliseconds, empty arms and three single-start contrasts OK
256 time masks x 6 windows, fully reused packets, no eligible denominator 252
30 live gaps, partial reuse, zero clocks, vetoes, incompatible values, post-score revisions OK
result clocks 23 registration faults 8 and 6 isolated gaps OK
crossed arrival, local/full equality, 8 completions, audit-only detail, source recovery OK
appearance 120 complete and 120 incomplete surveys OK
group draws 46656 valid 38528 empty 8128
pressure endpoints [[2, 13], [-8, 3]] net [25, -5] M7 channel separation OK
study/1 effect: summary and detail, denial before version, revoked at send, reissue OK
09 transfer: two prefix reads, six local points and one omitted, wrong stage and unused global OK
source revocations {'registry': 1008, 'issuer': 153, 'provider': 234, 'rebuild': 9, 'send': 18} scope minimum, no stale issuer or partial response OK
duplicate IDs, opposing evidence, fresh/old reads, mid-read drift, views, adjacent tasks OK
unchanged projections 9 retired, prior/action/result boundaries, reuse and limited scope OK
current task registration: missing, null, malformed, foreign, no arrival, repair OK

```

## 10E.py

返回码 0

```text
C → r7/r8: direct and derived passage, end of c0, possible launches, conflicts and raw prompt.
J9: same r8 event, two d8 approvals, two proof sets. Mixed and incomplete proofs held.
Handoffs: 12 mixed p1 reports or records held, including equal totals and completed r9.
Cutover: 30 foreign records, 16 absent or mismatched clocks, six late losses held.
Service clock: 21 cache variants, whole-case handoff, C withdrawal, five steps and restored clocks verified.
Intake: 18 time boundaries, 7 revisions, 8 endpoints, 6 incomplete/conflicting sums and late evidence.
Repairs: C prompt / reply and both contradictory prefixes refused; five state swaps and four outcome changes rejected.
Repairs: independent alarm commit before 14 bad M/J9 inputs; 30 missing/swapped O0 cases blocked at approval and switch.
Repairs: transition and replay lower bounds checked; three event conflicts rejected live and after restart.
C closure B/U/N/U. E: 15 altered receipts and 138 premature or damaged event histories refused.
E: 16 cost and latency pairs, four missing components, two damaged clocks and four live conflicts checked.
V originals and rulings refused 29 M packets refused 11 activation losses fenced 8 invalid histories or shadow 18 supplement stays separate
J8: 48 prefixes, six isolated M changes, three shared losses. Due limit first on 18 requests.
Clock: 308 invalid readings, 7 cutoffs, 8 pending replacements, future retag, three signed states, lost settlement and four missing stops held.
Settlement: 55 full/split pairs, seven corrections, three second changes, two guard faults, four late supplements, nine period checks.
Monitoring: six shorter cuts, ten bounded supplements, 14 failed commits, eight fault orderings, 32 changed damaged inputs and six container or membership changes.
Pending: 16 source substitutions, six revoked conditions, two independent referrals, 44 damaged records quarantined.
C → E: exact proposal, disjoint frame checks, two blind votes and third decision, +1 ms, missed empty read
I/J: initial 2/3 → 3/3, catalogue 1/3, cursor 3, distinct occurrences 2, one proposal
P TP, FN, FP, U, empty [(4, 5, 0, 3, 3), (9, 0, 0, 3, 3)] paired delta ['4/9', '2/3']
Q TP, FN, FP, U, empty [(4, 4, 0, 3, 3), (8, 0, 0, 3, 3)] paired delta ['3/8', '5/8']
both TP, FN, FP, U, empty [(8, 9, 0, 6, 6), (17, 0, 0, 6, 6)] paired delta ['7/17', '5/8']
O0: 30 individual omissions give 29/30 even with a duplicate. Missing receipt blocks review.
14 contrasts / 12 manifests. Q 7/8 fails. Historical FP ratio 1/7 → 2/11: reject.
review {"code":"OK","data":{"decision":"d8","families":["BLOCK","EARLY"],"verdict":"limited"},"key":"u1","snapshot":"Early-2","status":200,"wire":"study/1"}
activate {"code":"OK","data":{"families":["BLOCK","EARLY"],"pointer":"r8","revision":"8"},"key":"u2","snapshot":"Early-2","status":200,"wire":"study/1"}
observe {"code":"OK","data":{"breaches":["latency"],"finding":"N26/p1","first_stop_ms":86405000,"gaps":[],"net":92,"observed_ms":86405000,"p95_ms":251,"pointer":"r8","state":"fenced"},"key":"u3","snapshot":"Early-3","status":200,"wire":"study/1"}
recheck {"code":"OK","data":{"decision":"d9","families":["BLOCK"],"verdict":"limited"},"key":"u4","snapshot":"Early-3","status":200,"wire":"study/1"}
revert {"code":"OK","data":{"families":["BLOCK"],"pointer":"r9","revision":"7"},"key":"u5","snapshot":"Early-3","status":200,"wire":"study/1"}
5 immediate replays; stale context / authority, stale target and commit refusal. r7 → r8 → fenced → r9.

```

## 10F.py

返回码 0

```text
base refresh abcdefg drop - reuse - rates [4, 6] [3, 5] [3, 6] [1, 6] equal True
late refresh a drop - reuse bcdefg rates [4, 5] [3, 4] [3, 5] [-1, 3] equal True
omit5 refresh a drop f reuse bcdeg rates [4, 5] [3, 4] [2, 5] [2, 3] equal True
withdraw refresh a drop - reuse bcdefg rates [4, 5] [3, 4] [3, 5] [-1, 3] equal True
gap refresh a drop - reuse bcdefg rates [4, 5] [3, 4] [3, 6] [-1, 3] equal True
recover refresh af drop - reuse bcdeg rates [4, 6] [3, 5] [3, 6] [1, 6] equal True
A/D comparison 18 branches. Mutated proof, type, coverage and windows rejected.
V1: four changed rules, five branches, same-source drift and binding at handoffs checked
Local goal cases + fGap 10 changed points 13
N20 and c stay in scope, 29 ordered builds and receipt checks, 12 early stops
A-only task registration removed and restored: stale results rejected, full and local agree
24 duplicate roots stopped before results, uncertain routes preserved, same-root reissue checked
Preview {'FG-01': 'IN', 'FG-02': 'IN', 'FG-03': 'IN', 'FG-04': 'IN', 'FG-05': 'IN', 'FG-06': 'IN', 'FG-08': 'GOAL_UNKNOWN', 'FG-09': 'NO_TIME_SUMMARY'} 46 D07 [[(5, 6), (8, 10)], [(8, 10), (13, 14)], [(13, 14)]] empty 0→1, affected 7 10C old→new [] ['EY-01', 'EY-02']
O0 (2, 3, ['26-C']) → (3, 3, []) D11 90/100 recall,false,rare,delivered,miss,abstain,critical ['3/5', '1/7', '1', '3/4', '4', '1', '0'] ['9/10', '2/11', '1/2', '3/4', '1', '1', '1']
O0 required roots 30 of 36 windows and 10 of 12 windows; J9 missing/crossed receipts rejected
Cost arithmetic 550 / 260, exclusive charge 332 nearest rank {'p50_ms': 50, 'p95_ms': 100, 'timeout': 1, 'total': 7} ledger (net,held,remaining) 72 25 3
study/1 [200, 202, 200, 202, 200] partial handoff rejected, exact p95 allowed, expiry rejected
Permission walk 11 old handles denied after fresh grant, independent B remains

```

## 10AD-check.py

返回码 0

```text
A → D: two editions checked, eight changes at entry and two after tabulation, recovered
3000 intervals verified
6 C5 coverage and 7 binding checks
6 point, 3 prefix and 2 override checks
freeze while all results withheld, seven choices sealed before first read, direct q8 denied
stage changes {'stop': 110, 'last': 21, 'permission': 16, 'delivery': 24, 'isolated': 7}
D rejected changed seal before outcome access, then verified all choices before seven arrivals
direct V02 unknown and no retained c; missing or late c retained b; wrong goal key rejected
goalYY adoption=[4, 6] appearance=[3, 5] arrival=[3, 6] delta=[1, 6] bounds=[[-1, 10], [5, 12]]
goalYN adoption=[3, 5] appearance=[3, 5] arrival=[3, 5] delta=[1, 2] bounds=[[0, 1], [2, 3]]
goalYU adoption=[3, 5] appearance=[3, 5] arrival=[3, 5] delta=[1, 2] bounds=[[0, 1], [2, 3]]
goalNY adoption=[3, 5] appearance=[3, 5] arrival=[2, 5] delta=[0, 1] bounds=[[-1, 4], [1, 3]]
goalNN adoption=[2, 4] appearance=[2, 4] arrival=[2, 4] delta=[1, 2] bounds=[[-1, 6], [2, 3]]
goalNU adoption=[2, 4] appearance=[2, 4] arrival=[2, 4] delta=[1, 2] bounds=[[-1, 6], [2, 3]]
goalUY adoption=[3, 5] appearance=[3, 5] arrival=[2, 5] delta=[0, 1] bounds=[[-1, 4], [1, 3]]
goalUN adoption=[2, 4] appearance=[2, 4] arrival=[2, 4] delta=[1, 2] bounds=[[-1, 6], [2, 3]]
goalUU adoption=[2, 4] appearance=[2, 4] arrival=[2, 4] delta=[1, 2] bounds=[[-1, 6], [2, 3]]
fGap adoption=[4, 5] appearance=[3, 4] arrival=[3, 6] delta=[2, 3] bounds=[[-1, 10], [4, 5]]
26 unbound or mixed grants rejected before status
192 prior search and freeze keys denied across new grants
upstream denied {'precedence': 540, 'narrow': 10, 'provider': 15, 'commit': 40} unchanged ledgers
two public projections, side grants {403: 20, 200: 28} prefix unaffected
same-seat witnesses: 96 conflicts, 8 denials, 4 prior keys retired, 16 changes before commit
same projected values, distinct revisions {'prefix': 24, 'goal': 27, 'action': 11, 'result': 5} old keys and full replays checked
56 source changes after first and final reads, including concurrent loss of access
six task receipts retired at both ports, missing point ignored, four substituted 09 seals rejected
108 root collisions held before results; 28 variants, 9 pairs of routes and another match
108 route and start cells {'yes': 18, 'no': 24, 'unknown': 66} c and d unknown at both ports
same root, different parent chain retired; invalid or colliding chain rejected at both ports
six borrowed fields held before results, m1 alias replaced, six same-root changes rejected
66 action boundary cells, 16 at both ports, 18 excluded-start cells and two positive witnesses
12 deadline pairs, 8 incomplete scans, 4 assignment cases, full detail and both summaries
five empty-arm cases, V1 and single-start sensitivities for gap, unscanned and fGap
missing clocks: 576 cells plus empty cohort; qualification, reuse, F, D and research agree
36 invalid times, 216 authorized conflicts, 216 denials, three malformed requests
20 task and clock boundary cases; qualification and choice seals preserved
crossed tickets {200: 18, 403: 306} distinct identities [3, 17, 18]
base adoption=[4, 6] appearance=[3, 5] arrival=[3, 6] delta=[1, 6] bounds=[[-1, 10], [5, 12]]
whatif adoption=[4, 6] appearance=[3, 5] arrival=[3, 6] delta=[1, 6] bounds=[[-1, 10], [5, 12]]
recover adoption=[4, 6] appearance=[3, 5] arrival=[3, 6] delta=[1, 6] bounds=[[-1, 10], [5, 12]]
extra adoption=[4, 6] appearance=[3, 5] arrival=[3, 6] delta=[1, 6] bounds=[[-1, 10], [5, 12]]
positive adoption=[4, 6] appearance=[3, 5] arrival=[3, 6] delta=[1, 6] bounds=[[-1, 10], [5, 12]]
surveyGap adoption=[4, 6] appearance=[3, 4] arrival=[3, 6] delta=[1, 6] bounds=[[-1, 10], [5, 12]]
late adoption=[4, 5] appearance=[3, 4] arrival=[3, 5] delta=[-1, 3] bounds=[[-3, 5], [1, 4]]
lateReceipt adoption=[4, 5] appearance=[3, 4] arrival=[3, 5] delta=[-1, 3] bounds=[[-3, 5], [1, 4]]
withdraw adoption=[4, 5] appearance=[3, 4] arrival=[3, 5] delta=[-1, 3] bounds=[[-3, 5], [1, 4]]
gap adoption=[4, 5] appearance=[3, 4] arrival=[3, 6] delta=[-1, 3] bounds=[[-2, 3], [5, 12]]
unscanned adoption=[4, 5] appearance=[3, 4] arrival=[3, 6] delta=[-1, 3] bounds=[[-2, 3], [5, 12]]
omit5 adoption=[4, 5] appearance=[3, 4] arrival=[2, 5] delta=[2, 3] bounds=[[2, 5], [3, 4]]
once adoption=[3, 6] appearance=[3, 5] arrival=[3, 6] delta=[2, 3] bounds=[[1, 6], [3, 4]]
mixed adoption=[2, 5] appearance=[2, 4] arrival=[3, 6] delta=[1, 3] bounds=[[-5, 12], [3, 5]]
partial adoption=[3, 5] appearance=[3, 5] arrival=[3, 6] delta=[1, 2] bounds=[[-1, 10], [3, 4]]
silent adoption=[4, 7] appearance=[3, 6] arrival=[3, 6] delta=[1, 3] bounds=[[1, 6], [5, 12]]
outcomeGap adoption=[4, 6] appearance=[3, 5] arrival=[3, 5] delta=[1, 2] bounds=[[-1, 10], [2, 3]]
bothGap adoption=[4, 6] appearance=[3, 5] arrival=[3, 5] delta=[1, 6] bounds=[[-1, 6], [5, 12]]
18 registered cases plus 10 local trials verified

```

## 10BC-check.py

返回码 0

```text
R-FERRY V1 7/7 {'base': ([4, 6], [3, 5], [3, 5]), 'once': ([3, 6], [3, 5], [1, 2]), 'mixed': ([2, 5], [2, 4], [2, 5]), 'partial': ([3, 5], [3, 5], [3, 5])}
R-FERRY 9 independent goal pairs, qualification -> choice -> effect
R-CROSS V1 raw -11/50 standard 1/10 -> null | 1/18 -> 1/10
R-CROSS 6^4 roster/endpoint patterns, 200 rows but 194 groups, member and series replay
R-SERIES V1 Q role: also_without -> need_control -> also_without
R-SERIES uR/vR/party, 6 cut tests, forced raise, 5 omissions
R-BENCH 0..60000, missing, outside, fractional target/value/quartile
R-BENCH 31 registration changes, first 409, replay 410, denied 403
R-SERIES 63 build, rule, party and player changes, payments retained, comparisons held
R-SERIES 24 incompatible measurements, no derived amount, timing or direction
R-EARLY V1 3**8 cases, 729 conflicting routes {'YES': 1, 'NO': 6241, 'UNKNOWN': 319}
R-EARLY V1 {'EY-01': 'YES', 'EY-02': 'YES', 'EY-03': 'NO', 'EY-04': 'UNKNOWN'} outcome swaps 16, counter ['EY-02'] PROPOSE_ONLY
study/1 compare + discover invalid, retired and denied envelopes
study/1 A/B/C full and prefix, 48 revoked variants denied before status or decode
discover implicit ledger, changed projections, altered replay and purpose held
study/1 pending, partial, member, summary, principal and target coverage
B/C 2 out-of-window payments, 6 signal boundaries and 6 execution boundaries
R-EARLY V1.1 24 orders, sums 19/11/10 over 250, rep 04 edge 01 counter 02, review only
R-EARLY 9 end times, cumulative 1/25, leaked activity 19/100
R-EARLY 6 contradictory prefixes held by C and both E classifiers
R-EARLY 6 matched and 18 contradictory route pairs, 6 same-tick cases
R-EARLY 144 known launches, 432 missing launches; full empty receipts checked separately
R-EARLY 24 receipt bounds, opening tick, risk order, missing times and independent denials
R-EARLY 12 closure3 receipts retired, 403 first, closure4 recomputed
R-AUDIT unique 2/3, explicit repeat 5/9, new design pi=5/8 -> 19/27, no mixing
R-AUDIT 62 incomplete frames held, 486 explicit draws, C full read and J8 restored
R-EARLY J8 K 12 + V 36, M plan only, 5 observation variants, 17 identity/plan/input refusals
R-EARLY V1 proposal -> V2 evaluation input 48 synthetic windows, 7 altered proposals, 5 scope and 3 witness changes held
R-EARLY retrospective 60 windows including 12 M observations, separate from J8

```

## 10EF-check.py

返回码 0

```text
base [4, 6] [3, 5] [3, 6] [1, 6]
late [4, 5] [3, 4] [3, 5] [-1, 3]
omit5 [4, 5] [3, 4] [2, 5] [2, 3]
withdraw [4, 5] [3, 4] [3, 5] [-1, 3]
gap [4, 5] [3, 4] [3, 6] [-1, 3]
F: equal totals, changed premise / references / type / identity rejected
A → D → F: 18+10 ordered deltas, 25+13 fresh rows, b/c goal swap denied
A → D → F: five changes stop 15 fresh or reused analyses, historical comparison retained
E → F: eight pre-close and close statements, three successive late deliveries
C → E: 60 prefixes, V has 9 early, 8 blocked, 7 negative, 6 empty, 6 unknown
V: stratified group multiplicities 27 × 27, central 90% of recall differences ['7/17', '5/8']
F → E: 17 changed fields blocked, time boundary closed to new work
C → E: switches 1/32, fenced, unsafe reversions 0/3, r9 back to r7 content
E: five immediate replays preserved, 45 changed contexts denied or retired
C → E: 3 package changes, 3 outcome changes, 4 contradictions and 38 class swaps blocked
E: 8 post-review input changes retired old approval and blocked activation
E: alarm fenced before 43 unusable recovery inputs, late loss also blocked
E: approval and event time lower bounds, exact replay and six event conflicts checked
C → E: nine closure and receipt order boundaries checked in both versions
C → E: 18 closure observations, 4 constraints on unobserved departure, original model columns
E → F: two independent reviews, both legitimate returns, 14 mixed results declined
E → F: 5 lawful dossiers, 20 mismatches at consecutive decisions, no new publication
E: 32 alarm/restore combinations, 8 stable, 22 held, 2 recoverable, 20 malformed observations still fenced
E: 200 altered histories blocked, including replay after each commit
E: 31 damaged original records and 5 corrupted replay responses refused
C → E: four activation losses with M and J9 absent, stop time held on replay
E: four running totals stopped the batch before the reporting deadline
E: falling holds allowed, regressing totals and conflicting final settlement held
F → E: receipt expiry, switch lease and runtime fence at three activation times
F → E: 10 invalid clock cases and a corrected charge at the valid endpoint stayed fenced
F → E: 11 split settlements, receipt expiry, pre-signature loss and immutable signed observation
C → E: missing audit rows fenced r8. J8 and J9 re-filed without reusing a signature
A → D → F: cross-window result held, stale rows stopped, c alone refreshed and restored
A → D → F: 54 cross-window root collisions before results. Unknown routes retained
A → D → F: 36 missing time cases and 36 corrections refresh only the affected window
A → D → F: six equal-valued replacements retired the old evidence at its own stage
E: 18 foreign or out-of-window outcomes denied before and after approval
E and F: 80 revoked and reissued old-key combinations refused without content

```

## economics.py

返回码 0

```text
{'eligible': 3, 'ineligible': 2, 'pending': 1, 'adoption': [1, 2], 'appearance': [1, 2], 'arrival': [2, 3], 'use_arrival': [1, 1], 'other_arrival': [0, 1], 'unknown_use': ['EC-05']}
56 unordered or missing deposits, two balances and both schedule variants
120 technology observations checked against independent known bounds
24 closed or incomplete windows checked against independent milestones
EC6 rows cross-checked; ER2 observed endpoints retained, 0 eligible. Eight invalid fixtures rejected.

```

## research.py

返回码 0

```text
8 withdrawal and recovery cases, 5 independent action conditions, prompts follow actual unknowns
handoff 24 requests. Scores rebuilt; recipient, epoch, snapshot, support, omission and refusal checked.

```

## backtrace.py

返回码 0

```text
12 EC budget cases, old observation retired, pupil prefix retained, zero deposits rebuilt
accepted scope, source, request, recipient and unchanged prefix verified
54 action states, 108 false claims refused, 24 root assignments, 13 broken chains, 2 actual handoffs
32 q1 checks on missing labels, 4 same-seat contradictions rejected
84 same-seat and other-view permutations, two independent summary conflicts
42 prefix variations, 216 incorrect fields and 42 substitutions refused, original restored
35 window mutations, 30 exposed endpoints refused, 5 unobserved remain missing
9 time and assignment cases, invalid value and release refused, no known endpoint, original restored
12 clock pairs, two independent denials each, four unresolved tasks, two choice spans, two empty cases
155 game combinations; 4 changes to FG-02 and 8 false denominators or counts rejected
R-FERRY six snapshots and 14 deliberate corruptions; R-CROSS four cells and C009; R-EC four corruptions and three sealed inputs

```

## receipts.py

返回码 0

```text
R-FERRY: 8 study changes, two consumers, current and new keys, four changes at issue, independent R-EC
R-FERRY: actual and independent editions, ordered summaries, details and observations 72
reader withdrawals at internal projection boundaries 200
EC source changes and target switches 171
independent of time of invalid work record, observation vs prefix 448
effect and research_view: original and arbitrary keys, same-epoch mismatch, role loss, retirement, regrant and hidden source drift

```
