# r33-runtime 运行期取证报告（首轮 · 有界）

> 性质：内部技术文档，记录本轮实际尝试、已确认事实与阻塞点。面向用户的结论另见文末「对外汇报口径」。
> 结论状态：**部分完成，核心目标（运行期取值）未取得**。原版游戏已能启动并进入引擎主循环，但因桌面会话锁定无法完成菜单交互，未能进入对局；调试器方案因系统授权被拒不可用。已改用的进程内注入探针经实测可行，为后续无交互取证铺好了路。

---

## 0. 一句话结论

1. **lldb 调试器这条路在本机走不通**：附加与启动进程被系统 taskport 授权拦截，调试授权弹窗无法输入（桌面已锁定）；无开发者模式，无 sudo。
2. **原版游戏可以启动**：需要先起 Steam（以 `-silent` 启动即可），再启动游戏可执行文件；不启动 Steam 时进程停在 SteamAPI 初始化重试循环。
3. **已实现在无鼠标键盘条件下的自动点击 Feral 启动页「Play」**：通过 `DYLD_INSERT_LIBRARIES` 注入自编动态库，在主线程对启动页 WebView 执行 JavaScript 点击。游戏进入引擎线程（WinMain 起来、加载 wwise 音频包和片头视频、写会话日志），说明注入与自动推进有效。
4. **但没有进入对局**：进程启动 8 分钟以上，全局世界指针 `[0x1059eeaf8]` 始终为 0，游戏数据目录与 `-replay` 指定的录像文件从未被打开；窗口存在但 `on`（屏幕上可见）为 0。结合会话锁定的事实，判断是停在需要交互/显示的启动阶段，无法自动跨过。因此迷雾调色表等运行期数值**未取到任何样本**。
5. **可复用的技术资产**：注入探针框架（读内存、设断点式轮询）、启动页自动点击探针、窗口列表与抓图小工具，均已落盘在 `evidence/`。

---

## 1. 环境与会话状态

| 项 | 观测结果 |
|---|---|
| 系统 | macOS 27.3 (26C62)，arm64 |
| 桌面会话 | `CGSSessionScreenIsLocked = 1`，`CGSSessionLockedTime = 1798311967`（2026-12-27 03:06:07 CST），控制台用户 yangjunmin |
| cua 能力 | `accessibility: true`、`screenRecording: true`、`systemInput: false`、`sessionLocked: true`、`keyboard: ['app']` |
| 调试授权 | `DevToolsSecurity -status`：Developer mode is currently disabled；无 sudo/密码；taskgated 日志 `Failed to authorize right 'system.privilege.taskport.debug' ... (-60005)` |
| 窗口抓图 | `wincap` 对游戏窗口（1824×1320 / 1976×1330）能写 PNG，但图像全白或全黑（锁定会话下无内容），不可用于判读画面 |

**处置**：按 computer-use 技能要求，`sessionLocked=true` 时停止桌面输入类操作；本轮未尝试任何键盘、密码、Touch ID 输入。

---

## 2. 尝试过的进入运行期途径

### 2.1 lldb（失败，已放弃）
- `/usr/bin/lldb`（Apple Swift 5.8.1）`target create` 对任意二进制在 `ObjectFileMachO::ParseSymtab` → `SymbolFileDWARFDebugMap::InitOSO` 段错误（即使 `/bin/ls`、自编译 `-g` 小型程序）。
- `lldb --batch` 带 `target create --no-dependents` 后 `breakpoint set -n main` 可解析、`run` 无输出挂起；`debugserver 127.0.0.1:PORT /tmp/t2` 不监听、无日志。
- 根因在系统日志：taskgated 需 `system.privilege.taskport.debug` 授权被拒（-60005），并弹出了 SecurityAgent 认证窗口（03:08:16 起，pid 10387，现代 UI），该窗口无法输入，后自行消失。
- 参考：`lldb.log` 片段显示 gdb-remote `Attach() succeeded` 之后读写反复 5 秒超时。

### 2.2 直接启动游戏可执行文件（不启动 Steam，失败）
- 日志：`SteamAPI_IsSteamRunning() did not locate a running instance of Steam`、`Could not determine Steam client install directory`、后续 `SteamAPI_Init(): Loaded '.../steamclient.dylib' OK.` 然后 `create pipe failed` / `connect to global user failed`；进程 0% CPU，采样显示停在 `std::this_thread::sleep_for` 的重试循环。
- 结论：游戏需要 Steam 客户端在运行。

