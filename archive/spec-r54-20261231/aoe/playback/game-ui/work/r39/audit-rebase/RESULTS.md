# R39 逻辑一致性验收 · 台账重定位结果

- 被测默认：`public/app.js` sha256 `b666a33df8fd5a9f…`（4623 行），R38-MERGE。
- 351 条规则保留；`check_ledger.py` 退出码 0，问题 0，仅 2 条既有 warning。
- 计数：ALIGNED 75 / PARTIAL 128 / ABSENT 86 / CONFLICT 13 / UNPROVEN 40 / OPTIN 9。
- 相对 R38 基线（72/121/89/17/40/12）：一致 +3，部分 +7，未实现 −3，冲突 −4，仅开关 −3；另有证据/状态改判见 `LOGIC-ACCEPTANCE-R39.md` §三。
- 主报告 `LOGIC-ACCEPTANCE-R39.md`；清单 `FINDINGS.md`；逐条 `tracks/*.tsv`；全局统计 `results/ledger-summary.md`。
