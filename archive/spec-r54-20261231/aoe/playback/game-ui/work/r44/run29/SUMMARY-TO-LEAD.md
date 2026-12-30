# r44-run29 摘要（给 Lead）

**结论：当前默认（R42+R43）重跑旧 run29 清单，无新增失败，可记为 C1 的当前默认正式证据（按下列口径）。** 正式结果 JSON：`work/r44/run29/results/run29-hud-verify-prod-r24.json`（`ok: true`）。

## 读数

- 总计 73 项：**65 PASS / 0 FAIL / 8 N/A**。
- 主清单（非 supplementary）54 项：**46 PASS / 0 FAIL / 8 N/A**（R29 run6：56 PASS / 0 FAIL / 13 N/A，总 69）。
- supplementary 19 项：**19 PASS / 0 FAIL**。
- FAIL 明细：无（0 项）。
- 8 项 N/A 原因：4 项 6780 + 3 项 9486 的 DOM 计分板旧断言（默认已改为画布列表，DOM 0 行），加 1 项旧时钟后缀（R28-C6 已移除）。两项旧内容分别由 `?oldsb=1`（supplementary 8 项 PASS）与默认时钟断言（supplementary 2 项 PASS）覆盖，详见报告第 3 节。

## 与 R29 run6 的差异

- 同名的 49 项状态逐项一致：41 PASS / 0 FAIL / 8 N/A。
- 旧 t90 音乐预览断言 18 项（主清单 9 + OPTIN_MUSIC 9）删除：对象是已移除的 HTMLAudioElement 字段；R33 改为 WebAudio 对局长曲。新写 14 项引擎检查进主清单 + 3 项 URL 开关进 supplementary，全 PASS。
- 6780 计分板默认断言由 DOM 行改为画布列表；`?oldsb=1` 8 项保留为 supplementary 全 PASS。
- stats tab6 由「显式空态」改为「时间表已绘制」，PASS。
- 新增 R31 重玩确认 5 项（supplementary）；R2-03 时钟、R28-C6 空 DOM 等 2 项移入 supplementary。
- 净 69→73。

## C1 计账口径

C1 门槛写「49/49 通过」。这 49 项 = 40 项非音乐 + 9 项已删除的旧音乐 DOM 断言。本次 40 项中 32 PASS / 8 N/A（N/A 是已移除/已改画布的对象，不能计 PASS），替换的 14 项新音乐检查全 PASS。因此字面 49/49 不成立；实际可写「当前主清单 54 项：46 PASS / 0 FAIL / 8 N/A」。是否按 0 失败通过或按通过比例计分，请 v2.20 账本裁定。

## 测试偏差（均已在报告与 JSON 中记录）

1. `RUN29_MIN_FREE=200`（Lead 已批准，原 1700）；启动前实测可用 2156 MB、内存压力 58%；串行占锁，无 caffeinate。
2. 新增 Chrome 参数 `--disable-audio-output`：本机无头 Chrome 的 AudioContext 时钟在其余 6 种变体下冻结（1.6 s 只走 0.0053 s），加此参数后正常（1.509 s）；依据 `work/r44/audio-rt/results/r44rt-clock-probe.json`。仅影响无头环境走时，不改断言。
3. 传输沿用 R21 gzip 回环代理。
4. 修正 3 处测试期望算术（setRtpc 通过 `__R33_MUSIC__` 调用；`setAudioVolumeChannel` 返回 `gain` 字段；music 50 + global 55 时 total 为 −15.712 dB）。不涉及产品代码。

## 复现

```
cd playback/game-ui/work/r44 && mkdir .chrome-lock \
  && RUN29_MIN_FREE=200 node run29/scripts/run29_mac.mjs > run29/logs/run29-run-r44-attempt4.log 2>&1; rmdir .chrome-lock
```

结果路径 `work/r44/run29/results/run29-hud-verify-prod-r24.json`，抓图 `work/r44/run29/shots/run29/`（16 张）。正式运行：2026-12-28 04:41:08–04:44:43 UTC（约 3 分 35 秒）。

## 交付

`work/r44/run29/`：REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、results/、logs/、scripts/、shots/、snapshot-cand/。未改 `public/`，未碰 git。临时 Chrome profile/缓存 73 MB 已清理并登记到 `work/CLEANUP-LOG.md`。

## 终版默认复跑（c377afee，2026-12-28 14:03–14:06 CST）

**结论：HUD-F-10-04 古典五文明时代盾牌晋升后的默认（app.js c377afee）复跑旧行为清单，零失败，与 494cd0d5 那次逐项结果相同。** 正式结果：`results/run29-hud-verify-prod-r24-c377afee.json`（`ok: true`，generated 06:03:19Z，finished 06:06:43Z，控制台错误 0）；首轮 `results/run29-hud-verify-prod-r24.json` 保留未动。

- 总计 73 项：**65 PASS / 0 FAIL / 8 N/A**；主清单 54 项：**46 PASS / 0 FAIL / 8 N/A**；supplementary 19 项：**19/19 PASS**。73 项的名称、主/补充归属、状态与 494cd0d5 那次完全一致。
- 测试对象：`public/app.js` = `c377afeeb2c9ea0b…`（419,757 B），快照 `snapshot-cand-c377afee/` 与 public 四文件哈希一致（JSON snapshotHashes / servedHashes["app.js"] 均记 c377afeeb2c9ea0b）；data/ui-afri 50 张 PNG 由实服提供。
- 抓图 `shots/run29-c377afee/` 16 张：14 张与首轮逐字节相同；两张插值暂停图不同是因为暂停落在真实帧 1205（首轮 1203），同次运行内「插值开 vs 关」两图仍逐字节相同（sha256 d2223a84…），t79 九项全 PASS。
- 条件与首轮相同并已记入 JSON：RUN29_MIN_FREE=200（启动前空闲 1627 MB / 压力 62%）、`--disable-audio-output`（flagsDeviation）、R21 gzip 回环代理；envOverrides 记 W5_VARIANT=prod-r24-c377afee、RUN29_SNAPSHOT=snapshot-cand-c377afee、RUN29_SHOTS=run29-c377afee、RUN29_MIN_FREE=200。脚本仅新增三个环境变量开关（快照目录、抓图目录、输出变体名），无断言逻辑改动；sha256 前 16 位 e26b1617e6b2a37d。
- 锁：`mkdir work/r44/.chrome-lock` 抢占成功（14:03:19），运行结束 14:06:43 释放；14:06:58 他线 r44-c3 重新占用，未动。
- 已清 `tmp/run29/` 20 MB（1 对 profile/cache），登记 `work/CLEANUP-LOG.md` 与 run29/CLEANUP-LOG.md；REPORT.md 新增第 11 节「终版默认复跑」；未改 public，未提交 git。
