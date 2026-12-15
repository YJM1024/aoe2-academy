# 帝国学院 · Go 离线分析器

[探测输入并导出观测包](V2.md) · [批量导入、取消与恢复](architecture/batch.md) · [按编号核查战术线索](architecture/review-queue.md)

当前实现覆盖第一期的首批交付。程序在本机读取文件，写入 SQLite 和私有样本目录。模型调用由固定规则模拟，无需 API 密钥。本机浏览器通过 [React 与 TypeScript 工作台](V2.md) 读取复盘结果。

## 从一场比赛开始

需要 Go 1.26 或更新版本。首次下载模块后，运行与分析均可离线完成。以下命令在仓库根目录运行。

```sh
go mod download
go build -o outputs/bin/academy ./cmd/academy
outputs/bin/academy import -source /path/to/match.zip
outputs/bin/academy list
```

输入可为单局 SAGE 平铺 ZIP、包含同名 Parquet 表的目录，或单个未再压缩的 DE `.aoe2record`。不提供比赛文件时也能运行 `go test ./...`，其中包含合成的 Parquet 导入与命令行工作流。

复制导入结果的 `ID`，用 `points` 返回的候选 `ID` 查看一个具体判断。`-side` 和 `-kind` 可省略，默认按游戏时间列出所有候选。

```sh
MATCH='替换为比赛 ID'
outputs/bin/academy profile -match "$MATCH"
outputs/bin/academy audit -match "$MATCH"
outputs/bin/academy plan -match "$MATCH" -min 55 -budget 4096
outputs/bin/academy report -match "$MATCH"
outputs/bin/academy points -match "$MATCH" -kind dual_range -side 2
POINT='替换为候选 ID'
outputs/bin/academy clip -match "$MATCH" -point "$POINT" -pad 5000
outputs/bin/academy explain -match "$MATCH" -mode point -point "$POINT"
outputs/bin/academy explain -match "$MATCH" -mode overview
outputs/bin/academy explain -match "$MATCH" -mode preview
```

| 命令或字段 | 解读 |
|---|---|
| `report` | 双方独立的时代片段，阶段末的资源与人口读数、命令数量、完工与科技事件计数、能力缺口、采样审计。时代保留数据源编号。计数为零时也要检查轨道覆盖。 |
| `Coverage` | `observed` 为记录命中，`no_hit` 仅表示在可用记录中没有匹配，`unknown` 为证据不足，`not_implemented` 表示规则尚未实现。未穷举所有可能的战术。 |
| `points` | `dual_range`、`cancel_build`、`garrison`、`tower_observed`、`military_drop`、`wood_low`、`maxpop_zero`、`unclassified` 等。优先级是规则分值，用于筛选，不代表成功概率。剩余指令按参与方和 30 秒段归档。 |
| `clip` | `Frames` 和 `Events` 是指定时间附近的全图上下文。`Evidence` 单独带回直接引用，包括更早的施工事件。原表行号从 1 起，帧用参与方和从 0 起的窗口号定位。普通录像保留时间线序号和字节偏移。 |
| `samples` | 玩家粒度的保留时刻、目标间隔与触发原因。`site -match "$MATCH" -side 2 -entity 2737` 独立导出指定建筑的任务变化及坐标。录制间隔是观测精度的上限，目标 100 ms 不代表补出了新帧。 |
| `facts` | 当前标准化投影，可能较大。`recording` 单独查看普通录像头、动作包和未识别的字节区间。 |
| `profile` | 玩家观测区间、各时代人口与生产任务、资源首末值和极值、样本均值及按时间加权的均值。按相邻有效观测的左端值加权，不跨缺口。单位分类计数表示实体行数。仅有指令时无状态画像。 |
| `audit` | 校验报告身份、数量、时间、证据来源和指令归档。每条已投影指令必须恰好归入一个命名或待分类候选。事件本身不要求逐条给出战术解释。 |
| `plan` | 按优先级降序预估单点补析，在相同分数内按时间排序。每个候选保留一条记录，区分已缓存、低于阈值、超出预算和选中。放不下的大卡可让后续小卡使用余额。只做计划，不会调用模型。 |
| `rebuild` | 读取现存事实，按依赖摘要复用事件与玩家分析，重新汇总。不会触发模型。 |
| `revise` | 对独立文件执行相同分析并列出各片段的版本、摘要和复用结果。独立评估不会覆盖正式报告。 |

