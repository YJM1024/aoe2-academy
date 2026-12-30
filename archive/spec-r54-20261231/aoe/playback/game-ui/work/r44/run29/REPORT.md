# R44 run29 旧行为清单回归报告（r44-run29）

日期：2026-12-28 12:04–12:50（Asia/Shanghai）。工作目录：`playback/game-ui/work/r44/run29/`。

测试对象：当前正式默认（R42+R43）。脚本用 `snapshot-cand/` 下四个静态文件（app.js `494cd0d57120b459…` 418,276 B、app.css `868f40f1c0d7f4b9…` 29,308 B、index.html `68584084ddc37b84…` 21,839 B、ui-fonts.js `10f6f4ed3a24eed1…` 14,378 B）与磁盘 `public/` 其余资源；`servedHashes` 记录的 app.js/index/colorcompose/colorlight/audio-music/audio-game-music/audio-volume/audio-music-data/server.mjs 前缀与 ROUND-PLAN 所列一致。未改 `public/`，未提交 git，未删工作区文件。

## 1. 结论

原版对局配乐接入、音量曲线修正、画布计分板成为默认之后，旧行为清单在当前默认上**无新增失败**：正式结果 73 项检查，65 PASS、0 FAIL、8 N/A；补充（supplementary）19/19 全过。可执行的主清单 54 项为 46 PASS、0 FAIL、8 N/A（R29 run6 为 56 PASS、0 FAIL、13 N/A，总 69）。与 R29 run6 同名的 49 项状态逐项一致（41 PASS、0 FAIL、8 N/A）。

可作为 C1 的当前默认正式证据，但需按下列口径记账：C1 原「49 项」中的 9 项是已移除的 HTMLAudioElement 预览断言，不能原样重跑；本次由 14 项新引擎检查替换（全部 PASS）。剩下 40 项旧断言中 32 PASS、8 N/A（N/A 均为已改为画布绘制或已移除的 DOM 形态）。因此字面 49/49 不成立，实际读到的是「当前主清单 54 项：46 PASS、0 FAIL、8 N/A」；是否按 0 失败记通过或按比例计分，请以账本口径决定。

## 2. 结果文件与复现

- 结果 JSON：`results/run29-hud-verify-prod-r24.json`（schema aoe-game-ui-run29-hud/2，generated 2026-12-28T04:41:08Z，finished 2026-12-28T04:44:43Z，`ok: true`）。
- 正式运行日志：`logs/run29-run-r44-attempt4.log`；服务端日志 `logs/run29-server-prod-r24.log`。
- 复现：`cd playback/game-ui/work/r44 && mkdir .chrome-lock && RUN29_MIN_FREE=200 node run29/scripts/run29_mac.mjs > run29/logs/<名>.log 2>&1; rmdir .chrome-lock`（锁由执行者自抢自放；脚本不抢锁）。
- 抓图 16 张：`shots/run29/`（6780/9486/5745/7412 画面、统计六个页签、页脚、重玩确认、插值暂停开/关等）。

## 3. 逐组结果

