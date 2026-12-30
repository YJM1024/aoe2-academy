# R52-winrt：Windows 主机交互桌面启动能力探查报告

> 内部技术文档。轮次：R52。日期：2026-12-29（Asia/Shanghai）。执行：r52-winrt 子任务。
> 范围：只读探查与可行性验证；**未启动 Steam，未启动游戏**；未安装任何系统级软件，未改 sshd / 防火墙 / RDP / 安全配置，未重启。

## 0. 结论

**可以在交互桌面（Session 1）里启动进程——已验证。** 通过 SSH（Session 0，管理员高完整性令牌）用计划任务模块注册"仅交互令牌 + 最高权限"的计划任务并立即触发，任务内的进程落在 Session 1、窗口站 `WinSta0`、桌面 `Default`，可以创建窗口，可以用 `System.Windows.Forms` 的 `CopyFromScreen` 截全屏 PNG，且它启动的子进程（含 GUI 进程）留在 Session 1 并能在任务结束后继续存活。全过程没有被要求输入账户密码。

- 可复用的一键封装：`playback/game-ui/work/r52/winrt/scripts/run_in_session1.ps1`（已同步到 Windows `E:\dsh_home\workspaces\aoe\.tmp\r52winrt_run_session1.ps1`）。它负责注册任务、触发、等待、清理，不留任务。
- 本任务**没有**启动 Steam 或游戏本身；按分派要求只证明"能在交互会话启动进程"。
- 限制：该方案依赖 yjm1024 用户已登录且会话为活动状态。本次探查时 Session 1 状态为 WTSActive，桌面可见、未锁屏（截图里有任务栏、时钟与多个前台窗口）。若会话锁定或被注销，任务将无法获得交互令牌（未做"锁定后会怎样"的实验，因为不允许打扰用户桌面）。另外这台机器当前空闲内存偏紧（15.7 GB 总量，探查期间可用仅 1.4–1.8 GB），游戏与 Steam 同时启动的内存余量需要在正式启动前留意。

## 1. 两条会话路径对比

| 项 | SSH 直接执行（Session 0） | 交互式计划任务（Session 1） |
|---|---|---|
| SessionId | 0 | 1 |
| 令牌 | 高完整性（High Mandatory Level，已提升管理员） | `/IT` 为 Medium（非提升管理员）；`-RunLevel Highest` 为 High（已提升） |
| 窗口站 / 桌面 | `Service-0x0-b87b7585$` / `Default` | `WinSta0` / `Default` |
| `Environment.UserInteractive` | False | True |
| `GetSystemMetrics` 屏幕 | 1024×768（服务会话虚拟值） | 1920×1080（真实桌面） |
| 枚举可见窗口 | 0 个 | 20 个（含资源管理器任务栏、Chrome、DeepSeek Harness、ChatGPT 等） |
| `CopyFromScreen` 截屏 | 失败：`The handle is invalid` | 成功：486,497 字节 PNG，400 个抽样点全为非零色 |

WTS 状态：活动控制台会话 ID = 1；session 0 = WTSDisconnected / Services / 无用户；session 1 = WTSActive / Console / 用户 YJM1024。

**含义**：SSH 里的进程在服务会话，既看不到桌面也无法截屏；必须在 Session 1 内起进程才能拿到真实画面与运行期状态。

## 2. 可行方案与具体命令

### 2.1 已验证的做法（推荐）

在 Windows 上注册计划任务时用 `New-ScheduledTaskPrincipal -UserId 'YJM1024\yjm1024' -LogonType Interactive -RunLevel Highest`，再用 `Start-ScheduledTask` 触发。因为用户已交互登录且属于 Administrators，**无需输入密码**。

已封装为 `scripts/run_in_session1.ps1`（Windows 侧文件名 `r52winrt_run_session1.ps1`）：

