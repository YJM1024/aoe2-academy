# 12 隔离复算

b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c

Python 3.12.16 · 逐件比对 120 件 · 新编正文 394 处本地引用 · 仓外内容未载入。

## ../proof/pack.py 12 b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c

返回码 0

```text
12 120 b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c

```

## relations.py

返回码 0

```text
三树原件互查、147 对两端、108 项、含外部点数 (Counter({'双端': 95, '外部技术': 34, '外部功能': 18}), Counter({'供给边界': 83, '规则设计': 25}), 141)
检出对象互换、末项缺失、重复、错验法、漏关系、错接原树要求

```

## 12A.py

返回码 0

```text
requests Refs 360 kinds 16
ports Refs 602 kinds 14
装包与影响 ['08', '10', '12', 'N04', 'N05'] ['34e26f4cda47', '05ad17b00d75', 'f4f55d6be660']
66 个字段各移除其来源，8 个错值，1 条绑定遗漏，4 个夹带变更，3 个错父均拒
木材 缺省=显式100 b642be45f2a971beaff1439a14681ef80062e5e4ef1a100f514b4b048c90f788 零 ab48e42268b9aaf59eb7c25d6c69174f2a4ec2fbcb7b73e5e99a79c66da6402d
独立四项 应有4 入库3 完整1 冲突1 域外e，撤目录保留清单
转运两义，斥候撤旧称仅科技，海岸同码两包
端口 s1 s2 d1 d2 d3 d4 d5 d6 d7 含目录双向。分拆 陆+2 海0，合并 陆+1 海+2
距离差 +16 -16 0，改准备或去规则 +16，单查近路 [('G1', 'short'), ('G2', 'short')]
独立路线登记 72 组，配对缺证或相斥 48 组。词录缺失、布局错缺与无规则逐层核对
规则原值、缺件、冲突逐字段组合 5832 组，另核错型目录、双侧独立值、惰性取件和恢复
从演习原件到原格逐层止读 96 组，错型容器只核类型
四支原距与速度交叉 1024 组，进入相依规则 320 组。另验两向极值差与错端值
海岸两包联合筛选 140 自定义零、缺录、撤权、重查及独立分支
拆并移交撤件两向及焦点 128 相邻组独立，更名净差 +5 仅限端点
更名源件逐撤及冲突 15 双向，旧称拒读，原词独立，重授可查
独立业务键分配，解锁两模式两通道，12 个效果字段逐撤
两组四态交叉，正反点查 128 全册与两种分页，未知涉及范围、无权、错对端与局部恢复
原名、词条及数差 20 种环境，逐侧两证相斥 72 组，另验异域和失权
逐模式检索、释义和配置 176 格，另核错型、改码、许可、语言与别名

```

## 12B.py

返回码 0

