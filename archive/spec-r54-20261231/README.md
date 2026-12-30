# 原版游戏逻辑规范归档（spec-r54-20261231）

## 用途

本归档保存《帝国时代 II：决定版》网页回放复刻项目的规范与分析结论，供后续查阅、核对与审计使用。
它只包含已经整理完成的规范正文、轮次报告、以及支撑这些结论的必要证据；不包含任何游戏原始素材与资源包。

## 档位范围

- **第一档（结论）**：总规范金字塔 `r54-pyramid`、控制台规范 `r53/console`、`r52` 各分册规范与报告、
  项目顶层文档（`AGENTS.md`、`MASTER-PLAN.md`、`PROJECT-STATUS.md`、法律与调研文档、`handoff/` 等）、
  以及 `r30`–`r51` 与 `w1`–`w5` 各轮的报告与结论摘要（`.md`）。
- **第二档（必要证据）**：报告明确引用的关键截图与对比图、校验脚本与结果数据、规则与数据表（json/tsv/csv 等小文件）、
  以及 `r52` 分册内的证据文本、日志与脚本。
- **第三档（明确不包含）**：游戏原始素材与资源包（`banks*`、`banks_xml`、素材 payload）、大型 `.pkl` 中间索引、
  反汇编全集、生成帧缓存、截图全集（`shots/` 整包）、中间候选副本（`cand*`、快照、备份）、工具链与环境目录
  （`tooling/`、`.venv`、`node_modules` 等）、`_incoming` 备份、巨型日志（如 149 MB pmset 日志）、以及本次清理的数据。

## 来源

源工作区：`/Users/yangjunmin/dsh-workspaces/aoe`（只读，未改动）。归档内路径保留来源相对路径：
`aoe/playback/game-ui/work/...`、`aoe/AGENTS.md` 等，便于逐文件追溯。

## 生成时间

2026-12-31 01:38:43 +0800（Asia/Shanghai）

## 规模

共 4924 个文件，185284584 字节（约 176.70 MB）。详见 `ARCHIVE-MANIFEST.md` 与 `ARCHIVE-MANIFEST.jsonl`。

## 如何校验

`ARCHIVE-MANIFEST.jsonl` 每行一个 JSON 对象：`path`（相对本归档根）、`bytes`、`sha256`、`category`。
在归档根目录下运行以下脚本即可逐文件核对大小与 SHA-256（预期输出 `mismatches: 0`）：

```bash
python3 - <<'EOF'
import json, hashlib
bad = 0; n = 0
for line in open("ARCHIVE-MANIFEST.jsonl", encoding="utf-8"):
    r = json.loads(line); n += 1
    d = open(r["path"], "rb").read()
    if len(d) != r["bytes"] or hashlib.sha256(d).hexdigest() != r["sha256"]:
        bad += 1; print("MISMATCH", r["path"])
print("files:", n, "mismatches:", bad)
EOF
```

## 敏感信息扫描

已对归档内全部 {total_files} 个文件做敏感模式扫描（私钥头、GitHub token、OpenAI 风格密钥、云 API key、
password/token 赋值、Bearer token 等）。结果：无真实密钥、口令或令牌。

- `aoe/playback/game-ui/work/r52/winrt/evidence/baseline.txt` 第 131 行匹配到 `sk-` 模式，属误报：
  该行是 Windows 计划任务清单 `OneDrive ... Task-S-1-5-21-...` 的名称，不是密钥。
- 另有三个 r52 字符串表文件（`r52/spec-inventory/data/` 下的 `fn_strings.tsv`、`rodata_refs.tsv`、`cstrings_refs.tsv`）
  因含游戏二进制字符串的字面量（其中包含 `-----BEGIN OPENSSH PRIVATE KEY-----` 与 Google OAuth 客户端标识串），
  被 GitHub 推送保护判定为疑似凭据并拒绝推送，故未纳入本归档；它们可在源工作区只读查阅。