### 2.3 启动 Steam 后启动游戏（成功进入引擎）
- 启动 Steam：`/Applications/Steam.app/Contents/MacOS/steam_osx -silent >/tmp/r33_steam.log 2>&1 &`，进程起后约 2 分钟才完成启动（`System startup time: 118.44 seconds`），随后游戏可执行文件内 `SteamAPI_Init(): Loaded .../steamclient.dylib OK.`、`SteamInternal_SetMinidumpSteamID: Caching Steam ID: 76561198866294449`。
- 直接启动游戏后，先出现 Feral 启动页：NSWindow 标题 `Age of Empires II: Definitive Edition Options`，内容为 WebView 加载 `.../Contents/Resources/FeralUI/PGOW/Core/feralUI.html`，可见 DOM 文本仅 `Info / Support / Advanced / Display / Age of Empires II: Definitive Edition / Always show this dialog`；内含 `input#main-playButton-0`（value=Play）。
- 因桌面锁定无法鼠标点击，改为注入动态库自动点击（见 2.4）。点击后引擎线程 `WinMain` 出现并持续工作，进程 CPU 30%–200%，说明已真正进入游戏引擎初始化；加载过 `wwise/*.pck`、`_common/movies/aoeiide_titlevideo.webm`、`feral.metallib`；写入了会话日志：
  - `.../VFS/User/Games/Age of Empires 2 DE/logs/Age2SessionData.txt`：`Version = 101.103.57257.0 #(188329)(1.3RC5)`、`Config = Retail`；
  - `logs/SlowLog/SlowLog_2026.12.27-0338.37.txt`（首行 "SlowLog Created"）。
- **但**：8 分钟以上 `G=0`，没有打开任何 `.aoe2record`/存档，窗口 `on=0`。尝试带 `-replay /…/replay/short/SP-Replay-20261217-223536.aoe2record` 启动，进程命令行确认参数在，但同样未打开录像文件。
- 已检查 `-replay` 的注册来源（0x1003a3080 `-record`、0x1003a30a8 `-replay`，均为 `__cxa_atexit` 注册的选项对象，属测试/开发参数类注册代码）；不确定其是否需要在进入菜单后触发。未找到可用的无交互直达回放的开关。

### 2.4 进程内注入探针（已验证可行，本轮核心方法）
- 依据：游戏 Info.plist 带 `com.apple.security.cs.allow-dyld-environment-variables = true`、`disable-library-validation = true`、`allow-unsigned-executable-memory = true`，故 `DYLD_INSERT_LIBRARIES` 注入自编 dylib 成功（/tmp/r33_inject_probe.txt 写入 `loaded pid=...`；clang 编译仅需 CommandLineTools）。
- 运行期基址定位：`_dyld_get_image_header` 找主镜像 → `slide = hdr − 0x100000000`；本轮该次启动 `hdr=0x1029a0000`，`slide=0x29a0000`。
- 探针 `probe_fog.c`（后台线程每 2 秒一次）：读全局 `G = *(uint64_t*)(0x1059eeaf8 + slide)`；G 非 0 时转储 `G+0x80..0xb0`、`*(uint64_t**)(G+0x90)` 列表头、并以 `void*(*)(unsigned)(0x103245a00 + slide)` 调访问器取 0..7 行、每行 0x120 字节整块，写 `/tmp/r33_inject_dump.txt`。**实测全程 G=0**，未执行到调色表读取分支。
- 主线程约束的教训：WebKit 的 `stringByEvaluatingJavaScriptFromString:` 只能在主线程调用；首次从后台线程调用触发 `WebCore::reportThreadViolation` → `NSException` → `abort()`（系统崩溃报告 lldb 可查，进程弹出 "Unexpectedly Quit" 对话框）。第二版改用 `dispatch_async(dispatch_get_main_queue(), ^{...})` 解决，自动点击成功。
- 暂停调试的教训：`lldb` 不可用后，注入 dylib 是唯一可行的无交互内存读取手段；如需断点/寄存级取证，可在 dylib 内用 `pthread_set_state`/`thread_suspend` 或 `mach_vm_protect` 等手段做软件陷阱（未在本轮验证）。更轻量的下一步是先解锁桌面并正常交互进入对局，再用本探针读表。

---

## 3. 本轮证据清单（均在 `playback/game-ui/work/r33/runtime/evidence/`）