```text
h1 ["ok",{"hypothesis":{"damage":{"value":13,"unit":"hp","step":1}}}]
h2 ["ok",{"hypothesis":{"damage":{"value":7,"unit":"hp","step":1}}}]
h3 ["ok",{"hypothesis":{"damage":{"value":16,"unit":"hp","step":1}}}]
h4 ["ok",{"hypothesis":{"damage":{"value":10,"unit":"hp","step":1}}}]
h5 ["unverified",{"gap":"effective_ms"}]
h6 ["unverified",{"gap":"target"}]
t1 ["ok",{"hypothesis":{"feasible":true,"route":"B+C","finish":{"value":42000,"unit":"ms","step":1}}}]
t2 ["ok",{"hypothesis":{"feasible":false,"shortage":{"value":40,"unit":"gold","step":1}}}]
t3 ["unverified",{"gap":"actor"}]
t4 ["ok",{"hypothesis":{"feasible":true,"route":"D","finish":{"value":45000,"unit":"ms","step":1}}}]
resume-01 ["ok",{"hypothesis":{"route":"B+C","remaining_ms":[37000,37000],"finish_ms":[42000,42000],"margin_ms":[3000,3000],"feasible":true,"due":{"food":{"value":50,"unit":"food","step":1},"gold":{"value":60,"unit":"gold","step":1}}}}]
relative time ["ok",{"hypothesis":{"feasible":false,"route":"B+C","finish":{"value":42000,"unit":"ms","step":1}}}]
A+B+C {"due":[90,60],"finish":42000,"timeline":[["A",1,0,12000],["B",1,12000,32000],["C",2,12000,42000]]}
A-ready=False [[42000,90,60],[62000,90,60]]
A-ready=True [[30000,50,60],[50000,50,60]]
A>B>A rejected ValueError
D independent 45000
wait lab2 50000
critical path sold as executable rejected AssertionError
resume 2/5000 ["ok",null,[37000,37000],[42000,42000],[3000,3000],true,{"food":{"value":50,"unit":"food","step":1},"gold":{"value":60,"unit":"gold","step":1}}]
resume 1/5000 ["ok",null,[57000,57000],[62000,62000],[-17000,-17000],false,{"food":{"value":50,"unit":"food","step":1},"gold":{"value":60,"unit":"gold","step":1}}]
resume 2/None ["unverified","progress_ms",[37000,42000],[42000,47000],[-2000,3000],null,{"food":{"value":50,"unit":"food","step":1},"gold":{"value":60,"unit":"gold","step":1}}]
resume 1/None ["unverified","progress_ms",[57000,62000],[62000,67000],[-22000,-17000],false,{"food":{"value":50,"unit":"food","step":1},"gold":{"value":60,"unit":"gold","step":1}}]
resume 2/0 ["ok",null,[42000,42000],[47000,47000],[-2000,-2000],false,{"food":{"value":50,"unit":"food","step":1},"gold":{"value":60,"unit":"gold","step":1}}]
resume 2/2000 ["ok",null,[40000,40000],[45000,45000],[0,0],true,{"food":{"value":50,"unit":"food","step":1},"gold":{"value":60,"unit":"gold","step":1}}]
bounds [42000,42000]
bounds [42001,54000]
bounds [42001,42001]
invalid ["invalid_request","invalid_request","invalid_request","invalid_request","invalid_request","invalid_request","invalid_request","invalid_request","invalid_request","invalid_request","invalid_request","invalid_request"]
underfunded ["ok",{"hypothesis":{"feasible":false,"route":"B+C","due":{"food":{"value":50,"unit":"food","step":1},"gold":{"value":60,"unit":"gold","step":1}},"shortage":{"food":{"value":1,"unit":"food","step":1},"gold":{"value":0,"unit":"gold","step":1}}}}]
insufficient funds hidden rejected ValueError
pause+rate 12000
gap null
two orders ["18","17"]
mul then add [["mul","10","15","15"],["add","15","17","17"]]
noncommuting order hidden rejected AssertionError
commute ["12"]
intermediate rounding ["14","15"]
round evidence missing rejected ValueError
food as hp rejected ValueError
half even ["2","4"]
exception ["drill"]
exception ["force","r7"]
mutual exclusion cycle rejected ValueError
team [10,12,10]
shared unknown [8,10]
complement [10]
building only [[13,7],[16,7]]
unknown order [13,16]
armor gap [null,7]
invented hit rejected AssertionError
notice only [[650,900],[550,750],[-100,-100]]
DES05 A [9000,1002]
DES05 raw [1144065,1147224,1148225,1008202,1009008,1009021]
last window [3159,1001,819,13]
first window [3159,null,819,13]
command only [null,null,null,null]
no command [3159,1001,819,null]
generation break [null,null,null,null]
east/south [false,true]
queue [30000,"full",null]
wood [175,135,36,0,4,171]
transit [[135,0,36,4]]
missing refund [[60,36,0,4],[135,36,0,4]]
invented 100 available rejected AssertionError
hold before/after [0,0]
layouts [3,6,5,2,"3/4","4/5",36.0,[],3]
gap distribution [30,42,30,6.0]
distance rings [12.0,3,1]
101 replay [3,6,5,2,"3/4","4/5",36.0,[],3]
101 first [3,6,5,2,"3/4","4/5",36.0,[],3]
root with contradictory layouts rejected ValueError
101 alone [0,0,0,0,null,null,null,[],0]
seat shape rejected ValueError
seat shape rejected ValueError
seat shape rejected ValueError
seat shape rejected ValueError
root missing [2,4,4,2,"3/4","3/4",36.0,["s3"],2]
seed collision rejected ValueError
missing seat [3,6,4,1,"1","1",36.0,[],3]
restore seat [3,6,5,2,"3/4","4/5",36.0,[],3]
detour [true,false]
victory ["A","tie","unknown"]
travel1 outer ["ok",{"hypothesis":{"duration":{"value":42000,"unit":"ms","step":1}}}]
travel1 short ["ok",{"hypothesis":{"duration":{"value":18000,"unit":"ms","step":1}}}]
travel1 clear "inapplicable"
travel1 clear "unverified"
travel1 clear "ok"
FG G1 [42000,1518000,6000]
FG G1 [42000,1518000,0]
FG G1 [42000,1518000,-4000]
FG G2 [50000,1510000,-2000]
routes [42000,18000,50000,18000]
delta [16,8000]
withdraw child [42000,18000,null,18000]
reissue child [42000,18000,50000,18000]
withdraw M [null,null,null,null]
I partial [null,null,null,null]
I released [42000,null,null,null]
I revoked [null,null,null,null]
drop speed [null,null,null,null]
exception+0 [42000,1518000,6000,4,6,3,5]
exception+6000 [48000,1512000,0,4,6,3,5]
exception+6001 [48001,1511999,-1,4,5,3,4]
separate all-seven assumption [3,4,3,4]
seven margins [-1,6999,-2001,1999,11999,999,-1001]
FG-05 short adoption bias rejected AssertionError
two clocks [6000,-4000,1564000,true]
two clocks [-4000,-4000,1564000,false]
observed margins [-22000,-12000]
distance-only vs speed [-2000,23000]
ceil 334
zero speed rejected ValueError
same selected course ["ok",{"hypothesis":{"duration":{"value":12000,"unit":"ms","step":1}}}]
finite results only {"distance_u":9223372036854775807,"duration_ms":9223372036854775807,"latest_ms":0,"margin_ms":-1,"arrival_ms":null}
extra beyond accepted input rejected ValueError
original point still required rejected ValueError
U independent ["alpha","beta"]
V unresolved [5,6]
U provenance after ban ["beta"]
U none false
wait subtraction [false,true]
seconds as ms rejected AssertionError
ER1 [[90,90,140000,true,110000],[60,60,140000,false,110000],[90,90,160000,false,110000],[60,90,140000,null,110000],[90,90,140000,true,110000],[90,90,140000,true,110000]]
ER2 [[146000,false],[146000,false],[166000,false],[146000,false],[146000,false],[146000,false]]
same tick [true,null,false]
lack funds 20
changed consequence true
revealed start/delivery [[true,true],[false,null],[false,null],[null,null],[null,true],[false,false]]
first nonnegative tail 30000
replace ER1 with ER2 rejected AssertionError
legal orders [["ABC",62000],["ACB",62000]]
surplus food {"value":40,"unit":"gold","step":1}
well funded but actor unknown "unverified"
signal now/revealed [[true,true],[false,true]]
no legal lab (0, 1, False) rejected ValueError
work unaffected 62000
no legal lab (2, 5, True) rejected ValueError
work unaffected 62000
strike evidence [true,false,false,false,false,false]
coexist/strengthen [["B","C"],false]
conditional only [true,false]
joint prerequisites/age 144
t3+B ["conflict",{"gap":"completed","limitations":["actor"]}]
t3+AB ["unverified",{"gap":"actor"}]
early residual ["C"]
facility boundary true
facility boundary false
distinct channels 2
effect requires op rejected ValueError
effect requires selector rejected ValueError
effect requires trigger rejected ValueError
effect requires field rejected ValueError
effect requires channel rejected ValueError
effect requires arg rejected ValueError
effect requires group rejected ValueError
effect requires repeat rejected ValueError
effect requires duration rejected ValueError
effect requires order rejected ValueError
effect requires round rejected ValueError
effect requires basis rejected ValueError
seven threshold [[3,4,3,4],[3,3,3,3]]
ER boundary [true,false]
comparison ["ok",[[40,8,1],[180,5,3]],[[40,10,1],[180,7,3]],{"value":16,"unit":"hp","step":1},{"value":16,"unit":"hp","step":1}]
comparison sources ["stats-building","stats-domain","stats-hit","stats-order","stats-unit","stats-upgrade"]
stats_no_hit ["unverified",true]
stats_wrong_seat ["unverified",true]
stats_wrong_generation ["unverified",true]
stats_missing_age ["unverified",true]
stats_missing_civ ["unverified",true]
stats_missing_projectile ["unverified",true]
stats_missing_settlement ["unverified",true]
stats_other_build ["unverified",true]
stats_confounded ["unverified",true]
stats_no_match_grant ["unverified",true]
stats_order_missing ["unverified",true]
stats_cutoff_order_missing ["unverified",true]
stats_precedes ["unverified",true]
stats_late ["unverified",true]
qualitative only ["unverified",false,"qualitative_building_bonus"]
independent sample retained {"value":16,"unit":"hp","step":1}
independent loss ["conflict",{"value":15,"unit":"hp","step":1},{"value":16,"unit":"hp","step":1}]
stats_revoked ["unavailable",null]
stats_hit_revoked ["unavailable",null]
not_registered ["unavailable",null]
stats_early ["ok",5000]
stats_wider ["ok",5002]
authorized_same_proof_restored ["ok",5001]
wrong observation evidence rejected ValueError
missing sample scan 0
no authorization no scan null
earlier sample ["unverified",[[40,8,1],[180,5,3]],13]
gap civilization ["unverified","civilization",false]
gap age ["unverified","age",false]
gap effective_ms ["unverified","effective_ms",false]
stats invalid ["invalid_request",null]
stats unavailable ["unavailable",null]
birth coordinates [[4,1,1],["m4"],[51,52,53]]
seat predicates [{"1":"inside","2":"inside"},{"1":"outside","2":"inside"},{"1":"inside","2":"missing"}]
initial only true
partition axes 9
inconsistent copy rejected ValueError
ambiguous source rejected ValueError
ambiguous source rejected ValueError
ambiguous source rejected ValueError
ambiguous source rejected ValueError
position conflict rejected ValueError
position conflict rejected ValueError
swap seats [3,2,1]
repeat root by seed [3,0,1]
unproven root [3,0,1]
late position [3,0,1]
one tile and restored [6,0,0]
same cutoff old/new [5003,0,null,5003,1,"OBS1-late-fix"]
no read stats_revoked null
no read stats_hit_revoked null
no read stats_no_match_grant null
clock restoration [5000,5001]
V1 starts [["FG-02/A","FG-02/B","FG-03/A","FG-04/A"],["FG-01/A","FG-05/A"],["FG-06/A"]]
V1 occurrence [["FG-02","FG-03","FG-04"],["FG-01","FG-05"],["FG-06"]]
V1 known and bounds [[6,[4,5,7]],[5,[3,4,6]]]
missing protocol [[0,[0,7,7]],[0,[0,6,6]]]
local known and bounds [[5,[4,5,6]],[4,[3,4,5]]]
global 6001 windows [[4,[3,3,4]],[1,[0,3,4]]]
global 6001 games [[4,[3,3,4]],[1,[0,3,4]]]
global 7000 windows [[4,[3,3,4]],[1,[0,3,4]]]
global 7000 games [[4,[3,3,4]],[1,[0,3,4]]]
global 7001 windows [[3,[3,3,3]],[0,[0,3,3]]]
global 7001 games [[3,[3,3,3]],[0,[0,3,3]]]
global 8000 windows [[3,[3,3,3]],[0,[0,3,3]]]
global 8000 games [[3,[3,3,3]],[0,[0,3,3]]]
global 8001 windows [[2,[2,2,2]],[0,[0,2,2]]]
global 8001 games [[2,[2,2,2]],[0,[0,2,2]]]
global 13000 windows [[2,[2,2,2]],[0,[0,2,2]]]
global 13000 games [[2,[2,2,2]],[0,[0,2,2]]]
global 13001 windows [[1,[1,1,1]],[0,[0,1,1]]]
global 13001 games [[1,[1,1,1]],[0,[0,1,1]]]
global 18000 windows [[1,[1,1,1]],[0,[0,1,1]]]
global 18000 games [[1,[1,1,1]],[0,[0,1,1]]]
global 18001 windows [[0,null],[0,null]]
global 18001 games [[0,null],[0,null]]
7001 exact latest [49001,1510999,-1001]
7001 earliest boundaries [999,0,-1]
possible start -43000 "yes"
possible start -42000 "no"
impossible or malformed start -41000 rejected ValueError
impossible or malformed start -46001 rejected ValueError
impossible or malformed start -42000.0 rejected ValueError
impossible or malformed start True rejected ValueError
impossible or malformed start None rejected ValueError
unproved choice rejected ValueError
unproved choice rejected ValueError
unproved route rejected ValueError
V1 admissible but excluded [false,-43000,null,null]
excluded still checked FG-02/B rejected ValueError
excluded still checked FG-06/A rejected ValueError
excluded still checked FG-05/A rejected ValueError
excluded still checked FG-02/C rejected ValueError
unknown window rejected ValueError
malformed scope ['FG-02/B', 'FG-02/B'] rejected ValueError
malformed scope FG-02/B rejected ValueError
malformed scope ['FG-02/B', 2] rejected ValueError
malformed scope [['FG-02/B']] rejected ValueError
malformed scope False rejected ValueError
negative extra rejected ValueError
fractional shift rejected ValueError
boolean duration rejected ValueError
route (0, 41999, 90, 100) {"feasible":false,"within_deadline":false}
route (0, 42000, 90, 100) null
route (0, 45000, 90, 100) null
route (3000, 45000, 90, 100) null
route (3001, 45000, 90, 100) {"feasible":false,"within_deadline":false}
route (3001, 45001, 90, 100) null
route (3000, 45000, 89, 100) {"feasible":false}
route (3000, 45000, 89, 99) {"feasible":false,"affordable":false}
route (3001, 45000, 89, 99) {"feasible":false,"within_deadline":false,"affordable":false}
route (3001, None, 90, 100) null
route (3001, None, 90, 59) {"feasible":false,"affordable":false}
slot competition {"feasible":false,"within_deadline":false}
completed A removes veto {"gap":"actor"}
D settled {"food":0,"gold":0}
known both {"feasible":false,"shortage":{"value":40,"unit":"gold","step":1},"within_deadline":false}
known money only {"feasible":false,"shortage":{"value":40,"unit":"gold","step":1}}
known open {"feasible":false,"route":"B+C","finish":{"value":42000,"unit":"ms","step":1}}
age optimistic veto {"feasible":false,"within_deadline":false}
candidate exclusions B [["missing_prerequisite"],["missing_prerequisite"]]
candidate exclusions ABCD [["forbidden_D"],["exclusive_BC"]]
candidate exclusions BCD [["missing_prerequisite","forbidden_D"],["missing_prerequisite","exclusive_BC"]]
common prerequisite restored [{"B":["A"]},{}]
route late falsely sufficient rejected AssertionError
route mixed falsely late rejected AssertionError
open catalog falsely exhaustive rejected AssertionError
same register [{"food":50,"gold":60},{"A":12000,"B":20000,"C":30000},30000]
second use rejected ValueError
untrusted snapshot rejected ValueError
replaced duration rejected ValueError
changed conditions rejected ValueError
same result other input rejected ValueError
unfunded attempt rejected ValueError
expired authorization rejected ValueError

```

