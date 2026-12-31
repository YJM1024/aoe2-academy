# 第十九阶段 · 仓库归档说明

[设计总览](README.md) · [开发接手](handoff.md) · [运行与验收](tests.md) · [全局复审](reviews/global.md) · [原交付凭据](reviews/delivery.md)

下载完整的 `specs/016-analysis-evolution` 目录，在浏览器中打开 [prototype/index.html](prototype/index.html)。四个网页文件需保留原有相对位置。工作台离线运行，刷新后重置。网页展示模拟操作，不接触实际模型、账单或发布系统。

## 归档版本

本包基于主分支 `4c17b22`。016 r1 的签收顺序为任务清单送审、框架独审通过、本地交付、负责人授权入库。清单中的待审标记和原交付凭据中的未提交描述均保留对应时点。原工单含会话标识，留在本地。仓库新增本页和[固定产物清单](reviews/outputs.txt)，保留全部 43 项签收产物原文。

在本目录运行下列命令可重算[第六批](reviews/b6-r2.md)的产物摘要。工作区和检出工具应保留文件原始字节及 LF 换行。

```sh
python3 - <<'PY'
import hashlib, pathlib
manifest = pathlib.Path('reviews/outputs.txt').read_bytes()
digest = lambda data: hashlib.sha256(data).hexdigest()
assert digest(manifest) == '2117b702c343eae35b80ee4b3f508f8db44aef13147916b00857f1a919acff47'
rows = manifest.decode().splitlines()
assert len(rows) == 43
for row in rows:
    name, expected = row.rsplit(' ', 1)
    assert digest(pathlib.Path(name).read_bytes()) == expected, name
print('43 files verified')
PY
```

归档前在独立副本复跑 H01～H09，九题通过。离线 Chrome 在 1440 × 900、390 × 844 两个视口均走完 8 个视图、106 次操作，未改写[原验证记录](proof/results.json)。

## 外部资料的使用范围

主分支基线缺少本包引用的 24 个外部目标，保留签收时的来源路径。以下资料不参与本包九题复算或离线网页运行。跨阶段联调时应从对应责任方取得有效版本。

| 资料 | 核对时机与本包入口 |
|---|---|
| 战术专项元模型、L0～L1 及游戏事实专项 | 接入领域事实和证据前确认身份、时窗和版本。参见[旧实体去向](mapping.md)和[演练案例](examples/cases.md) |
| 第十四阶段工作台的领域、质量、分析和发布细则 | 开始接入真实工作台前确认操作权限与审批。参见[操作契约](contracts/README.md) |
| 跨局与知识试点、知识领域模型 | 接入正式适配前核准样本独立性与知识生产边界。参见[演化](evolution.md)及[评测与发布](release.md) |
| 项目宪法和本地设计协作说明 | 回查过程时使用。阶段检查见[开工审查](G2.md)及[需求追溯](trace.md) |

真实模型效果、生产部署、权限与容量验证、三塔正式适配仍属后续工作。
