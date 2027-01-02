# T040　12A 实体与版本作者自查

**责任与版本**　/root/wikiab/a。AOE09-13 r1 Step 3 · Spec Kit 009 r1 Phase 5 T039、T040。T052 候选 7 退回后第八轮，修订 12A.md 和 12A.py，复验与联测见 §18，本次五件签名见 §19。沿用主会话同一任务，未另建卡或改任务表。自查供 /root/wikiab 内审。

§16～17 属于候选 7 原封包（本地存档）与当轮自查（本地存档）。布局逐层定位与固定演习上限以第八轮 §18 为准。

§14～15 属于候选 6 原封包（本地存档），原自查（本地存档）当时的实读以整份规则为准。第七轮只取本路所需字段。

§12～13 属于候选 5 原封包（本地存档）与当轮自查（本地存档）。历史释义只定位 /words/G1 或 /words/G2，本轮从 §14 起精确到对应原行 /words/G1/i 或 /words/G2/i。

§10～11 属于候选 4 原封包（本地存档），当轮自查（本地存档）的结论及签名仅属该轮。

§8～9 记录候选 3 原封包（本地存档），原自查（本地存档）中的 B、F 取件时点仅属该轮。§8.2 的联测在第四轮重跑，新的读取依据另见 §10。

**历史记录**　§1～5 记候选 1 当时的分析、实测与第一次预审的五处错误。§3 还原片段只适用于候选 1 原封包（本地存档）内的 12-wiki-data，原文见候选 1 封存自查（本地存档）。§6～7 是候选 2 历史，§6.2 还原片段只适用于候选 2 原封包（本地存档）内的 12-wiki-data，原文见候选 2 封存自查（本地存档）。涉及本地设计文件的历史描述均以相应封包为准。

## 1　原始依据、预期与方法