### 导出和复算

```sh
outputs/bin/academy export -match "$MATCH" -gzip > outputs/match.ndjson.gz
outputs/bin/academy analyze -source outputs/match.ndjson.gz -point "$POINT"
outputs/bin/academy revise -source outputs/match.ndjson.gz
```

去掉 `-gzip` 可导出文本。`analyze` 不打开数据库，省略 `-point` 可返回整份报告。没有自己的录像时可直接运行 [合成样本与交换格式说明](FACTS-V1.md)中的命令。其余操作可通过 `-store` 选择本机目录。默认 `outputs/phase1`，其中 `sources/<ID>/` 保存原件或识别的原始表与描述文件。SQLite 按输入内容摘要、解析版本、规则版本分隔事实与报告。压缩包和目录内的同名内容共享标识。更改解析版本需要重导入。不要把本机数据、语音、选手资料或原件提交到仓库。当前入口供可信本地材料使用，未作为对外上传服务加固。

### 事实与模型的分工

1. SAGE 导入器按顺序校验时钟，按窗口关联玩家和实体。事件与指令保持源时间和行号。保留原始表，另存分析投影。缺少整张可选表时标注缺口，缺核心字段或时钟紊乱时拒绝导入。
2. 检测器扫描完整投影。相邻玩家观测断档或未知值会切断相应区间。双靶场要求两座不同的已完工建筑、对应单位任务与有效进度。施工取消要求同时具备瞬态生命周期、开工事件和同归属取消指令。驻扎配对排除同刻歧义。建筑 79 仅标记首次观察，无法直接命名为塔攻。
3. 稀疏展示独立运行。逐玩家或逐建筑观察变化，保护变化两侧和首尾，在前因、后效附近加密，稳定后逐级放宽到 10 秒。事件单独完整保留。没有状态的输入不能获得经济、位置或生产曲线。
4. `preview` 只发候选索引和首条引用，`overview` 按玩家与观测阶段选代表点，`point` 读取指定候选的完整判断与引用。模拟器复述已验证的规则结果，不回答任意自然语言问题。`-question` 是问题标签，参与缓存区分。`-budget` 限制新任务的输入 JSON 字节数，默认 2 MiB。字节数不等于 token。缓存命中无需新预算。模型标识、视角、截止时间、内容和引用不符时拒绝结果。同一服务实例合并并发的相同请求。模拟临时故障最多重试一次，重试同样占用字节预算。输出中的 `InputBytes` 表示单张卡体积，`SubmittedBytes` 表示这次实际送入模拟器的字节数，`Attempts` 为模拟执行次数。错误引用不得重试或写入缓存。

## 本机验证记录

2026-12-14，Go 1.27.4，darwin/arm64。以下为样本回归结果，尚无独立盲标的全战术召回率。

| 输入 | 玩家观测 | 动态保留 | 事件与指令 | 候选记录 |
|---|---:|---:|---:|---:|
| KotD4 | 3,786 | 1,249 | 17,027 | 205 |
| 00049 | 3,576 | 975 | 11,872 | 282 |
| 00123 | 3,602 | 1,091 | 15,423 | 343 |
| 01846 | 7,154 | 1,998 | 66,921 | 535 |
| 01927 | 7,154 | 2,325 | 77,477 | 835 |
| 02368 | 7,190 | 1,459 | 68,483 | 583 |
| 03048 | 3,606 | 1,144 | 13,412 | 373 |
| **合计** | **36,068** | **10,241** | **270,615** | **3,156** |