## 12C.py

返回码 0

```text
C1 items 5/1/1/1, rows 5/1/1, atoms 2/2/2/2; U=2000ms roots alpha,beta; 3/5 registered, 1/5 complete
C2 restart 1234+876543 matches full; atomic failure, altered field, parent rule, observation or grant blocked
C3 units, zero, malformed duplicates, v2 isolation/repair/withdrawal, orphan, inverse and cycle checked
C4 3000=1000+2000ms; 7099 hidden/7100 known; translation follows source; permission windows, purposes and N26 checked
C5 M G1 42000/18000 G2 50000/18000ms; withdraw child leaves 3; parent leaves 0; I 84 alone insufficient; I+R 42000
C6 re-sealed false values, edges, hit count, locator and coverage rejected
C7 three clips -> one known match, no unseen transfer; missing projectile or settlement blocks actual hit
C output 18333ace58b3634a79d7b89590d30f9215aa46f30473777916c3508a4d726427
C8 3x3 cutoff/known, adjacent scope, row5 locator and 5 invalid cuts checked
C9 outside only 0/2; mixed, extra conflict and unknown denominator excluded
C10 2 purposes x 7 authorities x 6 time bounds; reacquisition, expiry and prior authority checked
C11 edition class-roots@1: same match, series, other library, union, reassignment and gaps
C12 O9 empty scan, snapshot and window changes, correction and denial checked
C13 42 mixed rule pairs, multi-cause, evidence, 6 forgeries, expiry and repair
C14 14 distance inputs, limited reads, evidence, isolation, 6 forgeries and repair

```

