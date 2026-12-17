# SAGE 十局原表字段普查

> **十局研究**　仅适用于指定十局。逐局材料与原复算程序不随文档发布。 [查看说明](../../README.md)

**11 张表共 354,877,135 行，213 个顶层字段，另展开 61 个结构成员和数组元素路径。** 十局逐文件比对列名、顺序与 DuckDB 类型，未见局间结构差异。29 个顶层字段全空，其中命令 27 个、事件 1 个、玩家 1 个。不能从列存在推断十局都具备该观测。

作者依据为 [Siewart/sage 数据卡的 Arrow / Parquet Schema](https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/README.md#arrow--parquet-schema)，本次只读本地十局已经解包的 Parquet 与 descriptor。公开字典可说明设计意图。以下计数均来自本次数据，不能推至其他版本、地图或样本。未回放引擎、未做玩家身份联结。

- [中文字段字典](dictionary.csv) 的 table、field 对应 [全量逐列统计](profile.csv) 的复合键。author_line 指向上述公开 README 的行号。nullable 的问号表示作者该行没有独立声明。作者明确必填的路径在适用分母上均有值。字典编码读出为字符串，不能从 DuckDB 的 VARCHAR 反推物理字典编码。四个 orig 开头的升级前属性由作者合写，类型未细分。
- [描述文件清单](descriptor.csv) 记录十局一致的分组、逻辑类型、标称宽度及相对路径。[关系检查](checks.csv) 的每行给出该指标在十局中的最小、最大、合计及非零局数。时刻、偏移和极值只读范围，不叠加解释。
- profile.csv 的 rows 对顶层列取表行数，结构成员取父结构非空行数，数组元素取实际展开的元素数。measure 为 value 时给非空值极值，length 统计数组元素个数或文本字符数，present 表示结构只核存在性。自由文本、玩家名和账号仅统计长度。非空不排除 NaN。values_count 为不超过 32 个不同非空值的完整“值、频数”列表。空白表示高于阈值、全空或结构容器，可由 non_null 和 measure 区分。先用 64 位散列位图排除明显高基数列，剩余列精确分组，散列碰撞不会截掉低基数枚举。

## 表、粒度与可用连接

以下连接均须先限定同一局。W 指 sage:windowId，所有候选键仅对本次十局实测成立。局内物理行号按原文件从 1 起保留，过滤排序前赋号。

| 表 | 顶列 | 十局行数 | 粒度与实测连接 |
|---|---:|---:|---|
| settings | 3 | 10 | 每局一行，地图宽高按格计算 |
| map | 4 | 144,000 | 静态格 x、y 唯一。与 fow 同格比对时保留采样时刻 |
| strings | 2 | 2,294 | 局内 id 唯一。名称缺项保留原编号 |
| world | 5 | 18,257 | W 从 0 连续至末窗，time 等于本窗末 tick 的游戏毫秒 |
| players | 34 | 54,771 | W、id 唯一。0 为中立槽，1 和 2 为两席。文明和颜色偏移后均能回查 strings |
| entities | 39 | 53,201,275 | W、id 唯一。W、ownerId、masterId 与 masters 对应，无失配。跨窗仍需按生灭和换主核代次 |
| masters | 33 | 1,569,125 | W、playerId、id 唯一。按玩家和当窗取原型，不能只用全局单位号 |
| research-states | 9 | 36,633,607 | W、playerId、researchId 唯一。作者文件名写作 research，实物以 descriptor 的 researchStates 路径为准。作者只导出可进入研究状态的技术，缺行不可作零进度 |
| fow | 6 | 263,044,800 | time、x、y 唯一。每个观测时刻 14,400 格。独立按 time 取样 |
| commands | 62 | 49,048 | 轨加物理行定位。按 worldTime 去重会少 10,390 行。席位 issuer 只有 1、2 |
| events | 16 | 159,948 | 轨加物理行定位。按 worldTime 去重会少 59,679 行。object 与 subject 角色须结合事件种类解释 |

检查脚本在每局分组内用位集合计数验证窗口和空间复合键，先限定坐标域。map 和 strings 分别按坐标对与编号验证唯一性。world、players、entities、masters、research-states 共用同一窗号集合，不保证所有对象或科技在各窗出现。

## 描述文件与时间

[作者的 descriptor 说明](https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/README.md#descriptorjson)给出四组文件及时间轴。name 是材料基名，只核类型，不输出内容。dictionaries 指向 strings，records 指向 settings 和 map，series 指向 commands 和 events，windowed 指向余下六表。每项的 type 是逻辑类型，path 是相对文件名，windowed 另有 binWidth，实测均为 1,000 毫秒。metadata.civStringIdOffset 为 10,270，colorStringIdOffset 为 10,631，分别与玩家文明、颜色编号相加后查字符串。

metadata.binTimes[i] 是第 i 窗首、末两个已采集 tick 的时刻，单位为游戏毫秒。十局首 tick 均为 104，单局 710 至 2,650 窗。末减首的实测跨度为 13 至 1,012 毫秒，前窗末与后窗首相隔 13 至 104 毫秒。不能用窗号乘 1,000 代替真实边界。原始事件按 worldTime 定位，处于两边界之间的记录应保留原时刻和对齐规则，不默认移到前窗。同刻跨轨没有共同序号证据。

**fow 是按时间关联的例外。** 虽属 windowed，实物没有 W。每局时刻集合恰为首 tick 加上所有 world.time，合计 18,267 个时刻。直接用连续序号对齐会错位。作者说明 bit i 对应席位 i 的部分可见性，且仅做过视觉核查。十局掩码含高位，不能将掩码非零当作指定玩家可见，也不能从格可见推导全部对象可见。实体 lastSeen 固定三槽，原始玩家号从 0 计，DuckDB 数组下标须加 1。159,603,825 个元素中有 71,152,021 个空值，留作未知。

## 作者定义与实物边界

1. **人口。** [玩家字段](https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/README.md#L181)把 maxPop 标为人口上限。两席 36,514 个读数中 31,860 个小于 population，另有 40 个负读数分布于两局。该列不能直接作硬上限，亦未凭此确认余量公式。四种库存与带 Total 的累计字段分别保留，库存差不能直接解释为采集。
2. **研究。** [研究表](https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/README.md#L333)中 researchDone 的作者范围为 0 到 1，本批全为 0，timesResearched 同样全为 0。state 有 0 至 4 五种值。实体生产动作中有 13,821 条非空 researchProgress，最大约 189.845，不能直接当比例。原始计时、工作进度、速度和价格等没有独立单位依据时保留原值，不自行折秒、百分比或每百单位价格。
3. **动作与队列。** [动作结构](https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/README.md#L521)列出文字子型。实际 currentAction 的 sage:modelType 读成数字字符串 0、3、4、5、7、8、9，currentProductionQueueAction 为 1、2。不可按文档顺序猜映射。生产队列长度 0 至 4，队列元素可见 -1 标记。负实体编号与负原型编号确有出现，不可统一删除所有负编号。
4. **命令与事件。** 27 类指令中有 44 条 unknowncommand，保留原始命令号。595 个非空 waypoints 均为 3 元组，X、Y 有限，Z 全部非有限。profile 中该元素最大值显示 nan，有限值范围约 1.91667 至 118.5。事件观察到七类，没有观测到作者列举的贡品或胜利倒计时类。事件 tag 须与主类型组合，不能仅按标签计算研究次数。
5. **字符串。** 原型 129,283 行、研究 29,355,580 行无法按同局 stringId 命中 strings。即使只取正编号仍各有 10,256 行与 24,630,546 行失配。这里计重复出现的行数。左连接保留原号与缺名标志，避免内连接删掉轨迹。
6. **缺值。** profileId 全空。指令消息、改名文本等全空字段不能作为可用特征。结构为空、数组不存在、数组长度为 0、数组里有空元素，以及非有限数分开处理。

## 复算

从仓库根目录执行，使用本机已有 DuckDB 2.0.1 和私有原表。前两步只读本地数据。最后一步传入从[固定版本下载的公开 README](https://huggingface.co/datasets/Siewart/sage/raw/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/README.md)的本机路径。字典脚本先校验字节摘要，再展开合写字段和嵌套结构。若作者版本、样本范围、坐标域或编号边界变化，应先复查再扩展脚本。

公开 README 的 SHA-256 为 `02de2f253e50fd1c345d9b925cae264632d1d8f33b4954279041a36482bd4ecd`。统计输出只呈现十局汇总，未导出原始身份、私有局号、原始文本或单局行。