从[原 US21](../snapshot/outputs/design-pilot/kpx-01/source/specs/003-design-pyramids/spec.md) FR-075～077、SC-030、T079～081 和[试点 US27](../snapshot/outputs/design-pilot/kpx-01/work/specs/003-design-pyramids/spec.md) FR-092、SC-038、T106～108 分别取义务。按[六题计划 §三.1](../snapshot/outputs/design-pilot/kpx-01/第十二阶段设计方案.md)、[原实体卡](../snapshot/docs/architecture/entities/02-game.md)、[游戏世界范围](../snapshot/docs/delivery/v3.0.md#scope)、[试点 12.1](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/domain.md)、[六题及退回判据](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/evidence.md)和[本轮分母](../snapshot/specs/009-history-design-review/12-wiki-data/scope.md)，先手算后复测。009 US3 的 FR-001、004、007、008、010 和 SC-001～003 在本岗只签下表所涉设计和自查，不签整段。

[设计 §1～5](../snapshot/specs/009-history-design-review/12-wiki-data/12A.md)、[原行](../snapshot/specs/009-history-design-review/12-wiki-data/12A-cards.json)、[词表与两侧名册](../snapshot/specs/009-history-design-review/12-wiki-data/12A-origin.json)、[字典](../snapshot/specs/009-history-design-review/12-wiki-data/12A-fields.csv)、[演算](../snapshot/specs/009-history-design-review/12-wiki-data/12A.py)可双向核对。查 [trace](../snapshot/specs/009-history-design-review/12-wiki-data/trace.csv) T039 共 22 行，按任一侧编号筛 [edges](../snapshot/specs/009-history-design-review/12-wiki-data/edges.csv) 命中 35 对，22 项均可反查。主责和共同供给不重复算成整项交付。

|既定义务和定位|预期、实际核对、剩余交接|
|---|---|
|FR-075、092，F47.01、F48.02、F49.01、F50.01～02、I2.01、K1.01、03、06，§1～3|保留十类型与 66 行，补每行十列及共用规则。按原卡逐行比较七列，另对 66 个来源逐个删除，完整题均拒。10 张卡、8 个启用对象、6 个嵌入码。未知构建不签规则，技术项的实际启停、同刻和库存数值交 B，2 秒与 2000 ms 的两种来源交 C|
|FR-076、092，F51.01、02、K1.04、05，§3～4|保留同构建勘误及跨构建差异，补双向覆盖、目录整组、拆合与旧空查。独立四件应有、入库三、完整一、冲突一。信号分别撤销重取，未用 10 的统计反推规则。全链发布与回滚由 E 核|
|FR-077、092，F55.01、56.01、57.01、58.01、58.04、63.02、64.03、K3.04、L3.03，§1、2、4|入口按授权时界、同席观测、同局去重、按窗资格及映射查证。学习前置与 N05 先修、未知与不适用分开。G2 迁移重取。与 D、F 及后续 11、13 分工，未测试这些阶段的实装|

## 2　实走及反证

在根执行 `python3 -IBS specs/009-history-design-review/12-wiki-data/12A.py`。教学函数按原件生成后再比原约定。原试点程序未执行。

1. check_lexicon 从“转运”得到科技及单位，撤科技仅见单位，另核后精确选择科技。按试读手算付过的 A 余 7000 ms，加双槽较长支 30000，当前 5000，终点 42000，余 3000。删进度得终点 42000～47000，不能承诺准时。排程由 B、封套由 F 和组审联接。另按 s1、s2 实测 G2 斥候有 t1、u2，限科技一项。撤更名依据只余 t1，恢复后两项。两张海岸同码异包，不代选。
2. validate_refs 读十份原实体文档 110 英文名。W 指试点 12/0002/out。全树含预期和恢复的 Ref 往返，W/requests.json 实为 360 处 16 类，W/ports.json 为 602 处 14 类，未混用旧 0001 的计数。拒编号、未注册、布尔代号。公布授权和早期生成的实际取证由 F 验，身份往返不证明真实授权。
3. check_fit 从同一原件算 standard、event、勘误 standard 的摘要前缀 5eba0b012798、70bdc18d7e22、70b53bab2750，五个受影响类型为 N04、N05、12、10、08。先找到两包共享的 r@1。勘误后只有 standard 指 r@2。撤 clarification 只波及后者，共同 mechanism 失效则三份投影均命中五类并退回 /applies/2。另改错值 8 个、删绑定 1 个全拒。合法重建与原版相同。check_config 复核显式 100 与有据默认同签不同依赖、显式零异签，缺默认或同号异内容不得套用。
4. check_catalog 对 s1～2、d1～7 逐一比对状态与数据，另翻转目录七次。正向新增、退出、覆盖未核、谱系未核、更名、无权、全册三组，反向增退互换，未证仍未证。删关系后 u1 和 u2 各自待核；补有据对应才恢复。S→T/U→V 独核陆 7、9、10 及海 4、4、6，陆差 +2 和 +1。缺口、冲突和两端不是一对时都不能直接相减。
5. check_routes 分别取 G1、G2 的外路 84、100 和近路 36、36。正反差 +16、−16，近路 0。无配对不给差量，错代、错路线、浮点冒整拒。实改准备和撤规则仍给 +16。近路探针读且仅读 G1/short、G2/short。手算耗时 42000、50000，已核原局 G1 启动 1540000、抵达 1582000 是教学观测，不能倒填路线选择。读同版词义和规则的条件值仅供合法引用，实际生成比赛 M 与 L 的顺序见本轮 F。

## 3　失败、修复与复测

历史原件见试点 12/0001 的 initial-1.md、topics-v1-1.md 和 stage-review.md。三次实际退修涉及首包循环与实参、编号误作 kind、无跨类型查询及单边增删入口。按 0002 的域、字段和分支保留修订，新版另用空库、撤源、反向增删及拆合重算。未在端口保留必给双侧对象的旧限制，点查与目录分开。独立 M 无需 35， A 不替 F 签收。以下为本轮试作，不作历史签字。摘要均为 SHA-256。

|失败件|实际错报与修复，当前重验位置|
|---|---|
|v1 464d78e86c80a3e7d15a9716de3a6763161183103a9fac93e24617841c14186a|组长预审，作者重现。改右准备为 1 或删 rules，距离差由 +16 误成 None。改用 layout，只核必要三项。check_routes 两项均 +16|
|v2 d8d1409bfc82282fe308fe09174f770088ef7f324112b124d483d405d1c3c286|组长预审，作者重现。近路查差先取 G1 外路被拒。改先对身份和许可，再取实际两路。探针见第 5 项|
|v3 348a54cfbaa23f54ee822a4d97123b3388e739c9ae2df427f509cf15ccb4f356|组长预审。作者在同逻辑追加测试件 3122d0f820a52a391a385f05fd10d45f2f89d0b263967b9855f92106d9e2d90e 重现。改地图件仍建 valley@2，改命名空间或时长也混进补证。现只接获准补件并从原行重建父，check_fit 四个变更、三个错父全拒|
|v4 dc6d6d9a6944144a3d1b3a1b2eb960e639cdf064c997b98dab15bbb4d803c4c9|作者逐字段删来源，删 platform 时意外 KeyError。补原头及指针完整性检查。66 次受控 ValueError 并重建原版|
|v5 0ab780f06e5388d0e8a1e1a8a8b98bb15841c10e8c8414f10afacf1d4d8f561c|组长预审。已登记 Evidence、GameObject 检索在 A 抛 ValueError。与 F 对齐 110 类，作者重现后修订。validate_refs 另 100 类空结果，未注册仍拒|

### 只读还原

在 12-wiki-data 目录以 Python 3.12 标准库执行以下片段，内存还原五份本轮课堂草稿，不执行旧代码。v1、v2 的 12A-origin.json 取 raw12，SHA-256 为 397784beac0c4169406bd8835d0f5254146e4c4f2754ea1be5dfd81f7a06a0a2。v3 起取本版两份 JSON。v3 的复现追加件为去掉 v4 中下方指定的六行勘误前检，再保留至 check_fit 打印装包摘要行及其换行。已复算以下五个摘要及追加件与退回时一致。

```python
from pathlib import Path
import hashlib
import json

here = Path('.')
body = (here/'12A.py').read_text()
def by(s, key):
    return s.split(key,1)[0].rstrip()+'\n'
def excise(s,left,right):
    return s[:s.index(left)] + s[s.index(right,s.index(left)):]
v5=body.replace(' or kind in registry().values()', '').replace('def registry():','def validate_refs():')
v5=excise(v5, '    return types\n', '    def refs(obj):')
v4=by(v5,'def check_catalog')
v4=excise(v4,'    require(all(type(material','    return tuple(material')
v4=excise(v4,'        require((type(d)','        d = d[int(part)]')
v3=by(v4,'def inventory')
v3=excise(v3,'        # 只有原题','        fix = c[')
before=v3[:v3.index('def layout')]
after=by(v3[v3.index('def catalog'):],'def dictionary')
d=v3[v3.index('def layout'):v3.index('def pair')]
old_pair="""def pair(left, right, *, proven=True):
    \"""重新取教学投影并比对两端。无权调用者应在进入本函数前被拒。\"""
    if proven is not True:
        return None
    drill = read(W / 'fixture.json')['program']
    entries = {x['ref']['id']:x for b in ('G1','G2') for road in ('outer','short')
               for x in (layout(b,road),)}
    def projection(obj):
        if type(obj) is not dict or set(obj) - {'ref','distance','unit','rules'}:
            return None
        return canon({k:obj.get(k) for k in ('ref','distance','unit')})
    try:
        for a,b,unit,program in origin()['routePairs']:
            if unit == UNIT and drill == program:
                for i,j in ((a,b),(b,a)):
                    if projection(left) == canon(entries[i]) and projection(right) == canon(entries[j]):
                        return entries[j]['distance'] - entries[i]['distance']
    except (TypeError, ValueError):
        return None
    return None


"""
v2=before+d+old_pair+after
r=d.replace('def layout','def route').replace('距离不以规则齐全为前提。映射经已签词典。','内部教学投影。只读 fixture 布局、规则、单位，映射经已签词典。')
r=r[:r.index('    return dict(ref=choices')] + "    return dict(ref=choices[0], distance=distance, unit=f['unit'], rules=f['rules'])\n\n\n"
one=excise(old_pair,'    def projection','    try:')
one=one.replace('(layout(b,road)','(route(b,road)').replace('projection(left)','canon(left)').replace('projection(right)','canon(right)')
v1=before+r+one+after
for s in [v1,v2,v3,v4,v5]:
    print(len(s.splitlines()),hashlib.sha256(s.encode()).hexdigest())
o=(here/'12A-origin.json').read_text()
raw12=o.replace('"fixed_route_drill","outer"]','"fixed_route_drill"]').replace('"fixed_route_drill","short"]','"fixed_route_drill"]')
print('origin12',hashlib.sha256(raw12.encode()).hexdigest())
extra = excise(v4,'        # 只有原题','        fix = c[')
print('extra',hashlib.sha256(by(extra, '    for path,v in (').encode()).hexdigest())
```

## 4　查漏与边界

同周期额度首查 56%，交件前 53%，未触线。正文 29 个链接及显式锚点在同一工作树可达。核 [Phase 5](../tasks.md) 与 [G2](../G2.md)，本岗有 T039、T040，同一候选交负责人查漏及内审，未改勾选。封包后须按同版再核。当前最弱处是没有实际授权的游戏目录，独立完整性、用途、时点和谱系只在限定题核。外部输入责任在版本资料方、授权方、比赛及知识运营方。条件缺失时只供合法已证字段，不能据缺件作全量声明，取得新资料须重验身份、目录、权限、反查及下游缓存。复合字段未穷举。未执行生产模型、鉴权、存储、并发或性能测试，无独立页面分母。没有主张发布、真实运行或独立评审结论。

## 5　候选 1 五件（历史）

```text
8cad639a60b13e049a0034cb08aa7a92bc0e3ccb2629d9af06ebaf9540fd344a  12A-cards.json
6625eb6dce936578564606afd42ce512d386d8146f294c8adf95b5b7e5cedee4  12A-fields.csv
7ca83b693f2f41d31fd14a6e7c17281949161ee2eb5a5a4252203dc0862735c4  12A-origin.json
a9bcb396ddcf5bb27571d951946c9850b25d0690df727c06b56326868e5fb2c2  12A.md
e03796a67ff10246d4acdd9338a72a12b3d0107b133c1d09957bd0e19d492179  12A.py
```

## 6　T052 退回后的第二稿（历史）

依原分责（本地存档）及本次退修（本地存档），回查候选 1（本地存档）的六份意见汇总（本地存档）、A 退件（本地存档）、规则退件（本地存档）、消费退件（本地存档）及[产品树 F47～52](../snapshot/docs/capabilities/product-tree.md#f47)。按 §1 的来源重核 T039，仍为 22 项、35 条直连。核原包五件字节与 §5 对应，第二稿保留字典，修另四件。以下均为我在课堂输入上的本地实测，工作对象为设计演算。复跑用 §2 命令。

### 6.1　先复演，再修

- **K1.04 和 F51.01～02**　原件 split、merge 分别删第一或第二条 edges，逐个聚焦剩余边两侧，在八次点读中均见 ok、renamed。实际只余一个用途有证。现用独立 domains 对双方逐项核，分类还要核 titleProof。repair_lineage 逐撤边、撤左用途、撤右用途、撤整份用途表。两题各两边，四种损失，整册与三处聚焦，正反共 128 次，均 unverified、unpaired，资料恢复后 ok。原题陆海分别 +2、0 与 +1、+2，撤局部仅留其他获证交集。合并邻组后翻页不拆组、不把缺口传播给独立更名，换源旧票需刷新。另由同一战斗单位在 G1、G2 早期标准无升级两个端点核“斥候”30→“先遣”35 hp，净差 +5。中间补丁未证，不能连线或断言首次改动。
- **F50.01～02**　旧题只返回 coast1、coast2 两个 Ref 与包标识。独立 valley 不能补海岸开局。见正文 §1.2。repair_maps 先手列七个有效的包、模式、人数组合，再穷举两包、两模式、1～5 人和七种选项输入，共 140 个正反例。标准 coast1 两人得 80×80、100 食和 96×80、160 食，三四人只得后者。自定义两人得 72×72、0 食，三人无适用项，四人 120×96、240 食。coast2 标准双人 88×88、120 食。逐验缺行、重项、单支撤资源、恢复、错类型、撤权、未登记题设和两种重授。海岸、s1～s4 和 [B 的随机出生题](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md#coordinates)分开，双人 80×80 也不能跨图套数据。
- **F47、F49 和 F52**　原 w0 仅换 outer 或含空格的正式词可搜却读不到。第二稿同时核 outer、“ 外路 ”和别名“外圈”，撤别名后只拒别名。逐项打开两个“转运”、G2 两个“斥候”、海岸、弓手和箭楼。撤单件权后原定位拒读，重授后重查。改模式不得借词条。F48 条件与求值责任见 B，实例及原位见 F，本岗核对象和转交。
- **装包与求值**　候选 1 两个模式的 N04 效果均缺 channel，改档案、地图包或木材为零仍可错复用身份。第二稿 repair_assembly 重装空库，木材改零仅换 08，地图件仅换 09，档案或 edition 改动十项全换，重跑同键同身份，不可接原父。显式 100 仍同身份但凭据有别。个人和团队各用核准原料，按 (mark, channel, mark) 区分。check_fit 的 standard、event、勘误三份摘要前缀现为 34e26f4cda47、05ad17b00d75、f4f55d6be660。十卡 66 字段逐撤、8 个错值、1 处漏绑、4 处夹带、3 个错父均受控拒绝。inventory 另查只带域外字段不得增加入库分子。重新实跑 §2 的引用、词义、配置、目录、撤回、双向与两路距离，结果同 §2，装包摘要按本段更新。

### 6.2　第二稿内的实际退修（还原仅用 ec545a93a7c374b9 归档）

中间件 66e7dcda82660d789d6e8981b3d8231d8cc2680f3e4fe4d1d61f37093e76f758 首次逐撤原码遇到 KeyError '09'。当时 ids 只查已收值是否合法，删 cards()['local']['09']['code'] 后到 allocated 才访问缺项。现前置 set(ids)==set(KINDS)，逐字段复测均 ValueError。该中间件未整份封存，保留故障条件。

组测指出旧称与对照判定不一致。我用下面可复原的 114c0234 中间件，分别在 units 复制首边、删除 released 右 u2、向 titleProof 加入 ['u1','u2','异名','先遣']。原对照依次 conflict、unverified、ok，三次 search('G2','斥候') 都误留 t1、u2。现统一 rename_status，三次分别为 conflict、unverified、conflict，检索均只 t1。repair_rename 扩到 15 种撤件、重复和矛盾情形，双向对照与生命差不得确认更名，旧称读 u2 拒绝，独立原名和科技可读，恢复后两项。以下在第二稿 12-wiki-data 目录仅内存重建当时文本，已复核摘要。

```python
from pathlib import Path
from hashlib import sha256
p=Path('12A.py').read_text().splitlines()
del p[1126]
del p[1006:1047]
p[325:329]=["                if a in titles and b in titles and verified_rename(facts,a,b,titles[a],titles[b]):"]
p[322]="                titles = facts['titles']"
p[117]="              any([old,i,'all'] in raw['units']['edges'] and new == i and"
p[88:89]="""    return (facts.get('domains',{}).get(left)==facts.get('domains',{}).get(right)==['all']
            and [left,right,'all'] in facts['edges']
            and not any((l==left or r==right) and (l,r,d)!=(left,right,'all') for l,r,d in facts['edges'])
            and [left,right,a,b] in facts.get('titleProof',[])
            and facts['titles'].get(left)==a and facts['titles'].get(right)==b
            and left not in facts['auditedNoPeer'][0] and right not in facts['auditedNoPeer'][1])""".splitlines()
del p[62:87]
assert sha256(('\n'.join(p)+'\n').encode()).hexdigest()=='114c023474fdc5572ef7ffbe1cc97479714a4905b3a94fe5740aa77a18457bd0'
```

### 6.3　同工作树联测与未验处

用 runpy 取 [A](../snapshot/specs/009-history-design-review/12-wiki-data/12A.py)、[B](../snapshot/specs/009-history-design-review/12-wiki-data/12B.py)、[F](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py) 的函数。B.unlock_key 与 A.effect_key 在两模式、两通道实取一致，逐次撤一项共 48 次两端均拒。F.reply 依 vocabulary 逐个以本名、类型、原 Ref、构建和 field=definition 打开 13 项，G1 九项、G2 四项均 ok，证据在 /words/G1、/words/G2。F.resume_reply 用 resume.json 的请求核 /teaching/tech-a、/teaching/route-a、/teaching/slots，read66 命中 7。用 map_request 查首图默认、另一图标准、首图自定义双人和三人，分别为 2、1、1、0 个选项，65 查 /maps/coast1 或 /maps/coast2，空查 66 保留限定条件。缺食不填零，撤权不带原值。term_pair_request 正常查 /units/stats/u1、/units/stats/u2 与 /units/titleProof，read66 命中 6。mapping_missing 只留两侧命中 4，revoke_right 拒读。联测初次漏传场景，read66 重核未通过，按 read66(r,out,given) 与制答同场景复测。

复核正文 40 个本地链接及显式锚点。首查余额 52%，自查时 49%，同周期。仍受 §4 课堂限制，真实目录、授权和实装行为待验证。本人只核 A 和所列跨端取件，未签其他作者件、独审、发布或终验，整包须以各岗定稿同版再验。

## 7　第二稿本人五件 SHA-256（历史）

```text
0e816acf59e2cd3bd96950881e199e3955c2ff924e3ffe9ad1212ef5dc523557  12A-cards.json
6625eb6dce936578564606afd42ce512d386d8146f294c8adf95b5b7e5cedee4  12A-fields.csv
dbd1f8b53eaf94dfcedc90e6b5ce3e848b7db0482b4cd02dc24c26dc8b635c6a  12A-origin.json
c994d02e40209fa93877d0e64468eb5fc2bc5fd5cd4a5bc33aec5256e377123d  12A.md
1017d3eec02e786ea83a1d38362462a426af7d60818b1cd2521b92f062da61df  12A.py
```

## 8　第三稿复演和复查

依第三轮分工（本地存档）、首轮退回（本地存档）与次轮六份原审（本地存档），逐读 A（本地存档）、B（本地存档）、C（本地存档）、D（本地存档）、E（本地存档）、F（本地存档）和追加退回（本地存档）。复演前比对 ec545a93a7c374b9 清单（本地存档），当时的 12A.py、12F.py 与该件字节相符。以下改动和演算归本岗，线上鉴权、模型、工程和其他阶段验收不在本次范围。

### 8.1　谱系冲突的实际影响

原稿把关系图任何一处错误直接作为全部查询的结果。按 A 的复现步骤向 units.edges 加 ['old','new','all']，与无对应裁决矛盾。verified_rename 为真，u1、u2 两焦点各正反向均得 conflict，parallel_terms 也不给 +5。另以原件将 titleProof 重复一次，old、new 各正反向都错误停算。两次全查、翻页均只回 conflict、lineage_conflict，独立项消失。原稿的缺证相邻组测试没有覆盖冲突。

按正文 §4～4.2 修正。原输入仍整册冲突，矛盾组保留实际成员、暂列 unpaired。独立点查八次均 ok，第一题两个端点仍为更名及 30→35，第二题 old、new 的增退按方向互换。检索、差分与取值从同组核验，另拦住用不同右端的有证改名为原两端算差。不能把未知右端当作已证无关。撤权先于定位与分页。

在根运行 `python3 -IBS specs/009-history-design-review/12-wiki-data/12A.py`。新增 check_conflict_scope 实取以下分支。

- u1→u2 原件、缺原名凭据、重复凭据、重复边，分别与另一组的排查齐备、撤左排查、加冲突边、加右端未发布的边交叉。16 组各查原册四个焦点、两个方向，共 128 次。逐个核预期分类、整册 32 次、逐页大小 1 和 2 共 64 轮、错向票、换件票、拒读、重取、旧称及 +5。真实互换两册、凭据及 06 方向后，原 side 四次都拒，按新册翻 side 四次均与原册反向展示一致。
- 叠加不同失效范围。确切且两端均在册外的悬边只使整册待核。缺一端 ID 或整行缺失停所有潜在命中组，交叉指向已知他组则合并核冲突。有冲突又有独立待核时两种原因均保留。发布码重复与应有表缺失分开，撤对端完整性才停依赖该侧完整性的增退。两次拆合均逐支重复、改未知两端、再撤用途，已证异用仍可算，未知用途时两支都拒。
- 地图完整性另按 §1.2 核。small 宽度置零后原标准双人未选尺寸报冲突，指定 wide、标准三人、自定义双人仍与原件相同。再撤问题行的模式则自定义双人待核。无权时传空材料直接拒读。

### 8.2　同一次读的证据

原稿标准地图一人空答可错写五人，三人的 wide 也能错记四人。w0 令 return_to=null、term=外圈，再以 outer 和 alias_revoked 读取原答，也能登记成原码。实际按别名重读已拒。下列为本次联测，见[接收口](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py)。在仓库根以 `python3 -IBS - specs/009-history-design-review/12-wiki-data` 执行。B、F 脚本在联测时的 SHA-256 分别为 919112e4e9985825725c449773f29a232a1203d68514ab04f8be499845d4df22、0100ef0aabb37737f1594a463b3446ea2f4c9a453c199f06892247cf73ee2acf，仅标联测时点，定稿须组审重跑。

```python
from pathlib import Path
import runpy,sys
from types import SimpleNamespace
from copy import deepcopy
k=Path(sys.argv[1])
a,b,f=[SimpleNamespace(**runpy.run_path(str(k/f'12{x}.py'))) for x in 'ABF']
def rejected(r,out,given='',receipt=None):
    try:
        f.read66(r,out,given,receipt=receipt)
    except ValueError:
        return
    raise AssertionError('mismatch accepted')
def actual(r,given=''):
    out,t=f.invoke(r,given)
    if 'data' in out:
        frozen=f.read66(r,out,given,receipt=t)
        assert frozen['request']==r and frozen['environment']==given
        rejected(r,out,given)
        return out,t,frozen
    assert t is None
    return out,t,None
for mode,i,j in [('standard',1,5),('standard',3,4),('custom',1,3)]:
    for n,m in [(i,j),(j,i)]:
        r,q=(f.map_request('coast1',mode,p) for p in (n,m))
        out,t,seen=actual(r)
        assert actual(q)[0]==out and seen['selector']['setting']['players']==n
        rejected(q,out,receipt=t)
        rejected(r,out,'map_denied',t)
        assert actual(r,'map_denied')[0]['status']=='unavailable'
        assert actual(r,f.RESTORE)[0]['status']=='refresh_scope'
        reauthorized=dict(r,reader='session-C',epoch=12)
        fresh,u,new=actual(reauthorized,f.RESTORE)
        assert new['selector']==seen['selector']
        rejected(reauthorized,fresh,f.RESTORE,t)
        seen['selector']['setting']['players']=m
        assert f.read66(r,out,receipt=t)['selector']['setting']['players']==n
r=a.read(a.W/'requests.json')[0]['request'];r['return_to']=None
r['query']['term']='外圈'
out,t,seen=actual(r)
q=deepcopy(r); q['query']['term']='outer'
assert out==actual(q,'alias_revoked')[0]
assert actual(r,'alias_revoked')[0]['status']=='unavailable'
rejected(q,out,'alias_revoked',t)
rejected(q,out,'',t)
rejected(r,out,'alias_revoked',t)
assert actual(r)[2]==seen
print('空查、同值、撤权、换代及别名')
for r in [f.map_request(),f.map_request('coast2'),f.map_request(mode='custom'),f.map_request(mode='custom',players=3),f.term_pair_request()]:
    for given in (('', 'map_food_missing','map_denied') if 'setting' in r['query'] else ('','mapping_missing','revoke_right')):
        out,t,seen=actual(r,given)
        print(out['status'],seen and seen['hits'])
for g,kind,i,code,lang,name in a.origin()['vocabulary']:
    r=f.map_request()
    r['scopes']=[f.scope(int(g[-1]))];r['ref']=a.ref(kind,i)
    r['query']=dict(mode='entry',field='definition',term=name,type=kind,examples=False)
    out,t,seen=actual(r)
    assert out['status']=='ok' and seen['hits']>0
for card in [a.cards(),a.team_cards()]:
    for mode in ['standard','event']:
        step=a.assemble(card,a.dictionary(),mode)['definitions']['N04']['effect']
        assert b.unlock_key(step)==a.effect_key(step)
        for key in step:
            for fn in [b.unlock_key,a.effect_key]:
                a.blocked(fn,{u:v for u,v in step.items() if u!=key})
r=f.load(k/'resume.json')['request']
print('词条、效果通道及在研',actual(r,'C1-resume')[2]['hits'])
```

实测六次同号同值换筛选均拒。逐题撤权、旧代、换会话与新权、错用旧凭据、修改已读副本、缺凭据均未改写原选择。别名换码及退役错配被拒。正常四个地图选择依次为 2、1、1、0，缺食保留选项，撤权无读边。更名端点原证据支持路径 6，撤映射 4，撤右权无读边。13 项原词可读，双模式两通道逐撤 12 项共 48 组两端拒，在研命中 7。另将 5 个构建组合键置空，Technology/t1 的 hidden_tech 与 Map/coast1@17 各用第 6、7 代重读，四次均 unavailable 且无取用凭据。课堂内存凭据不能证明真实服务的持久性或安全性。

### 8.3　原口径与全量复核

[口径 V1](../snapshot/outputs/design-pilot/kpx-01/source/docs/architecture/cross-match/cases.md) SHA-256 为 89fcfea9c965d0f14dc534a169702e9e2e5a6818ad116ac5ff59dc5db614d23f，核同目录 opportunities.csv 与 W 同名字节一致。FG-02/B 在 [−46,−42] 秒内启动。按 42 秒行程，−43 加停顿 4、−42 加 3 均晚到 3 且符合原 yes，−41 加 2 虽同到达却不合原标记。加 1 毫秒前两种实启分落新窗内外。三项均是机制边界试算，不补写实况。逐行筛首次可动加外路耗时及额外准备不大于截止的机会。全加 6001 后保留 02/A、03/A、04/A、05/A，原标记三是、一否，重判只有一否可知。全加 7001 则末项再退出，剩三项原是，新窗均待补。原标记与新时窗的判定交 [B](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md) 和各用途重新核定。

沿 §1 逐项回查现行 trace、edges，T039 共 22 项、35 对，仍计主责及共同供给。正文补明录像头、开局、环、迁移、曝光与出生分母的取件边界。复跑 §2、§6 的引用 360 与 602、原十卡 66 字段逐撤、装包三份摘要、影响五项、配置、目录、s1～2、d1～7、四条距离。原两种地图 140 次、拆合 128 次、别名 15 类及通道、身份和恢复均符合上稿预期。本次额外 128 次为冲突范围点查，分开记。复核正文 43 链和显式锚点，额度同周期 49% 至 48%。本次只修正文及演算，原行、字典、词表与候选 2 相同。组审、独立复验与用户验收另列，未执行旧试点。

## 9　第三稿本人五件 SHA-256

```text
0e816acf59e2cd3bd96950881e199e3955c2ff924e3ffe9ad1212ef5dc523557  12A-cards.json
6625eb6dce936578564606afd42ce512d386d8146f294c8adf95b5b7e5cedee4  12A-fields.csv
dbd1f8b53eaf94dfcedc90e6b5ce3e848b7db0482b4cd02dc24c26dc8b635c6a  12A-origin.json
6fba8ec3b90397e57b37f80084e93ad6f0c278cd7bca41f57e58f397f9c02f06  12A.md
e281cb8d9b7333358c450db87d74409a16272bc5690a375f073fc0a43b3d64f8  12A.py
```

## 10　第四轮 T052 复验

按本轮分工（本地存档）及前三轮分工（本地存档），核候选 3 清单（本地存档）和六岗意见（本地存档），逐项读 A（本地存档）、B（本地存档）、C（本地存档）、D（本地存档）、E（本地存档）、F（本地存档）和主会话复现（本地存档）。复演时 A、B、F 与原包逐件同摘要。本轮仅写作者记录。

### 10.1　先从原件复演

- 取 W 原 t3，设 100 金、双槽、全未完成、截止 45000。3000 时甲恰到、乙迟到。3001 时甲乙分别最早 45001、48001。原 B、F 明给两文明答真、假、假、假，去掉主体后两种起点都只给 actor 缺口，漏掉后者两条均超时的共同约束。
- 原 t3 完成项分别仅 B、全 ABCD。旧公答均报完成项冲突和主体未知。消费记录 hits=0、proof=[]、parameters={}，缺两类不同排除依据。未实际排程本来就不应给公开路线，问题在受托读取缺了已查条件。
- 原 t1、h1、在研、属性比较分别换成 layout2 或 layoutC1，发布组合五键均空。6 代八次均刷新、7 代八次均提示补版且能读空凭据。依 12A §1 的本侧登记，应先拒绝不在此域的显式成员。另换 d1 和两端生命题的单侧为相反侧或自定义侧，并清空该侧组合，16 次也都误报刷新。
- 修订过程中另验 F 脚本 ca733a4bb76486dd617581321d649cb269026aaa2875ea487d4d97bb0de3d07e。地图从当前转历史仍能读，叠加 current_changed 却误报 unavailable。右侧变化和只撤历史读权也会误停独立当前查询。现由 F 先核权和代次，仅核准后把与单侧地图资料无关的控制情形映射回基础题面，原环境与实际题面分别留在 66。A 不接收外部给定态作为授权。

### 10.2　重核完整目录、原始供给与新消费

1. A 仍只给相应题目的身份与范围。G1 九词、G2 四词只用于检索。Technology/goal@1 与 UnitType/goal@1 分开，只有 G1 标准模式能由转运科技进入本题。G1 自定义只登记两图。d1～7 为 G1 old、u1 与 G2 new、u2 的战斗单位名册。另一题的空库十卡不供排程。以上三处均不能证明文明穷尽。按实际册与原头核 [B 的合成登记](../snapshot/specs/009-history-design-review/12-wiki-data/12B-route.json)，book1、G1、standard1 首修订和 goal 与选中的入口一致。完整册和未穷尽册同列 a、b，覆盖凭据不同。
2. 按 §2 命令重跑 A 全部演算。§6～8 的 66 字段逐撤、三份装包、目录增退、地图、谱系、授权与恢复均符合原预期。核 T039 的 22 项、35 对和正文 43 个本地链接。另把拆合残边与 old→new 的矛盾放在同册，正反各查七个真实成员，共 56 处有权点查和对应的失权拒绝。全查、两组一页、撤权时的旧票、独立更名 +5 及另一分支局部差分别核。两侧应有表逐一改为未知、空、少一项、多一项、重复一项，两个方向共 20 组，仅停依赖该侧完整覆盖的增退。
3. 原 24 个六端情境与 30 个专项按公开应答逐字段重验。共 46 个含数据、133 条取证。重跑 §8.2 及本节新题。14 个求值请求和 9 个目录或端点请求，各按已知与未知组合、两代和侧别复核，错侧 112 和 144 次均只回三键拒绝，无读取凭据。另将 14 求值与 5 地图各核当前、历史、6 种环境和两代，共 456 组。失权先拒，当前版改变只刷新有关当前侧。历史已核准时保留历史状态或原部分答复，66 保留实际环境。A 仍拒未登记题设。
4. 手算双槽无在研的所有完成集。甲的 B、C 共有 A，余项取较慢支。乙只需 D。先验同时生效是否合法，再独立比费用和时限。三主体、6 对时限、4 种余额、16 个完成集、2 种目录共 2304 组。明给主体 624 组 ok、912 组冲突，未知主体 456 组待核、312 组冲突，各核 F 公答、内部 route_scan 和 B 实取。未知主体的 3001 例在完整册给 feasible=false、within_deadline=false 并保留 actor 缺口，不能指定路线。目录不完整不推全域否决。单有 B 缺共同 A，两册均能否决。全 ABCD 则甲禁 D、乙互斥 B 和 C，未穷尽不能断言再无其他文明。
5. 分别以 B 与 ABCD、B 与 C、ABCD 与 ACBD、空与 A 做四对同答异请求，凭据互换及改环境拒收。另对原 t3、缺 A、全 ABCD、3001 加 100 金、已知乙五题各取两册，按 scan.reads 的 file、locator、ref 和 consumers 追十组材料。初核直接拿 /tech 整段比较，发现会把原表的 expected 答案也纳入。改按实际工期、食物、黄金与 D 的原输入核对，凭据确实未取 expected。

### 10.3　复演入口和限度

在仓库根用 `python3 -IBS - specs/009-history-design-review/12-wiki-data` 运行本段。此处由本人独立按固定槽、零释放时刻和原费用列期望，按脚本内原件重算。共用 [B](../snapshot/specs/009-history-design-review/12-wiki-data/12B.py)、[F](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py) 仅作被测方。历史课堂原件只读，不执行旧试点。

```python
from pathlib import Path
from copy import deepcopy as cp
from types import SimpleNamespace
import runpy, json, sys
k = Path(sys.argv[1])
a, b, f = [SimpleNamespace(**runpy.run_path(str(k / ('12' + x + '.py')))) for x in 'ABF']
w = {i['request']['request']: i for i in json.loads((a.W / 'ports.json').read_text())}

def t3(actor=None, at=0, gold=60, done='', deadline=45000):
    t = cp(w['t3']['request'])
    c = t['query']['context']
    c.update(at_ms=at, actor=f.ref('Civilization', actor) if actor else None)
    c['state'].update(gold=gold, completed=[f.ref('Technology', i) for i in done], deadline_ms=deadline)
    return t

def check(q, given=''):
    out, t = f.invoke(q, given)
    return (out, f.read66(q, out, given, receipt=t) if t is not None else None)
q4 = (w['t1']['request'], w['h1']['request'], json.loads((k / 'resume.json').read_text())['request'], b.comparison_request())
bad_sides = (w['s2']['request']['scopes'][0], f.map_scope())
from itertools import product

def travel(route):
    state = dict(route=route, terrain=f.ref('TerrainType', 'road'), clear=True, party=4, same_speed=True)
    ctx = dict(actor=f.ref('UnitType', 'courier'), target=f.ref('Map', 'drill'), scenario_mode='hypothetical', at_ms=1512000, state=state)
    return dict(cp(w['h1']['request']), request='travel1', return_to=None, ref=f.ref('GameRule', route + '1'), query=dict(mode='evaluate', field='route.travel_ms', context=ctx))
items = [row['request'] for row in w.values() if row['request']['query']['mode'] == 'evaluate'] + list(q4[2:]) + [travel('outer'), travel('short')]

def expect(q, st, given=''):
    o, t = check(q, given)
    assert o['status'] == st, (q['request'], st, o['status'], q['scopes'][0]['source'], given)
    if st == 'unavailable':
        assert set(o) == {'schema', 'request', 'status'} and t is None
    elif st == 'build_required':
        assert all((v is None for s in o['scopes'] if s['build'] is None for v in [s[k] for k in f.COMBINATION]))
    elif st == 'refresh_scope':
        assert t is None
    return (o, t)

def switch(q, i, new, missing, epoch):
    x = cp(q)
    x['scopes'][i] = cp(new)
    if missing:
        x['scopes'][i].update(dict.fromkeys(f.COMBINATION))
    return dict(x, epoch=epoch)
assert len(items) == 14
n = 0
for request, epoch, missing in product(items, [6, 7], [False, True]):
    for side in bad_sides:
        q = switch(request, 0, side, missing, epoch)
        expect(q, 'unavailable')
        n += 1
    good = switch(request, 0, f.scope(1), missing, epoch)
    bad = cp(good)
    bad['ref']['revision'] = 2
    expect(bad, 'unavailable')
    expect(good, 'unavailable', f.REVOKE)
    expect(good, 'refresh_scope', f.RESTORE)
    if epoch == 6:
        expect(good, 'refresh_scope')
    elif missing:
        expect(good, 'build_required')
    else:
        assert check(good)[0]['status'] in ('ok', 'unverified')
    fresh = dict(good, reader='session-C', epoch=12)
    if missing:
        expect(fresh, 'build_required', f.RESTORE)
    else:
        assert check(fresh, f.RESTORE)[0]['status'] in ('ok', 'unverified')
print('求值错侧', n)
pair_rows = [w['d' + str(i)]['request'] for i in range(1, 8)] + [f.term_pair_request(), json.loads((a.W / 'requests.json').read_text())[1]['request']]
n = 0
for request, side, epoch, missing in product(pair_rows, [0, 1], [6, 7], [False, True]):
    for wrong in (f.scope(2 - side), f.map_scope()):
        q = switch(request, side, wrong, missing, epoch)
        expect(q, 'unavailable')
        n += 1
    good = switch(request, side, f.scope(side + 1), missing, epoch)
    if missing:
        expect(good, 'build_required' if epoch == 7 else 'refresh_scope')
    if request['query']['mode'] == 'catalog':
        q = cp(good)
        q['query']['focus'] = dict(side=side, member=f.ref('UnitType', 'new' if side == 0 else 'old'))
        expect(q, 'unavailable')
    expect(good, 'unavailable', ['revoke_left', 'revoke_right'][side])
print('目录/两端错侧', n)
from collections import Counter

def history(actor, done, closed):
    if set(done) & set('BC') and 'A' not in done:
        return ('prerequisite', [])
    actors = [actor] if actor else ['a', 'b']
    valid = [v for v in actors if ('D' not in done if v == 'a' else not set('BC') <= set(done))]
    return ('exclusion' if not valid and (actor or closed) else '', valid)

def result(v, done, at, deadline, food, gold):
    if v == 'a':
        paid = 'A' in done
        duration = (0 if paid else 12000) + max(0 if 'B' in done else 20000, 0 if 'C' in done else 30000)
        due = ((0 if paid else 40) + (0 if 'B' in done else 50), 0 if 'C' in done else 60)
    else:
        duration = 0 if 'D' in done else 45000
        due = (0, 0 if 'D' in done else 100)
    return (duration, due[0] <= food and due[1] <= gold, deadline is None or at + duration <= deadline)

def oracle(actor, at, deadline, food, gold, done, closed):
    reason, valid = history(actor, done, closed)
    if reason:
        return ('conflict', {}, reason)
    options = {v: result(v, done, at, deadline, food, gold) for v in valid}
    if actor:
        duration, can, ontime = options[actor]
        return ('ok', dict(feasible=can and ontime), options)
    out = {}
    if closed and (not any((can and ok for _, can, ok in options.values()))):
        out['feasible'] = False
        if not any((can for _, can, _ in options.values())):
            out['affordable'] = False
        if not any((ok for _, _, ok in options.values())):
            out['within_deadline'] = False
    return ('unverified', out, options)
seen = Counter()
times = [(0, 41999), (0, 42000), (0, 45000), (3000, 45000), (3001, 45000), (3001, None)]
for actor, pair, wallet, bits, closed in product(['a', 'b', None], times, [(90, 100), (90, 60), (49, 100), (39, 0)], range(16), [True, False]):
    at, deadline = pair
    food, gold = wallet
    done = ''.join((t for i, t in enumerate('ABCD') if bits >> i & 1))
    req = t3(actor, at, gold, done, deadline)
    c = req['query']['context']
    c['state']['food'] = food
    env = '' if closed else 'route_open'
    mark, projection, how = oracle(actor, at, deadline, food, gold, done, closed)
    status, d, scan = b.route_with_scan(cp(c), env)
    h = d.get('hypothesis', {})
    assert (status, projection) == (mark, h if not actor or status == 'conflict' else {'feasible': h['feasible']}), (actor, at, deadline, done, wallet, closed, projection, how, status, d)
    if actor is None and status == 'unverified':
        assert d['gap'] == 'actor'
    if actor and status == 'ok':
        duration, can, ok = how[actor]
        if can:
            assert h['finish']['value'] == duration
        else:
            assert 'shortage' in h and 'finish' not in h
    if status == 'conflict':
        assert d['gap'] == 'completed'
    resp, dep = check(req, env)
    assert (resp['status'], resp['data']) == (status, d), (req, status, d, resp)
    assert dep['route_scan'] == scan
    assert scan['catalog_complete'] == closed and scan['exhaustive'] == (actor is not None or closed)
    assert scan['membership']['selected'] == ([actor] if actor else ['a', 'b'])
    assert sorted(scan['candidates']) == scan['membership']['selected']
    assert scan['reads']['route-catalog' if closed else 'route-open']['value']['complete'] == closed
    for uid, row in scan['candidates'].items():
        reason = []
        if set(done) & set('BC') and 'A' not in done:
            reason.append('missing_prerequisite')
        if uid == 'a' and 'D' in done:
            reason.append('forbidden_D')
        if uid == 'b' and set('BC') <= set(done):
            reason.append('exclusive_BC')
        assert row['reasons'] == reason
        assert ('route-' + uid in scan['reads']) == (not reason)
        if reason:
            assert 'timeline' not in row
        else:
            duration, funded, legal = result(uid, done, at, deadline, food, gold)
            assert row['finish_ms'] == at + duration and row['affordable'] == funded
            assert row['within_deadline'] == (None if deadline is None else legal)
            assert row['feasible'] == (funded and legal)
    if status == 'conflict':
        assert scan['decision']['outcome'] == 'contradiction' and 'work-cost' not in scan['reads']
        assert resp['proof'] == []
    assert scan['selector'] == c and scan['conditions'] == env
    seen[status, 'actor' if actor else 'unknown'] += 1
print('排程对照', sum(seen.values()), dict(seen))
controls = ('current_changed', 'right_changed', 'history_denied', 'revoke_right', 'expired_rights', 'revoke_left')
maps = [f.map_request(), f.map_request(option='wide'), f.map_request(players=1), f.map_request(mode='custom'), f.map_request('coast2', mode='custom')]
n = 0
for req, mode, given, epoch in product(items + maps, ('current', 'historical'), controls, (6, 7)):
    r = cp(req)
    r['scopes'][0]['read_mode'] = mode
    original = check(r)[0]
    r['epoch'] = epoch
    if given in ('expired_rights', 'revoke_left') or (given == 'history_denied' and mode == 'historical'):
        expect(r, 'unavailable', given)
    elif epoch == 6 or (given == 'current_changed' and mode == 'current'):
        expect(r, 'refresh_scope', given)
    else:
        o, t = expect(r, original['status'], given)
        assert o == original and t['environment'] == given and (t['request'] == r)
        if 'route_scan' in t:
            assert t['route_scan']['conditions'] == given
        if req in maps:
            assert t['map_scenario'] == 'base'
    n += 1
for r in maps:
    for mode in ('current', 'historical'):
        x = cp(r)
        x['scopes'][0]['read_mode'] = mode
        expect(x, 'unavailable', 'map_denied')
        assert a.map_query(x['ref'], x['query']['setting'], given='typo') == ('unavailable', None)
print('单侧时点与授权', n)
```

本次复验时三项直接联动材料的 SHA-256 如下，后续组审以正式整包再验。首查 47%，自查 46%，同周期。结论限合成课堂与所列输入。尚未核真实目录的完备性、线上授权、生产数据库或服务，不代替本轮独审、组审和终验。

```text
4aed1a0a16ccb9633861ed6156e7a5438a2f2708d6e4d3bbf40b991ecf9bd1f3  12B-route.json
6b13aef3f1ba97a9382a1737bd2f4b8dc9e5df712cffa989e39b78fb01efaeae  12B.py
5873d11caa4f4fb133dcc8a413aca407fa790292ad68a7ccfaf2dab06640d789  12F.py
```

## 11　第四轮作者五件 SHA-256

逐件与 ed9cdd9c18ef7d41 归档字节复核。词表、字典、装包原料、正文和演算均保持第三稿，新增的文明覆盖证明和消费凭据分别由 B、F 负责。

```text
0e816acf59e2cd3bd96950881e199e3955c2ff924e3ffe9ad1212ef5dc523557  12A-cards.json
6625eb6dce936578564606afd42ce512d386d8146f294c8adf95b5b7e5cedee4  12A-fields.csv
dbd1f8b53eaf94dfcedc90e6b5ce3e848b7db0482b4cd02dc24c26dc8b635c6a  12A-origin.json
6fba8ec3b90397e57b37f80084e93ad6f0c278cd7bca41f57e58f397f9c02f06  12A.md
e281cb8d9b7333358c450db87d74409a16272bc5690a375f073fc0a43b3d64f8  12A.py
```

## 12　第五轮作者复核

按退修分工（本地存档），核六岗原审（本地存档）、身份评语（本地存档）与主会话反例（本地存档）。退件清单 digest 为 1a2c7bfd1ef49ae739a98edcbb26853382946361c39e073b87be5c902e642e75。修前核对 12A.py e281cb8d9b73、12F.py 5873d11caa4f，先按反例第一个代码块在内存同时替换导出函数与实际调用处的原件，修后同法回放。旧证据与本轮结果分列。

|只变合成原件|修前复现|本轮实测|
|---|---|---|
|左原文“旧卫”或右原文“新卫”|d5、d7、端点均误作缺证，与撤空凭据同答|三处均 conflict，只有撤空时三处 unverified。重复同文、异文仍冲突。30、35 独立保留，三处均不提供该项对应证明或数差|
|只改同域属性名|目录 ok，端点 unverified|同侧可定位反证生效，目录和端点均 conflict。独立词条本名另查|
|两侧原件和词录同步改为同名|目录 continued，端点仍误报无对应|有证延续可比 +5 hp，无证同名只给端值。本名直接命中不受旧称停用影响|
|读端仅存两条属性依据|无法说明比过哪份反证|查当次 66 的 name_scan，含选择条件、实读与未读缘由。两个焦点分别检查，公开层仍不签未核映射|

中间演算 5c2c8841bdf6 有两处返修。改题前无条件读首行，E 提示后按上例清空原件复现 IndexError，改在需要改行时才取。组长和 B 另指出冲突并缺右侧 hp 只列 mapping。现以 name_mixed 同撤边和右生命，目录并列 lineage_conflict、lineage_unproven，属性保留左值并列 mapping、profile。组检前再核 name_typo，未登记变体拒用。口径与取证范围见[第五稿 §4.1](../snapshot/specs/009-history-design-review/12-wiki-data/12A.md#names)和 §5。

**本人联测。** 从仓库根以 python3 -IBS 及 runpy 加载本轮 12A.py 与 12F.py。逐项遍历 A.NAME_CASES 的 20 个题本，每次用 W/ports.json 原 d5、d7、s1（只把 query.type 改为 UnitType），另取 F.term_pair_request() 和 F.name_entry()。先按下表手列状态和候选，再调 F.invoke(r,given)。每行的词条结果对应按“斥候”点读 G2 的 u2。简称均省去 name_。

|变体|d5、d7|端点|s1 候选和点读|
|---|---|---|---|
|left、right、repeat、disagree、title、title_right、stat、stat_right、mixed|冲突|冲突|空，拒读|
|missing、unscoped、mapping_denied|待核|待核|空，拒读|
|homonym|待核|待核|u2，可读|
|no_stat|有据|待核|u2，可读|
|no_name、continued、restored|有据|可比|u2，可读|
|word、index、alias|有据|可比|空，拒读|

100 问得 ok 45、conflict 27、unverified 13、unavailable 15。15 次拒读只有三键且无回执。另 85 次均按 F.read66(r,out,given,receipt=receipt) 逐件验 name_scan.conditions 和 events。筛 op=diff，122 次读取 /units/titleProof 与该题本实值相符（含空表），4 次 not_authorized 无该读项。左右原文反证两份 d5 公开相同，回执交叉调换被拒。用 F.position66 同次回读生成位置，F.frozen 绑定原词条后再比。continued、homonym、no_stat、no_name 的新材料均要求刷新，restored 可回原词和原筛选。revoke_left、left、missing、mapping_denied 无新词条凭据，整侧撤权即使持旧视图也拒。

**重验范围。** 本轮运行 python3 -IBS specs/009-history-design-review/12-wiki-data/12A.py，含十类 66 逐字段撤件、身份与装包、两向目录和拆并、两组冲突、海岸 140 项、距离与独立近路。新增 check_name_inputs 核 20 种环境，再逐侧从三份名称撤一、将另两份各改一份，交叉原样、缺另一 ID、缺另一原名、缺用途、缺边、缺 hp 共 72 组，另核异域、修订、词录、别名、失权和重查。重跑 §8.2 与 §10.3 的 Python 段，含错侧 112 和 144 组、排程 2304、单侧 456。另运行组长的 12AB-check.py，复核原 24＋30 题逐字段一致、46 份数据和 133 条可见依据，名称交叉 432 组、两向聚焦 168 次、分页 264 次及同答异因 6 对。后者沿用组检方法，不计独立审查。本轮仅限本地合成教学资料，未核真实游戏词库、线上撤权或持久化。联测所用文件如下。

```text
6b13aef3f1ba97a9382a1737bd2f4b8dc9e5df712cffa989e39b78fb01efaeae  12B.py
142eaf7dcbd704713e356f7dc58f88a15d91e00c6c59b6b855ec703e0c97e643  12F.py
c12b0a544813f1cab4cef36edd2c98afecd08e5cf0fecedd3c14248d084af8b6  12AB-check.py
```

## 13　第五轮作者五件 SHA-256

/root/wikiab/a · AOE09-13 r1 Step 3 · Spec Kit 009 r1 T039、T040。三份原料与第四轮封包摘要相同。正文和演算按以下字节交组内复核。

```text
0e816acf59e2cd3bd96950881e199e3955c2ff924e3ffe9ad1212ef5dc523557  12A-cards.json
6625eb6dce936578564606afd42ce512d386d8146f294c8adf95b5b7e5cedee4  12A-fields.csv
dbd1f8b53eaf94dfcedc90e6b5ce3e848b7db0482b4cd02dc24c26dc8b635c6a  12A-origin.json
f1e4c1b69a130879079eb8a5648a31984eed5fa1d569a9636d054c00c66038e8  12A.md
d055fce15c8d546143b293a735c41566f68942a58195d9de18fe111968703707  12A.py
```

## 14　第六轮作者复核

依本轮分工（本地存档），核六份原审（本地存档）、A5-01（本地存档）和主会话原例（本地存档）。退件清单 digest 为 65b0c6ab04f43ebeb2488e3ac956c9bfd62e9a9dc3d4e4d7486ced34f0b6da95。先在 A d055fce15c8d、F 142eaf7dcbd7 运行主会话代码块，后在本轮同法重验。仅替换内存教学题本，最后恢复。

|原件变化|修前复现|本轮实际|
|---|---|---|
|coast1 的双模式一行拆成两种模式各一行，顺序各试一次|四次直接点读有两次检索读 /6，点读回 /5。标准先排时 F 的自定义也回标准|四次检索与点读同址，各得所问模式。标准在前时自定义给 /6，反排给 /5|
|两条标准在前，后接一条自定义|标准拒绝，点自定义取首条标准|标准仍拒绝，自定义给 /7。仅有标准时自定义拒绝|
|首行修订为布尔真，次行合法|两种模式都误给“错修订”|两次均取合法 /6。单独设浮点 1 也不能代替整数修订|

**修订判断。** [12A §1.1](../snapshot/specs/009-history-design-review/12-wiki-data/12A.md)按构建、类型、ID、首版及实问模式归组。归组后才核唯一行的原码、词义、语种和指针，别名失效独立于本名。旧定义在检索后按 ID 等另取第一行，旧配置还重读另一份原件和常量码。现按 select_words 实际选中的原行取值，定义和配置都留同次词条定位。逐处核其余词录入口，路线比对不再用最后一个同号登记覆盖先前项。模拟换名只选当代同域词条。

**本人核验。** 从仓库根运行 python3 -IBS specs/009-history-design-review/12-wiki-data/12A.py。新增 check_mode_rows 列出 88 份词条排列，两种模式共 176 格。每格同时核名称检索、原码点读、地图可选项和对应原行。另核空白与非字符串、未知和错型模式、同域缺件、无关错行、别名撤证与错指、换原码、词录非中文、读者询其他语言、撤成员。单独改原码与登记相斥则停该项，两处同改合法码后配置仍可查。原十类 66 逐项撤件、谱系、目录、装包、距离及海岸 140 种配置等原自查也重跑。

**跨组实读。** 按主会话双入口替换法，从 F.map_request('coast1',mode,2,None) 派生 definition 与 map.options。入口询 coast，来处询“海岸”，保留来处的 Map 筛选及字段。按下列顺序手列题本，标准与自定义释义分别写“通用甲”和“特殊乙”。共用原行、分行正反序、两种模式分别重复、标准合法与标准缺义并列、行首各插入空行或布尔真或浮点 1 或异类型或混未知模式、仅自定义、仅标准、撤空、单行数字释义、标准错名兼自定义重复，共 16 份。逐份在两种模式问两种字段，64 次得到 ok 32、choose_identity 10、unavailable 22。逐项核返回模式、释义或配置，65 的释义精确行或 /maps/coast1，66 的入口、来处与投影同址、同原值。两种顺序再用 position66、frozen、reopen，四个入口均在本件可回、重排刷新、撤权停用。初次回位试算保留了最后一道错件，错误期待它可回。按每次回位实际载入相应题本，重跑 12 次。

**追加复查固定布局。** 先前 A f4c287862733 与 F 3d1ae60269b4 把原局登记依赖到词录。按[端口](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/ports.md)第 58、69、72、74 行和[证据](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/evidence.md)第 93 行，该依赖不成立。先把 F.lesson('A') 导出及其函数环境内的 origin 同时换成原件深拷贝，最后复原。每册分别施加七项单变更，重复或撤掉 vocabulary 第 3 或第 9 行、该行与词条同改 ID、同改原码、另加异 ID 同码成员、释义置空或限自定义。下标从 0 起。每次跑原 54 题。G1 单重复时有 18 个 ambiguous 异常，单改码或加同码成员各有 27 个，G2 单重复 5 个。只改任一侧 ID 时 w5 有两次 invalid_request 异常。

改用[独立标准演习登记](../snapshot/specs/009-history-design-review/12-wiki-data/12A.md#fixed-layout)后，按同法重跑 2×7×54 次，无异常。G1 重复、撤行、改 ID、缺义、限自定义五种各有 9 个用到原词或来处的请求不可用，其余 45 个与原件相同。G1 另两种、G2 七种均与原 54 答相同。逐次回读 w2、w4、w5、m1～4 中成功答复的 layout_scan，按 file、locator 反查实际取值，均未取 name_scan。另以撤右外路身份、撤配对、重复配对、原配对再叠错单位四种条件跑 w1、w5、m1 共 12 次。两端点明查右件失效则拒，配对失据待核、矛盾报冲突，w1 保留两端合法原值，w5 不签假设。m1 始终可读左布局。A 新增 check_route_registration 单验 72 组登记、48 组配对，另验缺规则、值缺或错型、撤词录和独立近路。这里仅核逻辑取用与原题合成登记，不推论真实游戏目录完整。

本轮再跑 §8.2、§10.3 两段、§12 的 100 次联测与位置复核，结果同当轮。另用 F.cases 取 24＋30 道原题，逐一调 invoke 与给定预期对比，46 份数据均以本次凭据回读，合计 133 条可见依据。下列为最终重跑所取 B、F 文件。组检全量交组长另验，未替代独立复审。仅限合成教学字典和给定权限，不涉及真实授权、译库、并发服务或旧试点程序。

```text
6b13aef3f1ba97a9382a1737bd2f4b8dc9e5df712cffa989e39b78fb01efaeae  12B.py
2586a541b901b2cbfaa1f026b294b26a05039888d787665a22119b4d1a0fd96c  12F.py
```

## 15　第六轮作者五件 SHA-256

/root/wikiab/a · AOE09-13 r1 Step 3 · Spec Kit 009 r1 T039、T040。12A-cards.json 和 12A-fields.csv 与第五轮清单一致。12A-origin.json 只增独立路线登记，本次签名覆盖本轮先前自查。

```text
0e816acf59e2cd3bd96950881e199e3955c2ff924e3ffe9ad1212ef5dc523557  12A-cards.json
6625eb6dce936578564606afd42ce512d386d8146f294c8adf95b5b7e5cedee4  12A-fields.csv
930caf93bbdc077b50c76a3664a5f27e992fd2d804a5efe53fd362b994277739  12A-origin.json
5010b247fe0f10feed20a0ee27f5259c8eec696e8cd418d23c15b81abc109081  12A.md
eb194fd81c05a51fec8e4b59980c79248ac1d31e2bbc1a2816a9257e118f9163  12A.py
```

## 16　第七轮作者复核

按本轮分工（本地存档），回看六岗原审（本地存档）、B 的跨册反例（本地存档）、主会话补验（本地存档）和复演程序（本地存档）。上轮清单 digest 为 dde4a1e2214ca0761ba5680a3a90cfbf6246b47c92ce78e081d04c4d65967cdc。A 领域上轮单岗通过未能发现本处阻断。以下实测限本地合成演习，由本人复核，未代替独立验收。

**旧件与改判。** 在 A eb194fd81c05、B 6b13aef3f1ba、F d7c5971023b8 上先运行 python3 -IBS specs/009-history-design-review/reviews/12/preflight/rules-mixed.py。w0 仅改取整为 floor_ms 得 conflict，仅撤速度得 unverified，二者同时仍仅报缺速。已读取的错取整明列在 66。六字段一次改坏一项并撤另一项，30 组乘 10 问中，210 次相关请求都只报未核。原因是 A.route 先在发现任一空值时终止，F 再从缺速字段推断唯一缺口。

改为[按实问范围逐项核](../snapshot/specs/009-history-design-review/12-wiki-data/12A.md#route-checks)。中途 6f71038e 已改判，接续核出布局根为错型时尚漏结构矛盾，且登记失败前已打开演习原件。后改为完整登记后才开，同次复用，格式、原件缺列、现有列值为空分别核查。只收外路六项，近路另查放行条件。保留实际来源和未取缘由。用布局拒绝或既有排除理由停在前一层时，不再读规则。编辑裁决与补件分别登记，验权并核旧消费者后重算。

**A 本责。** 同版执行 python3 -IBS specs/009-history-design-review/12-wiki-data/12A.py。新增 check_route_issues 在两版分别对外路六项和近路七项枚举原值、缺值与相斥值，2×(3⁶＋3⁷) 共 5832 组。每组核返回或拒绝、已读字段集和每项身份、路径与状态。另验错型根、两端距离一空一错及换向、缺登记、重复行含错列、整行缺列与单个空值、零次或一次打开演习原件和补齐后恢复。原十类 66 字段装包、目录、词录、模式分行、海岸、对应及历史反例均重跑。

**联测。** 以 runpy 装入本轮 12A、12B、12F，在内存替换 F.lesson('A') 的读件，结束恢复原函数。重跑上列 300 题，另按有序的两项逐一核 invoke 与同次 read66。w0、w2、w4、w5、m2～4 各 30 次均为 conflict，gap、items、layout_scan.issues 逐字段和源指针相符。w0 独立 84 仍在。w1、w3、m1 各 30 次 ok 且没读规则。人数 3 和缺速并存时，仅补速度仍冲突，仅恢复人数仍待补，修齐后恢复正常，原票保留当时两项。撤权不能取新票。

- w1 与 w5 在原配对上追加两条单位错误、另一条单位为空的记录。66 保留三个单元格，公开同状态的两个冲突来源并列，缺项单列。另把 G1 距离置空、G2 距离设为布尔，w1 同时给左缺值与右冲突。
- B.course_fg 取四条实读路线，原值分别为 42000、50000、18000、18000 ms。另以 travel1 测双路、通行真假或未知、六种规则条件，共 36 问得 ok 3、conflict 7、unverified 14、inapplicable 12，逐次撤权均拒绝。三种可动条件未核，m2 不读布局。初检误以为此时仍有空 layout_scan，查明没有登记读取，改为断言整份扫描缺席后通过。另以可动时钟为空或布尔，分别测 w2、w4、w5、m2、m4，再给 w4 叠加错距，共 12 次均不读取规则。w4 已核出的距离错型与时钟缺项或冲突分别可查。
- 将 w3 每页限一条，依次得 requires 与 counter。仅改未读规则或 G2 近路不影响续读，重排登记需刷新，撤权拒绝。只对整包替换的 G2 规则加两处冲突和一处空值，w5 单换距离仍可签。整包替换保留 G1 基线余量 6000 ms，右侧三项独列，不给假设。恢复原件可重算。
- 重跑 §8.2、§10.3、§12 的 100 问及位置核查、§14 的 64 问与 12 次回位、756 次词录变参及 12 次登记和配对反例。66 按 fields 取本路原值。原 24＋30 题完整响应相符，46 份有数据且 133 条可见依据。实际读取 B、F 版本如下。生产权限、真实游戏规则、持久回执与服务并发不在本次验证内。

```text
d29c09951b9d30427f0850085c72a2e2b9484062a22de951a8b508da24fd60a7  12B.py
32f0ac01b7be85715aebbba5ff58706cfcf19cdb2ac2f9187269d51344c1f4be  12F.py
```

## 17　第七轮作者五件 SHA-256

/root/wikiab/a · AOE09-13 r1 Step 3 · Spec Kit 009 r1 T039、T040。三份原料与候选 6 清单相同。

```text
0e816acf59e2cd3bd96950881e199e3955c2ff924e3ffe9ad1212ef5dc523557  12A-cards.json
6625eb6dce936578564606afd42ce512d386d8146f294c8adf95b5b7e5cedee4  12A-fields.csv
930caf93bbdc077b50c76a3664a5f27e992fd2d804a5efe53fd362b994277739  12A-origin.json
6acf3c05a6fff0e269e0c9f33b28f4f0b5ee06a54c633bfa14fdcb7fdd981410  12A.md
233cc877990d04ef58f0197d512f767320478e28f32cfc568a894429333b0223  12A.py
```

## 18　第八轮作者复核

按本轮分工（本地存档）读六岗原审（本地存档）、C 退件（本地存档）、E 退件（本地存档）、主会话复现（本地存档）。候选 7 清单 digest 为 e77c74cf087a97dd3eae01fe0649e9cdff888d03521e82e1ab56da037c18fec6。本人负责固定演习的成员、布局、原值规则和对应取用，复核[当前判据](../snapshot/specs/009-history-design-review/12-wiki-data/12A.md#route-range)经 B 算值到 F 公开答、同次 66，并用 C、D、E 预检对照编辑侧。仅在合成原件副本上演算。未验真实游戏、外部资料、鉴权服务或生产发布。本记录交组内复核。

### 18.1　原错、修订和纠偏

- 修前按仓库根目录用 python3 -IBS 分别跑问答与缺层（本地存档）、编辑单路与邻支（本地存档）。第七稿 12A.py 为 233cc877。玩家 w0 原距 0 已判冲突且不取规则，但原距为 U＝9223372036854775807 和 U＋1、速度为 2 时分别误给 4611686018427387903500、4611686018427387904000 ms。编辑侧两层十种替换有八处 AttributeError。五条编辑路线乘两用途各验九种原距，十个零均误读规则、建候选并冻结成零，另五十个相斥值按普通缺距处理。E 后续对照未发布错误零值。
- 第八稿先限固定题原距和速度为 1～U 原生整数，准备为整数 0。一般配置、编辑另案准备时间、同距差零及食物零仍按各自题面判。传入对应两端也核上限。U 距离配速度 2 仍有原证，但耗时越界，F 报待核及 duration_out_of_range。U＋1 在布局原格报相斥，未取规则。原证和算术问题分开。旧 §16 的原值检查按本节范围补足。
- 稿中 171a8723 按上轮习惯，遇分表错型会把未查的原格又记一条待核。EF 指出这会虚报读取，我用缺层、空表、错型逐级重现后，按主会话确认的首处停止口径改正。现在 /layouts 缺键只记该处查空，显式 null 则有键有空值，空表可继续查 /layouts/G1。该版分表为数组时只记录该处 raw_type 为 array，后继原格标 parent_unavailable。独立单位、程序仍核，依赖规则标 layout_not_verified。另一版能独立读到时保留它的值。按 C 的位置对照，首处相同。玩家侧的 66 保留本次内部查询，完整演习原件为 null 或非对象的附题只直验 A，不宣称 F 可以解析任意文件。
- 最终重跑预检。w0 单距 1 和 84 分别为 500、42000 ms。编辑十个层级变体无异常，空或缺按源处待核，错型冲突。单路 90 例中 60 相斥、20 缺证，均不读规则、不提值、不冻结，另 10 个距离 1 取规则并得 500 ms。四路并存时 G1 外路 0 不影响另外三路，恢复 84 时四路可见。

### 18.2　同版重验和后续取用

1. 仓库根执行 python3 -IBS specs/009-history-design-review/12-wiki-data/12A.py。check_route_bounds 对两版、两路、16 距离、16 速度共 1024 格，逐项按独立枚举的期望核实际原位、错误和结果。320 格原距有效才查规则，704 格止于布局。另以不可复制项作探针，四支从整件到原格共 96 次层级受阻，确认不取子项和规则。再验 U、1 两向差与零差、假端超限。原十类 66 字段、谱系、许可、装包、分模式词义 176 格、海岸 140 格、名实、目录、撤件、恢复、规则 5832 格等原责重跑。
2. 复跑 §8.2、§10.3 和 §16 的同版联测。原 54 答逐件比对相等，其中 46 次回执、133 项公开依据。分模式 64 问再核 12 次回位，名称变体 100 问和错回执拒绝均合。词录两侧各七种变参重验 756 次，撤对应、重复行、错单位及缺登记 12 次。原 300 个双问题（本地存档）逐项按 66 再判，210 次冲突并列原因，90 次无关问答照常。36 问通行及逐题撤权、时钟与距离混合 12 次、独立图谱与换距或整包、恢复、旧回执复查均合。
3. §18.3 逐次以 12F.invoke、同答同件 read66 验 42 组单侧距离或速度变参。每组对原 54 题共 2268 次。336 次拒绝无回执，924 次不依赖布局且与原答相同，1008 次有布局记录，其中 378 次未读改动处且原答不变。按原件反查 4418 个位置记录和 372 条计算所交付值的范围。再按 11 个指定入口分别手列应读、应答和错因，共 462 次得 ok 222、conflict 176、unverified 64。两组有交叠，不累加成独立题。三处表层各六变体分别进 w0、w1、w5，54 次中各 24 次待核、冲突，6 次无关照常。核首处位置、真实读取、跳过原因，以及替换失败时原局余量 6000 ms。
4. 另验 12 对原距与速度，对照 Fraction 和 ceil 独算时长、12D.travel 与 w0，逐题撤权。再交叉五个可动时刻和三个截止时刻，每组查全量及四种子集，180 组共 900 次 12B.course_fg。原距 U 速度 1000，时长恰为 U。可动时刻 1、截止 0 时到达越界，余量 −U−1 合法。耗时越界时依赖它的结果全停。接收端需要新数据时重读同次原件、核版本和权限，不能把一次有效结果当作持续授权。

### 18.3　联测复演

从仓库根将下列 Python 块交给 `python3 -IBS - specs/009-history-design-review/12-wiki-data`。四段共用同一套原始材料，各段结束归还原读取函数。附加题只换内存副本。

```python
import runpy,sys,json,hashlib
from pathlib import Path
from copy import deepcopy as cp
K=Path(sys.argv[1]);a,f=[runpy.run_path(str(K/f'12{x}.py')) for x in 'AF']
bk=f['lesson']('A');ctx=bk['origin'].__globals__;get=ctx['read'];source=cp(get(f['W']/'fixture.json'))
b=runpy.run_path(str(K/'12B.py'));U=9223372036854775807
qs={r['request']:r for k,g,r,e in f['cases']() if k in ('success','port') and r['request'] in ['w'+str(i) for i in range(6)]+['m'+str(i) for i in (1,2,3,4)]}
whole=cp(qs['w5']);whole['query'].update(mode='ruleset',replace=[{'field':'bundle','from':a['ref']('Recording','book1'),'to':a['ref']('Recording','book2')}])
def ask8(q,given=''):
 out,c=f['invoke'](q,given)
 if not c:return out,None
 return out,f['read66'](q,out,given,receipt=c)['layout_scan']
from collections import Counter
print('ABF',*[hashlib.sha256((K/f'12{n}.py').read_bytes()).hexdigest()[:12] for n in ('A','B','F')])
absent=object()
values=(absent,None,-1,0,False,True,0.5,'1',1,84,U-1,U,U+1,10**40)
def direct(i):
 return 'unverified' if i<2 else 'conflict' if i<8 or i>=12 else 'ok'
def end(t):
 return t in ('w0','w2','w4','w5','m2','m3','m4','whole')
totals=Counter()
try:
 ctx['read']=lambda p:cp(trial) if p.name=='fixture.json' else get(p)
 for field in ('G1','G2','speed'):
  for i,n in enumerate(values):
   trial=cp(source)
   obj,key=(trial['rules'],'speed_u_per_s') if field=='speed' else (trial['layouts'][field],'outer_u')
   if n is absent:del obj[key]
   else:obj[key]=n
   for tag,q in dict(qs,whole=whole).items():
    public,scan=ask8(q)
    applies=field=='G1' or field=='G2' and tag in ('w1','w5','whole') or field=='speed' and end(tag)
    status=direct(i) if applies else 'ok'
    overflow=field!='speed' and applies and i in (10,11) and end(tag)
    if overflow:status='unverified'
    assert public['status']==status,(tag,field,i,status,public)
    totals[status]+=1
    data=public['data'];ev=scan['events']
    if not end(tag):
     assert not any('/rules' in e['reads'] for e in ev)
    if field=='G1' and direct(i)!='ok':
     assert not any('/rules' in e['reads'] for e in ev)
     assert not scan.get('calculations')
    if field=='G2' and direct(i)!='ok':
     assert all('/rules' not in e['reads'] for e in ev if e['selector'].get('build')=='G2')
     if tag in ('w5','whole'):
      assert data['derived']['base_slack']['value']==6000 and 'hypothesis' not in data
    if status!='ok' and not overflow:
     cause='rules.speed_u_per_s' if field=='speed' else 'layout.distance'
     ptr='/rules/speed_u_per_s' if field=='speed' else '/layouts/'+field+'/outer_u'
     assert any(d['field']==cause and d['source']==ptr and d['status']==status for d in scan['issues'])
    if overflow:
     assert data['gap']=='duration_out_of_range' and not scan.get('issues')
     assert scan['calculations'][-1]['issues']==['duration_out_of_range']
     if tag=='w0':assert data['facts']['distance']['value']==n
    if tag=='w1' and field!='speed' and direct(i)=='ok':
     assert data['derived']['delta']['value']==(100-n if field=='G1' else n-84)
    if tag=='w0' and field=='speed':
     assert data['facts']['distance']['value']==84
     if direct(i)=='ok':assert data['derived']['duration']['value']==1+83999//n
 print('matrix',sum(totals.values()),totals)
finally:ctx['read']=get

from itertools import product
from fractions import Fraction
from math import ceil
print('ABDF',*[hashlib.sha256((K/f'12{n}.py').read_bytes()).hexdigest()[:12] for n in ('A','B','D','F')])
dmod=runpy.run_path(str(K/'12D.py'))
direct=a['route'].__globals__;aget=direct['read']
cases=0
try:
 ctx['read']=lambda p:cp(trial) if p.name=='fixture.json' else get(p)
 direct['read']=lambda p:cp(trial) if p.name=='fixture.json' else aget(p)
 for d,v in [(1,U),(U,1),(U,U),(U-1,1000),(U,1000),(U,999),(U+0,1001),(101,7),(84,2),(335,7),(336,7),(337,7)]:
  trial=cp(source);trial['layouts']['G1']['outer_u']=d;trial['rules']['speed_u_per_s']=v
  course=a['route']('G1')
  duration=ceil(Fraction(d*1000,v));known=duration<=U
  assert dmod['travel'](d,trial['rules'])==(duration if known else None)
  for ready,due in product((0,1,2,1512000,U),(0,1560000,U)):
   m=due-duration-ready
   observed=b['course_fg'](course,ready_ms=ready,deadline_ms=due)
   expected=dict(distance_u=d,duration_ms=duration if known else None,latest_ms=due-duration if known else None,
                 arrival_ms=ready+duration if known and ready+duration<=U else None,margin_ms=m if known and -U-1<=m<=U else None)
   assert observed==expected,(d,v,ready,due,observed,expected)
   for subset in [('distance_u',),('duration_ms',),('duration_ms','margin_ms'),('arrival_ms',)]:
    assert b['course_fg'](course,ready_ms=ready,deadline_ms=due,required=subset)=={k:expected[k] for k in subset}
   cases+=1
  out,s=ask8(qs['w0']);p=out['data']
  assert out['status']==('ok' if known else 'unverified')
  assert s['calculations'][0]['required']==['duration_ms']
  if known:assert p['derived']['duration']['value']==duration
  else:assert p['gap']=='duration_out_of_range' and not s.get('issues')
  assert p['facts']['distance']['value']==d and p['facts']['speed']['value']==v
  assert ask8(qs['w0'],'revoke_left')[1] is None
 print('clocks',cases,cases*5)
finally:
 direct['read']=aget;ctx['read']=get

from collections import Counter
absent=object()
values=(absent,None,-1,0,False,True,0.5,'1',1,84,U-1,U,U+1,10**40)
tot=Counter()
all54=list(f['cases']())
assert len(all54)==54
try:
 ctx['read']=lambda p:cp(trial) if p.name=='fixture.json' else get(p)
 for field in ('G1','G2','speed'):
  for i,n in enumerate(values):
   trial=cp(source)
   obj,key=(trial['rules'],'speed_u_per_s') if field=='speed' else (trial['layouts'][field],'outer_u')
   if n is absent:del obj[key]
   else:obj[key]=n
   for kind,g,r,e in all54:
    q,c=f['invoke'](r,g)
    tot['total']+=1
    assert (c is None)==(e['status']=='unavailable')
    if c is None:
     assert q==e
     tot['denied']+=1
     continue
    scan=f['read66'](r,q,g,receipt=c).get('layout_scan',{})
    if not scan:
     assert q==e,(field,i,g,r['request'])
     tot['independent']+=1
     continue
    tot['layout']+=1
    touched=False
    for event in scan['events']:
     for path,rec in event['reads'].items():
      if rec['file']!='fixture.json':continue
      tot['paths']+=1
      cur=trial
      for part in path[1:].split('/'):cur=cur.get(part,absent)
      assert rec['present']==(cur is not absent)
      if cur is not absent:
       if 'fields' in rec:cur={k:cur[k] for k in rec['fields'] if k in cur}
       assert json.dumps(rec['value'],sort_keys=True)==json.dumps(cur,sort_keys=True)
      if path==('/rules' if field=='speed' else '/layouts/'+field+'/outer_u'):touched=True
      if field=='G1' and i not in (8,9,10,11):assert path!='/rules'
    if not touched:
     assert q==e
     tot['untouched']+=1
    for cal in scan.get('calculations',[]):
     tot['calcs']+=1
     for k,v in cal['results'].items():
      assert v is None or type(v) is int and (-U-1 if k=='margin_ms' else 0)<=v<=U,(k,v)
 print('all54',tot)
finally:ctx['read']=get

from collections import Counter
tot=Counter()
absent=object()
try:
 ctx['read']=lambda p:cp(trial) if p.name=='fixture.json' else get(p)
 for layer in ('layouts','G1','G2'):
  for i,v in enumerate((absent,None,{},False,[],'bad')):
   trial=cp(source)
   d=trial if layer=='layouts' else trial['layouts']
   if v is not absent:d[layer]=v
   else:del d[layer]
   for label in ('w0','w1','w5'):
    q,scan=ask8(qs[label])
    mismatch=layer=='G2' and label=='w0'
    expected='ok' if mismatch else 'conflict' if i>2 else 'unverified'
    assert q['status']==expected,(label,layer,i,q)
    if not mismatch:
     markers={(n['field'],n['source'],n['status']) for n in scan['issues']}
     for ev in scan['events']:
      if ev['op']!='layout' or ev['status']=='ok':continue
      build=ev['selector']['build']
      chain=['/layouts','/layouts/'+build,'/layouts/'+build+'/outer_u']
      j=int(layer!='layouts')+int(i==2);ptr=chain[j]
      assert ('layout.distance' if j==2 else 'layout.structure',ptr,expected) in markers
      assert set(ev['reads'])=={'/unit','/program',ptr}
      assert ev['skipped']=={x:'parent_unavailable' for x in chain[j+1:]}
      got=ev['reads'][ptr]
      assert got['present']==(i not in (0,2))
      if i==4:assert got['raw_type']=='array' and 'value' not in got
      else:assert got['value']==(None if i in (0,1,2) else v)
    if layer!='G2' or label=='w1': assert not any('/rules' in event['reads'] for event in scan['events'])
    elif label=='w5':assert q['data']['derived']['base_slack']['value']==6000 and 'hypothesis' not in q['data']
    tot[expected]+=1
 print('layers',sum(tot.values()),tot)
finally:ctx['read']=get
```

同版联测取用文件 SHA-256。B 补充整件非对象拒绝后，以 e67a4dc1 再跑 §18.1 的两项预检和 §18.2～18.3 全部演算。编辑侧仅核本节所列对照，其他作者的全面自查由各自签署。

```text
e67a4dc160f007a0375df2c88114673333e48b771e38b8618e53bb17074bf9a3  12B.py
2675bf67617a54ce7b9cfed0ffa05d652a6573a5f8c262518b45a5d044611622  12C.py
0cb25bb019fa2690bed51f5341b7adc4464a259d1fb74f5bd822f464915ee35c  12D.py
2640d2193b23cc2390d60dd2fc49aabbffd45984b7f2817c16d04f5afe908d1d  12E.py
13345967ecfe55e3266082db1be601f766bc6fc468ea88517d9b4d1e72e9dacc  12F.py
b73340aea69abb873bfde168944ff3606ec54b2e265f8e8bc5f85ca83b9959da  12F-window.json
```

## 19　第八轮作者五件 SHA-256

/root/wikiab/a · AOE09-13 r1 Step 3 · Spec Kit 009 r1 T039、T040。三份原料与候选 7 清单相同。

```text
0e816acf59e2cd3bd96950881e199e3955c2ff924e3ffe9ad1212ef5dc523557  12A-cards.json
6625eb6dce936578564606afd42ce512d386d8146f294c8adf95b5b7e5cedee4  12A-fields.csv
930caf93bbdc077b50c76a3664a5f27e992fd2d804a5efe53fd362b994277739  12A-origin.json
c88517c4bd8c2aaa3cb8e34effd557235bab8d20bb0ecd7c299d9b85106b03f7  12A.md
b8c12f3387ae7434e1d62ce85b5dcf9b892f3948b6159f6cef104ddd159d9792  12A.py
```