```powershell
# 在 Windows 上（SSH aoe-win 调起即可）：
powershell -NoProfile -ExecutionPolicy Bypass `
  -File E:\dsh_home\workspaces\aoe\.tmp\r52winrt_run_session1.ps1 `
  -ScriptPath E:\dsh_home\workspaces\aoe\.tmp\<你的脚本>.ps1 `
  -ScriptArgs "-OutDir E:\dsh_home\workspaces\aoe\.tmp" `
  -WaitSeconds 20
```

来自 Mac 的完整调用形态：

```bash
scp playback/game-ui/work/r52/winrt/scripts/<你的脚本>.ps1 aoe-win:E:/dsh_home/workspaces/aoe/.tmp/
ssh aoe-win 'powershell -NoProfile -ExecutionPolicy Bypass -File E:\dsh_home\workspaces\aoe\.tmp\r52winrt_run_session1.ps1 -ScriptPath E:\dsh_home\workspaces\aoe\.tmp\<你的脚本>.ps1 -ScriptArgs "-OutDir E:\dsh_home\workspaces\aoe\.tmp" -WaitSeconds 20'
```

脚本会自动打印 `REGISTERED task=...`、`TASK_STATE_AFTER_WAIT=...`、`LastTaskResult=...`、`TASK_DELETED=...`（默认执行完即注销）。需要保留任务时可加 `-KeepTask`。

### 2.2 用 `schtasks.exe` 手工创建（也验证过）

```cmd
schtasks /Create /TN "R52-WinRT-Probe" /TR "powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File E:\dsh_home\workspaces\aoe\.tmp\<脚本>.ps1 -OutDir E:\dsh_home\workspaces\aoe\.tmp" /SC ONCE /ST 23:58 /RU "YJM1024\yjm1024" /IT /F
schtasks /Run /TN "R52-WinRT-Probe"
schtasks /Delete /TN "R52-WinRT-Probe" /F
```

要点与坑：

- `/RU` 必须写完整 `YJM1024\yjm1024`（只写 `yjm1024` 报 `(40,4):UserId` / `The parameter is incorrect`）。
- `/IT` 与 `/NP` 不能同时用（`ERROR: /IT switch cannot be used with /NP`）。
- `/IT` 方式创建的任务是 InteractiveToken 登录类型，见 `evidence/task.xml`。
- **不要**用 `schtasks /Change /TR ...` 改已有任务的命令行：会弹 `Please enter the run as password for YJM1024:` 并卡住。要换命令就 `/Create ... /F` 重建。
- 创建任务需要管理员权限——SSH 来的进程已是 High 令牌（`whoami /priv` 显示大部分特权 Enabled），直接可用。

### 2.3 不采用/未采用的路径

- `quser` / `qwinsta` / `query.exe` 不存在（被系统裁剪）；`tscon.exe` 不在 `C:\Windows\System32`。因此状态查询改用 WTS API（`WTSQuerySessionInformationW`）、`Get-Process` 的 SessionId 和枚举窗口。
- PsExec 不在系统目录，工作区 `tooling` 里也没有找到。
- WMI `Win32_Process.Create` 从 Session 0 创建仍是 Session 0，不能跨会话。
- 没有去取 explorer 的令牌或做任何注入提权；`RunLevel Highest` 已足够拿到管理员令牌，不需要它。

## 3. 通过计划任务启动的长驻进程能存活

在 Session 1 的脚本里 `Start-Process notepad.exe -PassThru -WindowStyle Minimized`，脚本随即结束、任务回到 `Ready`（LastTaskResult=0）。1 分钟后从 Session 0 SSH 检查：`Notepad` 进程仍在，`SessionId=1`，启动时间 4:19:58。

- 说明：`Start-Process` 返回的 PID（40028）与进程表里看到的 PID（20664）不同——Win11 的 `notepad.exe` 是存储应用执行别名，会再拉起真正的记事本进程；两者都在 Session 1。启动 Steam / 游戏时如果是普通 Win32 exe，PID 应一致，但建议脚本里用进程名与 SessionId 复核。
- 之后已把该记事本进程结束（`Stop-Process`），并确认无残留。

## 4. 交互会话环境事实（2026-12-29 04:18–04:22 采集）

