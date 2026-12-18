# r9 · 从比赛结构到战术点

[目录](README.md) · [问题库](catalog.md) · [定义 60–62](../entities/07-analysis.md#e-60) · [比赛 M5](../match-analysis/M5.md) · [战术 L3](../tactical-analysis/L3.md)

## 1　冻结单局扫描条件

SEED-01 给每个 B 号一个首选结构入口。61 定义可复现的成员角色、空间、先后和排除条件，62 定义如何用可用轨道验证。R 号指检测规则，各自引用同号结构定义。B 号只索引问题和待核解释。60 是条件模板，C 号指其版本引用。三个编号独立演进，允许多对多。模板变更不得改写 26 的历史成员。

输入共同带实局、事实修订、构建规则、源定位、观察权限、主体、对象代次、角色、时标误差、有效区间和扫描分区。表列区别各规则的读取键，事件时间和目标沿成员原单取。移动类型、可通格、射程、科技表、人口成本从同版规则取。没有核准参数就记未绑定。同步容差按该构建和动作组冻结，不从命中样本反推。时间统一毫秒，区间左闭右开。同刻以可证偏序为准，不能仅据导出行号断先后。

1. E1 按账户、阵营有效期、目标代次、空间索引和有界时间窗归组，按角色连接 22/23/25。无合法界时覆盖授权全段，跨分片带入仍有效的活动，按最早规范成员归属去重，保留原始引用。只有投影可见的域才可参与事前计算。
2. E2 逐谓词取成立、排除、缺证。缺能力和上下界跨阈值为缺证，已证硬否决优先，证据彼此冲突先隔离。负结论须能证明全窗可查。登记正反依据、空查询 66、未扫范围和退出原因。前缀可用于发现机会，事后扫描结果只能用于回顾。
3. 已证结构在 M5 按同键复用或出 26，只把 23 或 25 写为成员。22 和统计量只提供判据，不能直接充当成员。记录角色、窗、规则版本与 r7 结构量。L2 只引用对应 26。命中开问题，未命中仍由 L1 残余、L2 全量初判和空窗提问。撤单、迟到、无响应可独立成为线索。不得把表中第一个条件当成建立 36 的必要条件。

## 2　结构成立与战术解释分开核

| 规则 | 主要比赛输入 | 结构通过例，均要求可定位 | 单项否决例 | 建议分支 |
| --- | --- | --- | --- | --- |
| <a id="r01"></a>R01 [转岗](catalog.md#b01) | `gather.moves` `action.actor` `action.switch_ms` | 同工人离开食物岗后转入木岗，关联同方后续工程队列 | 只有同岗换树 | C01 |
| <a id="r02"></a>R02 [转移](catalog.md#b02) | `resource.stops` `gather.moves` `obj.generation` `obj.xy` | 采集停止与原工人迁往另一同类矿任务接续 | 去往原矿同一对象 | C01 |
| <a id="r03"></a>R03 [接续](catalog.md#b03) | `action.products` `obj.kind` `obj.condition` `obj.xy` | 非初始独立新址的采集据点工程进入可用态 | 旧址修复 | C02 |
| <a id="r04"></a>R04 [转移](catalog.md#b04) | `action.target` `action.previous` `action.start_ms` `obj.xy` | 一条生产或集结链的实际处理地点从旧址切至新址 | 只有地图标记 | C02 |
| <a id="r05"></a>R05 [施工](catalog.md#b05) | `action.kind` `action.start_ms` `action.target` `obj.xy` `space.threat` | 防御塔实际开工且按核准射程投影可及当窗对方作业矿点 | 已知射程外 | C03 |
| <a id="r06"></a>R06 [封路](catalog.md#b06) | `action.products` `grid.passable` `space.reachable` | 障碍落成前可通格在同一通行规则下变为不可通 | 仅贴图变化 | C03 |
| <a id="r07"></a>R07 [接敌](catalog.md#b07) | `fight.engaged` `obj.xy` `resource.gather_ms` | 实际接触区与当时对方采集区相交 | 接触在别区 | C04 |
| <a id="r08"></a>R08 [同步](catalog.md#b08) | `event.actors` `event.targets` `event.time_ms` `fight.damage` | 至少两个独立来源的有效命中指向同一代目标，极差不超过同步容差 | 仅同一弹体重复上报 | C04 |
| <a id="r09"></a>R09 [并行](catalog.md#b09) | `obj.generation` `obj.kind` `job.work` `job.slot` | 同方不同射箭场同类有效训练区间交长大于零 | 仅端点相接 | C05 |
| <a id="r10"></a>R10 [受阻](catalog.md#b10) | `pop.free` `job.queue` `job.breaks` `action.reason` | 有待产项、余量低于该项需求且阻塞回执明确指向人口 | 仅资源不足 | C05 |
| <a id="r11"></a>R11 [替代](catalog.md#b11) | `job.queue` `job.work` `action.previous` `action.kind` | 同一设施或明确移交的职责上，前一类型停做后另一类型实做 | 两条互不相干的职责 | C05 |
| <a id="r12"></a>R12 [发现](catalog.md#b12) | `vision.objects` `vision.seen` `obj.generation` | 观察者本次投影比上次新增指定目标 | 仅已探索地块 | C06 |
| <a id="r13"></a>R13 [送达](catalog.md#b13) | `vision.receipts` `event.targets` `event.order` `input.commands` | 存在给指定接收者的目标消息及同对象后续响应命令 | 完整时序证实先响应 | C06 |
| <a id="r14"></a>R14 [升代](catalog.md#b14) | `state.research` `state.stock` `state.ledger` `job.queue` | 升代研究与训练需求在同一库存或独占队列的请求期相交 | 两个独立支付池且无共用队列 | C07 |
| <a id="r15"></a>R15 [解锁](catalog.md#b15) | `tech.effect_ms` `job.work` `prod.completed` `obj.kind` | 科技生效后出现符合版本解锁表的新类实产 | 产品在生效前已完成 | C07 |
| <a id="r16"></a>R16 [支援](catalog.md#b16) | `match.sides` `vision.receipts` `action.target` `obj.xy` | 盟友求援送达后，同一战区存在接收方调兵任务 | 当时阵营不同 | C08 |
| <a id="r17"></a>R17 [回撤](catalog.md#b17) | `match.sides` `obj.generation` `action.previous` `obj.xy` | 同一支援者从原线赴盟友区再回原线，任务有沿袭 | 返回的是不同代单位 | C08 |

优先复用 M5 的关系计算。R01–02、04、16–17 取转移和顺序，R03、05–07、10、12、14 取条件关系，R08 取同步，R09 取并行，R11 取替代，R13、15 取顺序。关系只在其原定义满足时写入，无法由成员证明的关联仅留线索。

例如 R09 取两座设施各自有效训练窗的并集再求交。[10,15) 与 [14,18) 有 1 秒并行，[10,14) 与 [14,18) 无交，只有两个下令时刻则未知。即使并行成立也须另查 B09 的交付。R12 首个有效快照已含目标时，缺前缀就不称首次。R13 只满足先送达后响应也不能证明消息促成决策。R16、R17 在已核单挑为不适用。

## 3　一个实例怎样生成自己的任务

- L3 汇入 N18，保留支持、反例、空查与未绑定。先按[去重与签出](../tactical-analysis/L3.md)对齐同一机会、选项和承诺。一次调动被两条检测器提到仍只作一次投入。已证并行也可能找不到新增承诺。
- [X3.01](../tactical-analysis/L3-types.md#x3-01) 和 [X3.02](../tactical-analysis/L3-types.md#x3-02)展开适配族，N21 记录模板修订、条件取值、输入绑定、方法次序、替代分支和实际执行器。按键、范围和版本相同的请求共享计算。缺专属能力只隔离所涉分支。
- 公共槽按以下顺序分组，组内按端口依赖排序。每项的精确输入、输出、执行方和拒绝条件见链接。先生成事前可行集，再接实际过程，目的假设不得回填事实。

- 信号、候选目的与当时信息　[T1.01](../tactical-analysis/L3-analysis.md#t1-01)、[T1.02](../tactical-analysis/L3-analysis.md#t1-02)、[T1.03](../tactical-analysis/L3-analysis.md#t1-03)
- 约束、窗口、选项和实际承诺　[T1.04](../tactical-analysis/L3-analysis.md#t1-04)、[T1.05](../tactical-analysis/L3-analysis.md#t1-05)、[T1.06](../tactical-analysis/L3-analysis.md#t1-06)、[T1.07](../tactical-analysis/L3-analysis.md#t1-07)
- 预期、增量、风险、执行和后果　[T1.08](../tactical-analysis/L3-analysis.md#t1-08)、[T1.09](../tactical-analysis/L3-analysis.md#t1-09)、[T1.10](../tactical-analysis/L3-analysis.md#t1-10)、[T1.11](../tactical-analysis/L3-analysis.md#t1-11)、[T1.12](../tactical-analysis/L3-analysis.md#t1-12)
- 竞争解释与重评　[T1.13](../tactical-analysis/L3-analysis.md#t1-13)、[T1.14](../tactical-analysis/L3-analysis.md#t1-14)

八个 C 分支各加[本族两问](catalog.md)，按数据依赖穿插公共槽。若 B04 还需核实到场则再合并 C04，B11 需要核解锁时再合并 C07。分支未触发时不得将相关成果当作已核。无匹配走 [X3.19](../tactical-analysis/L3-types.md#x3-19)，实例追加问题只用已注册且获准的方法，未注册保留请求。最后执行 [X3.20](../tactical-analysis/L3-types.md#x3-20)、[X3.21](../tactical-analysis/L3-types.md#x3-21)、[X3.22](../tactical-analysis/L3-types.md#x3-22)。34 分存判断及反证，36 记录独立选择，35 持有本版成员。层间只读获准的具体输入、中间值和结果，L4–L7 各自另问。

## 4　用同一次施工推演分支

按[合成局 G](../tactical-analysis/cases.md)，A 的实作及矿点射程投影打开 R05 → B05 → C03。N17 固定甲 100 秒所知的矿点和期限，32 指向是否在关口关闭前施工，33 分列建塔、另建和续采。可用木 110，80 与 60 可分别支付但不可并付。17 秒减 6 秒行军和 9 秒建造得 2 秒余量。实际 101 秒发令、117 秒建成。X3.07 只算施工与有效敌方威胁的交集，己方弓兵覆盖的 7 秒不能直接填进暴露。X3.08 单核 [118,126) 停采、替代与恢复。与“保护通路”并列检验，缺模型回执则解释待评。

| 仅改变一项 | 应当变化 | 不应变化 |
| --- | --- | --- |
| 施工改为发令即取消 | R05 不成立，转查取消决定及损失 | 原机会仍可查，不补完工 |
| 缺少替代路径 | 封死结论停在缺证 | 施工、已证停采仍保留 |
| 同一塔也挡路 | 已证通行变更再开 R06，共用 C03，另列通路目标 | 同一承诺不增加点数 |
| 新构建射程未知 | 依赖射程的 R05 投影待核，经 U00 留题 | 已记录的发令、施工不丢失 |
| 护建与施工可独立取消 | 分别核 A、B 的信号与选择，才进入 L4 | 不从塔的存在推导掩护意图 |

## 5　战术库怎样增长

日常只读冻结版。按行为与问题记录未命名、冲突、高补证成本、重复误报和漏报，附正反原单、影响层及建议。定期整理可由模型提出拆并、补模板或改检测器的草案。保留旧版和未见样本，在独立材料上比较覆盖、误报、成本与版本差异，获准发布后在新清单启用，旧局按依赖选择重跑。单局设计只交候选记录和版本接口，周期运营、跨局归纳和知识发布在后续范围。