本次读完整导出，不截取前 30 或 60 分钟。六局天梯中的 136 段双靶场、177 段低木材观测均保留两端。固定每 10 秒只取桶末观测时，这两类分别完整漏掉 7、91 段。动态保留行数减少约 71.6%，原始细事实仍在。实际磁盘与模型开销需另计。1,477 对驻扎出入事件中，89 对完全位于相邻观测之间，事件通道全部保留。

- KotD4 的 2737 号建筑在 920995 ms 完工。929995 ms 首次同时采到两座靶场有对应任务，930997 ms 两处进度读数上升。相隔 9 秒不能证明连续空转。6,240 条指令的 issuer 为 0，不归到任一玩家。
- 00123 的 5386 号对象在 1008202 ms 开工，1009008 ms 收到取消指令，1009021 ms 移除。三条证据全部出现在同一个候选中。
- [普通录像适配器](../internal/recording/SOURCES.md)的三个构建各测一局。15,745 个动作包里识别 14,795 个，另有 950 个保留为未知。建造指令分别为 320、136、135 条。测试仅覆盖指令与时钟，没有运行游戏重演。
- 一次双靶场预读索引 31,228 字节，指定该点的完整判断卡 1,054 字节。相同问题再次调用命中缓存。生产规则保留 `maxPop` 原值，缺少可靠口径时不输出卡人口、失误或选手主观判断。

### 扩展验收

- 上表七局加首批三份普通录像共十局。旧库事实导出后独立重算，十份完整报告的 JSON 逐字节相同。审计 4,548 个候选和 72,348 处引用。67,651 条指令中，746 条进入命名指令规则，66,905 条保留在待分类池。双靶场等状态型规则另计。指令已归档的比例不能衡量战术召回率。
- 十局分析投影合计 357,277,290 字节，gzip 后 35,639,727 字节。用独立读取脚本核对文件摘要、事件和观测数量。这个尺寸只描述上述字段，不能外推完整播放文件。
- KotD4 用问题标签 `demo`、最低优先级 55 和 4,096 字节预算，在无缓存时选出 4 个候选，预计 3,641 字节，另外 201 个仍可查询。该计划仅基于规则优先级，没有衡量跨局多样性或训练价值。
- 另取 [11 份独立普通录像](../internal/recording/SOURCES.md)。2 份支持指令流，共 11,908 包。8 份只返回头信息，1 份多章节输入明确拒绝。损坏测试还发现整块删除检查数据后时钟仍可能一致，现已加固并加入合成回归。
- 完整样本回归语句覆盖率 88.3%。另运行 Go 静态检查、竞态检查、合成命令行工作流和包依赖检查。没有调用在线模型，未测试网页或设备。

### 复现

```sh
go vet ./...
go test -race ./...
AOE2_HOLDOUT=/path/to/holdout ACADEMY_BASELINE=/path/to/store \
  ACADEMY_CORPUS=/path/to/corpus.json AOE2_RECORDINGS=/path/to/records \
  go test -count=1 -coverpkg=./... -coverprofile=coverage.out ./...
go tool cover -func=coverage.out
```

`ACADEMY_CORPUS` 为本机 JSON 对象，键使用上表七个样本名，值为对应目录或 ZIP 的绝对路径。[样本说明](../research/CACHE-STUDY.md)和[首批回归数据](../PHASE-1.md)列出来源。`AOE2_RECORDINGS` 是包含三份普通录像的目录。`AOE2_HOLDOUT` 指向独立样本目录。`ACADEMY_BASELINE` 指向已有的本机报告库，默认验证当前解析器。对照上一轮历史库时增加 `ACADEMY_BASELINE_PARSER=sage-de-2`。未设置某组变量时，对应的外部样本测试会明确跳过。当前不提供在线 GPT、跨版本游戏重演、玩家视野复原或网页交互。
