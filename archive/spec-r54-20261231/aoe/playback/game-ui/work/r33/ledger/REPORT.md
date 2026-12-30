# 严格口径账本 v2.17 简报（r33-ledger）

结论：已按严格口径完成 v2.17 重计，当前默认是 R33 合并版（app.js 2a1092c75b10，338,149B）。严格加权证据指数 10.14/100（v2.16 为 2.50）。上升来自新默认上新增的实测证据（含两片按固定公式计入的失败部分分），不是完成度，也不代表保真门通过，不可签收。

依据：R34 复核（smoke 24 PASS/1 FAIL 测试竞态/1 N/A；rules 34 PASS/1 N/A；统一交互探针 107/107；ORDER 11/11；run29 48 PASS/13 FAIL 全是旧音乐 API 断言的测试产物；统计 5 页 SSIM 数值 0.9817–0.9837 但证据自称锚点资格未评 anchor.eligible=false，严格不计分；世界 18 帧 full 0.459–0.602，HUD 0.5303）；R34 性能六次：13.88 fps、rAF p50 66.7 ms、trueDraw 中位 63.95 ms，?colorlight=0 回退 60 fps / 7.06 ms；清单 159+3,280=3,439 条 exit 0。

判定：硬门 1 PASS（E6）/ 7 FAIL（A1、A6、D1、D4、D5、C1、C2）/ 14 NOT_RUN；叶 4 PASS（C3、D2、D3、E6）/ 8 FAIL / 21 NOT_RUN。可计分：C3 3.0、D2 1.0、D3 1.0、E6 0.5、D1 部分 1.37、C1 部分 3.27。A2 地形 UV 仍默认关 FAIL 0。

决定记录：① A3 虽数值 5/5 ≥0.98，但证据自称仅度量、锚点资格未评，按严格口径不计分（若评后可重评 PASS 9.0，指数 19.14，本轮不计）；② C2 因 smoke 记录 1 项测试竞态 FAIL、且缺静态/运行/晋升后门禁集，按字面 0 FAIL 门槛判 FAIL 0，不改判通过；③ D1 连续余量分与 C1 通过比例沿用历史固定公式；④ 旧默认读数只留 boundary 参考。

产出：engine-spec/metrics/replica-metrics-v2.17.json、apply_r33_overlay_v217.py、verify_v217.py、v217-consistency-audit.json（514/514 通过）、v217-verify-hashes.log；报告 engine-spec/【R33-LEDGER】-STRICT-RECOUNT-2026-12-27-v217.md。

开放项：性能优化线（colorlight 整屏链，需重做）；修复 smoke 竞态并重跑门禁；锚点资格评定；全量 9,487 帧遍历；音频实时/听感/全链对拍；真机 GPU 复跑与签章；D7 golden。未生成 dashboard。
