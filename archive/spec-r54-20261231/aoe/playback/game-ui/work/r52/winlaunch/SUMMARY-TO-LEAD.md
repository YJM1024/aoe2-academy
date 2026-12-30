# R52-winlaunch 摘要（给 Lead）

**状态：04:33 按用户叫停停止；停止前已实测到原版游戏主菜单，未进入回放。停止后未再操作 Windows。**

## 停在哪一步

- 04:26 在 Session 1 启动 Steam（登录配置为自动登录，未出现登录界面、未要密码）。
- 04:29 通过 `steam -applaunch 813780 -replay "<录像路径>"` 启动游戏；游戏进程命令行确认带上了 `-replay <路径>`。
- 04:31 把游戏窗口置前后截到原版《帝国时代 II：决定版》简体中文主菜单（版本 101.103.57257.0）；04:32 再次确认仍在主菜单。
- **游戏走完片头后直接进主菜单，日志里没有回放加载记录**；`-replay` 开关是否被游戏识别、以及是否必须走界面入口，原因尚未确认。未做任何键鼠输入注入。
- 04:33 用户叫停；Lead 结束了 AoE2DE_s 与 steam 进程。

## 停止时的进程/脚本/窗口状态（04:34:05 复核）

- 我方启动的 Game、Steam 进程均已不在（Lead 已结束）。FreeMB=3446。
- 我方启动的所有会话任务均已结束并注销；遗留的 `R52-WinLaunch-Steam`、`R52-WinLaunch-Game` 已于 04:33–04:34 手动 Unregister。
- 我方脚本均已退出，无后台脚本在运行；未关闭、未改动用户任何程序；未装软件、未改系统配置。

## 截图（Mac 可直接 read_image，`playback/game-ui/work/r52/winlaunch/shots/`）

- `shot-043121-aoeact.png`：**关键**，置前成功后的原版游戏主菜单（简体中文）。
- `shot-043216-aoecheck2.png`：04:32 复核仍在主菜单。
- `shot-003-steam-t30.png`、`shot-004-steam-t45.png`、`shot-042956-game-t30.png`、`shot-043011-game-t45.png`、`shot-043027-game-t60.png`：置前前的整屏（前台是用户的 ChatGPT 窗口，Steam 界面未出现在前台）。
- `shot-043126-game-t120.png`、`shot-042809-steamfwd.png`：其他过程截屏。
- `run.log`：完整日志。

## 复用要点

- Session 1 启动、置前、截屏的脚本都在 `scripts/`（`launch_steam.ps1`、`launch_game.ps1`、`activate_and_shot.ps1`）；封装沿用 `..\winrt\scripts\run_in_session1.ps1`。
- 游戏稳定后工作集约 2.0–2.4 GB，系统剩余可用内存约 0.8–1.0 GB，可运行但偏紧。
- 桌宠 dsh-pet 的悬浮层会叠在游戏画面右侧，后续截图需注意。
- 完整细节见同目录 `REPORT.md`。
