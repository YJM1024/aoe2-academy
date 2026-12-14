# DE 普通录像指令适配器

`recording.Parse(io.Reader) (Report, error)` 接收单份未套 ZIP 的 .aoe2record。实现仅使用 Go 标准库。输入上限 64 MiB，压缩头区上限 16 MiB，解压后头部上限 32 MiB，动作包最多 200,000 条。超限或已知结构损坏时返回错误和空报告。输入整体有界读入，头部只提取必要前缀并检查 DEFLATE 流是否完整结束。

## 格式依据

参考 [aoc-mgz 的固定版本](https://github.com/happyleavesaoc/aoc-mgz/tree/2592a1b0c548ef94abb9ce91be61ed093e5b8994) 识别字段，独立编写 Go 解析逻辑。没有引入其运行时代码。

- [头与版本](https://github.com/happyleavesaoc/aoc-mgz/blob/2592a1b0c548ef94abb9ce91be61ed093e5b8994/mgz/fast/header.py) 提供原始 DEFLATE、版本编码、构建号、DLC 列表、地图编号及人数的布局。
- [流操作](https://github.com/happyleavesaoc/aoc-mgz/blob/2592a1b0c548ef94abb9ce91be61ed093e5b8994/mgz/fast/__init__.py) 和 [日志前导](https://github.com/happyleavesaoc/aoc-mgz/blob/2592a1b0c548ef94abb9ce91be61ed093e5b8994/mgz/body/__init__.py) 用于核对操作边界、同步增量、扩展校验块及倒序终局块。
- [动作编号](https://github.com/happyleavesaoc/aoc-mgz/blob/2592a1b0c548ef94abb9ce91be61ed093e5b8994/mgz/fast/enums.py) 和 [动作布局](https://github.com/happyleavesaoc/aoc-mgz/blob/2592a1b0c548ef94abb9ce91be61ed093e5b8994/mgz/fast/actions.py) 用于识别 14 类常见指令。实测三份样本中，移动和一般命令的固定载荷分别为 18、20、20 字节，排队分别为 12、12、16 字节。对象列表长度另计。上游称为 sequence 的包尾值在这三局逐包等于累积毫秒，本实现将相等作为支持条件，不能外推到其他格式。

## 能力与限制

- 只接受通过头部结构校验的 VER 9.4、定点存档版本、日志版本 5 和单章前导。仅下表三组构建号与原始存档编码开启指令解析。其他通过上述头部校验的组合只给头部及缺口，调用方应先查 capabilities。头部只读取部分设置，不解析选手身份。
- timeline 按文件顺序保存动作。同刻用 offset 排序，结合 source_sha256 和 length 回查原件。slot 仅为指令槽位，position 为命令所带坐标，类型 ID 需使用匹配版本的字典。无法推出执行、完工、移动轨迹、连续状态、视野或选手认知。适配器不重演比赛。
- 已知长度但未识别的动作保留 code、时间与字节范围，标记 unknown。遇无法确定长度的操作时停止并登记余下区段。聊天与镜头只检查包边界，不输出内容。clock_ms 只到已解析前缀，只有 postgame_clock_verified 为真才通过终局时钟核对。缺少终局时显式报告。时钟不符、包截断、长度矛盾、解压异常均拒绝。
- 时间核对来自原件内部多个字段。开发集每种布局各一份，另有 107882 和 158041 各一份独立回归。79888 尚无第二份同构建样本。没有独立重演或选手视角对照。

## 复现

从 [公开样本目录](https://github.com/happyleavesaoc/aoc-mgz/tree/2592a1b0c548ef94abb9ce91be61ed093e5b8994/tests/recs) 取得下表三个文件，保存在仓库外同一目录。测试内固定 SHA-256、首条建造指令的位置和时刻。原件不随本包分发。

| 文件 | 构建 | 终局毫秒 | 扩展同步校验 | 动作包 | 其中未知 |
|---|---:|---:|---:|---:|---:|
| de-50.2.aoe2record | 79888 | 2870715 | 434 | 5904 | 344 |
| de-61.5.aoe2record | 107882 | 1674855 | 257 | 6508 | 309 |
| de-66.6.aoe2record | 158041 | 2220129 | 324 | 3333 | 297 |

```sh
go test ./internal/recording
AOE2_RECORDINGS=/path/to/recs go test -count=1 -v ./internal/recording
```

## 独立回归记录

2026-12-14 另取 11 份未参与初次开发的普通录像。解包后的 SHA-256 均与上述三份不同，固定值见 [holdout_test.go](holdout_test.go)。样本来自解析项目和公开问题附件，不能代表天梯分布。发现的损坏问题已用于修正，此批今后作为回归集使用。

| 本地文件名，省略 .aoe2record | 构建 | Parse 输出 | 原件动作包 | 原件终局毫秒 |
|---|---:|---|---:|---:|
| test_recording | 107882 | 指令，136 包未知 | 2,674 | 1,994,193 |
| 427086205 | 158041 | 指令，261 包未知 | 9,234 | 2,766,308 |
| de-50.3 | 81058 | 仅头部 | 2,286 | 1,236,105 |
| de-50.4 | 82587 | 仅头部 | 5,317 | 1,978,795 |
| de-62.0 | 118476 | 仅头部 | 1,616 | 1,087,917 |
| de-63.0 | 127161 | 仅头部 | 2,337 | 1,408,873 |
| de-64.3 | 141935 | 仅头部 | 3,051 | 2,662,452 |
| de-66.3 | 153015 | 仅头部 | 9,695 | 2,875,892 |
| beargwyn_vs_kamlesh | 145651 | 仅头部 | 4,225 | 2,300,282 |
| MP11 | 160062 | 仅头部 | 5,454 | 2,949,953 |
| Fallingstar_vs_Eden_multichapter | 170934 | 多章节，拒绝 | 未查 | 未查 |

**核对方法。** 测试独立从动作内层 16 位长度推进，按日志声明的每 500 次同步定位检查块，正向读取终局世界时间。生产解析器使用外层 32 位长度、同步块标记及反向终局解码。同步间隔的交叉参考见 [LibreMatch Genie 的录像集检查](https://github.com/librematch/genie/blob/6eb7357074e9ada2f087e479fa108590f5625299/crates/formats/genie-rec/tests/de_corpus.rs)。测试读取十份单章原件的 45,889 个动作包和 2,418 个检查块。八份仅头部样本的包数和时钟只来自测试，对外无指令或时钟能力。MP11 与 158041 的存档编码相同，构建不同，仍需降级。

**支持范围。** 两局合计 208,135 次同步、415 个检查块、11,908 个动作包。逐包比较原件偏移、长度、顺序、编号与毫秒值。11,511 包另核对槽位、类别和适用的坐标或类型 ID。397 包保留未知和精确字节范围。可人工核对两条 52 字节的建造命令，偏移从文件起点按零计。

| 样本 | 偏移 | 毫秒 | 槽位 | 建筑类型 | 请求坐标 |
|---|---:|---:|---:|---:|---|
| test_recording | 288455 | 2938 | 2 | 70 | (98, 39) |
| 427086205 | 1136445 | 2968 | 5 | 70 | (99, 169) |

这只验证原件内部一致性及字段投影。六人局能读取动作包不代表已验证团战归因。没有外部真值来证明命令实际执行、所有数值未被修改或战术召回率。

**损坏与降级。** 两份支持样本各做十种内存变体。修改内外长度、包尾时间、检查块时间、终局时间、终局标记，截断动作包或删除整个检查块，均拒绝。未知操作截断可用前缀，整段终局缺失时保留已读动作并明确缺口。修正前按偏移 299615 和 1151629 分别删除首个 360 字节检查块，时钟仍匹配，解析器漏报缺失。现按日志前导指定的间隔核验应到检查块。无外部样本时也有合成回归。

### 取得独立样本

将下列文件放在仓库外的同一目录。只解出指定录像，不执行附件内容。

- 六份 `de-*` 文件来自[固定版 aoc-mgz 测试目录](https://github.com/happyleavesaoc/aoc-mgz/tree/2592a1b0c548ef94abb9ce91be61ed093e5b8994/tests/recs)，保留文件名。
- `beargwyn_vs_kamlesh` 和 `Fallingstar_vs_Eden_multichapter` 来自[固定版 aoe2rec 样本目录](https://github.com/aoe2ct/aoe2rec/tree/13ef5af81aa239d459fad433b1dbf5c08050c22b/crates/aoe2rec)，保留文件名。
- [问题 103](https://github.com/happyleavesaoc/aoc-mgz/issues/103) 的 [test_recording.zip](https://github.com/happyleavesaoc/aoc-mgz/files/14627684/test_recording.zip) 和 [问题 134](https://github.com/happyleavesaoc/aoc-mgz/issues/134) 的 [MP11.zip](https://github.com/user-attachments/files/23609559/MP11.zip) 各取同名录像。
- [问题 132](https://github.com/happyleavesaoc/aoc-mgz/issues/132) 的 [录像附件](https://github.com/user-attachments/files/22992325/AgeIIDE_Replay_427086205.aoe2record.zip) 内取 `AgeIIDE_Replay_427086205.aoe2record`，本地命名为 `427086205.aoe2record`。

```sh
AOE2_HOLDOUT=/path/to/holdout go test -count=1 -run '^TestHoldout$' -v ./internal/recording
AOE2_RECORDINGS=/path/to/recs AOE2_HOLDOUT=/path/to/holdout go test -count=1 -cover ./internal/recording
```

两个环境变量分别控制两个外部样本集，均未设置时只跑合成测试。测试本身无需联网。