## 12D.py

返回码 0

```text
C→D 七项 {'G1.U.duration': 2000, 'G1.V.power': None, 'G2.V.duration': 1000, 'G1.outer': 42000, 'G1.short': 18000, 'G2.outer': 50000, 'G2.short': 18000} V 冲突；同值换证重核，四类坏件前后各拒一次。
布局问题与规则问题依次复核，查空不造 65，规则到期不撤独立布局。精确中间值与耗时界已核。
两族、两用途分别核相斥、缺项及并存。独立距离、到期、伪改、净件复核。
O9 总时 3000，等待 1000，实启提前 1000 转冲突，删除实启待核。交集 {'G1': {'proof': ['s.1'], 'state': 'separate'}, 'G2': {'proof': ['s.2', 't.2'], 'state': 'conflict'}, 'G3': {'proof': ['t.3'], 'state': 'separate'}}
12→11→12 ['received', 'limited', {'ref': '44/terms@1', 'path': '/value', 'scope': ['G1', 'standard', 'wiki', 'teach'], 'origin': '19/76b8284ef97552d5c6c6844fa78e1f629c3af6de37255e6b59cebd5c6cc38cdd@1'}, 'stopped', 'blocked', None] 新证与再次停用、乱序和六项缩权已核。
Q1 同题三址只计一次，组合缺项；信心、私评不改词义。 ({'basic': [1, 1], 'joint': [0, 1], 'empty': [0, 0], 'pending': None}, {'q1': [1, 1], 'q2': [1, 2]}, ['joint'])
复验：异行四组、九窗、三处原件漂移、六处撤权、复发前逆向禁止与三项时界均拒错。
异议受理：三附件与无关根、三种权利右端、31/32 秒旧批和重建对照 24 组。无取得、迟可用、异窗、换权与换证原票均拒。
异议复用：4 种未用译文，7 个实用授权逐项到期。独立冲突、迟到回执及净稿再取已核。
合成最小输入 {"anchor": "p", "build": "G1", "language": "zh", "original": "升级后仅建筑受影响，宜提前研究。", "span": [0, 16], "task": {"ask": "圈出限定，列歧义、依据和所缺证据。不得补数或裁决。只回JSON。回传mode和anchor，subject为主体，clauses逐条含span原文码点半开区间、verb、target、condition和布尔polarity，alternatives列条件备选，need列补证。用词限building、research、started、completed、effective、unknown、activation、cost、counterexample及给定动作。", "mode": "suggest", "verbs": ["modify", "recommend"]}, "unit": "U"}
模拟路由 small / large / human，401 退人工，400 可用，提示或回执越界拒收。
课堂账 {'trace': [['r1', 0, 8], ['f1', 3, 0], ['r2', 3, 6], ['f2', 8, 0], ['j1', 7, 0]], 'net': 7, 'held': 0, 'exceptions': [], 'per_thousand': 1750.0, 'per_rule': 3.5} 越线实扣 {'trace': [['p', 0, 5], ['q', 13, 0]], 'net': 13, 'held': 0, 'exceptions': [['q', 'over_reserve'], ['q', 'over_cap']], 'per_thousand': None, 'per_rule': None}
V1 及时反例 FG-02/B。原 4/6，单窗 4/5。全加 6001、7001 重切 3/4、3/3，重判可判 1、0。补证点、区间、失证、同值换题和换代均已核。

```

## 12E.py

返回码 0

```text
book0 1 6000 [4, 6] [3, 5]
book5999 1 1 [4, 6] [3, 5]
bookB 1 0 [4, 6] [3, 5]
bookC 1 -1 [4, 5] [3, 4]
book7001 1 -1001 [4, 5] [3, 4]
6001 ms, 1 hit in shared book vs all 7: [4, 5] [3, 4]
bookA→B→C→A, shared partitions, 4 wrong outputs blocked
text 6 x 8, study and project 6 x 5, 3 corrupt grids held
V1, resliced labels, subwindows and groups, empty lookup, supplement and denial
12 identity transitions, 84 scans, 13 distinct books, original recovered
2 roots x 2 purposes: layout first, derived bounds, rule review after repair
exact milliseconds, independent bounds, missing new eligibility and recovery
4 routes, 4 thresholds, 2 selected starts, actual 1540000→1582000, M 4→3→0, I 0→1→0
U 2 roots→blocked→beta only, V conflict→pending, changed bytes/receipts/rights rejected
wiki acquisition, effective rights, expiry, reacquisition, stale input checked
analysis acquisition, effective rights, expiry, reacquisition, stale input checked
O9 same window / late / shifted / wrong locator, N26 holds both uses
dual revoke b or h2: both gated, retries and blocked rollback checked
A=1..4 on/off/on/off, 5 failed, 6 both live, old delivery/retry held, rollback rights checked

```

## 12F.py

返回码 0