| 组（主清单） | 项数 | PASS | FAIL | N/A | 说明 |
|---|---|---|---|---|---|
| hud-extra 数据 + decay-lite 三开关 | 4 | 4 | 0 | 0 | hud-extra 2.1、队伍=raw-1、游戏速度 2、8 人；decay-lite 默认关、`?decay-lite=0`、`?lite=0` |
| 6780 DOM 计分板 + R2-03 旧时钟后缀 | 5 | 0 | 0 | 5 | 自 R38 默认改画布列表（DOM 0 行）；R28-C6 已按 worldtimerpanel.json 移除拟合后缀，默认时钟为裸 HH:MM:SS（另在补充组验证） |
| 9486 结束提示与交互 | 6 | 6 | 0 | 0 | 结束提示自动打开、拦截 Space/方向键/Home/End/滚轮、离开地图不可用、统计在最上层、关闭统计回结束提示、返回地图保帧 9486 |
| 9486 DOM 计分板旧断言 | 3 | 0 | 0 | 3 | 同 6780，DOM 旧断言 N/A；`?oldsb=1` 在补充组验证 |
| 5745/7412 选中面板 + 清选 | 3 | 3 | 0 | 0 | 城镇中心 2751（4693/4800）、敌方兵营 3740（P8，1800/1800）、清选回默认记录表 |
| 统计页签 1–6 + 关闭 | 10 | 10 | 0 | 0 | tab1–5 数据同参考 40/48/48 格；tab6 时间表已绘制；切回 tab1 数据保留；closeStats 回 HUD |
| t79 插值 | 9 | 9 | 0 | 0 | 默认开、暂停走真实帧、暂停截图与关插值逐字节相同、帧号与进度条只走真实帧；`?interp=0` 关插值 |
| t90 对局配乐（R33 引擎） | 14 | 14 | 0 | 0 | 默认开、手势前已解码等待、手势后播一次、默认增益链 −2 dB、暂停/拖动/全片播放不断不换段、关闭/重开、R43 音量曲线（50 → music −8.519375 dB、total −10.519375 dB）、只动 music 总线节点、global 0.55 → 55、sound 37 只记录不接线、恢复 100 回 −2 dB、非法输入拒绝 |
| **主清单小计** | **54** | **46** | **0** | **8** | 不含 supplementary |
| 补充：默认计分板与时钟 3 + R31 重玩确认 5 + 音乐关断开关 3 + 旧计分板 `?oldsb=1` 8 | 19 | 19 | 0 | 0 | 默认画布计分板状态与空 DOM 确认（R44/R38 1 + R28-C6 2）；R31 页脚四按钮与重玩确认（Esc 否 / Enter 是重启回帧 0 暂停）；`?gamemusic=0`/`?music=0` 关闭及再启用；旧 DOM 计分板 6780/9486 8 项全过 |
| **合计** | **73** | **65** | **0** | **8** | 以 JSON 的 `summary` 为准 |

## 4. FAIL 明细

无 FAIL（`ok=false` 0 项）。8 项 N/A 均为断言对象已按原版依据移除或改为画布：4 项 6780 DOM 计分板、3 项 9486 DOM 计分板、1 项旧时钟后缀。N/A 不计 PASS 也不计失败，原因逐条写在 JSON 的 `reason` 中；被替代的内容由 supplementary 组验证通过（`?oldsb=1` 8/8、默认时钟/空 DOM 2/2）。

## 5. 相对 R29 run6 的差异（脚本适配，均不是产品行为回退）

- 删除 18 项旧 t90 音乐检查（主清单 9 + OPTIN_MUSIC 9）：它们断言已移除的 HTMLAudioElement 字段（`preview/approximate` 标记、audio.currentTime 与曲目表偏移），R33 已改为 WebAudio 播放同一 118.154 s 对局长曲并应用音量曲线。按 R33 报告（`work/r33/audio/REPORT.md` MUS-01/02/03/07/16/17/20 等）与 R43 报告（MUS-20）重写为 14 项引擎检查 + 3 项 URL 关断开关补充检查，全部 PASS；未降低标准。
- 6780 默认计分板断言：自 R38 起默认是画布玩家列表（`__SCORELIST__=true`），旧的 `#score-rows` 8 行 DOM 断言 N/A；改检查默认状态并保留 `?oldsb=1` 旧 DOM 8 项补充（全 PASS）。
- stats tab6：由「显式空态，无明细行」改为「时间表页已绘制、无错误、无明细表行」（`litFrac>0.3`）；需求是画出时间表，不是空态。
- 新增 R31 重玩确认 4 项 + 页脚 1 项、R44/R38 默认计分板 1 项（均在 supplementary）；新增 14 项 t90 进主清单。净变化 69→73。
- 同名的 49 项状态与 R29 run6 逐项一致（41 PASS、0 FAIL、8 N/A）。
- 时间预算：脚本对字体/资源等待保留原 150 s 上限（本机 loopback 慢），未改断言。

## 6. 测试偏差与依据

