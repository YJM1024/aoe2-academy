# 两个公开赛程截点怎样复算

013 r1 · T006 · [US2、FR-003～005](spec.md) · [P04、M14、X05、X08、X09](proof/preflight.md)。本页供赛务和画像人员手工核验。两例使用真实比赛的公开记录，取证于 2026-12-29。**能重算在指定阶段列出的成绩。未取得两队当时的收取记录、授权录像、逐手禁选单或裁判系统日志，不能复原参赛者当时所知。** 任意其他赛事仍可只录三项。

|代号|冻结的赛程范围|在这个节点能做的事|
|---|---|---|
|G|The Garrison 2026 单人正赛，11 月 25 日赛程结束，胜者首轮四场。按赛事日和阶段截断，不臆定最后一局的 UTC 结束秒|排出下一轮对手，给 Hera 和 Vinchester 各准备一个分支。保留败者组去向待定|
|L|The League 2026 Division 1 联赛。先算前四轮，再按公开赛程列时截至 8 月 29 日 23:59 UTC 多算两场。第 5 轮 VIT 对 NOC 仍遮住|比较两版积分，按四局打满分配准备工作。录播可能早已打完，不能据此宣称是实战前一刻|

## 使用边界与手录

1. 本页的链接是**核验员入口**，整页、链接跳转、缩略图、页面标题和全赛季统计都可能泄露后续。只把阶段白名单里的指定字段另抄到离线练习版。下方“封存”仅供判卷。正文分栏便于人工核对，生产端须物理分开读取权限，不能把全文发到选手端再隐藏。
2. 每条保留赛事、届次、阶段、组别、双方、系列、局位、地图、阵容版本、字段、来源段、修订和取得日。开局实例、重开、补丁、实战发生、发布、本人实收、许可时段及同刻次序分别记录，缺项留未知。日期相同未必同一系列，局位相同也可能重开。多站转载同一成绩只计一次，异名先核身份。短号仅在这一页有效。
3. **赛程重建**用赛后读取的表逐行还原阶段前缀。来源有早期刊期的另标日期，只能证明存在相应报道。动态网页缺当日版本，晚刊的逐局补注连同推论均留在核验侧。**真实当时视角**按[17A](foundation.md)逐席查当时修订、许可、发生、取得、发布与实收。两例均无当时系统取得和本人实收证据，自动进入该视角的外部材料为零。不得用开赛时间代填取得或收取时间。切换聚焦方不切换权限。
4. 赛程和画像分开。按下列三项手录开两个独立练习房，均以目标系列尚未计入任何一局为假设起点。参赛方只列该场，其他队在阶段表里。胜局初值不含联赛积分。无真实服务时钟，`state.cut` 留空。未确认的地图池、文明池、实战席位均不硬填。

```json
{
  "G": {
    "format":{"text":"单人双败，胜者半决赛五局三胜","bestOf":5,"stop":"firstMajority","equal":true,"maxParties":2},
    "parties":["Hera","Vinchester"],
    "state":{"node":"胜者首轮结束，准备半决赛","game":1,"score":{"Hera":0,"Vinchester":0}}
  },
  "L": {
    "format":{"text":"三对三，循环赛四局打满，每胜一局一分，赢系列另加一分","bestOf":4,"stop":"all","equal":true,"maxParties":2},
    "parties":["VIT","NOC"],
    "state":{"node":"第五轮目标场封存，准备第一局","game":1,"score":{"VIT":0,"NOC":0}}
  }
}
```

分别传给 `core.open`，再用 `event.read(room)` 与 `profile.read(room,null)`。预期为条件备战、双方公开空态。下面的赛程算式独立手算。B 保留 `Series.slot` 的预备局位 1、`Series.right` 待证。不能把拆分小分套为固定胜平负积分，也不能为运行简化禁选例凭空补规则。C 只取可证的索引，不把局位写成 `profile.opportunity`。

## G　谁已经确定，谁还要等

