# R50 audio-musicstate 报告：音乐状态切换的静态分析（MUS-U-01）

日期：2026-12-29　负责：r50-audio-musicstate　基线：public 只读（app.js 424,551 B，0710984e…）

## 0. 结论摘要

| 问题 | 结论 | 证据强度 |
|---|---|---|
| 音乐能否由 Wwise「State group」切换 | **不能**。音乐选曲用的是 **Switch group 3991942870**（非 State group）；Init bank STMG 的 2 个 State 组是别的用途 | 已证（bank XML） |
| 九个状态分支与曲目对应 | 与 R46/p1-music 一致；九条叶子已用 FNV-1 小写名逐一匹配 | 已证（xml 直读） |
| 地图状态播哪一段 | 同默认实现：`map` → ranseq 440528055 → 段 312391628 → 源 835777618（媒体 118,153.9 ms），段长 117,251.9 ms，单段循环 | 已证，默认一致 |
| **回放结束时**原版切到什么状态（MUS-U-01） | **未证。但排除了「回放一结束就自动切」的形态**：全二进制唯一触发胜/负音乐的代码在**结算/统计屏幕的初始化**里（胜 6 处、负同），读的是本地玩家的录像结果字节；对局内收到的 `?victory`/`?defeat`/`?player_eliminated` 叙述消息只把音乐状态置 0（停），不切到胜负曲。回放结束是否/何时打开那个屏幕、由谁调用该屏幕初始化，静态无法闭合 | 部分证（调用链上游未闭合） |
| 主菜单 / 统计页是否改音乐 | 主菜单初始化 → 状态 2（frontend）；统计/结算屏幕初始化 → 状态 7（胜）或 5（负）；mod 管理器 → 状态 1（credits）；多人大厅 → 4（lobby）；历史页面 → 3（history） | 已证（调用点 + 字符串） |
| 是否出默认候选 | **不出**。回放结束的切换时机与触发者未证，按约束不得接线；public/ 未改 | — |

## 1. 本次新增的事实（相对 R46 / p1-music 未解项）

### 1.1 状态机是 Wwise Switch，不是 State
- `base_music`（0x61a7d0be）的音乐切换容器 24633563（同 ID 也在 `base_civilization_music` 0x4dd01702）：`Arguments` 只有一项 `AkGameSync ulGroup=3991942870, eGroupType=0 [Switch]`，`uTreeDepth=1`、`uMode=BestMatch`、`bIsContinuePlayback=1`。
- 所有容器的 `StateChunk.ulNumStateGroups` 均为 0；Init bank（0x50c63a23）STMG 只有 2 个 State 组（85412153=ambience 及一个未反查名）与 4 个 Switch 组（85412153、812013758、1977672554、2568714709）；3991942870 只在 Init 里作为 **music 总线** 出现（hashname="music"）。游戏代码发给该组的 8 个状态常量等于 FNV-1 小写的 credits/frontend/history/lobby/lose/map/win/no，第 9 个 0x85ddac18 仍未反查。
- 9 个叶子到容器的映射见 `evidence/music-state-static.json`；map 叶子 1048449605 → 440528055；win 叶子 979765101 → 217963589（5 段，StepRandom 型 rstype=3）；lose 叶子 221232726 → 223468709（3 段）。

### 1.2 游戏侧真正的音乐状态分派函数：0x102b03f14(ctx, state, flag)
- 它把 state 写入 ctx+0xa8、flag 写入 ctx+0xac，并在 ctx+0xb0 / +0xb8 两个播放列表对象（类内字符串 "PhoenixMusicPlaylist" / "PompeiiMusicPlaylist"）之间切换；state=8 走单独分支。
- state 取值语义（由调用点字符串判定）：0=停止/无音乐，1=credits，2=frontend，3=history，4=lobby，5=lose，6=map，7=win。
- **它共 50 个直接调用者**（`scripts/all_callers.py` 全文本扫描 BL，输出 `results/all-callers-102b03f14.txt`、`results/caller-context.txt`、`results/caller-functions.txt`）：
  - **win(7) / lose(5)** 仅 2 处，都是同一模式：`0x10363ce0c`（函数 0x10363c7e0，引用 RankingMessage、ScreenAchievements）与 `0x103992c40`（函数 0x103992934，引用 FromGame/FromMenu、IDS_MAINMENU_RETURN、IDS_STATISTICS_RETURN_BATTLES/CAMPAIGN/CHALLENGES、NotFromGame）。两处都先读 `[screenObj+0x89]` 字节：等于 1 → state 7，否则 state 5；并在进入前用 `0x102d0ffe0`（读对象 +0x328 两个标志位与 +0x2a8 的枚举值 7..8）做门控。→ 胜负音乐进入点是**结果/统计类屏幕的初始化**，不是回放引擎的结束回调。
  - **map(6)** 8 处：0x103661378、0x103668874、0x1036719a0、0x10368ab5c（战役/场景选择界面一带），以及 0x1039a6034、0x1039b5728、0x1039f6454、0x103b5379c、0x103c59a00、0x103cb5adc 等（字符串含 Campaign/CampaignPage.xaml、ScreenMainMenu 相关等）。
  - **frontend(2)**：0x1036be508，函数 0x1036bded8，字符串 Age2MainMenu::CheckToShowNews()、Background/Button…（主菜单）。
  - **credits(1)**：0x1036e0634，函数 0x1036e000c（mod 管理器界面）。
  - **lobby(4)** 8 处：0x1036b2588 等（多人大厅/房间）。
  - **history(3)**：0x10368da9c（ScreenHistory）与 0x1039fc774（ScreenHistory，history.json/music_track 字段）。
  - **stop(0)**：0x1032c0e80，函数 0x1032c0d58，字符串含 `?victory` `?defeat` `?player_eliminated` 与 IDS_GAME_NARRATION_GAME_PAUSED/RESUMED/SPECTATOR_CAUGHT_UP——**对局内收到胜/负/被淘汰的叙述消息时，音乐状态置 0（停）**，并播 ?victory/?defeat 语音；不进入胜负音乐。
  - 其余：0x1032f00bc 是唯一 state=8；0x1032f2ad8 置 0 并调 0x102b04154 收尾；编辑器加载 0x103524cd0、若干 lobby/campaign 界面等。