```text
w0/success ok 65/supports/params 2 8 0
w0/degrade unverified 65/supports/params 1 1 0
w0/deny unavailable 65/supports/params 0 0 0
again0/recover ok 65/supports/params 2 8 0
w1/success ok 65/supports/params 3 9 0
w1/degrade unverified 65/supports/params 2 2 0
w1/deny unavailable 65/supports/params 0 0 0
again1/recover ok 65/supports/params 3 9 0
w2/success ok 65/supports/params 5 16 2
w2/degrade build_required 65/supports/params 1 1 0
w2/deny unavailable 65/supports/params 0 0 0
again2/recover ok 65/supports/params 5 16 2
w3/success ok 65/supports/params 3 5 0
w3/degrade conflict 65/supports/params 1 1 0
w3/deny unavailable 65/supports/params 0 0 0
again3/recover ok 65/supports/params 3 5 0
w4/success ok 65/supports/params 4 8 2
w4/degrade unverified 65/supports/params 1 1 0
w4/deny unavailable 65/supports/params 0 0 0
again4/recover ok 65/supports/params 4 8 2
w5/success ok 65/supports/params 6 41 22
w5/degrade inapplicable 65/supports/params 4 6 1
w5/deny unavailable 65/supports/params 0 0 0
again5/recover ok 65/supports/params 6 41 22
h1/port ok 65/supports/params 4 4 2
h2/port ok 65/supports/params 4 4 2
h3/port ok 65/supports/params 4 4 2
h4/port ok 65/supports/params 4 4 2
h5/port unverified 65/supports/params 0 0 0
h6/port unverified 65/supports/params 0 0 0
t1/port ok 65/supports/params 3 9 6
t2/port ok 65/supports/params 3 6 4
t3/port unverified 65/supports/params 0 0 0
t4/port ok 65/supports/params 3 9 6
s1/port choose_identity 65/supports/params 1 2 0
s2/port ok 65/supports/params 1 1 0
d1/port ok 65/supports/params 3 4 0
d2/port ok 65/supports/params 3 4 0
d3/port unverified 65/supports/params 2 3 0
d4/port unverified 65/supports/params 2 3 0
d5/port ok 65/supports/params 3 5 0
d6/port unavailable 65/supports/params 0 0 0
d7/port ok 65/supports/params 5 13 0
m1/port ok 65/supports/params 1 1 0
m2/port ok 65/supports/params 4 4 0
m3/port ok 65/supports/params 4 8 1
m4/port ok 65/supports/params 5 16 2
m5/port unverified 65/supports/params 4 4 0
m6/port unverified 65/supports/params 4 4 0
m7/port unavailable 65/supports/params 0 0 0
m8/port unverified 65/supports/params 0 0 0
m9/port ok 65/supports/params 5 16 2
w8/port unverified 65/supports/params 0 0 0
w9/port ok 65/supports/params 5 16 2
完整逐项核对 请求/有数据/65/支持/参数 [[24, 18, 56, 186, 53], [30, 28, 77, 144, 31]]
在研：足额、边界、缺证、余额与结构、许可及旧服务复验完成
六端结构、八种状态、目录原序、整队依赖、两种替换和 M 独立入口复验完成
E 两用途分离，封锁、同值换件、部分恢复、旧定位与当代拒绝均符合预期
可见页 [a,c]、[e]，换版拒旧页，跨空间、撤权、代次变化均未返原定位
历史标记、攻击冲突与命中缺证分开，保留独立基础值
同源重出非未见，课堂按房间、全员与主持权限判揭晓。私评、作答与题面分离
跨库曝光、同系列换题、跨房唯一原答、全员锁答、重连及失权恢复均重验
同名逐项读回，模式、两包、人数、零值、缺件、换模式、端点更名及原词已查
并列定义、条件属性、理论命中和 OBS1 独立许可、三时钟、撤权和缺证已核
四种原词×11 步查回首次窗口、原词和过滤，撤权、重发、旧键重用均符合预期
构建缺失及恢复、权限叠加、无关文明冲突，嵌套整数错型数 1040 每项叠加过期和撤权
交叉拒绝同号同值 9 对，拒绝伪造、变更、无据和跨授权，原证与重试分别可查
空组合显式修订逐处改错 209 项，分别核当代与旧代，回位与原词同验
受控观察 54 组点读与区间、同刻序、实际截止、空读补件与撤回复核
七窗三种重切与重判，九个增时值，按期启动的反例、补证、撤证与恢复已核
六端逐侧错源 1008 次均拒，不签凭据。合法缺版、错配、共享地图、重授与空查分验
同次排程、两类冲突、未穷尽目录与合并否决，文明、起点、截止、先修和余额组合 288
当前与历史侧控制变化 1104 次，另外复验两种重获权及在研实取费用
从六份原读取分别倒查共同先修、乙限制、乙路线、费用与槽，受影响项 6/4/2/4/4
名称两端、两向焦点、全册和旧称 20 组，同次有据调用 221
名称全册和词表分页 92 页，等答异据、回位、受限、换件与新权分别核验
删去先序项，两个目录各试三种焦点并逐页核原依据。删去任一主体，旧称和差值均停止
独立词情境与两个模式的配置 46 次，未知场景与失权均拒绝
模式登记、行序、释义与配置 52 组。逐次核实同册读取、精确原行、续查与回位
两册显示词变化 140 次。固定登记、配对、封路、反例及原件缺项分别重验
原词回位仅用有据视图。七个域外请求、五项答复变化和同答换件逐一核验
六项规则两两缺错互换，十问合计 300 次。另验整件未取、战术独立缺件及 95÷3
三种布局、八问、现行与历史共 48 组。每组五种视野内无值同答，另核错时、撤权与独立的 35 时刻
图谱首尾两页均按当页取证。读尽、撤项、改原行、改条件、空页与读权中断逐次复查
九类缺距或错距叠加规则问题各十问，均未读规则。另查总表和单侧十种异常
原值、乘法中间量、耗时、最迟启动与余量逐层查界。耗时合格时无关的到达溢出不阻断
替换倍速、换距、近路与封路各查实取。旧案例遇同耗时异料、原行移动、距离或速度变化均停用，恢复后重取

```

## 12AB-check.py

返回码 0

