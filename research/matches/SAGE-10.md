# 帝国学院 · 十局比赛样本索引

这十局来自 [SAGE 数据集](https://huggingface.co/datasets/Siewart/sage) 的 2026 年 5 月《帝国时代 II：决定版》1v1 随机地图天梯，游戏构建为 `175278`。共 5 小时 4 分 33 秒，其中 9 局阿拉伯、1 局 Land Madness。帝国学院用这组比赛试验比赛分析、战术发现和报告展示。

按五位编号查找同一局的三种文件。编号取自 SAGE 文件名前缀，双方按索引中的 `playerId` 排列，文件名里的先后顺序可能不同。时长按游戏时间显示为分和秒，舍去不足一秒的部分。

| 编号 | 地图 | 席位 1 | 席位 2 | 时长 | 获胜文明 | SAGE 文件页 |
| --- | --- | --- | --- | ---: | --- | --- |
| `00697` | 阿拉伯 | 朝鲜 | 日本 | 34:29 | **朝鲜** | [原生][n00697] · [CaptureAge][c00697] · [Parquet][p00697] |
| `00709` | 阿拉伯 | 印加 | 玛雅 | 25:20 | **玛雅** | [原生][n00709] · [CaptureAge][c00709] · [Parquet][p00709] |
| `00796` | Land Madness | 马普切 | 中国 | 26:56 | **中国** | [原生][n00796] · [CaptureAge][c00796] · [Parquet][p00796] |
| `00827` | 阿拉伯 | 葡萄牙 | 波希米亚 | 42:50 | **葡萄牙** | [原生][n00827] · [CaptureAge][c00827] · [Parquet][p00827] |
| `01116` | 阿拉伯 | 不列颠 | 鞑靼 | 23:29 | **鞑靼** | [原生][n01116] · [CaptureAge][c01116] · [Parquet][p01116] |
| `01120` | 阿拉伯 | 吴 | 意大利 | 11:49 | **意大利** | [原生][n01120] · [CaptureAge][c01120] · [Parquet][p01120] |
| `01121` | 阿拉伯 | 法兰克 | 凯尔特 | 44:12 | **凯尔特** | [原生][n01121] · [CaptureAge][c01121] · [Parquet][p01121] |
| `01391` | 阿拉伯 | 女真 | 瞿折罗 | 28:20 | **女真** | [原生][n01391] · [CaptureAge][c01391] · [Parquet][p01391] |
| `01395` | 阿拉伯 | 孟加拉 | 达罗毗荼 | 38:57 | **孟加拉** | [原生][n01395] · [CaptureAge][c01395] · [Parquet][p01395] |
| `02818` | 阿拉伯 | 匈奴 | 拜占庭 | 28:06 | **拜占庭** | [原生][n02818] · [CaptureAge][c02818] · [Parquet][p02818] |

## 如何选择文件

- **原生**（`.aoe2record`）供相应游戏版本重演，其他版本的兼容性需另行确认。
- **CaptureAge**（`.caderec`）供 CaptureAge 客户端查看。
- **Parquet** 是帝国学院本轮分析使用的 1 秒窗口导出包，含状态快照及单独计时的命令和事件。快照不能保证还原两次采样之间的全部变化。

先看最短的 **01120** 可以快速核对整局流程。**00796** 是唯一的非阿拉伯地图样本。**01121** 时长最长，适合检查跨阶段的时间线。

## 来源与范围

席位、文明、胜负和时长取自 [SAGE 当期索引](https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/index.json)。文件链接固定到[归档版本及字段说明](https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/README.md)。感谢 Siewart van Wingerden 等作者提供数据。文件使用条件见数据集原说明。

本页只列比赛信息与来源链接，不含录像、分析数据包或玩家身份推测。十局为试点样本，不能代表全部地图、分段或团队赛。

[n00697]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/aoe2rec/00697_Player2QoJUz_%28Japanese%29_2500_vs_Player41zMF1_%28Koreans%29_2500.aoe2record
[c00697]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/caderec/00697_Player2QoJUz_%28Japanese%29_2500_vs_Player41zMF1_%28Koreans%29_2500.caderec
[p00697]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/export/1000/00697_Player2QoJUz_%28Japanese%29_2500_vs_Player41zMF1_%28Koreans%29_2500/00697_Player2QoJUz_%28Japanese%29_2500_vs_Player41zMF1_%28Koreans%29_2500.parquet.zip
[n00709]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/aoe2rec/00709_Player0Q4eao_%28Mayans%29_2500_vs_Player2_%28Incas%29_2500.aoe2record
[c00709]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/caderec/00709_Player0Q4eao_%28Mayans%29_2500_vs_Player2_%28Incas%29_2500.caderec
[p00709]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/export/1000/00709_Player0Q4eao_%28Mayans%29_2500_vs_Player2_%28Incas%29_2500/00709_Player0Q4eao_%28Mayans%29_2500_vs_Player2_%28Incas%29_2500.parquet.zip
[n00796]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/aoe2rec/00796_Player0Q4eao_%28Chinese%29_2500_vs_Player2aGS5U_%28Mapuche%29_2500.aoe2record
[c00796]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/caderec/00796_Player0Q4eao_%28Chinese%29_2500_vs_Player2aGS5U_%28Mapuche%29_2500.caderec
[p00796]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/export/1000/00796_Player0Q4eao_%28Chinese%29_2500_vs_Player2aGS5U_%28Mapuche%29_2500/00796_Player0Q4eao_%28Chinese%29_2500_vs_Player2aGS5U_%28Mapuche%29_2500.parquet.zip
[n00827]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/aoe2rec/00827_Player4Zcl8H_%28Bohemians%29_2500_vs_Player41zMF1_%28Portuguese%29_2500.aoe2record
[c00827]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/caderec/00827_Player4Zcl8H_%28Bohemians%29_2500_vs_Player41zMF1_%28Portuguese%29_2500.caderec
[p00827]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/export/1000/00827_Player4Zcl8H_%28Bohemians%29_2500_vs_Player41zMF1_%28Portuguese%29_2500/00827_Player4Zcl8H_%28Bohemians%29_2500_vs_Player41zMF1_%28Portuguese%29_2500.parquet.zip
[n01116]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/aoe2rec/01116_Player2QoJUz_%28Tatars%29_2500_vs_Player41zMF1_%28Britons%29_2500.aoe2record
[c01116]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/caderec/01116_Player2QoJUz_%28Tatars%29_2500_vs_Player41zMF1_%28Britons%29_2500.caderec
[p01116]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/export/1000/01116_Player2QoJUz_%28Tatars%29_2500_vs_Player41zMF1_%28Britons%29_2500/01116_Player2QoJUz_%28Tatars%29_2500_vs_Player41zMF1_%28Britons%29_2500.parquet.zip
[n01120]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/aoe2rec/01120_Player1NnzEM_%28Italians%29_2500_vs_Player41zMF1_%28Wu%29_2500.aoe2record
[c01120]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/caderec/01120_Player1NnzEM_%28Italians%29_2500_vs_Player41zMF1_%28Wu%29_2500.caderec
[p01120]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/export/1000/01120_Player1NnzEM_%28Italians%29_2500_vs_Player41zMF1_%28Wu%29_2500/01120_Player1NnzEM_%28Italians%29_2500_vs_Player41zMF1_%28Wu%29_2500.parquet.zip
[n01121]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/aoe2rec/01121_Player0N95iR_%28Celts%29_2500_vs_Player41zMF1_%28Franks%29_2500.aoe2record
[c01121]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/caderec/01121_Player0N95iR_%28Celts%29_2500_vs_Player41zMF1_%28Franks%29_2500.caderec
[p01121]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/export/1000/01121_Player0N95iR_%28Celts%29_2500_vs_Player41zMF1_%28Franks%29_2500/01121_Player0N95iR_%28Celts%29_2500_vs_Player41zMF1_%28Franks%29_2500.parquet.zip
[n01391]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/aoe2rec/01391_Player0Q4eao_%28Jurchens%29_2500_vs_Player2_%28Gurjaras%29_1950.aoe2record
[c01391]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/caderec/01391_Player0Q4eao_%28Jurchens%29_2500_vs_Player2_%28Gurjaras%29_1950.caderec
[p01391]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/export/1000/01391_Player0Q4eao_%28Jurchens%29_2500_vs_Player2_%28Gurjaras%29_1950/01391_Player0Q4eao_%28Jurchens%29_2500_vs_Player2_%28Gurjaras%29_1950.parquet.zip
[n01395]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/aoe2rec/01395_Player0Q4eao_%28Bengalis%29_2500_vs_Player2_%28Dravidians%29_2050.aoe2record
[c01395]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/caderec/01395_Player0Q4eao_%28Bengalis%29_2500_vs_Player2_%28Dravidians%29_2050.caderec
[p01395]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/export/1000/01395_Player0Q4eao_%28Bengalis%29_2500_vs_Player2_%28Dravidians%29_2050/01395_Player0Q4eao_%28Bengalis%29_2500_vs_Player2_%28Dravidians%29_2050.parquet.zip
[n02818]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/aoe2rec/02818_Player0Q4eao_%28Byzantines%29_2500_vs_Player4PY3Q5_%28Huns%29_2400.aoe2record
[c02818]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/caderec/02818_Player0Q4eao_%28Byzantines%29_2500_vs_Player4PY3Q5_%28Huns%29_2400.caderec
[p02818]: https://huggingface.co/datasets/Siewart/sage/blob/4a5f43317d1afec1e49a0c6950cf10b09abc0f58/may2026/export/1000/02818_Player0Q4eao_%28Byzantines%29_2500_vs_Player4PY3Q5_%28Huns%29_2400/02818_Player0Q4eao_%28Byzantines%29_2500_vs_Player4PY3Q5_%28Huns%29_2400.parquet.zip