### 1.3 两个低层写入函数
- `0x103203fd0`：把 state 换成哈希常量表（全局 +0x600 判定通过用 0x104644780 的 1..8，否则 0x10464479c 的 1..7；越界回落 FNV1('no')）→ 调 `0x10115c830(event=0xedf036d6=FNV1("music"), value, 2 参数=1)`。该函数不是普通 BL 调用者，而是挂在两个空投描述符结构（0x1049fcfe8 与 0x1049fd100 各一份"播放列表"描述符，含文明字符串数组 BRITON-CIV…/EGYPTIAN-CIV…）的指针槽里；完整函数表已读出（`scripts/cfixlib.py` 解 LC_DYLD_CHAINED_FIXUPS）。
- `0x103208c80`：同型，event=0x476fe31a（5 个已解析 bank 中都不存在该 ID，未解），表 0x1046448bc 的 1..7（credits/frontend/history/lobby/lose/map/win）。
- `0x10115c830`：一个把 24 字节消息（eventId、value、type）入队并经 vtable 回调的 Wwise 封装（检查全局 0x105669918==1，否则返回 0x66）。具体落到 Wwise 的 SetSwitch/PostEvent 哪一路未符号化解析。

### 1.4 回放结束时到底怎样（MUS-U-01 边界）
- 未找到任何名为 ReplayEnd/ReplayFinished/OnGameEnd 的函数直连音乐分派；唯一的 ReplayEnd 字符串是遥测事件名（0x104187a5b、0x1052e9408 等）。
- 全二进制中设置 win/lose 音乐状态的地方只有 1.2 的两个屏幕初始化。因此**回放结束是否切胜负音乐，取决于原版在回放结束时是否自动打开/返回某个结果类屏幕**，这属于 UI 流程问题，本轮静态未能闭合调用者（这两个函数无直接 BL 调用者，应是 UI 框架的虚表/按名字分派）。
- 可以确定排除的做法：回放中收到 ?victory/?defeat 叙述只停乐；不能在"回放推进到最后一帧"时直接按胜负切歌——没有该依据。

## 2. 候选与默认路径
- 未出候选；public/ 零改动（app.js 仍 424,551 B / 0710984e…）。默认路径现状（map 单段循环，−2 dB，无 win/lose 切换）在本轮没有新的默认证据可改它。
- 不出候选的理由：win/lose 音乐进入依赖结果屏幕的初始化，而"回放结束时原版进入哪个屏幕、音乐状态由谁改"未证；此时接线就是拟合。

## 3. 下一步（运行期取证点）
1. Windows 原版或本地 Mac 原版（授权范围内）用 Frida/lldb 在 `0x10115c830` 下断点（或 `0x102b03f14` 调用者返回地址）：打一局录像，跑到结束，记录 (eventId, state值, 时间, 调用栈)。重点区分：回放结束→哪个屏幕→是否走到 0x10363ce0c/0x103992c40。
2. 在 0x10363c7e0、0x103992934 下断点观察 `[screenObj+0x89]` 与调用者，确认哪条路径在回放结束出现。
3. 查明 event 0x476fe31a 属于哪个 bank（可能只在 DLC 或未导出 PCK 的 bank 中；本轮只看了 5 个）。
4. 若要闭合 0x1032f00bc 的 state=8 语义与 0x102b03f14 的 flag 参数（w2）作用，可继续读 0x102b03f14 后半段与 deriver 0x102b04034。

## 4. 产物与复核
- `evidence/music-state-static.json`：结构化结论（含二进制/三 bank sha256）。
- `results/`：all-callers-102b03f14.txt、caller-context.txt、caller-functions.txt、descriptor-civ-lists.txt、fnv-key-match.json、id-reverse.json、input-hashes.txt。
- `logs/`：func_1032c0d58.txt、caller_10363ce0c.txt。
- `scripts/`：17 个只读分析脚本（capstone 反汇编 / chained-fixup 指针解析 / ADRP 交叉引用 / FNV 反查）。
- 未起 Chrome、未占锁、未装依赖、未启动原版游戏、未碰 .git、未写 PROJECT-STATUS.md 与账本、未删既有文件。