```text
F47～51、K1 合计 17 项，双向 23、20，交 17、并 26
含共同供给 A 22、B 31、重叠 7，合 46 项，24 个主对象，72 对双向反查
实体卡 → 两份清单，10 类型 66 字段逐行 7 列一致
查同名 7 次，双向目录 14 次，按实际成员核增删、更名、缺口和拒读
拆分与合并的缺边、缺用途、全查和焦点 100 次，按组分页，另核未受影响的改名与两端差值
交叉冲突、已知与未知影响范围，点查 80 次，逐一对比全册、分页、检索、失权及恢复
名称三种证据两侧交叉，另变用途、对应边、属性适用期和生命，核全查、两向焦点与端值 {'ok': 8, 'unverified': 256, 'conflict': 168}
F 词条与返回词分开取 84 次，检索与目录续读共 93 页，换据刷新、失权停读
完整与缺证、相斥、延续及恢复共 21 份，正反焦点 168 次，逐页 264 次，经 F 核目录、端值、检索、点读与依据
名称同答异因 6 对，交叉错配、停用和重授，关掉再制答后仍保留原记录
90 组名称取用回到原表，区分有权查空、撤权未查、直接命中和相反原文
互换原册、撤一条及补证 12 组，逐一核同次取件与旧证，另核撤成员和三种原因并存
跨版装包，两种通道按组分开，19 组坏效果逐一拒收，4 组错域首建换身份且拒续修
同名显式选中及撤回，h1～6、t1～4 的状态、缺口、路线与带单位的结果一致
两文明与未证文明，各 16 种完成集经 B、F 核对，26 组冲突，时代回溯 144 次，逐一撤权
在研与已付的独立排程 248 组，含绝对时点、0 与未知、上界和截止前后 1 毫秒
余额不足叠加结构错误 14 次，另核 2 个旧端口拒绝在研字段
无在研的绝对截止、已生效与延迟开放两槽互换 96 次
EC1 六局，ER1 与 ER2 独立重算；到账、先序、槽、价格及工期 420 次交叉
双构建四路，47 次条件试算；距离差独立于准备和他路，换距与右侧改速分列
两路通行、同速、整队和地形状态 108 次，明确否决与缺证分列
外路词录两册各十变，逐题重取 1080 次，涉及 G1 旧词的 45 次停用，其余原答不变
四条固定路线失去有效登记 40 组，另叠 12 组两端关联矛盾，独立一端和旁路仍能核对
独立去来处、撤配对、缺右登记和双表重排后的实证位置经 F 反查
原 54 题中有 24 份取固定布局或身份，逐份核同次实读与未读的字段
实际资料 30 种相斥与缺项并存。210 次逐条返回两因，90 次与规则无关
单项、三项及以上错缺、缺终点且准备错误等 170 次，保留独立原距或可动点
缺整份规则、明确封路、人数不足、队形或可动依据缺失、权利拒绝分别重验
两端九种组合分别查差、换距和整包。另查 104 次上层失效，未读子项、独立反例和右值逐项核
现行及获准旧版的同答换证须刷新，先补速度仍冲突，再修人数后可重算
原距、改距、同耗时异依据及右侧更短四题各九入口，不得另取默认件
两册四路 384 组时界与算术，每组独核全量及六种部分结果，输入超界另拒
前台极值 270 次，核读到的原值、实际求算、基线及替换的部分结果，非法原值与恢复另验
R-FERRY 单窗及全域各四档，验原标签、精确点、临界失格、越界待核与恢复
原标签按资格重切，单窗 4/5、3/4，全域另题 FG-05/A 余 999 毫秒，两项 3/4
R-FERRY 按 V1 逐窗与逐局独算，2944 组适用范围和缩窗端点，另验 81 组证据可用性及 13 组实启
B、E 两套资格及分类复核 144 组，另逐列核六行绝对时刻和 book7001 三个启动界
两席独立布局，撤证组合和确定复现乱序 96 次，空分母未给比率
独立坐标题，36 组范围端点，异尺寸与非初始时点单列，另拒绝六组同根、坐标及种子错误
别名与原码、110 类限词、两类同名词的查选和模式、跨版两端、非空案例与原位失效经 F 复核
双模板分模式逐行复核 148 组，可信 112 组，连同原位经 F 读三口 444 次
两构建逐项点读 13 个词条，重排行号与回位、名册、错版、错侧、权限和语言缺口
别名和原位两侧各选原码、本名或别名，交叉模式、凭据及撤回 288 次，实读 148 次
地图配置两页，换词行、改食物、失去标准登记与恢复，23 种无关词条状态与双模式共 46 次
海岸两包、两模式、1～5 人、指定及未选尺寸、食物数值与缺证经 A→F 复核 240 次，含空查与零值
两类对象同域并列，12 组生效时点、4 组时代文明、19 组实伤和缺证，另核 112 组发生至读取顺序
B→F 的观测取用 45 组，点与半开检索窗各自登记，空扫和命中同界，三种无权均未扫
记录 F 实际取用的 B 样本键，核 7 组原样本、另证、模拟差分、无权与撤回
同号同值的 9 对异问，双向换据、无据、伪据、变答均拒，关掉再制答后原记录仍可核
旧代次叠加六种错误，另核 16 组隐藏成员与来处的失权优先，缺构建且可读时只留缺口
W 的 24＋30 个响应与原件逐字段相符，46 份有数据并可取回 133 条可见依据，无数据不发凭据
按 A 原登记核五类六题的域、版、修订、撤回和重授 72 组，双侧互换或改为自定义 48 组
原题变参 324 组 {'ok': 170, 'conflict': 59, 'unverified': 95}，其中 21 组缺文明但能否定，核实排除 92 支、相容排程 340 支、原值和各次实际读边
当前、历史和双侧混合共 336 组，逐侧判刷新、撤历史、无关右侧和原条件留存
科技扩展 972 次复核时代与目录，核明、未核和禁用分别判断
四次独立试改先修、禁用、互斥、工时，实读键和 66 一致，旧据可追，错配和撤权被拒
在研同次核验 48 组，未足额未排程、撤权未读，改件、换环境、换输入及重用均拒
已检出 6 个注入的错报，涵盖选首项、进度填零、同刻冒认入账、重复布局、先修冲突和默认量

```

## 12CD-check.py

返回码 0

```text
原表与三树反查：12.4 共 26 项 40 对，加入 11 个交接点共 37 项 65 对。
本轮追溯：T043 八项，T045 四十项，去重 45 项 73 对。连同历史对照共核 53 项 83 对。
传输 8、原行 7、子项 8，45 组断点交叠倒序复原。登记 3/5、完整 1/5，孤证 V 仍待核。
7099 无 O9，7100 可核。公告缺文、缺语种或撤权均阻断转译。分析无 M.R 只得距离。
同域扣除排队 1000 ms 后相符，缺等待未核，改少 1 ms 冲突，异域不反驳。
U/V：4 根撤留 16 组。逐项核原行、子证、冲突和撤一根后的同值换件。
M 64 组、I 8 组独立撤留。撤 M 后仅长无耗时，I 全证重建 42000 ms 待审。
改 beta 为 2001 ms 后冲突，撤一根复核。改 M 共用准备与速度，验截止、取整与恢复。
错距、缺权限边、漏冲突方各两次均被拒。错单位值及撤源前旧稿亦拒。
12→11：收件无展示，限域后可见。撤权先拒，另发后旧决定过期，回撤及乱序均封锁。
全称与存在：空到三项、完整和不完整共 160 组，按可能补全独立求交。
G2 单格冲突。最小片段、引文、授权截止、路由和账例，净额 7，千根 1750，每项 3.5。
独立目录： 27 种目录内外、错量纲及缺项组合，目录外不增登记。
九个可知/截止组合、三次异行、四个撤权原单及两次独立新单核验。
D/1 与 D/3，收件、限域、撤回全部 12 种顺序及补拉，无迟到复活。
O9 当次读 29～32，先限域后到期，回拨不复活。伪改正文后自算摘要，两侧均拒。
FG-02/B 满足 V1 及时启动，仍晚 3 秒。实启点未知，增 1 ms 后两种解释分判。
E3/E4 区分完成与生效，数组与同名键对象分判。含在途预留再核升级资格。
原件、授权与同源：15 个限制，核母件、转译、同局、系列、复合与跨库来源。
O9 两用途 10 种空查凭据，2 次按原窗补证，2 次未获权未扫，独立投影不带隐藏证据。
O9 晚知六题，24 次空查，见证后 2 次坏实启、1 次缺实启、3 次有值。另撤权六次未扫。
6 个异议组合，2 个用途。登记相交格后，原投影停、待发稿拒、旧票拒。重审另发并核 11。
三种右端，三项必查附件，两种缺证形式，共 18 题。另核五次换证及两种错窗。
旧批送审、接收、裁决、投影与停用。到期停 7 组，独立保留 2 组。另验两用途当刻发布及原批再读。
四种重授及三种双冲突单撤。重授不补旧取得，合法重取后重签，独立冲突仍可查。
E 勘误六行逐列相符，核七窗 42 次读取及 24 次可动时刻。book7001 最迟 1510999 ms。
D/E 分别重切及重判，复核下游。单窗、七窗各 23 个增时量，撤证、点、区间、冲突另测。
11 校对件同值异点、异域、授权代次、撤证及原窗独立性已核。
E 同名目录一窗改七窗全换证。F 单室及双室各验 9 种曝光，未知或已见无可选题。
C→D→E→F：两用途 30 次许可边界，时刻 30 重取、错用旧票、晚 1 秒方可用。
整件审查 84 对相斥及缺项。M、I 两用途点验处置、撤权、净距离与重签。
11 内部提案、E 原窗及图谱两页反例同据。撤一侧后刷新，撤权先拒。
20 个无效距离或缺项按原支办理，不取相依规则。 28 次整数交付边界及独立距离。
七窗与首窗各试上界、上界加一及最大增量。区分失格、待核与仍然有效的原反例。
7 个来源的 128 种同时撤留，逐组复算字段和路线。

```