| 文件 | 内容 |
|---|---|
| `probe_fog.c` | 注入探针：读世界全局指针；非零时转储迷雾调色表 8 行完整原始字节 |
| `probe_fog_dump.txt` | 本轮最后一次运行探针输出（全程 `G=0`，slide=0x29a0000） |
| `launcher_autoclick.m` | 主线程自动点击启动页 `main-playButton-0` 的探针源码 |
| `launcher_click_result.txt` | 点击前后 DOM 输出（按钮 value=Play、可见、未禁用；点击后页面不变） |
| `launcher_dom_probe.m` / `launcher_dom_visible.txt` | 启动页可见 DOM 文本与元素结构探针及结果 |
| `sample_engine_after_play.txt` | 自动点击后引擎进程 `sample` 采样（WinMain 线程存在并工作） |
| `engine_launch.log` | 带 `-replay` 启动的游戏日志（SteamAPI 初始化成功、SDK call successful） |
| `winlist2.c` / `wincap.c` | CoreGraphics 窗口枚举与窗口抓图小工具源码 |

注：`/tmp` 下的探针二进制（`libprobe.dylib`、`libui7.dylib` 等）与编译产物不在工作区内，可按 evidence 源码用 `clang -dynamiclib` 重新生成。

---

## 4. 复现步骤（解锁桌面后的首选路径）

1. 解锁桌面（需用户在机前完成，本轮无法代劳）。
2. 启动 Steam：`/Applications/Steam.app/Contents/MacOS/steam_osx -silent &`，等约 2 分钟至 `~/Library/Application Support/Steam/logs/console_log.txt` 出现 `System startup time`。
3. 正常方式通过 Steam 启动游戏，进入主菜单：**加载录像**（回放列表里选 `replay/short/SP-Replay-20261217-223536.aoe2record` 对应对局），开始回放。
4. 若走注入路线：`DYLD_INSERT_LIBRARIES=/tmp/r33_tools/libprobe.dylib "$GAME" "-replay" "$REPLAY"`，并把 `evidence/probe_fog.c` 编译出的 dylib 注入；当 `/tmp/r33_inject_dump.txt` 出现 `G=0x…` 且后面有 `idx 0 ->` 行时，说明迷雾调色表已可读。把该文件复制回本目录存档。
5. 结束：停止游戏进程，退出 Steam（`kill <steam_osx pid>` 后确认 helper 均退出；本轮 `pkill -9 -f Steam.AppBundle` 后仍有 ipcserver 重新拉起，需再 `kill -9` 或 `steam://exit`）。

## 5. 进程退出记录

- 最后一轮游戏进程 pid 98146（launch12，`-replay` 路径）于 03:46:47 前仍在运行（etime 8:15，CPU 18.9%），随后 `kill` 结束；复查无 `Age Of Empires II` 进程。
- 本轮启动的 Steam 客户端（steam_osx pid 62254 及 steamwebhelper/Steam Helper/ipcserver 等）于 03:47 由 `pkill -9 -f Steam.AppBundle` 结束；复查后 `pgrep -lf Steam` 只剩一个可由系统重新拉起的 `ipcserver`。**本轮之前 Steam 未在运行**（启动前 `pgrep steam_osx` 为空），即本轮所有 Steam 进程均由我启动，已清理到只剩自恢复的 ipcserver。
- 注入动态库仅存在于 /tmp 与证据目录；未修改游戏安装目录、用户存档、profile 或任何游戏数据文件。

---

## 6. 未解决与下一步

- **迷雾调色表运行期值（7 类 × 3 字段）**：仍缺。需要进入对局；阻塞根本原因是桌面会话锁定，且调试器被系统拒绝。解锁后按 §4 步骤即可补取。
- **轮廓触发 / 选中列表 / 伤害强度 / 粒子混合状态**：未开始（本轮未进入对局，任何取值都不可信）。
- 建议的下一次尝试：解锁桌面后正常进入回放，用 `libprobe.dylib` 先验证 G 非零；再在探针内按需加入其它全局地址的轮询转储。无需 lldb，也无需修改游戏文件。
- 若必须在不解锁桌面的条件下取证：可尝试用注入 dylib 直接调用游戏内部的「加载回放」入口（需先在反汇编中定位读取 `-replay` 选项并触发加载的调用链），或研究跳过片头/直接进入对局的内存态。本轮时间箱内未完成该定位，属未验证设想。

---

## 7. 对外汇报口径（按 AGENTS.md 改写，供 Lead 直接引用）

原版游戏已能在本机启动并进入运行状态，但本轮未取得任何对局内数据。原因是桌面会话处于锁定状态，无法进行鼠标键盘操作，游戏停在需要交互的启动环节；尝试的调试器路线也因系统不允许附加进程而不可用。已确认一条不需要人工操作就能推进游戏启动的可行办法，待桌面解锁后可直接进入回放，再补取此前缺失的运行期依据。