1. **内存门 RUN29_MIN_FREE=200**（原 1700）：本机可用内存长期低于 1.7 GB，Lead 在 12:10 消息中批准降至 200；保留全部断言，无 caffeinate，Chrome 串行占锁。启动前记录 os.freemem + memory_pressure（本次 2156 MB / 58%）。
2. **新增 Chrome 参数 `--disable-audio-output`**：本机无头 Chrome 在默认、fake-device、进程内音频、mute-audio 等 6 种变体下 AudioContext.currentTime 冻结（1.6 s 内只前进 0.0053 s、0 个音频回调），关闭音频输出后才正常走时（1.509 s、17 回调）。依据：`work/r44/audio-rt/results/r44rt-clock-probe.json` 与 `clock_probe.mjs`。仅影响无头环境走时，不改变任何行为断言；已在 JSON 的 `flagsDeviation` 记明。
3. 传输偏差沿用 R21 冒烟：gzip 回环静态代理 + 字节一致文件 + 转发到临时 server.mjs（记录于 `transportDeviation`）。
4. 断言口径的三次修正（仅测试期望算术，不涉及产品）：setRtpc 不在 `__GAME_UI__.api`（用 `window.__R33_MUSIC__.setRtpc` 观测）；`setAudioVolumeChannel` 返回记录含 `gain` 字段（改读 `rG.gain.applied/graph`）；music 50 与 global 55 同时存在时总增益应为 −15.712 dB（非 −7.192 dB）。修正后全 PASS。

## 7. 规则与实现对照（本次只做回归，不改产品代码）

本次没有候选代码，不新增规则；核对的是既有规则在当前默认的实现：
- R33 对局配乐（MUS-01/02/03/07/17 等，`work/r33/audio/REPORT.md`）：默认开、单曲循环、手势后播放、不随对局时间切歌 → t90 前三项、暂停/拖动、全片播放、关闭/重开均 PASS。
- R43 音量曲线（MUS-20，RTPC 0..100 经 Exp1 映射到 dB，见 `work/r43/merge-audio/SUMMARY-TO-LEAD.md`）：music 50、global 55、恢复 100、非法输入、sound 37 只记录不接线 → PASS。
- R38 画布计分板（SCORELIST 默认）与 R28-C6 去拟合时钟后缀、R31 重玩确认、R42 默认（decay-lite 关）：分别 PASS/N/A，无回退。
- 视图插值（t79）：默认开、暂停走真实帧 → PASS。
- 边界：本轮为逻辑一致性回归，不替代逐像素验收；无头环境的音频仅验证 AudioContext 内的状态与增益节点，不验证扬声器实际听感（听感需实机 + 用户签章）。

## 8. 开关与回退

- `?gamemusic=0` 或 `?music=0`：关闭对局配乐（已测，PASS）；`?music=0` 后再调用 `setMusicEnabled(true)` 可重新启用。
- `?oldsb=1`：回到旧 DOM 计分板（8 项 PASS）；`?interp=0` 关插值；`?decay-lite=0` / `?lite=0` 关衰减合并（均 PASS）。

## 9. 性能与内存

单次浏览器运行约 3 分 35 秒（04:41:08–04:44:43 UTC），含字体等待与 16 张抓图；`statsDrawMs` 约 17–28 ms（统计页单次重绘，含慢回环环境）。启动前空闲 2156 MB / 内存压力 58%，运行期间未发生 Chrome 被杀；清理后剩余 run29 Chrome 进程 0、临时 server 已退出。

## 10. 未测与边界

- 仅无头 Chrome（1920×1080，deviceScaleFactor 1）一次运行；未覆盖真实扬声器输出与多浏览器。
- 旧 t90 的 9 项不再重跑（对象已移除）；如账本坚持原 49 项字面逐项，9 项无对象、8 项 N/A 均不能算 PASS，字面 49/49 不成立；本次新增 14 项覆盖其替代行为。
- C1 计分请以 v2.20 账本裁定；本报告的正式读数是主清单 54 项 46 PASS / 0 FAIL / 8 N/A，supplementary 19/19 全 PASS，与 R29 run6 同名项 49 项状态一致（41 PASS / 0 FAIL / 8 N/A）。

## 11. 终版默认复跑（HUD-F-10-04 盾牌晋升后，app.js c377afee）

**背景。** 2026-12-28 14:01 Lead 通知：r44-merge-hud 已把古典五文明时代盾牌（HUD-F-10-04）晋升到正式默认——`public/app.js` 由 `494cd0d5…` 变为 `c377afee…`（419,757 B，+21 行，新增 `r44ShieldSrc`，用于时代/计分板的盾牌图标三处）；`data/ui-afri/` 增 20 张 PNG（共 50 文件）；其余前端文件未动；样例录像不含古典文明，故 18 帧参考图逐字节不变。要求：用同一套已适配脚本对 c377afee 再跑一次旧行为清单（主 54 + supplementary 19），正式结果另写一份、不覆盖 494cd0d5 的结果，并补本节的终版默认读数与复跑偏差。

