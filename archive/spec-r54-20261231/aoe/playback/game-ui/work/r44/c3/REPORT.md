# R44-C3「当前默认构建统一口径重跑」报告

结论：当前默认构建（app.js 494cd0d5…）在 R44 统一口径下 **C3 113/113 通过、顺序控制 11/11 通过**，两项均为最终默认路径上的实跑结果，无失败项、无测试异常。R44 只重跑口径，不新增功能依据。

## 一、被验对象（只读快照，与 public 逐字节一致）

| 文件 | sha256 前 8 位 | 字节 |
|---|---|---|
| public/app.js | 494cd0d5 | 418276 |
| public/app.css | 868f40f1 | 29308 |
| public/index.html | 68584084 | 21839 |

传输层只覆盖 app.js / index.html / app.css / ui-fonts.js 四个文件，其余静态文件与 API 由私有临时 server（`server.mjs --port 0`，cwd = playback/game-ui）转发；重跑前后 `public/` 全量哈希未变，未改动 `public/`、`server.mjs`、`data/`，未 git 提交，未启动原版游戏。快照副本 `tmp/snap` 已在收尾时清除，哈希记录保留在 `results/snapshot-hashes.json` 与 `results/report.json` 的 `snapshotHashes` / `publicHashes`。

## 二、C3 统一口径（work/r44/c3/results/report.json）

环境：macOS，Node v26.13.1，Chrome 159 headless=new（CDP，真实键鼠事件），循环回环 gzip 静态代理。pass=true，errors=[]，13 个计分节共 113 项：

| 节 | 通过/总数 |
|---|---|
| A defaultInventory | 13/13 |
| B ageBar | 4/4 |
| C selectionDefault | 11/11 |
| D minimap | 12/12 |
| E minimapButtons | 6/6 |
| F endPrompt | 14/14 |
| G1/G2 restoreSwitches | 7/7 |
| G3 mainmenuOptIn | 5/5 |
| H nativeOptIn | 3/3 |
| J optionsOverlay | 12/12 |
| K restartConfirm | 11/11 |
| L statsFooter | 10/10 |
| I hygiene | 5/5 |

另有 `switchBaseline` 测量对象（无计分项），记录默认基线摘要：right、rt、stats、state、selAt5940。

### 相对 R36 探针的口径更新（原因均为 R39–R43 已晋升默认，探针跟随现行口径，不是改判）

1. **主菜单默认开启**（R39/R42）：A 节断言改为默认 `enabled=true`、`open=false`、`visible=false`、`loaded=false`（惰性）；图标 `pointer-events:auto`、cursor pointer、title「菜单」。实测默认开机不发 `/mainmenu/*` 图片请求，仅静态加载 3 个选项脚本（options-data.js、hotkeys-data.js、options.js，均 200）；首次 Esc 打开菜单（7 项、9 张 PNG 全 200、停帧 0 且暂停），再按 Esc 关闭；G3 新增 `?mainmenu=0` 开关还原为被动图标 + Esc 无操作。
2. **AgeBar 以 DOM 为默认**（R39）：B 节改用「原始回放数据 oracle」——直接抓 `/api/frame?i=N` 的 P1 `MakeTechAction` 行、按引擎科技宽度（130/160/190 秒）算进度 p，再判页面 `hudVisibility.ageBar` 的 label/to/mode/p、`p1.age`、`#hud-age` 文本、填充宽度（=p×100%，两位小数，误差 ≤0.006 个百分点）、进度为 0 时隐藏且实测宽 0、盾牌按当前时代文件；24 个边界帧（0、495、497、498、1425、1453、1533、1534、1539、5925、5926、5934、6304、6323、6436、6437、6465、7721、7722、7725、8464、8465、9000、9486）全部与 oracle 一致。oracle 分离验证：0 静态黑暗；495–1533 进度封建（495 p=0.0014，1534 起静态封建）；5934–6436 进度城堡（1534–5926 静态封建）；7725–8464 进度帝王；8465 起静态帝王。暂停稳定（1425，800ms）与单调性（0.8956<0.9226<0.9992）另两项通过。
3. **画布计分板为默认**（R38）：A 节改为 `#score-panel` 可见（display block）、0 个 `.score-row` DOM 行（画布绘制）；记录表 8 行 DOM，top0 58、pitch 16.5、行高 15，框 258,873,684×206.5。
4. **CTL 选择卡默认开启**（R41）：C 节改为默认选中即绘制 CTL 卡（非空像素 >0、标题与血量文字有墨，无旧拟合行/肖像/队列）；新增 `api.getCtlSelectionState()` 断言：我方城镇中心 2751 → 城镇中心 / 狄纳欧 (埃塞俄比亚) / 4693/4800 / own / stance 空；敌方兵营 3822 → 兵营 / 瓦斯科·达·伽马 (葡萄牙) / 1800/1800 / enemy / 敌对。G 节旧拟合卡回滚改为 `?ctl=0&selcard=1`，并新增「仅 `?selcard=1` 时仍绘 CTL 卡、摘要与默认一致」一项。
5. **最小地图按钮装饰态**（R39）：E 节断言 `pointer-events:auto`、命中点 id === 按钮 id、无多余 aria。

