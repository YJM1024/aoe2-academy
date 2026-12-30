# R39 合并候选晋升记录（work/r39/merge）

日期：2026-12-28 01:46:41 完成晋升。

## 1. 结论

R39 五条方向的改动已合并为一个候选并整体晋升到 `playback/game-ui/public/{app.js,app.css,index.html}`。晋升前在候选快照上通过了全部可用门禁：冒烟 36/36、时代升级区探针 19/19、时代条单元测试 16/16、18 帧抓图候选与基线各 18 帧且 0 错误、开关核对 13/13；晋升后对 54420 实际服务再跑冒烟 36/36；哈希清单重算并通过校验（0 坏、0 缺、覆盖无缺口）。唯一没有达到历史门限的是性能帧率：本时段主机被同时运行的其他任务压满，60 秒实测稳态 54.94（复测 52.81）帧/秒、基线同窗口 55.46 帧/秒，候选略低于基线 0.5 帧/秒、候选单次绘制耗时反而更低（10.08 对 11.47 毫秒）；该差距与主机噪声无法区分，未取得干净的 60 帧平台期数据，如实记为未闭合项。

## 2. 候选组成（相对晋升前 public）

- 三文件哈希（候选 = 晋升后 public）：app.js `6666a1167afebae857742569b5f44f01daa1ded7dda06160c246edd44ca7e0bd`（390548 B）、app.css `097e7f91480112ed1890b1776ba0c79cdd59b0f279ef74ca89bfabe77094706d`（28945 B）、index.html `cda778cb370bbee3b12d19a4c1db799e3199a6ed071674db14d3cae27c57ff1c`（19650 B）。
- 晋升前 public 三文件：app.js `b666a33df8fd5a9f3cad39913dbef9f889328b207b8f13b479b5e032cdd46c2a`、app.css `a9df4e4dffb3324ac452baddea98274b14def8a735ad9b7931cae1b2804b12d4`、index.html `0a7e9ca0a2e86a62f1ca0d1a1b5fb8e5648fdc99ce8887e6eb355d72d11f009f`。完整副本存 `snapshots/r38-baseline/`（附 `SHA256SUMS`）与 `backup/public/`。
- 相对 public 的逐行差异：`diff/app.js.diff`、`diff/app.css.diff`、`diff/index.html.diff`（重算确认与备份→候选的差异一致），`diff/cand.sha256`。
- 合并内容（五条方向，均已在候选内核对存在）：
  - hud-conflicts：记录表几何改由 JSON 推导（`RT_JSON`）、顶部/底部装饰条默认关、通知行距 20 与默认色、速度槽默认只有正常速 `data-speed=1`、血条颜色未证默认不画（`?hpcolor=fit` 回退）、时钟速度后缀默认不加（`?clockfit=1` 回退）、年龄文字改数据驱动（后被 agebar 方向整段接替）。
  - cam-smooth：镜头状态机默认启用（`ST.camSmooth=true`、`ST.camEntityZ=true`，`?camlegacy=1`/`?camlin=1` 回退），`cam-smooth` 的 99 行新增全部在候选。
  - sprites-cache：`?r38=1` 精确路径上的合成结果缓存 5 个 hunk（153 行补丁的新增行全部在候选；默认路径不含 `?r38` 时不启用）。
  - menus-default：`MM_ENABLED` 默认开启（`?mainmenu=0` 关闭），8 行新增全部在候选。
  - agebar：`ageBarState(f,p1)` 整段替换为数据驱动实现（科技动作行 researchProgress ÷ 升级时长），恢复 `#age-bar`/`#age-bar-fill`/`#age-shield` 的 HTML 与 CSS，42 行新增全部在候选；`ageBarState` 仅一处定义，旧的 `AGEFIT`/`ageUps` 拟合窗口代码已完全移除。
- 合并时 `hud-conflicts` 中间态里的 5 行旧 `AGEFIT` 文字（`?agefit=1` 保留拟合窗口的注释与读取）被 agebar 的整段替换覆盖，属预期：`?agefit=1` 现在是无效开关（见 §5）。

## 3. 门禁结果（晋升前，候选快照）