## 12EF-check.py

返回码 0

```text
更正（目录，可动，最迟，余量） [('bookA', 1512000, 1518000, 6000), ('zero', 1512000, 1518000, 6000), ('early', 1512000, 1512001, 1), ('bookB', 1512000, 1512000, 0), ('bookC', 1512000, 1511999, -1), ('late', 1512000, 1510999, -1001), ('bookA', 1522000, 1518000, -4000), ('bookA', None, 1518000, None), ('bookA', 1512000, 1518000, 6000)]
补丁 39 组，书号、成员、依赖、作用域和临界值
六条勘误表逐列反查，六种目录各五次可动边界演算
按 V1 独立重切和换窗 23 个增时值、三种作用范围，另验错窗、补点和撤销
续排 34 组含边界和未知进度，另查缺两种资源及六处错填
requests {'answer': 18, 'evidence': 56, 'supports': 186, 'reject': 6, 'parameters': 53}
ports {'answer': 28, 'evidence': 77, 'supports': 144, 'parameters': 31, 'reject': 2}
图谱原反例回读 V1，五种失效保留独立规则
旧三项重构、目录焦点回查、编队缺件、六端历史失权与用途
旧代次逐整数错填 1000 例，另查失权叠加 110 例
逐一替换显式引用 {'unavailable': 533, 'refresh_scope': 59} 另核未知构建 624
无构建、无主体、五项残缺、显式焦点和缺文明叠加冲突
内部两用途各十项反查，缺件、错批、换件、再撤
六端逐一核验内部获准件与独立读者授权，撤右端、撤配对及母件阻断原结论
时点、母子件与重取 {'wiki': 24, 'analysis': 24}
双域半批、迟到和逆序通知、逐侧失权及重复读取
停用题、成员失权、合法空查、换截止续页与回跳
附题 travel1 外路与近路各三态
原码、规范词、别名、两端更名和数值，地图 5 种读取与攻防 5 种观测
跨库根、系列、缺历史、两室锁答、同人重连与主持权限
12 对同值异问或环境，双向拒绝错配，另测异值、无回执、输入变化和合法重试
原词四式各 11 步，词条到盲窗再回原位及恢复，逐条查 65 和 66
独立样本 24 组命中与空查，时段、截止、可知序、撤权
隐藏成员、地图修订、别名、回位及合法入口，交叉核构建与代次
逐侧查来源登记 42 题，另核诚实空查和重新取权 {'ok': 49, 'refresh_scope': 132, 'build_required': 62, 'unavailable': 736, 'choose_identity': 1, 'unverified': 12}
逐侧查配置、摘要和来源修订 153
排程费用、时限和完成项，独立验 16 种完成集、两个目录状态和三个文明条件 {'ok': 312, 'unverified': 228, 'conflict': 612}
两类冲突及相邻有效输入、开放目录和续排共九件，逐项查九种更正范围
现行和历史交叉给定态 25 题 {'refresh_scope': 49, 'same': 138, 'unavailable': 123, 'restored': 100}
布局层损坏，编辑和消费实际停止位置 {'unverified': 32, 'conflict': 52}
已核路线的交付边界 {'静态与整队': 48}
耗时边界对资格和旧观察的影响 {'可计算但不合格': 18, '待核窗': 18}
固定演习，前台各层数域 {'耗时可交付': 66, '仅布局': 27, '原距冲突': 28, '原速冲突': 11, '耗时越界': 22, '余量独立判定': 15, '请求超界': 3, '替换duration': 7, '替换成立': 12, '替换margin': 3, '替换speed': 2}
同码、同耗时与案例回位，四种实际入口 {'需刷新': 28, '仍准': 8}
单独路线，编辑处置、冻结、独立对照与重新取件 {'零距离': 4, '错型': 4, '空值': 4, '缺键': 4, '超界原距': 4, '独立提议': 4, '最大耗时': 4, '耗时超限': 4, '超界原速': 4, '原题': 4}
两根、两用途，整件审批与普通读取 {'复合问题': 4, '只补速度': 4, '全部纠正': 4}
复盘与原局，按可知前缀核公开答复和时钟 {'获权实读': 16, '未证或晚知': 120, '时钟相斥': 72, '其中复盘混合': 16, '身份并布局': 4, '无权': 8}
相邻缺件与冲突 {'规则整件': 18, '并列战术或分支': 6, 'member同字段异处置': 4, '拒显式点查': 3, 'pair同字段异处置': 3, '布局复合': 7}
正向复算两端、两路、比赛、复盘与两种替换 300 {'w0': 20, 'w1': 20, 'w2': 20, 'w3': 20, 'w4': 20, 'w5': 40, 'm1': 20, 'm2': 20, 'm3': 20, 'm4': 20, 'travel-outer': 20, 'travel-short': 20, 'bundle': 40}
图谱小页、来处、可见集、旧句柄和新授权 {'读页': 17, 'refresh_scope': 15, '空页': 7, 'unavailable': 3}
按实取规则逐项判定，单缺、相斥、并存、未取与恢复 {'原300conflict': 210, '原300保留': 90, '附加组合conflict': 90, '独立conflict': 173, '独立保留': 124, '独立unverified': 80, '不越过先决条件': 4, '无权': 13, '编队未证': 3, '恢复': 13}
课堂回位适用范围、实际反例、失权与恢复 {'课堂名称': 17, '拒绝无凭据': 8, '无名称视图': 29, '变化与复原': 9, '同答异证': 2}
双侧词录分别变更，含回位、无来处、比赛九态与原码实例 {'受影响拒绝': 32, '保留原答': 436, '实例与原位': 78}
显式登记、图谱、反例、替换与双侧取证 {'登记': 288, '近路登记': 288, '配对': 126, '近路配对': 126, '逆序': 18, '端值': 72, '规则': 72, '近路条件': 36, '双侧并发': 4}
旧位置与道路附题 {'unavailable': 5, 'refresh_scope': 6, 'ok': 10, '附题行程': 30}
共享、分行、缺项、错型和次序，原件与完整请求逐模式 {'逐件查证': 53, '成员拒读': 13}
跨构建、同号异类、别名与来处、语言 {'实读': 16, '重授': 4}
词码和可见配置同换，标准两页、自定义一页，另核权利和原料变化
两模式配置，另逐项核旧授权代次 {'无关变化保留': 46, '拒绝': 20, '局部缺食': 2}
同答视图反向互换，另叠加全部失权 {'ok': 6, 'refresh_scope': 14}
原单译文后缺证或失权，另批不取译文 8
原名与配对正反向 {'焦点': 160, '拼页': 120, '整册': 40}
原名经 F 实取及回读 {'catalog': 100, 'search': 60, 'endpoints': 40}
同值两次读取、按实际给定态回位与分页 {'同答错票拒绝': 34, '有权回位': 5, '逐页': 88, 'unavailable': 48, 'refresh_scope': 48, '停用回位': 15}
原入口更正、查空、跨域、缺侧、恢复 {'原册变体': 52, '缺先序成员逐页': 6}
查空或有正文，旧批再用与同刻重建 {'拒绝': 90, '30秒可受理': 48, '可另受理': 78}
三种必要附件缺证且失权，另核独立冲突、值守登记和两用途恢复 {'停用': 6, '重发': 6}

```