[主办方 10 月 20 日名单](https://beingesports.com/de/aoe2/news/everyone-attending-the-garrison-2026)的单人部分列出表中八人，另列的团队决赛与本房无关。[11 月 25 日当日预告](https://www.reddit.com/r/aoe2/comments/1y4z4fe/the_garrison_2026_day_1/)可查对阵次序与双败规则。常规 BO5，败者组决赛 BO7，总决赛 BO9。按 [AoE Tournament Elo 的 WB Round of 8](https://dev.aoe-elo.com/tournament/915/The-Garrison-2026)核赛事日、阶段、双方和比分。按 [AoeStats 的 Upper bracket / Quarter-final](https://aoestats.net/tournament/the-garrison-2026)核每局顺序、地图、胜方和文明。两张成绩表均为赛后重建。以下所有表的 **左、右均按本行队名顺序**，不表示游戏位置。

|编号|左|右|比分|逐局胜方|局位从 1 起的地图|
|---|---|---|---|---|---|
|G01|Yo|Vinchester|1-3|右右左右|Arabia、Nomad、Tidepool、Hammaburg|
|G02|Hera|Sitaux|3-0|左左左|Tidepool、Hammaburg、Ubari|
|G03|Liereyy|TaToH|3-1|左左右左|Tidepool、Nomad、Altstadt、Arabia|
|G04|ACCM|Sebastian|1-3|左右右右|Xingu、Hammaburg、Regicide Fortress、King's Hill|

4 + 3 + 4 + 4 = **15 个计分局位**，两位焦点选手各 1 个系列，共 7 局。逐局图名与胜方覆盖 15/15，未收取游戏录像 15/15，独立开局数未知。G01、G02 的交集只有 Hammaburg 和 Tidepool。前图两人各胜一次，后图 Hera 胜、Vinchester 负。例查 G01 第 3 局是 Yo 的 Berbers 对 Vinchester 的 Sicilians，G02 第 1 局是 Hera 的 Dravidians 对 Sitaux 的 Persians。地图相同，文明和对手都不同，不能把这两局当作直接交手。

**下一步。** 依[对阵表](https://aoestats.net/tournament/the-garrison-2026)的阶段连接，胜方两组为 Hera 对 Vinchester、Liereyy 对 Sebastian。首负者仍有比赛，败者首轮为 Sitaux 对 Yo、TaToH 对 ACCM。Hera 或 Vinchester 若胜，下一场对手取另一场胜者半决赛的胜方。若负，转败者组，需等对应比赛和落位核定。此刻不填其对手。三胜即止，若 2 比 0 仍要准备第三局，若 3 比 0 则撤下第四、五局任务。

**时点反例。** [11 月 26 日预告](https://www.reddit.com/r/aoe2/comments/1y5srws/the_garrison_2026_day_2/)与[赛事日历](https://aoestats.net/tournaments/calendar/2026/11)都把两场败者组及另一场胜者半决赛排在目标场之前。预告中只有当天首场时间固定。11 月 25 日赛程结束与目标场临开前之间还有这三场。它们的比分、首发信息及其产生的新对手均不得出现在 G。另开晚版须逐场核发布和收取。

**图池冲突。** [AoeStats 的 Map pool](https://aoestats.net/tournament/the-garrison-2026)列 11 图，等于上表首轮去重的 9 图加 Chandalar Lake、Chaos Pit。按图名对应时 Regicide Fortress 对到 Fortress，逐局模式要保留。[OpenBracket 的 Map pool](https://www.openbrackets.org/tournaments/the-garrison-2026)仅列 Arabia、Arena、Four Lakes，漏掉已见的 Hammaburg。两份清单不能并集或取交集作正式余池。向赛务补核正赛手册修订、地图包、例外和该场禁选记录，再核先手、保护、禁权范围、跨局重用与选权。候选图在前轮打过，不自动扣除，也不证明本轮合法。

## L　同一轮里先后出现的两个积分表

[主办方联赛表](https://theleagueaoe.com/bracket/division-1-group-stage)的 ROUND 1～5 是每行轮次、双方及比分的依据。忽略页首终榜。[Liquipedia 的 Schedule、Format、Map Pool](https://liquipedia.net/ageofempires/The_League)给下表的 UTC 列时、赛制、同分顺序和候选图池，可对照[发行方赛事页](https://www.ageofempires.com/events/the-league/)的 3v3。联赛打满四局，每胜一局 1 分，系列胜者再加 1 分。前两队进季后赛胜者组，第三、四进败者组。同分依次核交手、系列胜数、战胜对手的积分、单局加赛。多人同分处理细节和裁判解释待核。

各行最后一列按报道列序，**只作逐局复核**。L01～06 来自[8 月 16 日周报 Recent Results](https://buttondown.com/aoe2newsletter/archive/aoe2-weekly-recap-august-16-2026/)，L07～18 来自[8 月 30 日周报同栏](https://buttondown.com/aoe2newsletter/archive/aoe2-weekly-recap-august-30-2026/)，后者刊期晚于两个截点，连同选手明细从两个事前版本排除。胜方次序可以独立还原比分，未用它推断选图权。时间均为 2026 年 8 月的日与时分。

|编号|轮|UTC 列时|左|右|比分|逐局胜方|局位从 1 起的地图|
|---|---|---|---|---|---|---|---|
|L01|1|13 16:10|Capy|Van|3-1|左左左右|Migration、Crescent、Nomad、Tres Leches|
|L02|1|13 19:20|VIT|TAG|1-3|右左右右|Tres Leches、Frontline、Cape of Storms、Menindee|
|L03|1|14 16:00|DS|LY|1-3|右右右左|Team Acropolis、Migration、Tres Leches、Arabia|
|L04|1|14 18:30|W|NOC|2-2|右左左右|Migration、Cape of Storms、Arena、Arabia|
|L05|2|15 16:00|W|SZ|4-0|左左左左|Frontline、Cape of Storms、Menindee、Tres Leches|
|L06|2|15 18:15|TAG|DS|4-0|左左左左|Menindee、Arabia、Crescent、Grand Bara|
|L07|2|16 16:00|LY|VIT|2-2|左右左右|Crescent、Tres Leches、Arena、Frontline|
|L08|2|16 18:40|NOC|Van|3-1|左右左左|Migration、Nomad、Cape of Storms、Tres Leches|
|L09|3|20 15:30|DS|W|2-2|左左右右|Crescent、Fortified Clearing、Migration、Black Forest|
|L10|3|20 19:00|SZ|NOC|1-3|右右右左|Migration、Frontline、Team Acropolis、Menindee|
|L11|3|21 15:30|Van|LY|1-3|右右左右|Nomad、Menindee、Cape of Storms、Tres Leches|
|L12|3|21 18:00|Capy|TAG|3-1|左右左左|Menindee、Fortified Clearing、Nomad、Crescent|
|L13|4|22 15:30|LY|W|4-0|左左左左|Tres Leches、Enemy Archipelago、Nomad、Grand Bara|
|L14|4|22 18:35|SZ|Capy|1-3|左右右右|Nomad、Fortified Clearing、Migration、Crescent|
|L15|4|23 15:30|TAG|NOC|3-1|左右左左|Fortress、Cape of Storms、Arabia、Grand Bara|
|L16|4|23 18:15|Van|VIT|1-3|右右右左|Frontline、Crescent、Tres Leches、Menindee|
|L17|5|29 15:30|Van|W|1-3|右右右左|Frontline、Menindee、Fortress、Arena|
|L18|5|29 18:25|SZ|DS|0-4|右右右右|Cape of Storms、Team Acropolis、Frontline、Grand Bara|

缩写按[官网队名](https://theleagueaoe.com/teams/division-1)核对。Capy 和 Van 是 Onimaru Capybaras 与 Onimaru Vanguard，必须分队。W 为 Wonders，DS 为 DARKSIDE，SZ 为 SalzZ，LY 为 LingYuan，TAG 为 Taiwan Aoe Gamer，VIT 为 Team Vitality，NOC 为 Nocturna eSports。不可把 NOC B、其他赛事的同名分队或同一人在 G 的单人局混入。

**第一版 L4。** 只取 L01～16，最后一行列时为 8 月 23 日 18:15 UTC。16 场 × 4 = 64 个计分局位。L04、L07、L09 平分，无额外分，合计 64 + 13 = 77 分。VIT 的 L02、L07、L16 分别得 1、2、4，第三轮无对阵，6 胜图 6 负图加 1 场胜奖得 **7 分**。NOC 的 L04、L08、L10、L15 分别得 2、4、4、1，9 胜图 7 负图加 2 场胜奖得 **11 分**。

**第二版 L5。** 加 L17 的 Van +1、W +4，加 L18 的 SZ +0、DS +5，18 场共 72 个计分局位，合计 72 + 15 = 87 分。以下按 L4 积分次序列示，未打满同样场数，均为暂计。

|队|LY|TAG|Capy|NOC|W|VIT|Van|DS|SZ|
|---|---|---|---|---|---|---|---|---|---|
|L4 积分|15|14|12|11|9|7|4|3|2|
|L5 积分|15|14|12|11|13|7|5|8|2|
|L5 已列系列数|4|4|3|4|5|3|5|4|4|

撤去 L17、L18 应逐队还原 L4。VIT 和 NOC 分数不变，暂列由第六、第四变为第七、第五。**不能由此锁定晋级。** 目标系列从 VIT 视角试算四局胜数 0、1、2、3、4 时，两队分别新增 (0,5)、(1,4)、(2,2)、(4,1)、(5,0)。即使 3 比 0，第四局仍改变积分。双方各 2 胜可平分，无系列奖励。

**时间与分母反例。** [8 月 29 日周预告](https://www.reddit.com/r/aoe2/comments/1w1fszs)标记周六 SZ 对 DS 和周日 VIT 对 NOC 均为录播，周日目标场预排 18:00 GMT。[赛程表](https://liquipedia.net/ageofempires/The_League)目标场列 8 月 30 日 18:45 UTC。两者相差 45 分钟，均不能证明实打时间、谁已知结果或首次公开时刻。L5 加的是两行**按列时重建的成绩**，无当日赛果发布证据时禁止当作当时已公布。若只验完整轮次，停在 L4。8 月 30 日周报的近两周表少计首轮，VIT 为 7 − 1 = 6 分，NOC 为 11 − 2 = 9 分。不得把这个窗口当作全程积分。

**材料清点。** L4 的 64 个局位和增量 8 个局位均能在两期报道找到图名与胜方。8 月 16 日一期覆盖 24 个，其余 48 个仅在本次取得的晚刊中逐局核过。焦点两队 7 场 28 局中，首期覆盖 8 局，其余 20 局属晚刊。72 局均未获取游戏录像或重开历史。报道中的观看入口和录播标记不能充当可解析的录像。联赛候选池 15 图，不能用首轮已见或未见某图倒推禁用。两场均缺逐手顺序、禁权归属、隐藏与公开边界和文明余池，合法首手、实际禁图、未上场文明都待证。

## 双向核对个人和团队

**先核谁上过哪局。** [联赛报名页](https://theleagueaoe.com/teams/division-1)给 VIT 的 Hearttt（队长）、Hera、Liereyy，NOC 的 Running（队长）、Annotoph、Target331、Terz、PhilippHJS。页面列中位或边位只代表登记。未核目标场逐局上阵、交换及位置，VIT 即使只有三个报名姓名也不自动绑定。下表从[首期](https://buttondown.com/aoe2newsletter/archive/aoe2-weekly-recap-august-16-2026/)和[晚刊](https://buttondown.com/aoe2newsletter/archive/aoe2-weekly-recap-august-30-2026/)各场 picks 栏按姓名集合重算。下标为串内位置，顺序不代表站位。这里只核报道署名，与本人身份、实战操作者和报名生效时间分开。

|署名组|成员|各系列的 4 个局位，顺序同 L 表|出现数|
|---|---|---|---|
|V|Hearttt、Hera、Liereyy|L02、L07、L16 各 VVVV|12|
|X|Annotoph、Target331、Terz|NOC 的 L04 为 XYZY，L08 为 XZYY，L10 为 XXYZ，L15 为 ZYYY|4|
|Y|Annotoph、Running、Terz|同上|8|
|Z|Annotoph、Running、Target331|同上|4|

VIT 三人各 12 个报道局位。NOC 的 Annotoph 16、Running 12、Target331 8、Terz 12、PhilippHJS 0，合计 48 = 16 × 3。0 只表示本批报道中未列，不能宣称缺席、被禁或不会。只看早刊时，VIT 每人各 4，NOC 依上序是 4、3、2、3、0。剔除晚刊不能把剩下的 8 局扩大为全部 28 局。早刊也无参赛席位实收证据。

**再核可比性。** 下表是核验员在重建版可填的索引，每格均按本方计算。G 两个历史对照取 [AoE Tournament Elo 的 Previous Encounters](https://aoe-elo.com/compare/player/Hera/Vinchester/28/55)两条具名记录。L 的资格赛和正赛属于同届不同阶段，单列作跨阶段反例，不计作往届。未核建造版本、独立开局、具体职责、信号和权利时，四格中的选图偏好、临场反应、按时兑现与协同能力都为未知。

|分析方向|当届团队|当届个人|历史团队|历史个人|
|---|---|---|---|---|
|Hera 看 Vinchester|自身单人参赛，无队内协作格样本|自身 G02 三局，对方 G01 四局，未直接交手|本题不适用|Hera 在 2026 年 3 月 14 日 T90 Titans League 5 小组赛第 5 轮 1–2，7 月 1 日 Brazilian Dynasty 首轮 3–0|
|Vinchester 看 Hera|同为单人，无团队协作样本|自身 G01 四局，对方 G02 三局|本题不适用|相同两场从 Vinchester 看依次 2–1、0–3。两次方向相反，不能重复入样|
|VIT 看 NOC|自身 3 系列 12 局，对方 4 系列 16 局。只比双方都碰到的 TAG、Van，各 1–3、3–1|先查 V 的三人，再逐一对照 X、Y、Z；目标三席未证|未核同阵容往届。另见[7 月 26 日资格赛 VIT 3–1 TAG](https://liquipedia.net/ageofempires/Hearttt/Results)，与 L02 同队名、胜负相反|尚无获准且能对齐岗位、补丁的个人旧样本|
|NOC 看 VIT|自身 4 系列 16 局，对方 3 系列 12 局。相同对手得分相同，全程积分不同|先分别核五名报名者和三种署名组合，再查 V。未见第五人不能压低其评分|未核同阵容往届。[8 月 2 日资格赛 NOC 3–1 Oni Barbe](https://liquipedia.net/ageofempires/Nocturna_eSports/Results)的对手不等于 Van|同样缺各人可比的旧样本，不用队分代填|

**交给 C 的分母。** 每个方向、时期、团队或个人各建一格，未分席保留空态。以上局数是计分局位或报道署名次数。以“能自由选某地图”为例，必须另证当局谁选择、可见余池是否至少有另一合法选项、是否强制、是否真的选择。以“能按时接援”为例，另证授权视角、实收时间、独立开局、岗位、有效承诺、截止和到达。两例对两类问题都能确认 **0 次合格机会，真实机会数未知**，不算 0% 或胜率。整份元数据即使补齐，也不能由选择代替执行。若撤去一个报道，先撤其独有的逐局注释与署名计数，其他来源独立支持的比分保留。

## 材料全部撤掉后怎样备战

仅用前面三项重新开房。没有阶段表时不展示前轮积分、旧局图名、报名人选或历史表现。保留领队手录的目标场和规则。目标对手也未知时用待配对方，先做方级条件计划。

- **G 双向。** 两边各自先列能接受的地图条件与备选。若本方先选，等正式余池、合法后续和选权确认再提交。若对方先选，等公开后重查；若原候选遭禁，撤依赖它的文明搭配并验证第二项。若仍缺条款，只演练“首局落后、持平后进入决胜局”的准备顺序，不能发正式选图或断言对手会选什么。
- **L 双向。** 双方均先为四个局位留准备量，列观察、支援、留守三项待分配职责。只在赛务确认人选和位置、规则准许且队员接受后绑定。换一人只撤依赖旧搭档的联动，未确认接替前不下达移交指令。若系列已 3 比 0，继续备第四局，禁止套用 G 的停止条件。丢失录像仍能算积分，丢失计分条款则保留比分并停算积分。禁止指导或权限不明时不向实赛推送。

## 封存　以下只供赛后核验

每行在生成练习输入前移除。G 取[逐场结果](https://dev.aoe-elo.com/tournament/915/The-Garrison-2026)及[半决赛逐局](https://aoestats.net/tournament/the-garrison-2026)。L 取[官网第 5 轮](https://theleagueaoe.com/bracket/division-1-group-stage)及[赛程、Trivia](https://liquipedia.net/ageofempires/The_League)。完整后续轮次、终榜、奖金和赛后评级同样默认排除。

|编号|日期|对阵|比分|核验侧附注|
|---|---|---|---|---|
|G05|11 月 26 日|Sitaux 对 Yo|1-3|败者首轮|
|G06|11 月 26 日|TaToH 对 ACCM|1-3|败者首轮|
|G07|11 月 26 日|Liereyy 对 Sebastian|2-3|另一场胜者半决赛|
|G08|11 月 26 日|Hera 对 Vinchester|3-2|依次 Hammaburg、Chaos Pit、Tidepool、Ubari、Nomad。Hera 负胜负胜胜，首局 Mongols 对 Magyars|
|L19|8 月 30 日|Capy 对 LY|4-0|第 5 轮另一场|
|L20|8 月 30 日|VIT 对 NOC|2-2|两队各加 2 分后为 9、13。第二局 Frontline。其余三局的图序、本场逐局名单和文明未核，四局皆无原始录像|

G08 的五图不能解释谁主动选图。L20 的第二局报道不能作为事前针对该图的依据。若事后为新时点结算，先由赛务确认并新建修订，旧版预测和未采用路径不能继承赛果。

## 资料岗自查

**取证。** 逐场对照赛程与结果表，再以另一列的胜方序列核比分。公开网页有整页直开失败的情形，使用 web.run 可读的索引正文，未封存网页快照。日期、图名、局号、比分及署名以本页摘记为复算输入，来源更新需另存修订并复核。最初按焦点两方前四轮算分，复查发现 8 月 29 日已有两条第五轮排期，且其中一场和目标场都标录播。已拆 L4、L5，并撤去把列时解释为实打时间的前提。

**复算方法。** 在本目录用 `node` 标准输入执行下列代码，无下载。读取上文两份三输入及 28 行赛程用例。计分核对使用逐局列，阶段输出只取对阵和积分所需字段，G 以 B 的 `schedule` 核实下一轮。先检查正确值，再轮流替换每一个封存比分、一个未公开文明说明和一条晚刊图序。可见项作阳性对照，互换 G02 的胜者和单改 L02 成平局须改变对应结果。

```sh
awk '/^```js$/{test=1;next} /^```$/{test=0} test' sources.md | node
```

```js
const fs = require('node:fs'), assert = require('node:assert/strict')
const core = require('./kit/core'), event = require('./kit/event'), profile = require('./kit/profile')
const doc = fs.readFileSync('sources.md','utf8')
const inputs = JSON.parse(doc.split('```json')[1].split('```')[0])
const rows = doc.split('\n').filter(x => /^\|[GL]\d\d\|/.test(x)).map(x => x.split('|').slice(1,-1))
assert.equal(new Set(rows.map(x => x[0])).size,28)
assert.equal(rows.length,28)
for (const data of Object.values(inputs)) {
  const room = core.open(data), c = profile.read(room,null), b = event.read(room)
  assert.equal(b.status,'conditional')
  assert.equal(b.right,null)
  assert.equal(c.matchups.length,2)
  for (const dir of [...c.parties,...c.matchups]) for (const cell of [dir.current,dir.history]) {
    assert.equal(cell.team.status,'empty')
    assert.equal(cell.players.length,0)
  }
}
let count = 0
for (const row of rows.filter(r => r.length > 5)) {
  const [score,seq,maps] = row.slice(-3)
  assert.equal(score,['左','右'].map(side => seq.split(side).length-1).join('-'))
  assert.equal(seq.length,maps.split('、').length)
  count += seq.length
}
assert.equal(count,87)
function phase(list,n) {
  const g = [], l = [], pts = {}
  for (const [id,...fields] of list) {
    const i = Number(id.slice(1))
    if (id[0]==='G' && i<=4) {
      const [a,b,s] = fields
      g.push({id,a,b,winner:s[0]>s[2]?a:b})
    }
    if (id[0]==='L' && i<=n) {
      const [round,time,a,b,s] = fields, [x,y] = s.split('-').map(Number)
      assert.equal(x+y,4)
      l.push({id,round,time,a,b,s})
      pts[a]=(pts[a]??0)+x+Number(x>y)
      pts[b]=(pts[b]??0)+y+Number(y>x)
    }
  }
  const fixtures = [...g,{id:'A',a:{winner:'G02'},b:{winner:'G01'}},
    {id:'B',a:{winner:'G03'},b:{winner:'G04'}},
    {id:'C',a:{winner:'A'},b:{winner:'B'}}]
  const bracket = event.schedule({parties:g.flatMap(f=>[f.a,f.b]),fixtures})
  assert.equal(bracket.ok,true)
  return {bracket:bracket.fixtures,l,pts}
}
const ref = [16,18].map(n => phase(rows,n))
assert.deepEqual(phase(rows.filter(r=>!['L17','L18'].includes(r[0])),18),ref[0])
assert.deepEqual(ref[0].bracket.slice(-3).map(f=>[f.status,f.a.party,f.b.party]),
  [['ready','Hera','Vinchester'],['ready','Liereyy','Sebastian'],['conditional',null,null]])
const order = ['LY','TAG','Capy','NOC','W','VIT','Van','DS','SZ']
assert.deepEqual(ref.map(r=>order.map(p=>r.pts[p])),[[15,14,12,11,9,7,4,3,2],[15,14,12,11,13,7,5,8,2]])
let checks = 0
for (const [k,n] of [16,18].entries()) {
  function edit(id,j,v) {
    const copy = structuredClone(rows)
    copy.find(r => r[0]===id)[j]=v
    return phase(copy,n)
  }
  for (const [id] of rows) if (Number(id.slice(1))>(id[0]==='G'?4:n)) {
    const col = id==='L17'||id==='L18'?5:3, old = rows.find(r=>r[0]===id)[col]
    assert.deepEqual(edit(id,col,old==='2-2'?'1-3':old.split('-').reverse().join('-')),ref[k])
    checks++
  }
  assert.deepEqual(edit('G08',4,'另一个未公开文明'),ref[k])
  assert.deepEqual(edit('L10',7,'删去晚刊图序'),ref[k])
  assert.deepEqual(phase(rows.filter(r=>r.length>5),n),ref[k])
  assert.equal(edit('L02',5,'2-2').pts.VIT,8)
  assert.equal(edit('G02',3,'0-3').bracket[4].a.party,'Sitaux')
}
console.log('核对局位',count,'逐项替换',checks,'两版积分',ref.map(r=>Object.values(r.pts).reduce((a,b)=>a+b)))
```

**实见。** 两房均为 `conditional`，选权未知，两个对位方向均无可用画像样本。G 下一轮两组就绪，胜者组决赛待定。首轮 15 与联赛 72 共核 87 个计分局位。L4、L5 得 77、87 分，移除增量还原 L4。两版分别换 8、6 个封存比分，赛程输出逐项相等。阳性对照出现 Sitaux 和 VIT 8 分。

**复测范围。** 另把 G 的 4 行图序和胜方、L 的 18 行列时及逐局表与本次网页摘记逐行比对。首次取代码误把 JSON 开头选成 JS，外部对照脚本也误在查找时递增行号。改为整行匹配代码围栏、每系列只编号一次，重新执行比对，22 场未见差异。上述命令只验本页摘记、内存内白名单、B 的有限赛程及 C 的无材料入口。独立开局、实战纪律、本人所见、服务权限、完整赛事引擎、界面侧信道与真实推荐效果均未验，须另取证。