- 用户：`YJM1024\YJM1024`；SSH 身份同名；`whoami /groups` 属于 Administrators、Users、docker-users。
- OS：Microsoft Windows 11 Home，Version 10.0.26300，64 位；16 个逻辑处理器；物理内存约 15.74 GB；上次启动 2026-12-28 02:28:56。
- 可用内存：04:17 可用 1.84 GB；04:22 可用 1.37 GB（用户前台开着多个应用）。
- 磁盘可用：C 14.4 GB、D 37.1 GB、E 10.0 GB（目录项报 10,701,889,536 字节）。
- 桌面分辨率 1920×1080；`LOGPIXELSX/Y=96`（缩放 100%）；`DESKTOPHORZRES/VERTRES=1920×1080`。
- 显卡：Intel UHD Graphics（驱动 32.0.101.7088）、NVIDIA RTX 3060 Laptop GPU（驱动 32.0.16.1714），另有 Virtual Desktop Monitor；当前 1920×1080 @ 60 Hz。音频设备多块状态 OK（Realtek、NVIDIA HD Audio 等）。
- 可见窗口（部分）：ChatGPT（前台，1920×1032 最大化的 Chrome_WidgetWin）、DeepSeek Harness、Chrome、dsh-pet 桌宠、VpnTray「代理链路」、系统设置、Alienware Command Center、资源管理器任务栏。桌面是解锁、有真实内容的（截图见 `evidence/interactive_screen.png`）。
- explorer：pid 13512，Session 1；winlogon pid 3420；dwm pid 3616。
- Steam / 游戏 / x64dbg 当时均无进程。路径存在：`E:\Steam\steam.exe`（5,830,808 字节，2026-11-13）、`E:\Steam\steamapps\common\AoE2DE\AoE2DE_s.exe`（72,176,952 字节，2026-12-18）；`E:\Steam\steamapps\common\AoE2DE\AoE2DE.exe` 不存在；x64dbg 在 `E:\dsh_home\workspaces\aoe\tooling\x64dbg\release\x64\x64dbg.exe`；`C:\Program Files\RenderDoc` 不存在。

## 5. 环境内置信息与窗口创建验证

- `probe_interactive2.ps1` 里 `Add-Type -AssemblyName System.Windows.Forms / System.Drawing` 通过；创建 WinForms 窗体（放在屏幕外 `-3000,-3000`，避免遮挡用户桌面）并 `Show()`，句柄有效、`Visible=True`，定时器 1.5 秒后关闭并正常退出。中完整性（/IT）与高完整性（RunLevel Highest）两种令牌下都通过。
- 子进程继承：`Start-Process powershell ...` 出来的进程 `SessionId=1`，可正常 `Stop-Process`。

## 6. 给 Lead 的正式启动建议（未执行）

1. 写一个 `launch_steam_game.ps1`，通过 `run_in_session1.ps1` 以 Session 1、High 令牌执行；先 `Start-Process E:\Steam\steam.exe -WorkingDirectory E:\Steam`，轮询等待 `steam` 界面窗口出现或 `steamwebhelper` 起来，再启动 `E:\Steam\steamapps\common\AoE2DE\AoE2DE_s.exe`。
2. Steam 当前是否已登录、是否能自动进入库页，本次未验证（未启动 Steam）。
3. **前台遮挡**：截屏是 GDI `CopyFromScreen`，抓的是整个桌面当前显示内容；用户桌面上现有 ChatGPT 抢在前台，且 `dsh-pet` 桌宠可能置顶覆盖。游戏启动后需确保游戏窗口在前台（或全屏），否则截到的可能是别的窗口。本次没有做任何窗口置前/输入注入。
4. **锁屏风险**：`InteractiveToken` 计划任务只在用户已登录且会话活动时才可运行；若会话被锁，任务可能排队或失败。本次无法验证锁屏行为（不允许锁用户的屏）。
5. 内存余量小：若同时开 Steam + 游戏，建议先确认空闲内存（探查时 1.4–1.8 GB）；可以建议用户关闭部分前台应用，或至少先只起 Steam 观察。不要重启、不要动系统设置。
6. 调试器 / 运行期取值所需的高权限：Session 1 的 High 令牌子进程可以直接 `Start-Process` 起 x64dbg 等工具；`SeDebugPrivilege` 在 SSH 的 Session 0 令牌里是 Enabled，但会话隔离限制仍然只有 Session 1 内的进程能操作桌面窗口。是否能让 x64dbg 以管理员身份调试游戏（需要提权启动子进程）未测试。

