# 009 r1 · 公开归档与复核

[设计总览](README.md) · [公开复核记录](reviews/public-check.md) · [下载 ZIP](delivery/package.zip) · [浏览完整副本](snapshot/) · [交付清单](snapshot/specs/009-history-design-review/proof/all.json) · [逐件差异](reviews/public-diff.json)

## 从空目录复算

在空目录解压 ZIP。使用仓库检出时，进入 `specs/009-history-design-review/snapshot`。两种方式的根目录结构相同，使用 Python 3.12 标准库运行以下命令。

```sh
cd specs/009-history-design-review
python3 -IBS proof/pack.py all 1fda7971897e37ac6b5a9047a108b538722f6333f292052e4a8db83a1f27db24
python3 -IBS delivery/replay.py
python3 -IBS delivery/replay.py --full
```

第一条 Python 命令核对 1,000 件交接文件。第二条核五段输入、两条业务链和离线实录。第三条再按[回归目录](snapshot/specs/009-history-design-review/delivery/regression.json)运行 107 项演算。要体验页面可直接打开[单文件原型](snapshot/specs/009-history-design-review/13-product/index.html)。浏览器录制工具与本地工单核验程序不属于开发运行依赖。归档根的 `proof/verify.py` 供追溯原工作区的签收方式，公开复核使用上面的三条命令。

## 版本和范围

| 对象 | SHA-256 |
|---|---|
| [原签收清单](reviews/original/all.json)中的内容摘要 | `bf2f374027a41a067890b6080a6b9883caae493842c75ee721ed203472810467` |
| 原始 ZIP，仅本地保留 | `79811f1b934707415997d4ee26940286dfa0a22280bfad666f51493e2ca22289` |
| 公开版清单中的内容摘要 | `1fda7971897e37ac6b5a9047a108b538722f6333f292052e4a8db83a1f27db24` |
| 公开版 ZIP | `51c9df52c5a6f2cfe845ba5e8f16f7b2882fc2f8c549068d8612c294ece209f8` |

以远端 `39e52013f1f39b625d66b01a05d97f4baea382e3` 为归档基线。开发包中有六份历史依据与该基线同路径的文件不同。包括两份概述和四份旧试点文档。全部历史件按原相对路径置于 `snapshot/`，不覆盖当前仓库的设计。该目录的 `outputs/` 仅含签收清单要求的历史依赖。不要在仓库根目录覆盖解压。

- 公开清单与原清单的 1,000 个路径相同，882 件逐字节相同。95 件旧试点材料以稳定匿名编号替换会话标识，个别绝对路径改为相对路径。另有一份失败记录去除临时目录前缀。其余 22 件仅随之更新摘要，包括文件清单、子阶段汇总、校验代码中的固定摘要及说明中的引用。未调整判断逻辑、案例输入或验收阈值。
- ZIP 和公开目录另含总清单与七份辅助材料，共 1,008 件。新增的七份只用于查阅管理和历史背景。003 的规格、任务取 T082 已锁定副本。历史材料内仍有指向完整原工作区的背景引用，不用于运行这 107 项。
- 外层保留规格、计划、任务、自查、各阶段裁决、贯通原答及[资源核算](delivery/usage.md)。评审材料按原判定时点保留标识和数字，参与者会话编号匿名化，公开路径重新定位。仅留本地的历史附件标为“本地存档”。个人资源明细、原生会话数据库、失败版本的重复压缩包和本机运行状态未公开。
- [框架回执摘要](reviews/framework.md)和[原签收记录](reviews/global.md)对应脱敏前的原件。公开归档单独复核。原型在离线环境验证，生产服务和真实设备的限制见[验收指南](delivery/README.md)。
