# 本地比赛检索、系列赛与同水平参考

覆盖 [F04、F05、F17](assignments.csv) 的离线入口。先按[运行手册](../ANALYZER.md)导入比赛。以下命令使用默认库 `outputs/phase1`，其他库在每条命令后加 `-store 目录`。仅供可信本机赛后观战，数据不会上传。

## 查询已导入的比赛

```sh
./academy catalog -h
./academy catalog
./academy catalog -build 188329 -map rms-9
```

`Count` 与 `Matches` 中的比赛数一致。每场列出导入 ID、来源类型、解析器、时钟范围及有观测或归属指令的席位。时间单位为游戏毫秒，末端可能仅为已读取的前缀。普通录像提供构建号和可用的 RMS 地图编号，分别标为 `HeaderBuild`、`HeaderMap`。原始地图编号 0 和 4294967295 按未知处理。SAGE 事实投影没有这两项可靠标识。空字段表示未知，不会命中具体条件。

选手、分段、文明和赛事归属需另附有来源的本地清单。使用 `-metadata` 时，只读取清单中列出的比赛，查询结果和统计只含列出的席位。省略清单时可查整个本机库。清单仅限定本次分析范围，不能用于在线访问控制或向不受信任的调用者授权。

## 准备比赛清单

使用 UTF-8 CSV，最多 4 MiB，首行和字段顺序如下。示例为合成数据，`MATCH_A` 等占位符应换为各自导入时返回的 64 位小写十六进制 ID。实际使用时核对自己的资料，未知字段留空。

```csv
match,ref,game,type,series,round,format,ruleset,map,build,side,player,band,civ
MATCH_A,r1,g1,tournament,cup-final,1,1v1,rm,rms-9,100,1,p1,b12,franks
MATCH_A,r1,g1,tournament,cup-final,1,1v1,rm,rms-9,100,2,p2,b12,celts
MATCH_B,r2,g2,tournament,cup-final,2,1v1,rm,arena,100,2,p1,b12,celts
MATCH_C,r3,g3,tournament,cup-other,1,1v1,rm,rms-9,100,1,p3,b12,franks
MATCH_D,r4,g4,ladder,,,1v1,rm,rms-9,100,1,p4,b12,celts
```

| 字段 | 填写及验证 |
|---|---|
| `match,ref,game` | 必填。按导入 ID 精确关联本库。`ref` 是本机核对资料的代号，`game` 是已核实的独立场次代号。一局的多个来源只选一份，重复使用场次会报错。 |
| `type,series,round` | 类型必填，限 `tournament` 或 `ladder`。仅赛事可填全局唯一的系列赛代号和局序，二者同时填或同时空。每个系列的正整数局序不可重复。 |
| `format,ruleset,map,build` | 赛制限 `1v1` 至 `4v4`。规则代号应区分模式和设置。地图用统一代号，已知 RMS 编号用 `rms-正整数`。构建号为正整数。能从录像头核实的构建、地图和人数不得冲突。 |
| `side,player,band,civ` | 每席位一行。`side` 必填，限 1–8 且有玩家帧或已归属指令。选手仅用 `p1` 至 `p999999` 的稳定本地代号。同局席位和非空选手代号均不可重复。分段代号需采用同一量表、时间口径与分箱，文明用统一代号。 |

同场各行的前十列必须一致。通用代号用 1–48 个小写英文字母、数字、连字符或下划线，首字符限字母或数字。`unknown`、`na`、`null` 禁用。整数不写前导零。不要放入真实姓名、账号、网址、文件路径或其他私密信息，代码无法核实代号背后的身份、比赛归属和分段。将资料原件与代号对照表分开保管。

程序逐局读取已存事实，选择当前或兼容的解析版本，校验命中局报告的身份、视角和证据。清单错误会整次拒绝，不输出部分结果。修正后重试即可。清单不写入事实、报告或持久索引，结果的 `MetadataSHA256` 标识本次清单原始字节。大库查询仍有逐场解压成本。

## 组合检索与逐场对照

```sh
./academy catalog -metadata matches.csv -type tournament -series cup-final -player p1 -band b12 -civ franks -map rms-9 -build 100
./academy catalog -metadata matches.csv -type ladder -band b12
./academy catalog -metadata matches.csv -mode series -series cup-final
```

筛选条件取交集，选手、分段、文明须由同一席位满足。首条命令只会命中示例 A。系列赛按指定代号和局序列出，示例 B 会关联到 A 的同一选手 p1，保留换位前的席位、文明及上一局地图，不会引入 C。缺少紧邻的上一局时标记 `no_previous_round`。构建、来源、解析版本、类型、赛制或规则缺失或不一致时，`Comparison` 给出原因，并停算战术变化。

`Signals` 逐类记录具名候选和行为模式的命中数、首次证据时间与 ID。`Changes` 记录相邻局同一选手的命中数或首次时刻变化。两局都命中才计算 `FirstShiftMS`，正值代表本局首次证据较晚。用对应场次的 `Match` 和 `FirstID` 复核。

```sh
# candidate/ 开头的种类
./academy clip -match "$ID" -point "$FIRST_ID"
# pattern/ 开头的种类，在 Patterns 中查 FirstID
./academy study -match "$ID" -section behaviors
```

同一证据可能支持多个候选或模式。命中变化受局长和观测缺口影响，不能推断主动调整、执行成效或胜因。

## 同水平参考

```sh
./academy catalog -metadata matches.csv -mode peers -match "$ID" -side 1 -metric command_rows
./academy metrics -match "$ID"
```

目标席位必须有选手、分段、地图、构建、赛制和规则。参考样本限其他比赛中不同于目标选手的已知选手，需要分段、构建、地图、比赛类型、赛制、规则、来源类型及解析版本全部相同。以示例 A 的席位 1 为目标时，只有 C 的席位 1 具备资格，仍需该席位有有效指标。B 地图不同，D 类型不同。

支持 `command_rows`、`build_orders`、`research_orders`、`command_xy`、`construction_starts`、`construction_completions`、`tech_completions`、`garrison_transitions`、`population_last`、`civilianPop_last`、`militaryPop_last`、`observed_ms`，以及 `food`、`wood`、`gold`、`stone` 分别加 `_sample_mean` 或 `_time_mean`。定义沿用[比赛指标](match.md)。每个有效席位等权，原始值和分母可按 `Samples` 的比赛 ID 和席位用 `metrics` 复算。

- `Matches` 仅列目标局。`Reference.N` 计有效参考席位，`Games` 计有值的局数，`Players` 计不同选手，`Missing` 计符合条件但无值的席位。无样本时范围和中位数为 `null`。缺目标读数时也不计算 `TargetMinusMedian`。
- `ExcludedGames` 按首个不满足条件的原因计局，排除目标局本身。即使一局有多个席位也只计一次。`Min` 与 `Max` 给出样本范围，`Median` 对偶数样本取中间两数的平均。
- 同局以及同一选手的多个观测可能相关。未控制文明、局长、覆盖率与对手。结果仅供描述样本，不能推算总体排名或胜率。

## 本地验证

```sh
go test -race -count=1 -v ./internal/academy ./cmd/academy -run '^(TestCatalog|TestPackageBoundaries)'
```

测试使用临时库。CLI 用合成 Parquet 数据导入再查询，覆盖清单隔离、同席位筛选、换位和断局、跨构建排除、缺测与零值、重复场次、文件错误脱敏及证据回查。没有在线权限验证、真人身份核验或真实分段分布评测。