## 7. 清理与环境状态

- 已删除计划任务 `R52-WinRT-Probe`、`R52-WinRT-ProbeElev`，以及助手临时任务 `R52-WinRT-Task-042218`；`Get-ScheduledTask` 过滤 `R52-WinRT*` 结果为空。
- 已结束探针启动的记事本进程；`notepad/steam/AoE2DE/x64dbg` 进程均为 none。
- Windows 工作区 `.tmp` 里的脚本与结果文件按"不删 Windows 文件"的约定保留（`r52winrt_*`），可复用。
- Mac 侧只写了 `playback/game-ui/work/r52/winrt/` 下的 `scripts/`、`evidence/`、`REPORT.md`、`SUMMARY-TO-LEAD.md`；未碰 `.git`。

## 8. 证据清单（`playback/game-ui/work/r52/winrt/evidence/`）

| 文件 | 内容 |
|---|---|
| `baseline.txt` | SSH Session 0 基线：身份/组/特权、会话、进程、OS/内存/磁盘、WTS 状态、已有计划任务、工具存在性 |
| `session_from_ssh0.txt` / `ssh0_result.txt` | Session 0 探针输出（窗口站 Service-…，1024×768，截屏 HANDLE_INVALID） |
| `interactive_result.txt` / `interactive_medium_result.txt` | 交互任务（/IT，Medium 令牌）探针输出：Session 1、WinSta0\Default、1920×1080、可见窗口、截屏成功 |
| `interactive_screen.png` | 交互会话真实全屏截图（1920×1080） |
| `interactive2_result.txt` | 第二次探针：/IT 令牌的 Medium 完整性、WinForms 建窗成功、GPU/音频/屏幕、子进程 SessionId=1、steam/game 文件大小、无 steam/game 进程 |
| `interactive2_elevated_result.txt` | `-RunLevel Highest` 令牌探针：High 完整性、Form 建窗成功、子进程 Session 1 |
| `launch_result.txt` + `persist_check.txt` | Session 1 启动记事本并退出任务；随后进程仍在 Session 1 |
| `task.xml`、`schtasks_create.txt`、`schtasks_run.txt`、`elevated_register.txt`、`elevated_check.txt` | 计划任务 XML（InteractiveToken）、创建/触发/查询输出 |
| `cleanup_tasks.txt`、`cleanup_notepad.txt`、`final_check.txt` | 任务删除、记事本结束、最终无残留检查 |
| `helper_test.txt` | `run_in_session1.ps1` 端到端自测（sid=1，admin=True） |

## 9. 复现脚本（Mac 侧 `scripts/`，均已同步到 Windows `.tmp`）

| 脚本 | 用途 |
|---|---|
| `probe_baseline.ps1` | SSH Session 0 只读环境基线 |
| `probe_session.ps1` | 会话/窗口站/窗口枚举/截屏探针（SSH 与交互任务共用，`-Tag` 区分输出） |
| `probe_interactive2.ps1` | 子进程会话、GPU/音频、WinForms 建窗验证 |
| `probe_launch_persist.ps1` | 用记事本验证"任务退出后 GUI 子进程仍在 Session 1" |
| `probe_elevated_task.ps1` / `check_elevated.ps1` | Register-ScheduledTask Highest 验证 |
| `run_in_session1.ps1` | **可复用封装**：注册(Interactive+Highest) → 运行 → 等完成 → 删除任务 |
| `probe_helper_check.ps1` | 封装自测小脚本 |
| `final_check.ps1` | 收尾检查（无残留任务/进程、会话状态） |