其余节（D 最小地图、F 结束提示、H 原生小地图开关、J 选项、K 重开确认、L 统计页脚、I 卫生）沿用 R36 断言原文，全部通过。

### 本轮探针适配中发现并修正的问题（仅为探针口径，非产品缺陷）

- 首跑因探针自写 `waitFor` 回调在 Node 侧引用 `document` 报「default Esc closes mainmenu: document is not defined」——已改为页内取样，属探针缺陷。
- 「静态帧填充宽度必须为 '0'」一条把 CSSOM 归一化后的 `0px` 误判失败（app.js 写 `'0'`，读回 `'0px'`，实测宽 0）——已改为接受 `0`/`0px`/`0%` 且实测宽必须为 0；进度帧仍严格要求实测宽 >0 且宽度误差 ≤0.006 个百分点。
- oracle 分离断言原先误写 495 为静态——按原始数据 495 已有 p=0.0014，改为 0 静态、495–1533 进度。

## 三、顺序控制（work/r44/c3/order/results/r44-order-control.json）

同一快照与同一传输层，真实键鼠事件，11/11 通过，exceptions=0、consoleErrors=0。检查项：

1. 传输层所供 app.js 与 R44 快照、与当前 public/app.js 逐字节一致（494cd0d5…）。
2. index.html 一致（68584084…）。
3. 开机 frame=0、frameCount=9487、paused、preset native。
4. 开机结束提示关闭。
5. 首个动作按 End → 帧 9486、结束提示打开。
6. 提示打开期间 Space 不启动、Home 不动、点击播放被遮罩拦截（模态）。
7. Esc 关提示（DOM 隐藏、stage.end-open 移除）。
8. Esc 后 Home → 帧 0 暂停。
9. Esc 后 Space → 1× 播放、页面侧速率 1.00 在 0.60–1.40 内、帧前进、再按暂停。
10. Esc 后鼠标点播放按钮 → 1× 播放、速率在区间内、再点暂停。
11. Esc 后 End → 9486、提示重开。

## 四、清理

约 500 MB 临时物（快照副本、4 + 2 个无头 Chrome 用户数据/缓存、18 个原始帧 JSON）已在确认无进程占用后清除；保留本报告、SUMMARY-TO-LEAD.md、results/、order/results/、scripts/、logs/、shots/、order/shots/、order/logs/。记录于 work/CLEANUP-LOG.md「r44-c3 收尾清理」条。

## 五、未证边界

- 本轮只验「现行默认 + 全部保留开关」的既有 C3/顺序口径；R39–R43 各方向自身的完整逻辑依据见各自报告，不由本轮重复。
- 未覆盖 Windows 平台与实机原版对照；听感不属本轮。
- 复用 R36 探针中未改动的断言原文，它们的逻辑依据仍以 R34/R36 报告为准。

