# ARCHIVE-MANIFEST — spec-r54-20261231

归档根目录：`archive/spec-r54-20261231/`（本清单中的路径均相对于该目录）

生成时间：2026-12-31 01:38:43 +0800

## 总计

- 归档文件数（不含本清单、ARCHIVE-MANIFEST.md 与 README.md）：4924
- 归档总字节数：185284584（176.70 MB）
- 清单文件：`ARCHIVE-MANIFEST.jsonl`（每行 JSON：path、bytes、sha256、category）

## 按来源类别小计

| 类别 | 说明 | 文件数 | 字节数 | 大小 |
|---|---|---:|---:|---:|
| `work/r54-pyramid` | 第一档：总规范金字塔（r54-pyramid） | 71 | 1053251 | 1.00 MB |
| `work/r53-console` | 第一档：控制台规范（r53/console） | 20 | 1055275 | 1.01 MB |
| `work/r52` | 第一档+第二档：r52 各分册规范、报告、证据与数据表 | 563 | 36248769 | 34.57 MB |
| `project-docs` | 第一档：项目顶层文档、交接、法律与调研文档、工作区索引报告 | 127 | 2766010 | 2.64 MB |
| `work/reports` | 第一档：r30–r51 与 w1–w5 各轮报告与结论摘要（.md） | 449 | 3278140 | 3.13 MB |
| `work/scripts` | 第二档：各轮校验与评测脚本 | 1960 | 19372683 | 18.48 MB |
| `work/results` | 第二档：各轮结论性结果数据（小文件） | 1695 | 43467854 | 41.45 MB |
| `work/key-screenshots` | 第二档：报告引用的关键截图与对比图 | 39 | 78042602 | 74.43 MB |
| **合计** | | **4924** | **185284584** | **176.70 MB** |

## 校验方法

在本归档根目录（或解包后的 `archive/spec-r54-20261231/`）下执行：

```bash
# 逐文件校验 bytes 与 sha256
python3 - <<'EOF'
import json, hashlib, os
bad = 0; n = 0
for line in open("ARCHIVE-MANIFEST.jsonl", encoding="utf-8"):
    r = json.loads(line); n += 1
    p = r["path"]
    d = open(p, "rb").read()
    if len(d) != r["bytes"] or hashlib.sha256(d).hexdigest() != r["sha256"]:
        bad += 1; print("MISMATCH", p)
print("files:", n, "mismatches:", bad)
EOF
```

说明：清单本身（`ARCHIVE-MANIFEST.jsonl`、`ARCHIVE-MANIFEST.md`、`README.md`）不列入自身清单，属正常约定。

