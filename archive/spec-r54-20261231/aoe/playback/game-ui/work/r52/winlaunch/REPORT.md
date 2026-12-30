# R52-winlaunch：Windows 交互桌面启动原版 Steam + AoE2 DE 报告

> 内部技术文档。轮次：R52。日期：2026-12-29（Asia/Shanghai）。执行：r52-winlaunch 子任务。
> **状态：被 Lead 按用户指令叫停于 04:33（Asia/Shanghai），停止时游戏停在主菜单，未进入回放。** 此后未再对 Windows 做任何启动操作。

## 0. 结论（一句话）

**可以在这台 Windows 的交互桌面成功启动 Steam 与原版游戏并拿到真实游戏画面——已实测到主菜单；但 `-replay <路径>` 参数没有让游戏直接进入回放，游戏走完片头后停在主菜单。** 04:33 用户叫停后，Lead 已结束 Steam 与游戏进程，本线不再操作。

## 1. 时间线（本机 Windows 时钟）

| 时刻 | 事件 |
|---|---|
| 04:26:19 | 通过交互式计划任务（Session 1、High 令牌）启动 `E:\Steam\steam.exe`，返回 pid 35516（随后实际进程为 steam#33356 + 6 个 steamwebhelper，全部 Session 1）。 |
| 04:26:30–04:27:35 | steam 进程正常，无登录界面出现，无密码要求；`E:\Steam\config\loginusers.vdf` 显示账号 yjm1048576、AutoLogin=1、RememberPassword=1。但整屏 GDI 截图里 Steam 窗口始终没有出现在前台（前台仍是用户的 ChatGPT 窗口）。Steam 的 `MainWindowHandle` 在 t0=35516、t30=33356 时非零，t45 起变为 0；枚举到的 steam 顶层窗口只有不可见的 vguiPopupWindow（0,0,64,24）。 |
| 04:29:26 | 在 Session 1 执行 `Start-Process E:\Steam\steam.exe -ArgumentList '-applaunch 813780 -replay "E:\dsh_home\workspaces\aoe\replay\short\SP-Replay-20261217-223536.aoe2record"'`。 |
| 04:29:29 | `AoE2DE_s.exe` 出现，pid 41300，Session 1。 |
| 04:29:55 | 出现主窗口 `Age of Empires II: Definitive Edition`（hwnd 在 t30=10620774，t45 起=593762，1920×1080）。此时整屏截图仍是用户 ChatGPT 窗口（未置前）。 |
| 04:31:17 | 用 `SetForegroundWindow` 成功把游戏窗口置前（`activated ... ok=True`，前台窗口标题/类名 = `Age of Empires II: Definitive Edition`，pid 41300）。 |
| 04:31:22 | 截图：**游戏主菜单**（简体中文，版本 101.103.57257.0 (#188329) 26272505），可见“单人游戏/游戏教程/合作战役/多人游戏/编辑器/模组/更多内容/退出”。 |
| 04:32:17 | 再次截图：仍在主菜单（背景轮播变了）。 |
| 04:33 左右 | Lead 转达用户叫停；Lead 随后结束了 AoE2DE_s 与 steam 进程。 |
| 04:34:05 | 本线复核：系统里已无 AoE2DE_s / steam 进程；FreeMB=3446。 |

## 2. 关键事实与证据

- **进程命令行（CIM 读取到）**：`E:\Steam\steamapps\common\AoE2DE\AoE2DE_s.exe -replay E:\dsh_home\workspaces\aoe\replay\short\SP-Replay-20261217-223536.aoe2record`。说明 Steam 的 `-applaunch 813780 -replay ...` 把 `-replay` 路径透传给了游戏可执行文件（命令行被原样带到）。
- **游戏日志**（`C:\Users\YJM1024\Games\Age of Empires 2 DE\logs\2026.12.29-0429.32\Main.txt`，1875 B）：`Play intro video AOEIIDE_TITLEVIDEO...` → `Opening video...` → `VideoPlayer shutting down. Advance to main menu...` → `endMovieFunction complete`。**没有回放加载相关记录**，从片头直接进入主菜单。日志目录与 12-18/12-19 两次启动的 Main.txt 长度与结尾一致（1875 B，同一结尾），即这次与普通启动走的是同一路径。
- **游戏进程占用**：主菜单稳定后工作集约 2.0–2.4 GB，私有内存约 4.5 GB；系统剩余可用内存约 825–1030 MB（用户多个前台应用开着，内存偏紧但游戏能正常运行、窗口响应）。t60 时工作集峰值约 2428 MB。
- **窗口遮挡**：不置前时 GDI 截图抓的是用户最前面的 ChatGPT/Codex 窗口（这也是桌面真实状态，不是截屏失败）。置前后截图即为游戏主菜单。桌宠 dsh-pet 的置顶悬浮会叠在游戏画面右侧（不影响游戏运行，但会影响截图策略；后续若继续截图，建议记录其遮挡区域或礼貌地暂时最小化这个自有桌宠，但本次未操作）。
- **Steam 窗口没出现的原因未确认**：可能是 Steam 未登录/未渲染完成，或窗口被其他前台窗口挡住（GDI 截图看到的是用户前台 ChatGPT），t45 起 `MainWindowTitle` 为空、仅有不可见 vguiPopupWindow 句柄；但 `-applaunch` 能成功启动游戏，说明 Steam 客户端实际可用。

## 3. 为什么没有进入回放——现状与下一步建议

- 实测 `-replay <绝对路径>` 透传到游戏命令行后，游戏仍停在主菜单。**原因尚未确认**。可查方向（留给后续线）：
  1. 游戏可能不把这个 `-replay` 开关当成启动入参（exe 字符串里有 `LoadReplay`、`LoadGameRequest.LoadReplay.filePath`、`ReplaySetup`、`AddReplayFilePath` 等，但未见 `-replay` 开关字样；可能是内部 RPC 或界面入口）。
  2. 可能需要游戏内 UI：主菜单“单人游戏 → 回放”或“更多内容/回放”路径通过输入注入点选；本次时间盒内未做任何鼠标/键盘输入注入。
  3. 也可能需要 Steam 参数写法不同（例如 `-replay` 后不要引号、或用 `-replay "路径"` 放在游戏 exe 直接启动）。
- 后续线若继续：可复用 `r52winrt_run_session1.ps1` 封装在 Session 1 起脚本；置前用 `scripts/activate_and_shot.ps1` 的 SetForegroundWindow+AttachThreadInput；游戏日志在 `C:\Users\YJM1024\Games\Age of Empires 2 DE\logs\<时间>\Main.txt`；回放文件 `E:\dsh_home\workspaces\aoe\replay\short\SP-Replay-20261217-223536.aoe2record`（9,328,837 B）。如果只能通过界面进回放，需要评估是否可行与用户授权边界。

## 4. 停止时的进程/脚本/窗口状态

- 04:34:05 复核：`Get-CimInstance Win32_Process` 过滤 AoE2DE / steam.exe 结果为空；`Get-Process AoE2DE_s` 为空 → **无我方启动的进程在跑**（Lead 已在 04:33 结束）。
- 我方启动的所有会话任务（`R52-WinLaunch-Steam`、`R52-WinLaunch-Game`、`R52-WinLaunch-Act`、`-Act2`、`-Act3`）均已结束，且 **已注销**：Act/Act2/Act3 由封装自动 Unregister；`R52-WinLaunch-Game` 由本线在 04:34 手动 Unregister（输出 `TASK_DELETED R52-WinLaunch-Game`）；`R52-WinLaunch-Steam` 也在 04:33 由本线手动 Unregister。复核时 `Get-ScheduledTask -TaskName R52-WinLaunch-*` 无输出（注：04:34:05 第一次 `state_after_stop.ps1` 运行时曾列出 `R52-WinLaunch-Steam Ready`，随后在 04:34:06 的清理中一并 Unregister，最终复核为空——见 SHOT/LOG 与下文）。
- 备注：04:34:06 之后未再操作 Windows 桌面；未关闭、未改动用户任何程序；未装软件、未改系统配置。

## 5. 截图清单（Mac 侧 `playback/game-ui/work/r52/winlaunch/shots/`，可用 read_image 直接看）

| 文件 | 内容 |
|---|---|
| `shot-003-steam-t30.png` | Steam 启动后 30 秒的整屏（前台是用户的 ChatGPT，未出现 Steam 界面） |
| `shot-004-steam-t45.png` | Steam 启动后 45 秒的整屏（同一状态） |
| `shot-042956-game-t30.png` | 游戏进程起来 30 秒，游戏窗口已存在但未置前（画面是 ChatGPT） |
| `shot-043011-game-t45.png` | 游戏进程起来 45 秒，未置前（画面是 ChatGPT） |
| `shot-043027-game-t60.png` | 游戏进程起来 60 秒，未置前（画面是 ChatGPT） |
| `shot-043121-aoeact.png` | **关键**：SetForegroundWindow 成功后的整屏——原版 AoE2 DE 主菜单（简体中文，版本 101.103.57257.0） |
| `shot-043126-game-t120.png` | 置前后、后台截图任务结束时的整屏（主菜单/游戏动画，5.3 MB） |
| `shot-043216-aoecheck2.png` | 04:32:17 复核状态：仍在主菜单（轮播背景不同） |
| `shot-042809-steamfwd.png` | 尝试置前 Steam 失败后的整屏（前台仍 ChatGPT） |
| `run.log` | 完整运行日志（启动 Steam、游戏、窗口枚举、置前、截图） |
| `run-steam-phase.log` | Steam 阶段日志快照 |

## 6. 脚本（Mac 侧 `scripts/`，已同步到 Windows `.tmp/`）

| 脚本 | 用途 |
|---|---|
| `launch_steam.ps1` | Session 1 启动 Steam，轮询 90 秒，每 15 秒截图+进程快照 |
| `launch_game.ps1` | Session 1 通过 `steam -applaunch 813780 -replay "<path>"` 启动游戏，轮询 150 秒，每 15 秒截图+进程/窗口快照，记录 Steam 窗口枚举 |
| `activate_and_shot.ps1` | 按进程名找主窗口 → ShowWindow(若最小化)+AttachThreadInput+BringWindowToTop+SetForegroundWindow → 等 N 秒 → 截图并记录前台窗口 |
| `proc_info.ps1` | 进程命令行/内存/窗口句柄查询 |
| `state_after_stop.ps1` | 停止后的状态与清理复核（注销遗留任务、列进程、内存） |
| 复用 | `..\winrt\scripts\run_in_session1.ps1`（Windows 侧 `.tmp\r52winrt_run_session1.ps1`） |

## 7. 复用要点（给后续线）

- 在 Session 1 脚本里启动的 GUI 进程在计划任务结束后仍存活（本次 steam / AoE2DE_s 均是）；查询进程用 `Get-CimInstance Win32_Process`（可拿命令行，验证 `-replay` 透传），或 `Get-Process`。
- 截屏：`System.Windows.Forms.Screen.PrimaryScreen.Bounds` + `Graphics.CopyFromScreen` → 1920×1080 PNG；游戏全屏时 PNG 约 5–5.3 MB（桌面前台时约 0.4–0.5 MB，可据此判断截到的是谁）。
- 置前在 Session 1 任务里用 SetForegroundWindow 成功（`ok=True`）；失败时前台仍为用户窗口。`MainWindowHandle` 要等窗口真正创建（本次 t45 起稳定为 593762）。
- 内存：游戏主菜单时系统 FreeMB 约 0.8–1.0 GB（工作集约 2–2.4 GB），仍能运行；继续做运行期取证要留意余量。
- Steam 账号已配置自动登录（`loginusers.vdf`: yjm1048576 / AutoLogin 1 / RememberPassword 1），本次启动未出现登录界面、未询问密码；未做任何凭据输入。