## 六、终版默认复跑（c377afee，2026-12-28 14:06–14:11）

结论：终版默认（public/app.js c377afee…，419,757 字节，r44-merge-hud 晋升古典五文明时代盾牌后的版本；app.css 868f40f1…、index.html 68584084…、ui-fonts.js 10f6f4ed… 未变）在同一套 R44 已适配探针与传输层、真实键鼠事件下，**C3 113/113 通过、顺序控制 11/11 通过**，pass=true、errors=[]、exceptions=0、consoleErrors=0、httpErrors=0。结果分别写入 `results/report-c377afee.json`（162,343 B）与 `order/results/r44-order-control-c377afee.json`；494cd0d5 轮的 `results/report.json`（8c5f3a44…）与 `order/results/r44-order-control.json`（eb174c7a…）未被覆盖。

被验对象：传输层所供 app.js 的 sha256 为 c377afeeb2c9ea0b3c71c3d094d17d7232c7d6aaf29a8d8f798cdded14fe9f99、419,757 B，与运行前后 `public/` 实测逐字节一致（`results/snapshot-hashes-c377afee.json`、`publicHashes`）；preflight 记 memMinMB=200、实测可用 10,554 MB（见 `results/preflight-c377afee.json`）。未改动 `public/`、`server.mjs`、`data/`，未 git 提交，未启动原版游戏。

### 与 494cd0d5 轮逐项比对

- 113 个计分项：名称与通过与否 **一项均未变化**（脚本比对 `ok` 与名称，0 项改变）；13 个计分节仍为 13/4/11/12/6/14/7/5/3/12/11/10/5。11 个顺序控制项中除第 1 项断言文本跟随版本号（sha 前缀改为 c377afee）外，其余断言与通过与否全同。
- 报告中的非计分测量差异仅为时间相关采样：直播相机跟随采样帧略有 ±1 帧漂移、播放测速 df/dt/eff 在小数第二位微动（仍落入 0.60–1.40 区间）、个别绘制耗时 drawMs 0.1→0/0.5、选项脚本返回顺序不同。以上均不构成判定变化。
- 与盾牌相关：本轮样品录像测量（时代条判定、默认清点、选择卡、小地图、选项等）未新增任何盾牌图片请求——默认开机网络资产面与上一轮完全相同（C3 相关资产 105 次请求 / 21 个不同文件，全部 200，无新增 4xx；hygiene 的已知 404 仍只有 base 的 `/ui-afri/civ/incas.png`）；时代条盾牌 `src` 在样品录像中仍指向既有 DarkAge/FeudalAge/CastleAge/ImperialAge 文件。原报告正文与上一轮抓图保留不动；本轮 20 张抓图在 `shots-c377afee/`、1 张顺序抓图在 `order/shots-c377afee/cand/`，与上一轮同名抓图逐字节相同（PNG sha256 同）。
- 探针仅改环境开关（TAG 输出路径、Chrome 锁重试 30 秒、内存门槛 R44C3_MIN_AVAIL_MB=200、版本哈希前缀 c377afee），断言逻辑未改动。
- 未证边界同第五节：未覆盖 Windows、原版实机对照与听感；古典文明盾牌在无古典文明样片中的实际呈现不在本轮 C3 范围内（见 r44-merge-hud 报告）。

### 清理

终版复跑产生的无头 Chrome 用户配置与缓存 62 MB、快照副本 484 KB、顺序控制 Chrome 缓存 14 MB 共约 77 MB 已清除（`tmp/` 与 `order/tmp/` 空目录一并删除），清理前后无残留进程、Chrome 锁已释放；已记入 `work/CLEANUP-LOG.md`「2026-12-28 14:13 · r44-c3 终版默认复跑（c377afee）收尾清理」。