| 门禁 | 命令/脚本 | 结果 | 证据 |
|---|---|---|---|
| 语法 | `node --check cand/app.js` | 通过 | — |
| 冒烟 | `scripts/r39_smoke.mjs --snap snap` | **36/36 PASS，0 FAIL，0 N/A** | `results/r39-smoke.json`、`logs/r39-smoke.log` |
| 冒烟（晋升后 54420 实服） | `R38_LIVE_ORIGIN=http://127.0.0.1:54420 … r39_smoke.mjs --snap public` | **36/36 PASS** | `results/r39-smoke-live.json`、`logs/r39-smoke-live.log` |
| 时代升级区探针 | `scripts/assert_agebar.mjs --variant cand` | **19/19 PASS**（16 帧状态 + DOM/素材） | `results/assert-agebar-cand.json`、`logs/agebar-cand.log` |
| 时代条单元测试 | `scripts/unit.mjs` | **16/16 PASS** | 日志见 `logs/progress.log` |
| 18 帧抓图 | `scripts/capture.mjs --variants base,cand` | base 18 + cand 18，全部命中规定帧；base/cand 各 0 HTTP 错误、0 非取消网络失败、0 异常、0 控制台错误 | `results/capture.json`、`shots/base|cand` |
| 开关核对 | `scripts/probe_r39_flags.mjs` | **13/13 PASS**，全程 0 错误 | `results/r39-flags.json`、`logs/flags.log`、`shots/flags-r39/` |
| 哈希（晋升前） | `scripts/verify-hashes.mjs` | 0 坏 / 0 缺 / 未覆盖 0 | `logs/verify-hashes-before.txt` |
| 哈希（晋升后） | `update-hashes.mjs` + `verify-hashes.mjs` | 清单 3 行变更（三个 public 文件），0 坏 / 0 缺 / 未覆盖 0（coverage files 137938）；`deliverables-sha256.txt` 新哈希 `083cfec00166cd9032a51297282f37a90d2f7eee75f6adfa8ccf7391de8bf96c`（425584 B），SHA256SUMS 对应行已更新 | `logs/update-hashes.log`、`logs/verify-hashes-after.txt` |
| 晋升后实服哈希 | 从 54420 取 /app.js /app.css /index.html | 三者 HTTP 200 且哈希等于候选/晋升后 public | `logs/progress.log` 记录 |
| 实服取回 | `curl http://127.0.0.1:54420/{app.js,app.css,index.html}` | 200，大小 390548 / 28945 / 19650，哈希与上一致 | — |

冒烟覆盖点（默认行为）：默认加载 `preset=native`、`debug=false`、帧 0、9487 帧、行数>0；字体 6/6 页 6 次解码；仅容忍已知 `/ui-afri/civ/incas.png` 404；四个速度槽可见位置 98.5/136.5/174.5/212.5 × 1019、35×35，只有正常槽带 `data-speed=1`，标题为原版慢/正常/快/最快；真实鼠标点慢/快/最快/正常默认不改速（speed=1、仅正常槽点亮、时钟 1×）；真实键盘 ArrowRight 10→11、ArrowLeft 11→10 且 dataFrame 跟上；Space 播放/暂停；End 到 9486 停住并弹出结束对话框（2 按钮），Esc 关；Home 回 0；真实点击 #btn-play 起 1× 播放（页面时钟推进比 0.60–1.40），播放中默认点快槽仍 1×；`?speedfit=1` 恢复 slow 0.5/normal 1/fast 2/faster 8，0.5× 播放速率约 0.5；主菜单默认 boot 关、F10 开/关、`?mainmenu=0` 禁用且 F10/Esc 与 `toggleMainMenu` 均无效；`?debug=1` 显示 seekbar 与原型速度组，4× 仅 `?speedfit=1` 生效。

## 4. 开关核对（`probe_r39_flags.mjs`，帧 1463，手动镜头下截图；结果 `results/r39-flags.json`）

| 查询 | 观察 | 与默认截图差异 |
|---|---|---|
| 默认 `/` | r38Exact=false、layers player/shadow on、scorelist on、fog engine off、notifsfx on、hp bars=0（skipped.colorUnverified=2）、agebar progress p=0.9322 label=封建时代、shield DarkAge 图、记录行顶 58px、camSmooth=true、mm enabled 且 closed | — |
| `?hpcolor=fit` | hp bars=2、颜色 `#4a79d0`、inferred=false | 462 px，bbox (454,318)-(492,578) |
| `?rtfit=1` | 记录行顶 58.2px | 10474 px，bbox (280,915)-(849,1061) |
| `?clockfit=1` | 页面正常；DOM `#clock-main` 文本同为 `00:01:13` | 532 px，bbox (916,8)-(1019,23)（仅时钟文字区） |
| `?camlegacy=1` | state.camSmooth=false、camEntityZ=true；手动镜头下同帧像素 0 差；默认 camSmooth=true | 0 px |
| `?mainmenu=0` | mm enabled=false、closed | 0 px（菜单 boot 本就关闭） |
| `?agefit=1` | agebar 状态与默认一致（progress 0.9322），盾牌同 DarkAge | 0 px —— 旧拟合窗口已整个移除，此开关已无效（见 §5） |
| `?r38=1` | r38Exact=true、layers on、在帧、0 错误 | 238006 px（11.48%），精确精灵路径生效 |
| `?r38=1&r39cache=0` | r38Exact=true、layers on、0 错误 | — |
| `?hudfix=all` | `__HUD_FIX__` on/bottom/top/score 全 true（默认全 false） | 40954 px（1.98%） |

