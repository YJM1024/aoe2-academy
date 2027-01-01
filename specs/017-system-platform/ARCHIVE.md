# 第二十阶段 · 系统工程架构与公共能力归档

[设计总览](README.md) · [离线工程台](prototype/index.html) · [开发接手](handoff.md) · [验证方法](tests.md) · [全局复审](reviews/global.md) · [原交付凭据](reviews/delivery.md)

## 使用与复现

单独体验时请下载完整的 `prototype/` 目录，保留四个文件的相对位置，在桌面浏览器打开 `index.html`。场景使用合成数据，刷新后重置。GitHub 文件页只显示源码。

完整复算请检出本次提交所在的仓库版本，在仓库根目录执行 [tests.md](tests.md) 的四条命令。跨系统用例读取第 14 阶段的[工作台命令契约](../007-professional-workbench/contracts/api.json)、第 16 阶段的[训练契约](../012-ar-decision-review/contracts/training.json)和第 19 阶段的[执行](../016-analysis-evolution/contracts/executors.json)与[特征](../016-analysis-evolution/contracts/features.json)契约。基线 `e0de45c` 缺少第一份文件，本次随附该原件供 J2 核验，未改写工作台接口。

独立副本已通过空库 53 个拒绝用例、五档容量复算和 J1～J6。Chrome 离线重放与原记录一致，1440 × 900 和 390 × 844 各完成 8 个视图、67 次操作和 28 次导航。重放沿用已有记录，未重录预期。

模拟结果保留千万局处理超时及多用户写入过载两项限制。工程接入须用正式关系类型做双向查证，详见[全局复审的补验](reviews/global.md)。生产负载、真实费用、三塔适配和恢复能力仍按[交接要求](handoff.md)另验。

## 版本核对

017 r1 的顺序为任务清单送审、框架独立签收通过、本地交付、授权归档。任务清单和原交付凭据中的状态保留当时语义。含会话身份的工单只在本地保存。

[签收清单](reviews/original-outputs.txt)和[公开清单](reviews/outputs.txt)均记录 51 件。49 件字节相同。接手和全局复审两份记录中以岗位代替四个会话标识，另在清单外的交付凭据中以岗位代替签收人标识。设计、原型、验证脚本、计算结果和裁决不变。公开版可核对原清单摘要以及公开文件的实际内容。带标识的两个原件须在签收环境核验。

在 `specs/017-system-platform/` 下运行以下命令，保留 LF 换行。

```sh
python3 - <<'PY'
from pathlib import Path
from hashlib import sha256
def digest(p):
    return sha256(Path(p).read_bytes()).hexdigest()
def read(name, expected):
    assert digest(name) == expected
    rows = dict(line.rsplit(' ', 1) for line in Path(name).read_text().splitlines())
    assert len(rows) == 51
    return rows
original = read('reviews/original-outputs.txt', 'e277501f4eede78c804f369e0e74374144ee0d28e4f511245665cbe2d68cc1b0')
public = read('reviews/outputs.txt', '245b9b83574a7f83597ed5c6e616c8a252b930a47a9fca0a74e323f4f4dd20f2')
assert public.keys() == original.keys()
assert {p for p in public if public[p] != original[p]} == {'reviews/takeover.md', 'reviews/global.md'}
for p, expected in public.items():
    assert digest(p) == expected, p
assert digest('../007-professional-workbench/contracts/api.json') == '011b35bca578e9f4a3d71545ec8a17aca1d41c1de6d55a75ad38bcbd7a342fb9'
print('51 public outputs and workbench API verified')
PY
```

## 引用边界

保留原文中的 19 个外部引用目标，归档时主分支未收录这些资料。它们不参与本包离线网页和四条验证命令。做真实工程接入时，需向相应负责人确认有效版本。

| 资料 | 未随本次提交的路径 | 用途 |
|---|---|---|
| 工作台 | `specs/007-professional-workbench/` 下的 `contracts/schema.sql`、`domain.md`、`foundation.md`、`handoff.md`、`intake.md`、`jobs.md`、`operations.md`、`release.md`、`reliability.md`、`services.md`、`storage.md`、`visual.md` | 复核生产职责、工作台生命周期与操作语义 |
| 历史复审 | `specs/009-history-design-review/09-ai-review/09E.md` | 对照 AI 复盘执行和追问约束 |
| 历史工程 | `go.mod`、`cmd/academy/main.go`、`internal/store/` 下的 `access.go`、`schema.sql`、`store.go` | 评估既有技术资产及迁移边界 |
| 协作说明 | `docs/design-process/README.md` | 追溯设计流程 |
