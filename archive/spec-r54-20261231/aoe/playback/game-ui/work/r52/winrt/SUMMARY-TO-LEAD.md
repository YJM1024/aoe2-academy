# R52-winrt 结论摘要（给 Lead）

**结论：可以。SSH（Session 0）可以通过交互式计划任务在 Session 1 交互桌面启动进程，已实测验证；未启动 Steam / 游戏。**

## 已验证的能力（均为实测）

1. 注册并触发"仅交互令牌 + 最高权限"计划任务，任务内进程：`SessionId=1`、`WinSta0\Default`、`UserInteractive=True`、1920×1080、High 完整性（管理员）；`/IT` 方式则是 Medium 完整性、同样 Session 1。
2. `System.Windows.Forms` 的 `CopyFromScreen` 截全屏 PNG 成功（486 KB，1920×1080，画面有真实桌面内容，桌面未锁屏）。
3. 建 WinForms 窗体成功（放在屏幕外，未遮挡桌面）。
4. 任务里 `Start-Process` 的子进程 SessionId=1；任务退出后子进程仍存活（用记事本验证，随后已结束）。
5. 全程无密码提示（用户在交互会话已登录且是管理员）。

## 可复用封装（推荐 Lead 直接调用）

Windows 侧已就位：`E:\dsh_home\workspaces\aoe\.tmp\r52winrt_run_session1.ps1`
Mac 源：`playback/game-ui/work/r52/winrt/scripts/run_in_session1.ps1`

```bash
# 1) 把要在交互桌面跑的脚本 scp 到 Windows .tmp
scp <your.ps1> aoe-win:E:/dsh_home/workspaces/aoe/.tmp/
# 2) 调用封装：注册→触发→等待→自动删任务
ssh aoe-win 'powershell -NoProfile -ExecutionPolicy Bypass -File E:\dsh_home\workspaces\aoe\.tmp\r52winrt_run_session1.ps1 -ScriptPath E:\dsh_home\workspaces\aoe\.tmp\<your.ps1> -ScriptArgs "-OutDir E:\dsh_home\workspaces\aoe\.tmp" -WaitSeconds 20'
```

输出会打印 `REGISTERED/ TASK_STATE_AFTER_WAIT / LastTaskResult / TASK_DELETED`。

手工 schtasks 形态（也验证过；需要管理员——SSH 的 High 令牌可用）：

```cmd
schtasks /Create /TN "R52-WinRT-Probe" /TR "powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File E:\dsh_home\workspaces\aoe\.tmp\<script>.ps1 -OutDir E:\dsh_home\workspaces\aoe\.tmp" /SC ONCE /ST 23:58 /RU "YJM1024\yjm1024" /IT /F
schtasks /Run /TN "R52-WinRT-Probe"
schtasks /Delete /TN "R52-WinRT-Probe" /F
```

## 坑（已踩过）

- `/RU` 必须写 `YJM1024\yjm1024`，只写 `yjm1024` 报 `(40,4):UserId`。
- `/IT` 与 `/NP` 不能同用。
- **不要** `schtasks /Change /TR` 改已有任务：会弹 `Please enter the run as password for YJM1024:` 并卡住；要换命令就 `/Create ... /F` 重建。
- `quser`/`qwinsta`/`query.exe`/`tscon.exe` 在本机不存在；状态用 WTS API + `Get-Process` SessionId。
- PsExec 未找到，未使用；没动 explorer 令牌、没改任何系统配置。

## 环境事实（2026-12-29 04:18–04:22）

- Windows 11 Home 10.0.26300 x64，16 逻辑核，内存 15.74 GB（探查时可用 1.4–1.8 GB，偏紧）。
- 磁盘可用：C 14.4 GB、D 37.1 GB、E 10.0 GB。
- 桌面 1920×1080 @60Hz，缩放 100%（LOGPIXELS=96）；Intel UHD + RTX 3060 Laptop；音频设备 OK。
- 用户 YJM1024 已登录，Session 1 状态 WTSActive（解锁、有多个前台窗口：ChatGPT 前台、Chrome、DeepSeek Harness、dsh-pet 桌宠等），explorer pid 13512。
- Steam 和游戏文件都在（`E:\Steam\steam.exe`、`E:\Steam\steamapps\common\AoE2DE\AoE2DE_s.exe`），当前无 steam/游戏进程；RenderDoc 未装；x64dbg 在 `tooling\x64dbg\release\x64\x64dbg.exe`。

## 正式启动游戏的注意事项（Lead 另派时）

- 用 `run_in_session1.ps1` 跑一个启动脚本：先 `Start-Process E:\Steam\steam.exe`，等 Steam 起来后再起 `AoE2DE_s.exe`。Steam 是否已登录/能自动进库页未验证（本次没启动）。
- 截屏是整屏 GDI，抓的是当前显示内容：用户桌面现在 ChatGPT 在前台、dsh-pet 可能置顶；游戏起来后需要把游戏窗口置前/全屏，否则截到的是别的窗口。本次未做任何输入注入。
- 锁屏时 `InteractiveToken` 任务可能不能运行（未验证，不允许锁用户的屏）。
- 内存余量小，Steam+游戏同开前留意可用内存。
- x64dbg 若需要以管理员身份调起游戏：Session 1 的 High 令牌子进程直接 `Start-Process` 即可以管理员运行；未测试实际调试。

## 清理

- 计划任务 `R52-WinRT-Probe`、`R52-WinRT-ProbeElev`、`R52-WinRT-Task-042218` 均已删除（`R52-WinRT*` 为空）；探针记事本进程已结束；无 steam/游戏/x64dbg 进程。
- 未启动 Steam / 游戏；未安装软件；未改系统配置；未重启；未碰 .git。
- Windows `.tmp` 的 `r52winrt_*` 文件按"不删 Windows 文件"保留；Mac 侧目录 `playback/game-ui/work/r52/winrt/` 含 `REPORT.md`、`SUMMARY-TO-LEAD.md`、`scripts/`、`evidence/`。
