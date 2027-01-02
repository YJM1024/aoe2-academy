# recv12front · takeover

review-a80027d16d3e · review-8e7e1c4c0a7a · 2026-12-27T16:43:37.331Z · gpt-6.3-astra / xhigh

归档对应 b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c

---

**009 r1 · T053 第二轮前端与产品交互接手结论：通过。阻断 0 项，必要依赖缺口 0 项。**

H＝`b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c`。首尾核包均为 12、120、H。额度 32%→31%，同周期。独立接手范围内，关键行为、取值、失败和恢复可由交接件确定，无需作者口头解释。结论限本阶段设计交接。

### 一、首轮疑问和假定的核销

|首轮疑问或假定|正式核对及差异|依据|
|---|---|---|
|在研未知进度可否从 0 时以前累积|明确禁止。进度是 `null` 或整数 0～min(11999,at_ms)，本题只需 0～5000 的区间。首轮更宽的无约束界不用|`extension.md:9–22`，`12F.md:107–110`|
|同名候选是否仅展示类型|检索只给有权 Ref。对每个候选再精确读 definition，显示原码、名称、释义和模式，玩家选定才求值|`12F.md:77–87`|
|原码专属分支、同 Ref 拆行是否合法|原码和中文名同走 search。先锁模式与来源，允许同 Ref 分模式各一条，重排须按实际原行取证|`12A.md:29–38`|
|配置元组与分页|第三、四项是人数闭区间，`s/w` 是内部行号。前端选项与升序键为 `small/wide`。两页均须消歧|`12A.md:49–75`，`12F.md:112–123`|
|原名缺证及相斥影响数差的范围|均须停止对应关系和数差，只保留独立名称及生命值，首轮未决定的联动范围已有明确裁决|`12F.md:127–148`|
|跨页反例撤回可否合法空末页|本题旧游标唯一处理为 `refresh_scope`，不能接受空末页代替刷新。完全无边另有独立合法空读|`12F.md:220–226`|
|近路改动是否使外路旧例失效|只改未使用近路，原批准关联仍有效。路程和速度都换，即使同耗时，旧例和旧回位停止|`12F.md:264–271`，`bridge.py:324–349`|
|证据、受控回位及跨局恢复|用公开 65、`supports` 和 `parameters`。内部 66 与公开返回凭据分离，地图、图谱、案例和原局各自重验|`12F.md:69,273–309`，`docs/architecture/des-05.md:37`|

### 二、可交前端的实现拆分及验法

**1. 共享读端与可见状态。** 以 `0002/out/contracts.md:6–20,39–48,66–69`、`ports.md:5–36` 和 `12F.md:40–69` 为接口。UTF-8 JSON，`schema=1`，独立 `request`，`op/purpose` 对应，`reader=session-A,epoch=7,language=zh-CN`；`sort=code,ref,page_size=10,cursor=null`。精确 Ref 为 `{kind,id,revision}`。G1 目录侧依次为 G1、standard1、book1、pub1、layout1 各首修订，配置与来源摘要分别为 64 个 `1`、`a`，导出、catalog/rules/public、synthetic/current。G2 用 G2、standard2、book2、pub2、layout2 和 `2/b`。自定义 G1 用 custom1、bookC1、pubC1、layoutC1 和 `3/d`。双侧有序，不能交叉补件。

先验证全结构，未知字段、布尔冒充修订、部分缺五项版本键报 `invalid_request`。无权、撤权、显式错误来源先 `unavailable`，仍有权但预期版本或代次改变 `refresh_scope`，均只回三键。版本五项全空且本侧对象合法才 `build_required`。消歧后按实质冲突、缺证、不适用分项；历史标志与状态分开。实测历史冲突 `conflict,true`，全历史仍有权经现行换版可继续，混合比较的现行侧换版须刷新。

客户端按完整范围、查询、语言、用途、分页、视图代次、揭晓和请求号检查回包。撤权先封锁旧读、提示、回位、导出和在途；重授权重新请求。授权空搜索 `ok,candidates=[]`，地图范围内无匹配 `inapplicable,options=[]`，不能混同失权。每个授权字段反查 65 的侧别、定位、轨和 `supports`。如 w2 的 ready 定位 `/match/ready_ms`，发生与可知均为 1512000；与规则 `/rules` 分列。

**2. 转运与在研试算。** 取 `s1` 外壳换 G1，`wiki/search`，`ref=null,term=转运,type=null,examples=false`。实得 `Technology/goal/1` 和 `UnitType/goal/1`，逐项 `entry,field=definition` 得研究目标 `/words/G1/0`、搬运单位 `/words/G1/1`。只在明确选择科技后进入 `evaluate`。

无在研按 `ports.json:t1` 的 `research.route`，已生效则 `completed=[Technology/A/1]`。在研按 `resume.json.request`，仅声明 `research.resume/1` 的服务启用。甲、5000 毫秒、当前食 50 金 60、截止 45000 含等，槽 1 `free_ms=null`，槽 2 如有为 0。`running` 带 drill-a 第 1 代、科技 A、槽号 1、已扣食 40 金 0、进度及 `checked_ms=5000`。

|实际复算|一槽绝对完成|双槽绝对完成|
|---|---:|---:|
|初始|62000|42000|
|A 已生效|50000|30000|
|已做 5000|62000|42000|
|已做 1999 / 2000|65001 / 65000|45001 / 45000|
|未知进度|[62000,67000]，false|[42000,47000]，null|

已做 5000 的剩余耗时分别为 57000、37000，剩余费用食 50 金 60。未知进度均 `unverified,gap=progress_ms`，仍给有证区间；进度 5001 为结构错。旧服务拒绝新增字段。食 49 实测 `ok,feasible=false,shortage={food:1,gold:0}`，不发完工时间。初始按 `finish` 耗时量解释，在研按 `remaining_ms,finish_ms,margin_ms` 三个闭区间解释。全部只进假设。证明为 `/teaching/tech-a`、`route-a`、`slots`，参数定位本次 `/ref` 和 `/query/context`。