## bridge.py

返回码 0

```text
词典→选择→B 与 F 双算→回查 229 组，另核 16 缺额、64 错参、旧端与权限
C→D→E→F，两个用途各核四路与 A、B，6 组依赖变化与 5 次加时，独立 I 另发后拒原定位
两组谱系各撤一边双向，六种地图配置及缺食，七组属性和实伤独立反查
两席两轴逐格临界与同源、异宽、缺位 320
目录值、分区与命中范围绑定不同身份 29 组。7001 及 book0 同号换规则通过
目录外计数、九组勘误时界和错行、六序撤回重放、两级建议及两用途取得时点
获准词表各版各模式点读和反查 [28, 14, 6]
异问同值的空答、有值和错时互换均拒，原凭据仍可查回。统计取用窗单点、截止及未命中
读端截断、硬冲突与证据不足同现、错构建与错窗、双版属性及样本空查
四个原词各 11 步，8 个回位，双室错答及已见或不明
不相关组的更名、增退、30→35 比较保留，全册如实报冲突
模式分录、行序、名与原码、布尔混入、撤权与重复 24 题
两种模式的原词定位、地图整查、逐页、按项及异问续页
两侧词录变化 100 次，旧来处另验，缺配对留基线与近路，补件重查
图谱的前提与反例分别续页，撤反例或缺原协议重取，逐页返查
同件规则冲突叠缺项 210 次，独立项目 90 次，恢复十个入口
同一布局的七个入口分别核四组速度和距离。另验两处矛盾又缺速、已知封路
两份独立原件两用途，分别补、同时补与撤规则 16 加四次未取
词条、所附实例和原定位各六次。同值换材、改一项、只改无关近路与恢复
全族仅一项可取。无合法原距不得先读规则，合法 1 得 500 毫秒 50
临界原距、速度、计算中间数及最终毫秒。四条问路与收录提案各 9
B、D、E 和读者复算七窗。恰到上界和无法出值按不同原因记，已知原标签和独立实到不丢
原名相斥与空证区分，两端合法值、无关增退均保留
目录、单组及属性比较 42 题，缺右属性时仍保留目录对应，另验单位、配对与缺属性并存
异议单实际受理 48 组，缺证、三类许可右端和无关资料分别核
撤去显式科技读权，构建已知或未定、当前或旧代均只提示不可读
四道求值题，另核两种错侧和本侧的缺版、旧代及未登记修订
六端点查，改变一侧来源 264 次，均无登记，另核 4 次同对象改模式提示刷新
读历史与现行 16 题 160 次对照，区分指定侧变更与历史许可收回
在研余额与同次排程，8 组欠款、足额、槽数与等值环境分别实读
未知文明与共同约束 144 组，缺先修与互斥冲突公答相同，检查依据可以区分
分别按原始分类、改窗重判逐项核 B 与 E 的七窗及整局 46 组，另给同窗精确时间三项
撤定义或单窗选择证据 35 组，另有已采用窗的局级存在性和独立实到不随之丢失
11 待审件与图谱原反例取相同依据，撤临界补件、原标签、授权与实到后分别重验
交给编辑的勘误表逐行实读六组时间、资格、扫描和分母

```

## downstream.py

返回码 0

```text
重切资格后原 V1 标签，余量 ms、采用、出现，原始 / 缺证 / 单窗 / 全窗 ({'FG-01/A': 6000, 'FG-02/A': 13000, 'FG-02/B': 4000, 'FG-03/A': 8000, 'FG-04/A': 18000, 'FG-05/A': 7000, 'FG-06/A': 5000}, [4, 6], [3, 5]) ({'FG-01/A': None, 'FG-02/A': 13000, 'FG-02/B': 4000, 'FG-03/A': 8000, 'FG-04/A': 18000, 'FG-05/A': 7000, 'FG-06/A': 5000}, [4, 5], [3, 4]) ({'FG-01/A': -1, 'FG-02/A': 13000, 'FG-02/B': 4000, 'FG-03/A': 8000, 'FG-04/A': 18000, 'FG-05/A': 7000, 'FG-06/A': 5000}, [4, 5], [3, 4]) ({'FG-01/A': -1, 'FG-02/A': 6999, 'FG-02/B': -2001, 'FG-03/A': 1999, 'FG-04/A': 11999, 'FG-05/A': 999, 'FG-06/A': -1001}, [3, 4], [3, 4])
原 V1 已证及时但不定位到点，增 1 毫秒后两解分离。重判 6001 及 7001（是、可判、待补） [(0, 1, 3), (0, 0, 3)]
五种命中集合、可签上界及两种越界。按窗判断待核，保留独立一窗和原记录
EC 原版可用木、最早、资格、实启和交付 [([90], 140000, True, True, True), ([60], 140000, False, False, None), ([90], 160000, False, False, None), ([60, 90], 140000, None, None, None), ([90], 140000, True, None, True), ([90], 140000, True, False, False)] 改版资格 [False, False, False, False, False, False]
共同已知 [('时限', '1560000'), ('可动', '1512000')] 单人提示另取。两号一人、全根首见、两室一答、全员锁定和回位。十种锁答错误与五种登记变动均不揭晓
获批且有匹配入口的主张、登记问题按组 (2, {'tempo': [1, 1], 'cost': [0, 2]}) 撤源 (1, {'tempo': [0, 1], 'cost': [0, 2]})

```