**本次测试对象。** `public/app.js` = `c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99`（419,757 B），副本 `snapshot-cand-c377afee/` 四文件与 `public/` 逐文件哈希一致（app.js `c377afeeb2c9ea0b` 419757、app.css `868f40f1c0d7f4b9` 29308、index.html `68584084ddc37b84` 21839、ui-fonts.js `10f6f4ed3a24eed1` 14378）；JSON 的 `snapshotHashes` 与 `servedHashes["app.js"]` 均为 c377afeeb2c9ea0b。服务端仍为磁盘 `public/` 与 `data/ui-afri/` 50 张盾牌 PNG。

**读数（全部通过）。** 结果 `results/run29-hud-verify-prod-r24-c377afee.json`（schema 同前，generated 2026-12-28T06:03:19Z，finished 06:06:43Z，`ok: true`，控制台错误 0）：

| 组 | 项数 | PASS | FAIL | N/A |
|---|---|---|---|---|
| 主清单（非 supplementary） | 54 | 46 | 0 | 8 |
| supplementary | 19 | 19 | 0 | 0 |
| **合计** | **73** | **65** | **0** | **8** |

与 494cd0d5 那次逐项比较：73 项名称、归属（主/补充）与状态（PASS/N/A）**完全相同**，无 FAIL。8 项 N/A 含义同第 3 节（7 项旧 DOM 计分板断言 + 1 项旧时钟后缀），其替代内容在 supplementary 中全部 PASS。**未出现新增失败；可按与首轮相同的口径作为 C1 的最终默认正式证据**（口径仍见第 1 节与第 10 节：字面 49/49 不成立，正式读数是主清单 54 项 46 PASS / 0 FAIL / 8 N/A）。

**抓图。** `shots/run29-c377afee/` 16 张（42 MB），未覆盖首轮 `shots/run29/`。其中 14 张与首轮逐字节相同；两张插值暂停图（`run29-interp-paused-on/off`）与首轮不同——因为本轮暂停落在真实帧 1205（首轮 1203），画面本身就是不同的真实帧；**同一次运行内**插值开/关两张仍逐字节相同（sha256 `d2223a84…`），断言 t79 九项全 PASS。这是无头运行取样时刻不同所致，不是产品变化；帧号、暂停状态、真实帧行取值三项断言逐项通过。

**测试条件与偏差（与首轮相同，结果 JSON 已记录）。** `RUN29_MIN_FREE=200`（Lead 批准；本次启动前空闲 1627 MB、内存压力 62%）；`--disable-audio-output` 沿用（依据 `work/r44/audio-rt/results/r44rt-clock-probe.json`，仅无头环境让 AudioContext 时钟走时，断言未降）；沿用 R21 gzip 回环代理；无头 Chrome 1920×1080、一次运行；Chrome 互斥锁自行 `mkdir work/r44/.chrome-lock` 抢占（当时未被他线占用），运行结束释放。结果 `envOverrides` 记录 W5_VARIANT=prod-r24-c377afee、RUN29_SNAPSHOT=snapshot-cand-c377afee、RUN29_SHOTS=run29-c377afee、RUN29_MIN_FREE=200；`flagsDeviation` 同首轮。脚本无逻辑改动，只增加了三个环境变量开关（快照目录、抓图目录、输出变体名，均由 `envOverrides` 记录）；脚本 sha256 前 16 位 `e26b1617e6b2a37d`。运行约 3 分 24 秒（06:03:19–06:06:43Z）。

**复现。** `cd playback/game-ui/work/r44 && mkdir .chrome-lock && W5_VARIANT=prod-r24-c377afee RUN29_SNAPSHOT=snapshot-cand-c377afee RUN29_SHOTS=run29-c377afee RUN29_MIN_FREE=200 node run29/scripts/run29_mac.mjs > run29/logs/run29-run-r44-c377afee.log 2>&1; rmdir .chrome-lock`。日志 `logs/run29-run-r44-c377afee.log`（99 行，含 `EXIT=0` 与 `SUMMARY checks 65/73 PASS; FAIL 0; N/A 8; supplementary 19; shots 16; errors 0`、`SUMMARY old-list 54: PASS 46 FAIL 0 N/A 8`），服务端日志 `logs/run29-server-prod-r24-c377afee.log`。运行后清理 `tmp/run29/`（20 MB，1 对 profile/cache），登记 `CLEANUP-LOG.md`。