**3. 海岸释义及配置。** 在内存拆 `coast1` 为标准“两种标准尺寸”、自定义“按人数指定自定义尺寸”，原码均 coast。两种行序、两模式、`coast/海岸` 两种检索均复算。标准在前时命中 `/words/G1/5` 和 `/words/G1/6`，对调后定位互换，模式和文字始终一致。两个模板独立消歧，地图配置证明 `/maps/coast1` 或 `/maps/coast2`，内部据同次 name_scan 追实取行和配置。

配置使用 `wiki/entry,field=map.options,type=Map,examples=false,setting={mode:standard,players:2,option:null}`。页长 1 先 small 80×80 食 100，再按原 `next` 取 wide 96×80 食 160。两页均 `choose_identity`，第二页 `next=null`，明确选 wide 后 `ok`。三人标准只得 wide，自定义双人 c1 72×72 食零。改模式却不换来源实测刷新。

保存各页输入游标、原词、过滤、末键和滚动位置，词条选项、配置详情和证明各自分区。实测第二页原视图回位 `ok`，错用首页视图或重排词条后续读均 `refresh_scope`。同次受托 `position66/frozen/reopen` 使用原实读依据，前端不自行合成内部凭据。

**自拟反例。** 同一用户同模式、同一目标、完全相同首屏值，分别由 `coast` 和“海岸”进入。两次数据相同，游标不同。双向交换游标均只回 `refresh_scope`，仅改变 `return_to.query` 也刷新；原游标各自仍能取 wide。再叠加撤地图权限，两者优先 `unavailable`。可据此验缓存不能只按目标和首屏内容合并。

**4. 版本差与改名。** `d7` 以 book1、book2 的 `diff/catalog,type=UnitType,focus=null` 先双向核全目录。原题依序新增 new、移除 old、u1→u2 更名。再用 `term_pair_request()` 的 `diff/endpoints,ref=UnitType/u1/1,right=UnitType/u2/1,field=base_stats.hp,unit=hp`。标准 early 未升级，实读 `/units/stats/u1`、`/units/stats/u2` 和获准时的 `/units/titleProof`。

- `name_missing` 返回 `unverified,unpaired,gap=mapping`，编辑补原名证明。
- `name_left` 唯一原行写旧卫而核准斥候，返回 `conflict,unpaired,gap=mapping`，编辑核原行并裁决。以上两项均保留斥候、先遣及 30、35，不给 +5；G2 旧称检索只剩科技 t1。
- `name_continued` 名称均斥候且有连续依据，返回 `continued,+5 hp`。反向验证 `name_homonym` 同名无依据时停止相减。`name_restored` 重新核证后恢复 renamed 和 +5。不得归因到中间补丁。

**5. 原局、外圈和案例。** 按 `requests.json:w2` 读 G1 的 fg1，seat1/observed/blind，FG-01、1512000 截止，领队第 2 代、map1。`match/joined` 给 facts、options 两修订和 deadline 1560000。实测 M 42000、L +6000，缺可知可动证明只报 `unverified,group_ready`。`m3/options` 没有 tactic 时只给生成输入。`w1/endpoints` 两版外路 84→100 差 +16，`w5/fields_only` 只替距离得 50000、余 −2000。撤右侧两项均 unavailable，独立 w2 仍 ok。近路两版均 18000。额外准备 6001 时外路 48001、最迟 1511999、余 −1。盲答不展示事后结果。

`12F-cases.json` 十一条公开报文逐项重建相等。外圈检索后选 outer1，`entry,duration,examples=true`，保留原词、`filters.type=null,last=null,scroll=13`。用返回键作 `match/case.origin`，Case/case1、FG-01/A、原规则，仅读批准的盲窗。用案例回执作 `wiki/return.key` 回原词，`position` 实测复原原筛选和第 13 行。原局按独立 w2 返回点恢复 1512000、cell、相机 `[12,7,2]`、原代选择、route 页签和 `decision.slack_ms` 字段。跨空间拒绝，视图改变刷新。

内存改 126、速度 3，词条仍 42000，`cases=[]`，旧案例及旧回词请求均 `refresh_scope`；撤权均 `unavailable`。仅改近路 36→37 时原三步均 `ok`。重授 session-B 第 9 代重走四步，新键 example-4 有效，原 example-0 返回刷新。要查旧组合须另有明确历史授权和登记入口，不能靠旧键越过重验。

**6. 图谱。** `w3` 的 K3、out、requires/counter、depth=1，每页一条。实测首页 clause 和 layout1，续页 clause 与 `case/FG-02/B`。反例撤回后旧续查刷新，重新首页只剩前提且无后页。仅前提撤去则新首页可见反例。反向无边时保留可见条款，整侧撤权仅 unavailable。反例证明按时启动仍可能晚到 3 秒，不推断所有条件下均迟到。

### 三、验证边界

`12F.py` 与 `bridge.py` 均独立运行退出 0，另在内存用公开请求及同次读回凭据复算上述变体。没有读评审、其他答案或调用旧试点，没有写文件或联网。

课堂回位键为占位常量，列表非空末键的在线储存和跨进程续读没有由该脚本实现，实际回位需按正式契约保存受控范围及页面位置。真实授权、真实录像和目录、网络迟到与跨服务撤销、生产持久化、界面呈现及交互测试尚未验证。`scope.md:25` 与 `12F.md:331–337` 明确这些不属于本阶段独立页面验收。本岗离线设计接手没有剩余的必要口头依赖。