开关核对时还确认了一段默认镜头状态：在施加手动镜头之前，默认 `cam.enabled=true、manual=false、hasTrack=true、track=(165.461067,-9.686344)`；`?camlegacy=1` 保持同一镜头轨道但关闭平滑状态机。

## 5. 性能门（`scripts/bench.mjs`，无头 Chrome、1920×1080、1×、60 秒、跳过前 5 秒）

| 被测 | 报告 | 稳态 fps | p50/p90/p99/max ms | >50/100/250 ms | 单次绘制 ms | 小地图 ms | 暂停时进程树 RSS MB | 主机 CPU/负载 |
|---|---|---|---|---|---|---|---|---|
| 候选 r1 | `results/r39-merge-cand-60s.json` | 54.94 | 16.7/16.8/33.4/366.6 | 4/4/4 | 10.076 | 2.229 | 1461.7 | 83.3%，load 18→14 |
| 候选 r2 | `results/r39-merge-cand-60s-r2.json` | 52.81 | 16.7/33.3/33.4/300 | 2/2/2 | 11.241 | 2.47 | 1420.8 | 98.7%，load 30→40 |
| 晋升前 public 基线（同一时段） | `results/r39-merge-base-60s.json` | 55.46 | 16.7/16.8/33.4/350 | 3/2/2 | 11.474 | 2.471 | 1413.1 | 99.6%，load 23→170 |

- 三次 60 秒 window 均 `consoleErrors 0`、无 fatal；app 哈希分别对应候选与 public 旧版。
- 比较只能取同窗口：候选 r1（54.94）与基线（55.46）相差 0.52 帧/秒，不足 1%，在主机噪声内；候选单次绘制 10.08 ms 低于基线 11.47 ms。
- 与 R38 晋升时的 60.00 帧/秒（`work/r38/promote/results/r38-promote-final-60s.json`，负载 22→14）相比，本次环境不可比：bench 运行期间 `os.loadavg()` 一度 30–220，宿主机被其他子任务（Go 测试、多个外部 Chrome、mds 等）压满，p99 与长帧均出现在这些窗口。
- 结论与未闭合项：本时段无法复现干净的 60 帧平台期，性能门（稳态 ≥ 约 59 帧/秒、>50 ms 长帧 0）未证实通过；已证实候选在同等负载下与基线同档且绘制耗时更低。建议主机空闲时补一次同窗口背靠背测。

## 6. 备份与证据文件

- `backup/public/{app.js,app.css,index.html}`（晋升前原样，含 mtime）与 `backup/public.sha256`；`backup/evidence/{deliverables-sha256.txt,SHA256SUMS}` 与 `backup/evidence.sha256`。
- `snapshots/r38-baseline/`：晋升前 public 三文件的另一份副本与 `SHA256SUMS`；`snap`：候选三文件快照（= `cand/`）。
- `cand/`：晋升三文件；`diff/`：相对 public 的差异与哈希；`cand.sha256`。
- `results/`：冒烟 ×2、capture、flags、agebar、bench ×3；`logs/`：对应日志与 `progress.log` 逐条时间线；`shots/`：18 帧 base/cand、flags-r39、冒烟截图、bench 截图。
- `scripts/`：`r39_smoke.mjs`、`probe_r39_flags.mjs`、`assert_agebar.mjs`、`capture.mjs`、`bench.mjs`、`unit.mjs`、`r30_lib.mjs`、`transport.mjs`、`diff_shots.py`、`update-hashes.mjs`、`specs18.json`。

## 7. 剩余风险 / 未证 / 留给后续

1. **性能门未在干净负载下复测**（见 §5）：本次 data 只到 54.94 帧/秒（基线 55.46），不能声称达到 R38 的 60 帧基线。已记入本轮遗留。
2. **`?agefit=1` 不再是回退开关**：hud-conflicts 报告写「`?agefit=1` 可恢复旧行为」，但随后 agebar 方向整段替换了 `ageBarState`，旧拟合窗口（`extra.players['1'].ageUps` 按时间窗口画的红色进度）已删除，合并后 `?agefit=1` 与默认完全一致（像素 0 差）。若需要保留旧对照，需另行恢复那段代码；按「无引擎依据不进入正式版本」的原则，删除是符合规范的。
3. 默认状态的其他未证边界沿用各方向报告：血条颜色未证不画（`?hpcolor=fit` 可回退）；时钟速度后缀未证不加（`?clockfit=1` 回退）；时代进度是「研究进度 ÷ 升级时长」的还原而非录像直读（原版那三个数来自录像不记录的消息）；盾牌只取 Normal 态。
4. `?r38=1` 精确精灵路径默认关；晋升只把缓存接在精确路径上，默认路径按原样未启用；本次没有把 R38 精确路径默认打开。
5. `?clockfit=1` 的核对属于页面状态 + 像素区域差异，不是文本级断言；默认与开关的 DOM 文本相同是因时钟画在 canvas 上。
