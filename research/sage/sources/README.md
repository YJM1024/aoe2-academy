# SAGE 公开依据与十局证据边界

> **十局研究**　仅适用于指定十局。逐局材料与原复算程序不随文档发布。 [查看说明](../../README.md)

RES-SAGE-166。仅考察公开技术说明、算法实现与本机归档。未收集选手身份，未向外部服务提供本机样本。链接指向公开技术资料。所列版本分别属于数据仓库、游戏和研究代码，三者不可混用。

## 这十局用的是什么

[数据集主页](https://huggingface.co/datasets/Siewart/sage) 和 [DOI](https://doi.org/10.57967/hf/10202) 用于找资源。复核十局要打开 [归档时的 README](https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/README.md)，下表行号均指这一版。[纯文本](https://huggingface.co/datasets/Siewart/sage/raw/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/README.md) 的 SHA-256 为 `02de2f253e50fd1c345d9b925cae264632d1d8f33b4954279041a36482bd4ecd`。

- 下载入口 对应 may2026/export/1000 的 Parquet 压缩包。逐包核对回执提交、压缩字节 SHA-256 与逐文件解压摘要，十局均匹配 P0.1 原始清单 中各自的文件摘要。见 [回执核验表](receipts.tsv)。仓库根执行 `python3 -B research/sage-audit/sources/verify.py` 可离线复核。结论只覆盖已归档文件，不证明原生录像重演逐帧一致。
- README 第 95–111 行把 KotD4 标为游戏构建 56005，开头可能缺秒。May 2026 是构建 175278 的 1v1 随机地图天梯，作者称可从游戏第 104 毫秒开始捕获。该值不表示每张表首行都在 104 毫秒。十局取自后者，未见组队赛制的实局证据。
- 作者在第 78–93 行说明样本筛选、地图偏好、版本更新和转换失败均可能造成偏差。要求声明胜者、局长至少十分钟。作者估计原生录像转 CaptureAge 再转 Arrow 的成功率约 80%–90%，这不是逐事件召回率。
- [论文正式出版记录](https://aclanthology.org/2026.inlg-short.7/) 已可查。归档卡第 43–48 行写 KotD4 共 179 局，May 数量待定。[论文附录 B 表 B1](https://aclanthology.org/2026.inlg-short.7.pdf#page=8) 统计 KotD IV 176 局，其中 142 局有视频，May 为 3100 局。当前主页查看器的 KotD4 子集又显示 173 行。三个来源的日期、对象和筛选可能不同，不能据差值推断具体丢失对象。此次统计分母仅为十份已核归档。

## 从原生录像到分析表

| 证据 | 直接支持 | 不足以推出 |
|---|---|---|
| README 第 50–76 行，[原生录像解析器 aoc-mgz](https://github.com/happyleavesaoc/aoc-mgz#supported-versions) | `.aoe2record` 记录开局条件和操作，具有关联游戏版本。第三方解析器可作为原生操作流的对照工具，需另验具体构建支持。 | 完整实体轨迹、连续经济状态、战争迷雾均能从字节解析直接读出。未用该解析器重演十局。 |
| [论文第 4 节](https://aclanthology.org/2026.inlg-short.7.pdf#page=4)，README 第 64–93 行 | CaptureAge 从录像或运行中的游戏重建对局。其 `.caderec` 包含元数据和内部 `.carz`。作者做了抽样播放验证，说明部分新机制可能未进入导出。 | 相同命令必然产生完全一致的实体状态，或本机十局逐局完成官方引擎复演。 |
| README 第 173–181、578–621 行 | SAGE 的 Arrow IPC 有 1 秒和 60 秒快照，Parquet 由 Arrow 转换。作者报告检查了模式一致性。descriptor 记录数据布局、窗口范围及映射。 | 两种文件代表独立证据。模式相同也不保证每值及语义正确。主页自动转成 Parquet 的索引行不能替代每局导出表。 |
| [论文方法](https://aclanthology.org/2026.inlg-short.7.pdf#page=3) 和 [语料说明](https://aclanthology.org/2026.inlg-short.7.pdf#page=4) | 提出按时空邻近、密度和序列关系组织事件，再筛选讲解内容。导出事件选择受前期观众调研影响。 | 事件全集、实际作战意图或可泛化战术召回。论文的讲解用户研究没有给这十局提供盲判真值。 |

## 字典和实表逐类对照

实表来源为 [十局字段剖面](../schema/profile.csv)、[实际文件布局](../schema/descriptor.csv) 与 经济复算。原始全表包含中立席，双人统计排除中立席。下列判据指十局当前导出，未出现的值不能外推为所有分辨率及所有版本均缺失。

| README 行号与字段 | 作者给出的口径 | 本次适用范围与需补依据 |
|---|---|---|
| 181–220、351–364，players 与 world | 各席各窗读数，世界时刻以毫秒表示。四资源字段为库存，带 Total 的为累计采集，遗迹另有字段。 | 适合核累计值增加量，库存差仍混合支出和其他收入。字典未逐项说明退款、交易、遗迹是否进入总量。不能由差值直接确定某个工人的具体贡献。 |
| 207–220，人口与时代 | 作者将 maxPop 注为人口上限，population 为在用人口，currentAge 从 0 到 3。 | 双方 36514 个样本中 maxPop 有 40 个负值，最低 −11。直接当上限与实测冲突。剩余额度解释还须解释与建筑容量不合的窗。不能据单值断言卡人口或阻塞持续时长。 |
| 224–295、521–554，entities | id 为对象编号，masterId 为原型，refMasterId 归一角色。载荷、驻入、群组、当前行动、当前生产和排队分列。队列记录含单位、归一原型、科技及单位数量。 | 队列项目数和单位数不同。空列表、缺字段、无当前活动应分开。只有观察时刻的排队和进度，窗间取消、退款或连续工作仍需反馈。行动的类型码、状态码和目标资源并未给出完整枚举。 |
| 297–350，masters 与 research | 原型按席位和窗口记录升级后的属性，负号可表示合成原型。作者称不输出不可研究项，研究进度范围 0 至 1。 | 实际文件名为 research-states.parquet。36633607 行 researchDone 全零，不能由它恢复曲线。另一字段 currentProductionQueueAction.researchProgress 有 13821 个值，最大约 189.845，不能套用 0 至 1。状态枚举可参照下方代码。 |
| 365–387、445–518，events 与 commands | worldTime 为事件或下令毫秒。命令字段依类型可空，部分同发起者、同时刻的复工与取消施工命令合并，涉及对象列入数组。 | 一条导出行、受影响单位数和人工操作次数是不同分母。按类型与 tag 联合过滤。KotD4 的发起者归属被作者明示有误差，转化时不能只看后续所有权。 |
| 293、426–443、621，lastSeen 与 fow | 掩码第 i 位对应席位 i 在该快照对地格至少部分可见。lastSeen 是按席位索引的游戏时间。作者称视野仅做了目视检查。 | 十局 fow 实际按 time 记时。需核调用席位、地格与同刻实体，保留未解高位。部分可见、历史探索、记忆副本与玩家实际注意到分别判断。 |
| 578–621，binTimes | 左右值对应首末捕获刻，窗间可有空隙，末窗可缩短。 | 按实际时刻对齐。不要将末刻认作下一窗起点，也不要用窗口号乘 1000 代替真实时间。命令和事件按各轨分别排序，不能从同刻行号推断跨轨先后。 |

## 作者公开代码能证明什么

[仓库说明](https://github.com/Siewart/sage#research) 指明论文复现实验用 [INLG 标签](https://github.com/Siewart/sage/tree/INLG)，短提交号 f4b2655。后续桌面版加入 DuckDB。以下定点检查基于另一份固定提交 d5e17c2aa02664cfbe3cee6974c99768daae2a3f，未运行作者应用、模型或下载用户研究材料。

- [时代科技与研究状态表](https://github.com/Siewart/sage/blob/d5e17c2aa02664cfbe3cee6974c99768daae2a3f/packages/sage-core/src/aoe2/ids.ts#L472-L514) 给出封建、城堡、帝王科技 101、102、103。研究状态依次为 −1 不可研究、0 后续可研、1 可研、2 正在研究、3 已研、4 排队。[时代提取](https://github.com/Siewart/sage/blob/d5e17c2aa02664cfbe3cee6974c99768daae2a3f/packages/sage-core/src/gamestate-extractor.ts#L426-L465) 使用科技状态，并用半级值表示升级中。这是作者下游编码，十局 players.currentAge 实测只有整数。需再以同局反馈绑定完成刻。
- [DuckDB 注册视图](https://github.com/Siewart/sage/blob/d5e17c2aa02664cfbe3cee6974c99768daae2a3f/packages/sage-data/src/duckdb/register.ts#L21-L63) 对齐 binId 和 windowId 的命名。[查询实现](https://github.com/Siewart/sage/blob/d5e17c2aa02664cfbe3cee6974c99768daae2a3f/packages/sage-data/src/duckdb/sql.ts#L151-L216) 可按科技状态、席位、事件类型、标签、时刻取数。时间条件使用包含两端的 BETWEEN，照搬到半开窗会重复边界。
- [顺序聚类实现](https://github.com/Siewart/sage/blob/d5e17c2aa02664cfbe3cee6974c99768daae2a3f/packages/sage-core/src/events/instant-parser.ts#L1-L33) 显式接收邻近、最少点数和关闭条件。适合研究分段稳定性，不能将其簇直接当作战术标注。抽查的作者下游代码没有给出 maxPop、四资源累计项、researchDone 和排队字段的原生生成公式。

## 授权差异

- [数据卡第 128–144 行](https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/README.md#L128) 将非字符串的 Arrow、Parquet 和 CaptureAge 录像列入 CC0，游戏字符串及原生录像另列条款。作者自述取得处理许可，未见其具体许可文本。
- [论文第 6 页](https://aclanthology.org/2026.inlg-short.7.pdf#page=6) 的例外更宽，列及源于游戏的统计、字符串与两类录像。两处对 CaptureAge 录像及部分统计口径有分歧。不能从主页许可标签推断完整包可公开分发。
- 核对 [CC0 说明](https://creativecommons.org/publicdomain/zero/1.0/)、[Xbox 游戏内容使用规则](https://www.xbox.com/en-us/developers/rules) 及 [Microsoft 开发者协议](https://learn.microsoft.com/en-us/legal/mdsa)。[作者代码仓库](https://github.com/Siewart/sage) 标注 MIT，第三方文件另看文件头。代码许可、数据集声明、游戏资产条款各有范围。此处只登记资料差异，不作分发授权判断。

## 独审汇总工具

在仓库根运行 `python3 -B research/sage-audit/sources/summarize.py`，默认读取 economy/p02.tsv 和 spatial/p03.tsv，写入 research/sage-audit/review 下的 summary.md、all.tsv、counts.tsv。每表须为制表符分隔的 id、status、reason、evidence、next 五列。按原树顺序输出，并核旧验收 141 与 113 项，原实证分别为 54 和 34。工具只检查结构、集合与统计，不能代替证据裁决。可通过 --p02、--p03、--out 指定临时输入与输出。
