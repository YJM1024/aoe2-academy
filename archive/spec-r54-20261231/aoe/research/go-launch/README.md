# 纯 Go 启动与重启引擎可行性研究

研究对象是 `E:\dsh_home\workspaces\aoe\client` 中的冻结版 Go 客户端（`client\bin\gocade.exe`，SHA-256 `3e01cd8395a683db0307af12a983322f548c0de52cfc2eba8b051f5fc16cb7a7`，冻结声明 12:52:53Z）以及一个不修改 `client\` 的研究候选集成。全部证据、原型与候选源码位于 `E:\dsh_home\workspaces\aoe\research\go-launch\` 和 `E:\dsh_home\workspaces\aoe\.tmp\go-launch\`；本次研究没有修改 `client\`、`capture-go\`、`verification\`、`rpc-analysis\` 或安装目录，没有删除或移动既有文件，没有运行 Capture Age，没有运行长完整回放。

## 1. 结论

当前 `--engine launch/restart` 失败的主要原因是运行环境，Go 实现层面的问题属于次要原因。DSH 工作区目录带 Windows 低完整性标签（Low Mandatory Level），工作区内的 `gocade.exe` 启动后继承 Low 完整性令牌（integrity token，Windows 用它限制进程能访问哪些对象）。Low 进程只能看到同级或更低级的进程，无法与 Medium 完整性的 Steam 主进程做单实例 IPC（进程间通信），因此由它拉起的 `steam.exe` 和 `cmd.exe` 都变成卡住的孤立进程。宿主 PowerShell 运行在 Medium 完整性，同一句 `cmd.exe /c start "" steam://rungameid/813780` 可以到达 Steam 主进程。这一因果链已用同一二进制的对照实验确认：工作区副本为 Low，Toolhelp 只看到 28 个进程；`%TEMP%` 副本为 Medium，Toolhelp 看到 407 个进程；给 `%TEMP%` 副本加上 Low 标签后，Toolhelp 回落到 28 个进程，令牌变为 Low。

纯 Go 可以替代 `tasklist`、`netstat`、`taskkill`、`cmd.exe` 与 `rundll32.exe`。本次动态窗口已经实测了两条路线。工作区 Low 副本先用 `GetExtendedTcpTable` 拿到 4341 监听者 PID 13116，再用 `OpenProcess(PROCESS_TERMINATE|...)` 加 `TerminateProcess` 在 562 毫秒内停掉了真实引擎，端口随即关闭。同一个 Low 副本调用 `ShellExecuteExW` 打开 Steam URL 时，shell 调用返回成功并给出 handler PID 150700，但 handler 在 6 秒内没有退出，也没有产生 4341 监听者或 Steam 日志的 `ExecuteSteamURL`；原型按超时清理了这个自己拉起的 helper。这说明**纯 Go 无法绕过 Low 到 Medium 的完整性边界**：Low 进程拉起的 Steam handler 仍然无法触达 Medium 的 Steam 主进程。把候选 `gocade` 复制到 `%TEMP%` 的 Medium 目录后，一条位置参数命令在 65 秒内完成了 ShellExecuteExW 启动、4341 等待、mTLS Info 就绪、Oracle/LoadGame/Frames 短采集与 `smoke_duration` 受控结束，退出码为 0。因此，`--engine launch` 的成立前提是 `gocade.exe` 以 Medium 完整性运行，且机器上已安装并登录了 Steam 客户端。

推荐把“一个 Go 命令完成附着或启动、再完成 mTLS 采集”作为产品形态，同时把启动能力做成真正的纯 Go 实现（`golang.org/x/sys/windows`，不依赖外部辅助进程），并修复部署边界：发布二进制必须放在普通目录运行，不能直接从带 Low 标签的工作区目录运行。仅就当前 DSH 子代理环境而言，最稳妥的支持路径仍然是“宿主 PowerShell 启动、`gocade --engine attach` 附着”；`client\bin\gocade.exe` 目前只有旧的 `cmd start`、`tasklist`、`taskkill` 启动代码，**它自身尚未具备纯 Go 启动能力**。本报告第 6 节给出一个候选集成构建（`gocade-candidate.exe`），它把纯 Go 引擎驱动装进同一个 `gocade` 程序并保留原采集/校验代码。动态窗口验证了候选构建在 Medium 副本下用一条命令完成自动启动与短采集，也验证了冻结二进制从 Medium 副本附着采集。候选构建不是冻结交付二进制，不能拿它替代签收对象；冻结二进制要实现“一条命令自行启动”，还需要把第 5 节的改动合入并重新发布。

## 2. 证据与根因

### 2.1 原有失败记录与 A/B 对照

现有失败证据来自 task-6 的独立验收，task-10、task-12、task-14 的复验没有重新执行启动测试，只在报告中沿用“本环境失败、非沙箱未验证”的结论。准确位置如下：

- `E:\dsh_home\workspaces\aoe\verification\acceptance.md:186-203`（第 5 节）：`--engine restart` 失败于 `taskkill` 看不到 `AoE2DE_s.exe`，`--engine launch` 中 `cmd start` 与 `rundll32` 都没有产生引擎；同节记录宿主 A/B 成功。
- `E:\dsh_home\workspaces\aoe\verification\engine-restart-test.console.log` 与 `E:\dsh_home\workspaces\aoe\verification\engine-launch-test.console.log`：两次失败的原始控制台日志；重启测试在 21.3 秒后报 `process "AoE2DE_s.exe" not found`，启动测试在 56.4 秒后报 `no AoE2DE_s.exe process appeared within 30s`。
- `E:\dsh_home\workspaces\aoe\verification\evidence-environment.txt:43-49`：宿主 `Get-Process` 为 396 个进程时，Go 的 `tasklist` 只报 29 个；两个由 Go 启动路径产生的 `steam.exe` 子进程（PID 52880、505520）命令行都是 `"E:\Steam\steam.exe" -- "steam://rungameid/813780"`，卡在子进程侧；Steam 主进程是 PID 569980，命令行 `"E:\Steam\steam.exe" -silent`。
- `E:\dsh_home\workspaces\aoe\verification\host-cmd-start-ab-test.log:2-9`：宿主停止旧引擎后，09:18:59.848Z 直接执行同一条 `cmd.exe /c "start "" steam://rungameid/813780"`，09:19:00.073Z 返回 0，09:19:27.594Z 观察到新监听 PID 530836。
- `E:\Steam\logs\console_log.txt:4620,4633,4647,4660`：17:12:53 与 17:19:00 的 `ExecuteSteamURL`、对应游戏进程添加记录；17:11:38 与 17:12:03 的两次 Go 启动尝试没有对应 `ExecuteSteamURL`。`E:\Steam\logs\console_log.txt:4591-4660` 覆盖了 17:03 到 17:19 的完整对照窗口。

这组证据说明命令字符串在宿主上下文有效、在 Go 子进程上下文无效，但 task-6 当时没有给出“为什么同一条命令会不同”的机制。task-10、task-12 没有重试该路径，`verification\acceptance-3.md:207,229` 与 `verification\acceptance-4.md:160,168` 只是把状态保持为“未验证、非范围排除项”。task-14 的最终报告 `verification\acceptance-5.md:240` 同样保留该状态。本报告补上的正是机制部分。

### 2.2 新实验：Low 完整性标签是决定性变量

本次研究在 task-14 复验使用引擎期间只做无副作用的读取和探测，没有停止或启动引擎。为了确认根因，按“先观察、再因果验证”的顺序做了以下实验，原始输出保存在 `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\`。

| 实验 | 对象与方式 | 结果 | 证据文件 |
|---|---|---|---|
| 进程枚举对照 | 同一时刻宿主 `tasklist` 与 `Get-Process`；冻结版 `gocade-repro ps`；自写原型 `golaunch enum` | 宿主 407–423 个；冻结版 `gocade` 的 `tasklist` 子进程 29–33 个；工作区内的原型 Toolhelp 28–31 个、EnumProcesses 同样 28–31 个；`%TEMP%` 副本 Toolhelp 407–415 个 | `evidence\host-vs-sandbox-counts.txt`、`evidence\enum-7-workspace-final.json`、`evidence\enum-8-temp-final.json`、`evidence\enum-3-workspace-tokenjob.json`、`evidence\enum-4-temp-tokenjob.json` |
| 令牌与作业 | 原型调用 `GetTokenInformation` 读取当前令牌；`IsProcessInJob`；`QueryInformationJobObject` 读作业进程列表 | 工作区副本完整性级别 `Low`（SID `S-1-16-4096`），`has_restrictions=true`，`token_restricted=false`，`is_appcontainer=false`，作业内 3 个 PID；`%TEMP%` 副本 `Medium`（SID `S-1-16-8192`），其余字段相同，作业内同样 3 个 PID | `evidence\enum-7-workspace-final.json`、`evidence\enum-8-temp-final.json` |
| 文件标签 | `icacls` 查看工作区、冻结 `gocade.exe`、原型与 `%TEMP%` 副本 | 工作区目录为 `Mandatory Label\Low Mandatory Level:(OI)(CI)(NW)`；工作区内文件继承 `Low Mandatory Level:(I)(NW)`；`%TEMP%` 副本无 Mandatory Label 行 | `evidence\host-vs-sandbox-counts.txt`、`evidence\icacls-labels.txt` |
| 因果验证 | 同一 `golaunch.exe` 复制到 `%TEMP%`，先运行，再执行 `icacls ... /setintegritylevel Low` 后运行 | 加标签前：Medium，Toolhelp 411、EnumProcesses 411；加标签后：Low，Toolhelp 28、EnumProcesses 28 | `evidence\tmp-low-before.json`、`evidence\tmp-low-after.json` |
| 直接系统调用能力 | 工作区 Low 原型调 `CreateToolhelp32Snapshot`、`EnumProcesses`、`GetExtendedTcpTable`；并对引擎、Steam、Explorer、自身做 `OpenProcess` 探测（只打开并关闭句柄） | Toolhelp 与 EnumProcesses 都只有 28–31，无法看到 Medium 的引擎与 Steam；TCP 表仍看到 4341 监听者 PID 13116 以及正在采集的 `gocade-repro` 连接；对引擎 PID 的 `PROCESS_QUERY_LIMITED_INFORMATION`、`SYNCHRONIZE`、`PROCESS_TERMINATE` 及其组合全部打开成功；对 Steam 569980、Explorer 12832 同样成功 | `evidence\enum-5-lowil-probes.json`、`evidence\enum-7-workspace-final.json`、`evidence\host-vs-sandbox-counts.txt` |
| 机制自检 | 工作区 Low 原型运行 `selftest`：CreateProcess 隐藏 `cmd /d /c exit 7`；ShellExecuteExW 隐藏 `cmd /d /c exit 0`；CreateProcess 一个隐藏 `ping` 子进程后用 `OpenProcess+TerminateProcess+WaitForSingleObject+GetExitCodeProcess` 结束它 | 全部通过：退出码 7、退出码 0、终止后退出码 1 且 Toolhelp 中 PID 消失 | `evidence\selftest-2-workspace-lowil.json`、`evidence\go-test.log`、`evidence\go-vet.log` |
| 路径解析 | `golaunch resolve` 读取注册表 `HKCU\Software\Valve\Steam` 的 `SteamExe` | 解析到 `e:\steam\steam.exe`，并推导出 `e:\steam\steamapps\common\AoE2DE\AoE2DE_s.exe`；未启动 Steam | `evidence\resolve-1.json` |

结论性事实是：进程可见性、`OpenProcess` 权限和子进程行为都随**映像文件的完整性标签**变化，与使用 `tasklist` 还是直接 Toolhelp 无关。工作区根目录 `E:\dsh_home\workspaces\aoe` 的 Low 标签通过继承覆盖了其中所有新文件，`client\bin\gocade.exe` 本身也是 Low 标签。一个 Medium 的 PowerShell 启动工作区里的 exe 时，Windows 会按可执行文件的低完整性标签把新进程令牌降到 Low；这解释了为什么“宿主 PowerShell 的 cmd 成功、Go 的 cmd 失败”，也解释了为什么 `gocade ps` 的 `tasklist_process_count` 在不同次运行间是 29 到 33。

作业对象不是这里的区分因素：Low 与 Medium 两个副本都在作业中，作业内 PID 数都是 3。AppContainer 与受限令牌也不是：两者 `is_appcontainer=false`、`is_token_restricted=false`。决定差异的是完整性级别。

### 2.3 根因判断：环境限制为主，实现缺陷为辅

环境限制部分已经可以下结论。Low 完整性进程的 Toolhelp 视图不包含 Medium 的 `steam.exe`、`AoE2DE_s.exe`、`explorer.exe`，也无法与 Medium 的 Steam 主进程完成需要写权限的 IPC。任务背景中的“Go 子进程 tasklist 只看到 29–31 个、宿主 396 个”与本次“Low 28–31 个、Medium 407–415 个”是同一现象在不同时刻的读数。宿主 PowerShell 的 A/B 成功不能证明 Go 代码路径本身有问题，只能证明 Medium 上下文可用。

实现缺陷部分与任务背景的判断略有不同：Go 代码在 `--engine launch/restart` 上确实存在独立于沙箱的可靠性与可维护性问题，即使放到 Medium 上下文也值得修复。

| 现有实现问题 | 位置 | 后果 |
|---|---|---|
| 进程枚举、停止、启动全部依赖外部程序：`tasklist`、`netstat`、`taskkill`、`cmd.exe`、`rundll32.exe` | `E:\dsh_home\workspaces\aoe\client\internal\engine\engine.go:27-35,37-65,143-196,198-257` | 每一层子进程都可能继承不同的令牌/作业环境；错误信息停在“找不到进程”或“没出现进程”，没有暴露完整性级别与权限事实 |
| 用 `WaitForGameProcesses(25s)` 作为启动成功的前置条件 | `client\internal\session\session.go:956-966` | Low 上下文下即使引擎已启动也无法通过该条件；Medium 下也会因启动慢而误判，并在 25 秒后重复触发 `rundll32`，可能造成重复实例 |
| 启动回退路径可能在 `cmd start` 成功但进程出现较慢时再次触发 URL | `session.go:956-966` 与 `engine.go:237-248` 叠加 | 可能两次拉起 Steam 或产生多余 `steam.exe` 进程；本次失败日志中 17:11:38 与 17:12:03 两个 stray 进程就是这两次触发 |
| `--engine launch` 在目标可达时直接走 attach | `session.go:988-997` | 参数语义与名称不一致；文档已说明，但用户容易误解 |
| 就绪判据只有 TCP 连接加固定 `PostListenDelay=2s` | `session.go:969-975,1023-1026`、`engine.go:273-282` | TCP 已监听但 gRPC/mTLS 尚未可用时会过早调用 Info；`--engine launch` 没有用 Info 成功来判定真正就绪 |
| `restart` 对端口未关闭只记 warning，再 sleep 2 秒继续 | `session.go:1008-1012` | 旧监听若未释放，后续 `WaitForTarget` 可能把旧端口当成新引擎；重启用旧 PID 风险未消除 |
| `StopMethod` 在 session 中硬编码为 `/IM` 形式的 `taskkill`，即使实际走的是 PID 回退 | `session.go:1003`、`engine.go:208-216` | 清单记录与实际停止方式可能不一致；纯 Go 重写后可如实记录 |
| 预检只覆盖 `tasklist` 可见的 Capture Age 与游戏进程，端口固定写死 4341 | `session.go:832-878`、`engine.go:101,143-177` | Low 上下文看不到未连接 4341 的 Capture Age；`--target` 改为其他端口时预检与真正目标不一致 |

需要再次强调边界：上述实现问题可以解释启动慢、重复触发、就绪误判与 `restart` 的失败，**不能解释为什么宿主同一命令成功而 Go 子进程失败**。后者由 Low 标签解释，并且纯 Go 重写无法在 Low 进程内部消除它。

### 2.4 为什么“纯 Go 停止”在 Low 沙箱内仍然可行

`OpenProcess` 的访问检查与 Toolhelp 的枚举可见性是两件事。Toolhelp 在 Low 令牌下只返回 Low 或更低完整性的进程，但按已知 PID 打开同用户、Medium 完整性的进程时，本次探测显示 `PROCESS_TERMINATE`、`SYNCHRONIZE`、`PROCESS_QUERY_LIMITED_INFORMATION` 全部成功。引擎 PID 可以从 `GetExtendedTcpTable` 的 4341 监听者行得到；`QueryFullProcessImageNameW` 对已知 PID 也成功返回 `E:\Steam\steamapps\common\AoE2DE\AoE2DE_s.exe`。这意味着新实现可以在终止前校验映像路径，规避 PID 复用，然后调用 `TerminateProcess`，随后以端口关闭和 TCP 表监听者消失作为停止完成判据。

动态窗口已经把这条链路验证到真实引擎。第一次尝试只按名称在 Toolhelp 里找 `AoE2DE_s.exe`，Low 视图为空，`stop` 报告 `nothing_to_stop`，没有触碰引擎；这证明 Low 下只靠名称的纯 Go 停止走不通。原型把 4341 监听者 PID 13116 从 TCP 表并入停止目标后，第二次运行输出 `explicit_pids=[13116]`、`status=stopped`、`port_closed=true`，耗时 562 毫秒；随后宿主视图确认 `AoE2DE_s` 进程数为 0、4341 监听数为 0，Steam 日志在 21:26:44 记录 `Game process removed ... ProcID 13116`。因此，纯 Go 停止必须**同时使用 TCP 表的监听者 PID 与映像路径校验**，名称枚举只适用于 Medium 上下文。

## 3. 现有实现盘点

`client\internal\engine\engine.go` 是唯一的引擎交互层，没有独立平台接口。`client\internal\session\session.go` 的 `prepareEngine` 负责模式选择与生命周期记录，`cmd\gocade\main.go` 负责 CLI 与 `ps` 诊断。

| 能力 | 现有实现 | 关键代码 | 纯 Go 替换对象 |
|---|---|---|---|
| 进程枚举 | 隐藏执行 `tasklist /FO CSV /NH` 并解析 CSV；`GameProcesses` 再把 `netstat` 的 4341 监听者 PID 并入 | `engine.go:27-35,37-112` | `CreateToolhelp32Snapshot` 与 `Process32FirstW/NextW`；`EnumProcesses` 作交叉验证 |
| 端口与连接归属 | 隐藏执行 `netstat -ano -p tcp` 并解析文本 | `engine.go:138-196` | `iphlpapi!GetExtendedTcpTable(AF_INET, TCP_TABLE_OWNER_PID_ALL)`；需要 IPv6 时再查 `AF_INET6` |
| 停止引擎 | `taskkill /F /T /IM AoE2DE_s.exe`，失败后逐 PID 调 `taskkill /F /T /PID` | `engine.go:198-227` | 监听者 PID 或 Toolhelp 精确名匹配，`QueryFullProcessImageNameW` 校验，`OpenProcess` 加 `TerminateProcess`，`WaitForSingleObject` 与端口关闭轮询 |
| 启动引擎 | `cmd.exe /c start "" steam://rungameid/813780`；25 秒后追加 `rundll32.exe url.dll,FileProtocolHandler steam://...` | `engine.go:229-257`、`session.go:947-978` | `ShellExecuteExW("open", steam://rungameid/813780)`；调用失败时回退 `CreateProcessW steam.exe -applaunch 813780` |
| 等待就绪 | 等 `AoE2DE_s.exe` 出现（25 秒），再等 TCP 可连，再固定 sleep 2 秒 | `engine.go:259-282`、`session.go:956-978,1023-1026` | 以 TCP 作为早期信号，以 mTLS `Info` 成功作为真正就绪；删除“必须看到进程”的前置条件 |
| 重启 | `StopGameProcesses`，等端口关闭（失败仅 warning），sleep 2 秒，再走启动 | `session.go:998-1019` | 停止后强制确认端口关闭与监听者消失，再启动；失败即失败，不带病继续 |
| 冲突检查 | `tasklist` 查 Capture Age；`netstat` 查 4341 客户端连接；`tasklist+netstat` 查游戏进程数 | `session.go:832-878` | TCP 表负责连接归属；Medium 下 Toolhelp 补进程；Low 下明确标注可见性不足，不能声称完成了全量 Capture Age 检查 |
| 命令行入口 | `capture --out <dir> --replay <path>`；`--replay` 默认值是硬编码的本机录像路径 | `cmd\gocade\main.go:38,94-115,285-346` | 增加位置参数与 `run` 别名；发布版去掉硬编码默认录像路径，要求显式输入 |

## 4. 纯 Go 方案评估

### 4.1 启动方式对比

三种启动方式都依赖外部 Steam 客户端。游戏由 Steam 启动后监听 4341；纯 Go 负责发出请求、等待与校验，不负责替代 Steam 的授权、登录、更新与 overlay 初始化。

| 方案 | 调用方式 | 本次验证状态 | 优点 | 风险与限制 |
|---|---|---|---|---|
| Steam URL 经 ShellExecuteExW | `ShellExecuteExW(0, "open", "steam://rungameid/813780", ...)`，可带 `SEE_MASK_NOCLOSEPROCESS` 与 `SEE_MASK_FLAG_NO_UI` | API 机制在 Low 下用隐藏 `cmd.exe` 子进程验证通过；对 `steam://` URL 的动态行为未验证 | 与宿主已验证的 `Start-Process 'steam://rungameid/813780'` 走同一 URL 处理路径；不经过 `cmd.exe`；可以直接拿到 handler 进程句柄用于诊断 | ShellExecute 返回成功只表示请求被 shell 接受，不代表引擎启动；Low 上下文拉起的 handler 仍是 Low，预期无法触达 Medium Steam；URL 处理依赖 `steam://` 注册表关联与已运行或可自启的 Steam |
| `CreateProcessW steam.exe -applaunch 813780` | 从注册表解析 `steam.exe`，`CreateProcessW` 传独立参数；用 `WaitForSingleObject` 观察 helper 是否退出 | API 机制已用 `cmd.exe` 验证；Steam 路径解析已验证；`-applaunch` 动态行为未验证 | 不依赖 URL 关联；可通过 `GetExitCodeProcess` 区分“helper 正常退出并转交主进程”与“helper 卡住”；可作为 ShellExecuteExW 调用失败时的回退 | 仍依赖 Steam 单实例 IPC；Steam 未运行时 `-applaunch` 是否先启动客户端再进游戏未验证；卡住的 helper 需要清理，且不能误杀可能是主客户端的进程 |
| 直接 `CreateProcessW AoE2DE_s.exe` | 直接运行游戏 exe，不带 Steam 参数 | 已知不可行：task-3 基线直接 `Start-Process AoE2DE_s.exe` 在 14:07:59 崩溃于 Steam overlay 的 `tier0_s64.dll`，fault offset `0x25a91` | 启动链最短，不经过 Steam URL 解析 | 本机会崩溃；缺少 Steam 注入与授权；即使能运行也可能没有 4341 服务或出现 overlay 问题；原型中默认拒绝，必须显式 `--accept-direct-risk` 才允许执行 |

直接启动的崩溃证据在 `E:\dsh_home\workspaces\aoe\capture-baseline\baseline.md:30,208` 与 `E:\dsh_home\workspaces\aoe\capture-baseline\state\launch.log:2`。该结论只针对本机与本次安装，但足以排除把直接启动作为默认方案。

### 4.2 进程、端口与权限能力对比

| 能力 | 纯 Go 实现 | 本次验证状态 | 说明 |
|---|---|---|---|
| 进程枚举 | `CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS)` 加 `Process32FirstW/NextW`；`psapi!EnumProcesses` | 两种 API 在 Medium 下均看到 407–415 个进程，包含引擎与 Steam；在 Low 下都只看到 28–31 个 | 进程枚举无法突破完整性视图；Medium 下可作为预检与进程存在性诊断，Low 下必须改用 TCP 表 |
| 进程路径 | `OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION)` 加 `QueryFullProcessImageNameW` | 对 Toolhelp 可见进程全部成功；对 Low 下不可见但已知 PID 的引擎也成功 | 终止前校验映像名，规避 PID 复用与误杀 |
| 端口与连接归属 | `iphlpapi!GetExtendedTcpTable(AF_INET, TCP_TABLE_OWNER_PID_ALL)` | 成功读出 792–846 行；4341 监听者 PID 正确；采集期间能看到 `gocade-repro` 的 ESTABLISHED 连接；Low 与 Medium 均可 | 不依赖 `netstat`；端口号按网络字节序转换，已有单测；当前只查 IPv4，需要时可加 `AF_INET6` |
| 停止引擎 | `OpenProcess(PROCESS_TERMINATE|SYNCHRONIZE|PROCESS_QUERY_LIMITED_INFORMATION)`、`TerminateProcess`、`WaitForSingleObject`、`GetExitCodeProcess` | 对引擎 PID 的打开权限全部成功；对自建 `cmd.exe` 隐藏子进程的完整终止流程通过；对真实引擎的终止未执行 | 失败常见原因是权限不足、目标为另一用户或受保护进程；需要给出明确错误并保留 `--engine attach` 回退 |
| 端口就绪 | `net.DialTimeout("tcp", addr, ...)` 轮询 | 已验证：对 4341 的拨号成功；同时能看到端口在停止后关闭的轮询路径 | 只能说明 TCP 可连；最终就绪应改为 mTLS `Info` 成功，并带退避重试 |
| 等待引擎监听 | TCP 表监听者轮询加 TCP 拨号 | 已验证读取监听者与拨号；等待循环代码已编译，动态启动场景未验证 | 不要求引擎进程对 Toolhelp 可见；Medium 下再附加进程信息 |
| Steam 路径 | `HKCU\Software\Valve\Steam` 的 `SteamExe` 或 `SteamPath`，回退 `HKLM\SOFTWARE\WOW6432Node\Valve\Steam\InstallPath` | 已验证 `SteamExe` 解析到 `e:\steam\steam.exe`；`SteamPath` 与 HKLM 回退未逐一实测 | 注册表值可能带正斜杠或小写，需要规范化；路径含空格时用 `CreateProcessW` 的独立参数并引用；不能依赖当前工作目录 |
| 单实例与独占 | TCP 表查 4341 监听者与 ESTABLISHED 客户端；可选命名互斥量 | TCP 连接检查已验证；命名互斥量未实现 | 发现其他客户端（Capture Age）连接时拒绝采集；建议加命名互斥量防止两个 `gocade` 同时抢同一引擎 |

### 4.3 外部依赖与状态处理

“一个 Go 命令”不能脱离以下外部条件：Steam 客户端已安装并完成登录，必要时已启动；AoE2 DE（AppID 813780）已安装；Capture Age 安装目录中的 `runtime-settings.json` 可读（只作为 mTLS 证书与密钥来源，不需要运行 Capture Age）；当前用户对引擎与 Steam 有访问权限。Steam 未登录、在更新、弹出对话框或需要交互时，命令只能超时报错，不能自动处理账号或交互。

| 状态 | 推荐处理 |
|---|---|
| 4341 已有监听者，mTLS `Info` 成功 | 走附着；不要重复启动。先用 TCP 表检查 4341 的 ESTABLISHED 客户端；发现其他客户端时拒绝并说明需要独占 |
| 4341 有监听者，但 `Info` 失败 | 视为不可用的已有引擎，不启动新实例；给出 TLS/版本/服务未就绪诊断，建议等待或使用 `--engine restart` |
| 看得到 `AoE2DE_s.exe` 进程，但 4341 尚未监听 | 先等待一个短暂的宽限期（例如 10–15 秒），确认是否正在启动；仍未监听时明确报错，不能直接再触发一次启动 |
| 没有监听者，也没有引擎进程 | 使用 `--engine auto` 的启动分支：先 ShellExecuteExW 打开 URL；调用本身失败时回退 `steam.exe -applaunch 813780`；等待监听者与 `Info` 成功；ShellExecuteExW 调用成功但启动超时不再重复触发，避免双实例 |
| 引擎在回放结束画面或正被使用 | 自动附着后若 `LoadGame` 失败，报明确错误并提示 `--engine restart`；不要在默认流程中杀死用户正在使用的引擎。回放结束后不重启再次 `LoadGame` 仍未验证（`client\ACCEPTANCE.md:222`、`client\README.md:337`） |
| 启动超时 | 记录每一步时间线、最新 steam 子进程、Steam 是否在运行、4341 是否监听、Info 最后错误；退出非零并在清单中标记 `failure_stage=engine`。超时不应只留“engine did not start”一句 |
| 权限不足 | `OpenProcess` 失败时保留 `ERROR_ACCESS_DENIED` 原文，判断是否进程提权或属于其他用户；建议以相同用户运行或改用宿主启动加 `--engine attach`；不要默认要求管理员权限 |
| 路径含空格或大小写差异 | `CreateProcessW` 的 `lpApplicationName` 传完整 exe 路径，命令行引用 exe；工作目录传 Steam 目录或留空；所有路径从注册表、参数或 `LOCALAPPDATA` 推导，不依赖当前工作目录 |
| 多个引擎实例 | Medium 下 Toolhelp 可见多个 `AoE2DE_s.exe` 时拒绝自动选择；以 4341 监听者 PID 为候选，若与进程列表不一致则报错；Low 下只能看到监听者，需在报告与日志中标注“进程可见性受限” |
| Low 完整性环境 | 在启动前读取自身令牌：如果检测到 Low，直接给出“当前进程处于 Low 完整性，无法驱动 Medium 的 Steam；请把二进制复制到普通目录或以 Medium 完整性运行”的可操作提示。不建议尝试提权或绕过 |

## 5. 推荐设计：一个命令完成附着或启动

### 5.1 CLI 形态

主入口建议改为位置参数形式，默认按“已有引擎则附着、没有则启动”工作：

```text
gocade <replay.aoe2record> --out <new-dir>
       [--engine-addr 127.0.0.1:4341]
       [--speed extra-fast|fast|normal|slow|none]
       [--engine auto|attach|launch|restart]
       [--runtime-settings <path>]
       [--drain-after-done 15s] [--quiet-timeout 180s] [--start-timeout 180s]
```

`--engine` 默认 `auto`：4341 可达且 `Info` 成功时附着，否则通过 Steam 启动后附着。`--engine attach` 只附着，找不到监听者立即失败；`--engine launch` 在无监听者时启动，在已有监听者时按兼容语义附着；`--engine restart` 先纯 Go 停止已有引擎，再启动。`--engine-addr` 作为 `--target` 的别名，推荐作为文档主名。非本机 loopback 地址只允许附着，不尝试本地启动或停止，避免在远端场景做本地进程操作。

子命令的关系建议如下：

| 命令 | 定位 | 建议 |
|---|---|---|
| `gocade <replay> --out <dir> [...]` | 唯一主入口，一次完成判断引擎、附着或启动、mTLS、Info、Oracle、LoadGame、Frames、结束判定、原始数据落盘 | 保留全部现有高级参数作为可选开关；日常只需录像与输出目录 |
| `gocade run <replay> --out <dir> [...]` | 主入口的显式别名 | 便于脚本与文档引用 |
| `gocade capture ...` | 高级/兼容入口，保留现有全部参数 | 继续支持现有宿主启动加 `--engine attach` 流程，不破坏既有验收与脚本 |
| `gocade verify --session <dir>` | 离线自检辅助命令 | 保留，但明确它绑定本次录像、版本、证书与环境；主命令不依赖它完成采集 |
| `gocade decode --session <dir>` | 离线解码辅助命令 | 保留为辅助，不影响主命令一次完成采集 |
| `gocade info`、`ps`、`summary`、`speed-probe` | 诊断/辅助 | 保留；`ps` 改用纯 Go 输出并显示自身完整性级别、TCP 表监听者与客户端连接 |

`capture` 与主入口必须共享同一套 `session.Config` 和落盘/结束判定代码，避免出现两套行为。默认 `--engine auto` 下，如果输出目录已存在非空内容、录像不可读或 runtime-settings 缺失，应在做任何引擎启动或停止之前失败。

### 5.2 自动附着或启动的决策顺序

1. 读取并校验输入：录像可读且哈希写入清单、输出目录可用、runtime-settings 可解密、当前进程完整性级别记录到日志和诊断字段。
2. 检查 4341 的 TCP 表：列出监听者与 ESTABLISHED 客户端。若存在其他客户端连接（排除自身），拒绝采集；若存在监听者，设置 `reachable_before=true`。
3. 若 `--engine auto` 且已有监听者：进入附着路径，记录监听者 PID、进程可见性、`Info` 成功时间。若 `Info` 失败，不启动新实例，按“已有引擎不可用”报错。
4. 若没有监听者：若 Medium 下看到 `AoE2DE_s.exe` 进程，等待宽限期后仍无监听者则报错；否则执行启动。先 `ShellExecuteExW` 打开 URL；若调用返回错误，回退 `CreateProcessW steam.exe -applaunch 813780`；等待监听者出现。
5. 监听者出现后，用现有 `Info` RPC 做带退避的就绪重试。原型阶段建议在建立采集连接后、记录第一条正式 `Info` 之前，用同一连接发不落盘的只读 `Info` 探测，直到成功或超时。这样采集记录仍以第一条 `c2s Info` 开始，不污染序号与消息统计。
6. 就绪后进入现有 `Oracle`、`AccessFlag`、`LoadGame`、`Frames` 流程，结束判定与数据格式不变。

启动成功判据应是“4341 监听者出现且 mTLS `Info` 成功”，进程可见性只作诊断。原因有两点：Low 上下文永远看不到 Medium 的引擎进程；Medium 下进程出现在监听者之前或之后都属正常，等待进程会把启动时序问题误判为失败。

### 5.3 对 client 的具体修改建议

改动集中在 `client\internal\engine`、`client\internal\session\session.go` 与 `client\cmd\gocade\main.go`，不需要改采集格式、TLS 或解码协议。

| 文件与位置 | 修改 | 风险与配套 |
|---|---|---|
| `client\internal\engine\engine.go:27-294` 整体 | 用纯 Go 适配层替换；保留对外函数名，内部改用 `internal\winproc` 的 Toolhelp、TCP 表、`ShellExecuteExW`、`CreateProcessW`、`OpenProcess` 与 `TerminateProcess` | 这是行为变化最大的位置；应在 `go build`、`go vet`、既有 session/verify 测试全部通过后再替换；对 Windows 以外的构建需加 `//go:build windows` 或保持仅 Windows |
| `client\internal\engine\engine.go:87-112` `GameProcesses` | 以 4341 监听者 PID 为主来源，校验映像路径；Medium 下再合并 Toolhelp 的 `AoE2DE_s.exe` 精确名 | Low 下 Toolhelp 盲区不再让调用方以为“没有引擎”；`verify` 的 preflight 字段仍能记录到监听者 PID |
| `client\internal\engine\engine.go:198-227` `StopGameProcesses` | 删除 `taskkill`；按 4341 监听者 PID 或 Medium 下的进程列表逐个 `QueryFullProcessImageNameW` 校验，再 `OpenProcess` 加 `TerminateProcess`；等待进程消失与端口关闭 | 不终止子进程树；如果引擎有独立子进程，需要按 PPID 另外清理；权限失败要输出 `ERROR_ACCESS_DENIED` 与具体 PID，不能吞掉 |
| `client\internal\engine\engine.go:229-257` 启动函数 | 用 `ShellExecuteExW` 与 `steam.exe -applaunch 813780` 替换 `cmd start` 与 `rundll32`；`LaunchSteamCommand` 记录真实调用 | 不再有 console window 风险；Steam 未运行与 URL 关联缺失时给出不同错误；`launch_command` 字段的字符串会变，旧 `verify` 只检查非空，新 schema 若要记录结构化方法需同步 verify |
| `client\internal\session\session.go:947-978` `launch` 闭包 | 删除 `WaitForGameProcesses(25s)` 前置；只在 ShellExecuteExW 调用失败时回退 `-applaunch`；以 `WaitForTarget` 与 `waitEngineReady` 为就绪判据；`NewPIDs` 从监听者与进程表合并 | 不再因为进程不可见而重复触发 URL；建议把 `--post-listen-delay` 保留但缩短，由 Info 重试兜底 |
| `client\internal\session\session.go:756-807` `execute` | 在 `doInfo` 前加入 `waitEngineReady(ctx)`（仅 `ResolvedMode=launch` 时执行）；失败归类为 `engine/engine_not_ready` | 就绪重试的 `Info` 不写入采集器，避免污染 `calls` 与序号；超时上限复用 `--start-timeout` 或单独 `--ready-timeout` |
| `client\internal\session\session.go:998-1019` `restart` | 使用新的 `StopGameProcesses`；`WaitForTargetClosed` 失败从 warning 改为返回错误；`lc.StopMethod` 记录新方法，不再硬编码 taskkill | 旧 `verify` 对 `restart` 只要求 `stop_method`、`stopped_utc`、`new_pids`、`launch_command` 等非空；新 `NewPIDs` 必须至少包含监听者 PID，否则 `verify.go:1980-1995` 的 restart 检查会失败 |
| `client\internal\session\session.go:832-878` `doPreflight` | 端口从 `--target` 解析而不是固定 4341；TCP 表查监听者与客户端；Medium 下补 Toolhelp；Low 下记录可见性受限的说明，不能把“tasklist 看不到 Capture Age”当作已排除 | 预检 stricter 检查在 `verify.go:1969-1975` 只看现有字段；改变端口支持后 `verify` 的 hardcoded `expectedTarget` 也需要放宽 |
| `client\cmd\gocade\main.go:57-115,285-346` | 增加位置参数主入口、`run` 别名、`--engine-addr` 别名；发布版去掉硬编码默认录像路径；更新 usage | `flag` 包遇到第一个非 flag 会停止解析，需把位置参数放到参数列表最前或自行重排；保持 `capture` 兼容 |
| `client\internal\verify\verify.go:38-48,1869-1870,1969-2019` 以及 `preflight_strict`、`oracle_expected_events` 规则 | 暂不改冻结版；未来把 `expectedReplay*`、`expectedBaseDirectory`、`expectedTarget` 改为从清单/参数推导或明确“基线专用”，把 engine_lifecycle 规则扩展到纯 Go 方法字段；对自动启动流程，允许启动前预检为空并校验就绪后的引擎证据，允许全新启动时初始 `currentscreenstate` 晚于 `PLAYING` | 这是辅助自检与新 CLI 解耦的必要工作；不改会让新环境的 `verify` 因硬编码目标、录像与目录而失败。动态短测已经实际触发 `preflight_strict` 与 `oracle_expected_events` 两项失败（§7.3）。风险是检测强度下降，需要单独设计可配置的基线包，并由独立复验确认没有放宽真实完整性检查 |

清单字段建议增加但不破坏现有键：`engine_lifecycle.launch_method`（如 `shell-execute-url` 或 `create-process-applaunch`）、`engine_lifecycle.stop_method`（纯 Go 描述）、`engine_lifecycle.integrity_level`、`engine_lifecycle.listener_owner_pids`、`engine_lifecycle.ready_info_utc`、`engine_lifecycle.ready_info_attempts`。现有 `verify` 不检查这些新键，新增字段不会破坏它；但若把它们纳入严格校验，需要新的 schema 版本与对应测试。

### 5.4 部署边界：Low 标签工作区不能直接运行发布二进制

本次发现对交付形态有直接影响。`client\bin\gocade.exe` 当前位于 Low 标签的工作区，继承 `Mandatory Label\Low Mandatory Level:(I)(NW)`。**即使由 Medium 完整性 PowerShell 启动，它也会以 Low 完整性运行**；实测中，从 Medium PowerShell 启动工作区里的 `golaunch.exe`，子进程令牌是 Low。由此可推断，用户如果在工作区原位运行冻结版 `gocade.exe`，即便 `--engine attach` 能工作，任何启动或停止外部 Medium 进程的行为都会受到限制；纯 Go 实现无法改变这一点。

发布与安装建议如下：

- 把发布二进制放到普通用户目录或安装目录，例如 `%LOCALAPPDATA%\Programs\gocade\gocade.exe`、`C:\Program Files\gocade\gocade.exe` 或用户自己的发布目录；这些位置没有从工作区继承的 Low 标签。用 `Copy-Item` 或安装程序复制后，文件会继承目标目录的标签；本次 `%TEMP%` 副本即因此变成 Medium。
- 若必须保留工作区中的文件，可由用户在明确知情后调整标签；更简单的做法是从工作区复制出一份再运行，不建议对工作区根目录整体改标签。
- 发布脚本与文档应检查目标文件与目录的完整性标签，并在启动时由程序读取自身令牌，输出 `integrity_level`；发现 Low 时在日志和报错中直接给出可操作的说明。
- 启动与路径解析不能依赖当前工作目录：录制路径用位置参数或 `--replay`，输出目录用 `--out`，runtime-settings 用 `%LOCALAPPDATA%` 默认值或参数，Steam 路径从注册表读取，引擎 exe 用于直接启动时从 Steam 安装目录推导。`client\internal\verify` 与 `cmd\gocade\main.go:38` 的硬编码路径只适用于本任务基线，发布版不应依赖它们。

候选集成在 Medium 目录下的动态验证见第 7 节。第 7 节会分别记录工作区 Low 副本与 `%TEMP%` Medium 副本的行为，用来区分“实现能力”与“运行环境”。

## 6. 原型、候选集成与已跑测试

### 6.1 原型 `golaunch`

原型源码位于 `E:\dsh_home\workspaces\aoe\research\go-launch\`：

| 路径 | 作用 |
|---|---|
| `cmd\golaunch\main.go` | 子命令：`enum`、`port`、`owners`、`wait`、`stop`、`launch`、`resolve`、`selftest` |
| `internal\winproc\process.go` | Toolhelp、EnumProcesses、ProcessPath、OpenProcess 探测、作业查询、`StopProcesses` |
| `internal\winproc\ports.go` | `GetExtendedTcpTable`、监听者与客户端筛选、TCP 拨号 |
| `internal\winproc\launch.go` | `ShellExecuteExW`、`CreateProcessW`、注册表 Steam 路径、`steam.exe -applaunch`、直接 exe 的受保护入口、三项无害自检 |
| `internal\winproc\diag.go` | 令牌完整性、AppContainer、受限令牌与作业进程列表诊断 |
| `internal\winproc\*_test.go` | 端口字节序、IPv4、状态名、Toolhelp 自身可见性、名称匹配、停止目标合并、命令行引用等单元测试 |

`stop` 与 `launch` 默认只打印计划并要求 `--execute`；`enum`、`port`、`owners`、`wait`、`resolve`、`selftest` 全程只读。`launch` 的 `direct-exe` 默认拒绝，除非显式传入 `--accept-direct-risk`，并会在输出中重复提示 `tier0_s64.dll` 崩溃。`--kill-spawned-on-timeout` 只应用于已知 Steam 主进程正在运行的场景，避免误杀可能成为主客户端的 helper。

构建与测试命令（工作区 Go 1.27.5，模块缓存与构建缓存放 `.tmp\go-launch\`）：

```powershell
$root = 'E:\dsh_home\workspaces\aoe'
$go = Join-Path $root 'tooling\go\bin\go.exe'
$env:GOMODCACHE = Join-Path $root '.tmp\go-launch\gomodcache'   # x/sys 从既有缓存复制；不联网
$env:GOCACHE = Join-Path $root '.tmp\go-launch\gocache'
$env:GOTMPDIR = Join-Path $root '.tmp\go-launch\gotmp'
$env:GOPROXY = 'off'; $env:GOSUMDB = 'off'; $env:GOFLAGS = '-mod=mod'
Set-Location (Join-Path $root 'research\go-launch')
& $go build -o (Join-Path $root '.tmp\go-launch\golaunch.exe') .\cmd\golaunch
& $go vet ./...
& $go test ./... -count=1 -v
```

本次实际结果：`go vet` 退出 0；`go test ./... -count=1` 退出 0，8 个测试全部 PASS（`evidence\go-vet.log`、`evidence\go-test.log`）；在 Low 工作区运行 `selftest` 全部通过（`evidence\selftest-2-workspace-lowil.json`）。`go build` 产物的 SHA-256 是 `AF92B41DE355407C18C9F20A6D6D11742FFD6236C5073B8D7AFC3915A4532305`（之后若再改源码需要重算）。

`enum` 在工作区 Low 副本与 `%TEMP%` Medium 副本上的关键读数如下：

| 读数 | 工作区副本 | `%TEMP%` 副本 |
|---|---|---|
| 令牌完整性 | Low（S-1-16-4096） | Medium（S-1-16-8192） |
| Toolhelp 进程数 | 28–31 | 407–415 |
| EnumProcesses 进程数 | 28–31 | 407–415 |
| 是否能看到 `AoE2DE_s.exe` | 否 | 是（如 PID 13116） |
| 是否能看到 `steam.exe` | 否 | 是（PID 569980） |
| 是否能看到 `explorer.exe` | 否 | 是（如 PID 12832） |
| 4341 监听者 PID（TCP 表） | 13116 | 13116 |
| `OpenProcess(PROCESS_TERMINATE)` 打开监听者 PID | 成功 | 成功 |
| 作业内 PID 数 | 3 | 3 |

`selftest` 的逐项输出在 `evidence\selftest-2-workspace-lowil.json`，其中包含 CreateProcess 退出码 7、ShellExecuteExW 退出码 0、`TerminateProcess` 后退出码 1 且 PID 消失、TCP 表 802 行、4341 拨号可达等结果。

### 6.2 候选集成 `gocade-candidate.exe`

为了让“纯 Go 启动/附着”落在同一个 `gocade` 程序里，而不是停留在独立原型上，本次在不修改 `client\` 的前提下做了候选集成：

- 候选源码基于 `client\` 复制到 `E:\dsh_home\workspaces\aoe\.tmp\go-launch\candidate\gocade\`，覆盖文件存放在 `research\go-launch\integration\overlay\`：`internal\engine\engine.go`（纯 Go 适配层）、`internal\winproc\*.go`、`internal\session\session.go`（启动/就绪/停止改动）、`cmd\gocade\main.go`（位置参数主入口、`run` 别名、`--engine-addr`）。
- 变更对比在 `research\go-launch\integration\candidate-vs-client.diff`；重建脚本在 `research\go-launch\integration\scripts\build-candidate.ps1`。
- 候选构建保留原有 mTLS、Info/Oracle/LoadGame/Frames、原始采集、verify、decode 代码，只替换引擎交互与启动流程，因此可以同时验证“同一二进制完成启动与采集”。
- 候选构建 `E:\dsh_home\workspaces\aoe\.tmp\go-launch\candidate\gocade-candidate.exe` 的 SHA-256 是 `1CC320B0490FF94D6E7EBBF9E6BFAFF193606078257CC0BDF680CCB8054A94B1`，大小 20,473,344 字节；`go build` 与 `go vet` 退出 0；`go test ./internal/winproc ./internal/session ./cmd/gocade -count=1` 退出 0（`evidence\candidate-go-test.log`）。
- 重建脚本 `integration\scripts\build-candidate.ps1` 已在一个新的 `.tmp\go-launch\candidate-rebuild\gocade` 目录验证可完成复制、覆盖、构建与 `go vet`（退出 0），产物可运行 `version` 与 `ps`。由于 Go 将源码路径写入二进制，重建产物 SHA-256 为 `F2FB661364E84855DFFB4C61933F11DEFD09A45F4F33E1DAAE24827B2E4E307A`，与实测的 `1CC320...` 不相同；动态测试证据以 `research\go-launch\bin\gocade-candidate-purego.exe` 的 `1CC320...` 为准，逐字节复现需使用同一构建目录与工具链。
- 候选中新增的 `waitEngineReady` 位于 overlay 的 `internal\session\session.go:816`，调用点在 `:788-790`；新的 launch 闭包在 `:995-1010`；停止方法记录在 `:1053`；`StopGameProcesses` 在 overlay 的 `internal\engine\engine.go:177-233`；ShellExecuteExW 与 `-applaunch` 在 `:243-296`；位置参数入口在 overlay 的 `cmd\gocade\main.go:64-77`，`--engine-addr` 在 `:307,331`。

候选自检 `gocade-candidate.exe ps` 在工作区 Low 下输出 28 个 Toolhelp 进程，但监听者仍由 TCP 表给出 PID 13116，目标可达为 true（`evidence\candidate-ps-workspace-lowil.json`）。候选的 `help` 与 `version` 正常。候选的完整动态流程在第 7 节。

## 7. 动态测试：结果与宿主复跑

动态窗口在 2026-12-17 21:25:59 至 21:29:25（本地时间，UTC 13:25:59 至 13:29:25）执行，期间没有 Capture Age，没有长完整回放，没有修改 `client\`。启动前状态是：引擎 PID 13116（21:17:28 启动）监听 4341，Steam 主进程 PID 569980，`gocade`、`gocade-repro`、`CaptureAge` 进程为空。每一步的原始输出在 `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\dynamic-*`。

### 7.1 实测时间线与结果

| 时间（UTC） | 步骤与对象 | 结果 | 证据 |
|---|---|---|---|
| 13:25:59 | 基线核对 | 引擎 13116 监听 `::1:4341` 与 `127.0.0.1:4341`；Steam 569980；无 gocade 与 Capture Age | 本段命令输出；`dynamic-08-final-state.txt` |
| 13:26:00 至 13:26:21 | 步骤①第一次：工作区 Low 原型 `golaunch stop --name AoE2DE_s.exe --execute` | Low 的 Toolhelp 看不到引擎，`targets=null`、`status=nothing_to_stop`，耗时 20,055 ms；引擎未受影响。原因是原型当时只用名称枚举，没有并入 4341 监听者 PID | `dynamic-01-low-stop.json` |
| 13:26:42 | 步骤①重试：原型把 TCP 表的监听者 PID 13116 并入目标，其他参数不变 | `explicit_pids=[13116]`、`attempts` 中打开与终止均成功、`status=stopped`、`port_closed=true`、耗时 562 ms；宿主视图引擎进程 0、4341 监听 0；Steam 日志 21:26:44 记录 `Game process removed ... ProcID 13116` | `dynamic-01b-low-stop-listener-pid.json`、`dynamic-08-final-state.txt` |
| 13:26:50 至 13:26:57 | 步骤②：工作区 Low 原型 `launch --method shell --execute --timeout 40s --helper-wait 6s --kill-spawned-on-timeout` | `ShellExecuteExW` 返回 `success=true`、`hinst=0x2a`、`has_process=true`、handler PID 150700；等待 6,001 ms 后 handler 仍未退出；原型按参数终止了它（`terminated=true`）。随后 40 秒内没有 4341 监听者、没有新引擎进程、Steam 日志没有 `ExecuteSteamURL`；`status=launch_timeout`，退出码 1，总耗时 40,649 ms。宿主视图只剩原 Steam 569980，没有残留 `steam.exe` 子进程 | `dynamic-02-low-launch-shell.json` |
| 13:27:45 至 13:28:50 | 步骤③与④合并：`%TEMP%` 的 Medium 候选 `gocade.exe` 执行一条位置参数命令（见下） | 预检时无引擎；13:27:46.002Z 发起 `ShellExecuteExW(open, steam://rungameid/813780)`，13:27:46.390Z 返回成功，handler PID 49396 很快退出（`exited=true exit_code=0`）；13:28:20.977Z 4341 可连，`target_wait_ms=34974.5`；观察新引擎 PID 360740；13:28:23.221Z 就绪 Info 第 1 次尝试成功（1,859 字节）；Info、TLS、Oracle、AccessFlag、LoadGame、Frames 依次完成；首帧 13:28:42.4636Z（`time=104`）；`--smoke-seconds 8` 在 13:28:50.5257Z 判定 `smoke_duration`；**capture 退出码 0**，289 条消息、272 帧、末帧 `time=14950 ms`、payload 10,948,547 B、帧字节 10,949,992 B、2 个块、清单 SHA-256 `26105976df058092d36dcfbafb1a8be5d699eabb9cb7ecd083fc6a1bea561311`；`result={ok:true,status:"success",normal_stop:true,end_rule:"smoke_duration"}` | `dynamic-03-medium-candidate-onecommand.log`、`dynamic-04-candidate-verify.log`、`.tmp\go-launch\dynamic-auto-smoke\manifest.json` |
| 13:28:58 至 13:29:04 | 步骤④补充：`%TEMP%` 的冻结版 `gocade.exe` 副本执行 `capture --engine attach --skip-load --max-duration 5s --speed none` | 退出码 0；12 条消息；`result={ok:true,status:"success",normal_stop:true,end_rule:"max_duration"}`；清单 SHA-256 `83450e9f0efa3cc3ddbd79c486f8dee23cad6877fa398a72f94fd2c506898fcc`；冻结版 `verify` 为 **43 通过 / 0 失败 / 0 警告** 加 16 个 NA | `dynamic-06-frozen-attach.log`、`dynamic-07-frozen-attach-verify.log` |
| 13:29:25 | 最终状态 | 新引擎 PID **360740**（本地 21:27:52 启动，UTC 13:27:52.3265665Z）监听 4341 的 `::1` 与 `127.0.0.1`；Steam 主进程 569980 保持不变；没有 gocade、golaunch、CaptureAge；Steam 日志 21:27:46 有 `ExecuteSteamURL`、21:27:52 有 `Game process added ... ProcID 360740` | `dynamic-08-final-state.txt`、`dynamic-06-frozen-attach.log` |

候选一条命令的实际调用如下。工作目录是 `%TEMP%\gocade-candidate`（不含 Low 标签），没有传 `--replay`，录像通过位置参数给出，所有路径都是绝对路径或从 `%LOCALAPPDATA%` 推导，不依赖工作区当前目录：

```powershell
$root = 'E:\dsh_home\workspaces\aoe'
$cand = Join-Path $env:TEMP 'gocade-candidate\gocade.exe'   # 候选 gocade-candidate.exe 的 Medium 副本
$out  = Join-Path $root '.tmp\go-launch\dynamic-auto-smoke'
& $cand "$root\replay\527798394\AgeIIDE_Replay_527798394.aoe2record" `
    --out $out --engine auto --speed none --smoke-seconds 8 `
    --start-timeout 90s --progress-interval 2s `
    --run-label 'research candidate one-command auto launch smoke (Medium copy, smoke 8s after first frame)'
```

候选副本的 SHA-256 是 `1CC320B0490FF94D6E7EBBF9E6BFAFF193606078257CC0BDF680CCB8054A94B1`，与 `research\go-launch\bin\gocade-candidate-purego.exe` 相同；冻结版副本的 SHA-256 是 `3E01CD8395A683DB0307AF12A983322F548C0DE52CFC2EBA8B051F5FC16CB7A7`，与 `client\bin\gocade.exe` 相同。两个 `%TEMP%` 副本都没有 Mandatory Label，运行时是 Medium 完整性。

### 7.2 对“一条命令自行启动与附着”的判断

**Medium 上下文与候选二进制已经足以支持这个产品形态。** 候选与冻结版共享同一套 mTLS、Info、Oracle、LoadGame、Frames、原始落盘与结束判定代码，只把引擎交互换成纯 Go；它在没有引擎运行时由一条命令自动启动引擎，完成就绪探测与短采集，写出完整清单并返回 0。引擎准备阶段没有启动 `cmd.exe`、`tasklist`、`netstat`、`taskkill` 或 `rundll32.exe`。附着路径在同一个已启动引擎上由冻结版 Medium 副本验证成功，说明引擎处于健康可附着状态。

**Low 上下文下的启动不成立。** 同一个 Low 工作区原型调用 `ShellExecuteExW` 时，系统接受请求并创建了 handler，但 handler 无法到达 Medium 的 Steam 主进程，最终被清理。纯 Go 代码、直接 Win32 API、URL 命令字符串都不能改变这一完整性边界。Low 上下文可以完成纯 Go 停止（监听者 PID 来自 TCP 表），这一点已经验证；这正好支撑 `--engine restart` 在 Low 下的“停止”半边，却不能支撑“启动”半边。

**冻结二进制尚不具备纯 Go 启动能力。** `client\bin\gocade.exe` 仍是旧实现，本次没有修改它。要交付“一条命令自行启动/附着”，需要把 `research\go-launch\integration\overlay` 的改动合入源码、重建发布二进制，并放到 Low 标签之外的安装目录；在 Medium 目录下运行同一个发布二进制，才是本次动态测试对应的交付形态。候选构建证明了这条路线可行，不等同于冻结版已经具备该功能。

### 7.3 候选 `verify` 的两个失败与适配建议

候选采集的 `verify` 结果是 **57 通过 / 2 失败 / 0 警告**，`decode` 因内置自检失败而拒绝。两处失败都落在校验规则对“自动启动”的新流程假设上，未出现分块、哈希、序号、解码或时间线类失败。

| 失败项 | 实际观察 | 原因与建议 |
|---|---|---|
| `preflight_strict` | 预检快照 `checked_utc=13:27:45.934Z`，`game_processes=[]`、`listeners_4341=[]`、`target_reachable_before=false`；规则报 `game process count=0 want 1`、`no 4341 listener recorded` | 自动启动时预检必然发生在引擎存在之前，`verify` 仍按“attach 已有引擎”检查。建议把预检分成启动前与就绪后两个快照，或在 `resolved_mode=launch` 时允许启动前为空，同时要求就绪后的证据：非空 `new_pids`（本次为 360740）、TCP 表监听者、`target_reachable_utc`、就绪 Info 成功记录。`preflight_single_session` 本身通过，不能把它与 `preflight_strict` 混为一谈 |
| `oracle_expected_events` | 规则报 `no currentscreenstate observed before PLAYING`：`PLAYING` 在 13:28:35.5062299Z，首条 `currentscreenstate` 在 13:28:42.1753888Z，晚 6.67 秒 | 历史流程都是在已经运行的引擎上附着，初始 `currentscreenstate` 通常先于 `PLAYING`；全新启动的引擎在本次出现先 `PLAYING`、后屏幕状态的顺序。建议对 `resolved_mode=launch` 的采集允许初始 `currentscreenstate=GAME_SCREEN` 出现在 `PLAYING` 之后，同时保留“必须存在屏幕状态事件、窗口状态与播放状态语义自洽、终态一致”的要求。是否放宽需要独立复验，不能直接删掉该项 |

另外两个与诊断参数有关的观察：`--max-duration` 从会话开始计时，自动启动的约 35 秒等待会占掉这个预算，设置 10 秒会在首帧之前到期并判失败；本次因此改用 `--smoke-seconds 8`（从首帧开始计时）。`--speed none` 用于本次短测，所以 `speed_control` 与 `acceleration_observed` 为 NA；加速路径仍由既有冻结版完整回放证据覆盖，本次没有重测。发布版应明确两者的计时基准，或在自动启动流程中把 `--max-duration` 从引擎就绪或首帧开始计算。

### 7.4 宿主复跑命令

以下命令在普通 Windows PowerShell（Medium 完整性）中可复跑；执行前确认没有其他人在使用 4341 引擎。复制到 `%TEMP%` 会得到不带 Low 标签的副本，这一点已用 `icacls` 与令牌读数验证。

```powershell
$root = 'E:\dsh_home\workspaces\aoe'
# 1) 构建候选（若 .tmp\go-launch\candidate\gocade 已存在，先把它移开）
powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $root 'research\go-launch\integration\scripts\build-candidate.ps1')

# 2) 复制到普通目录
$hostDir = Join-Path $env:TEMP 'gocade-host-test'
New-Item -ItemType Directory -Force -Path $hostDir | Out-Null
Copy-Item (Join-Path $root 'research\go-launch\bin\golaunch.exe') (Join-Path $hostDir 'golaunch.exe') -Force
Copy-Item (Join-Path $root 'research\go-launch\bin\gocade-candidate-purego.exe') (Join-Path $hostDir 'gocade-candidate.exe') -Force
Copy-Item (Join-Path $root 'client\bin\gocade.exe') (Join-Path $hostDir 'gocade-frozen.exe') -Force

# 3) 只读预检
& (Join-Path $hostDir 'golaunch.exe') enum --skip-children --skip-paths
& (Join-Path $hostDir 'golaunch.exe') owners --port 4341

# 4) 纯 Go 停止（如需重启；它会自动并入 4341 监听者 PID）
& (Join-Path $hostDir 'golaunch.exe') stop --name AoE2DE_s.exe --execute --timeout 20s

# 5) 一条命令自动启动与短采集（候选）
$out = Join-Path $root '.tmp\go-launch\host-auto-smoke'
& (Join-Path $hostDir 'gocade-candidate.exe') (Join-Path $root 'replay\527798394\AgeIIDE_Replay_527798394.aoe2record') `
    --out $out --engine auto --speed none --smoke-seconds 8 --start-timeout 120s --progress-interval 2s
& (Join-Path $hostDir 'gocade-candidate.exe') verify --session $out   # 需先完成 §7.3 的两项适配
& (Join-Path $hostDir 'gocade-candidate.exe') decode --session $out

# 6) 冻结版在 Medium 副本下附着到同一引擎（极短 skip-load）
$out2 = Join-Path $root '.tmp\go-launch\host-frozen-attach'
& (Join-Path $hostDir 'gocade-frozen.exe') capture --out $out2 --engine attach --skip-load --max-duration 5s --speed none
& (Join-Path $hostDir 'gocade-frozen.exe') verify --session $out2

# 7) 若候选启动失败、需要恢复引擎，使用宿主 PowerShell 的已验证流程
Start-Process 'steam://rungameid/813780'
while (-not (Get-NetTCPConnection -LocalPort 4341 -State Listen -ErrorAction SilentlyContinue)) { Start-Sleep -Seconds 2 }
```

复跑预期：步骤 4 输出 `status=stopped`、`port_closed=true`，宿主 `Get-Process AoE2DE_s` 为空；步骤 5 在约 35 秒后出现 4341 监听者，约 65 秒后 `capture` 退出 0，清单的 `engine_lifecycle.resolved_mode=launch`、`new_pids` 含新监听者 PID；步骤 6 退出 0 且冻结版 `verify` 为 43 通过 / 0 失败 / 0 警告。若步骤 5 失败，记录 `dynamic-*.log` 后按步骤 7 恢复，不要把失败掩盖为“宿主启动成功”。

## 8. 已验证与未验证清单

| 项目 | 状态 | 证据或说明 |
|---|---|---|
| 现有 `--engine launch/restart` 失败及 A/B 证据 | **已验证（既有证据）** | `verification\acceptance.md:186-203`、`verification\host-cmd-start-ab-test.log`、`verification\evidence-environment.txt:43-49`、`E:\Steam\logs\console_log.txt:4591-4660` |
| 工作区 Low 标签导致 Low 令牌、Low 视图 | **已验证** | `evidence\host-vs-sandbox-counts.txt`、`evidence\enum-7-workspace-final.json`、`evidence\enum-8-temp-final.json`、`evidence\icacls-labels.txt` |
| Low 标签与进程可见性的因果关系 | **已验证** | `evidence\tmp-low-before.json` 与 `evidence\tmp-low-after.json`：加 Low 标签前 Medium 411，加后 Low 28 |
| 纯 Go Toolhelp/EnumProcesses 在 Medium 下可见全部进程 | **已验证** | `%TEMP%` 副本 407–415 个，能看到引擎与 Steam |
| 纯 Go Toolhelp/EnumProcesses 在 Low 下无法看到 Medium 引擎 | **已验证** | 工作区副本 28–31 个，`AoE2DE_s.exe` 与 `steam.exe` 为空 |
| `GetExtendedTcpTable` 读 4341 监听者与客户端连接 | **已验证** | `evidence\owners-1.json`、`evidence\enum-1.json`（采集期间客户端 PID 319104）、`evidence\selftest-2-workspace-lowil.json` |
| Low 进程对引擎 PID 可打开 `PROCESS_TERMINATE` | **已验证（先探测打开，后真实终止）** | `evidence\enum-5-lowil-probes.json`、`evidence\enum-7-workspace-final.json`、`evidence\dynamic-01b-low-stop-listener-pid.json` |
| 纯 Go 停止真实引擎（Low 工作区原型） | **已验证** | `evidence\dynamic-01b-low-stop-listener-pid.json`：停止 PID 13116，耗时 562 ms，`status=stopped`、`port_closed=true`，宿主引擎进程与监听均为 0；Steam 日志 21:26:44 记录 `Game process removed ... ProcID 13116` |
| 纯 Go 停止在 Low 下只用名称枚举 | **已验证不可行** | `evidence\dynamic-01-low-stop.json`：Low 的 Toolhelp 看不到引擎，`targets=null`、`status=nothing_to_stop`；必须并入 TCP 表的 4341 监听者 PID |
| 纯 Go `TerminateProcess` 机制（自建子进程） | **已验证** | `evidence\selftest-2-workspace-lowil.json`：隐藏 `cmd.exe` 子进程被终止，退出码 1，PID 从 Toolhelp 消失 |
| `CreateProcessW` 与 `ShellExecuteExW` 调用机制 | **已验证（无害 `cmd.exe` 子进程）** | 同上，退出码分别为 7 与 0 |
| Steam 路径注册表解析 | **已验证** | `evidence\resolve-1.json` |
| Low 上下文 ShellExecuteExW 打开 Steam URL | **已验证（失败，符合预期）** | `evidence\dynamic-02-low-launch-shell.json`：shell 返回成功并给出 handler PID 150700，handler 等待 6 秒未退出，原型将其终止；无 4341 监听者、无引擎、无 `ExecuteSteamURL`，退出码 1 |
| Medium 上下文 ShellExecuteExW 启动引擎 | **已验证（候选 Medium 副本）** | `evidence\dynamic-03-medium-candidate-onecommand.log`：handler PID 49396 立即退出，35 秒后 4341 可达，新引擎 PID 360740；Steam 日志 21:27:46 `ExecuteSteamURL`、21:27:52 添加 PID 360740 |
| `steam.exe -applaunch 813780` 回退路径 | **未验证** | 本次 ShellExecuteExW 调用成功，未触发回退；代码与 `CreateProcess` 机制已编译并做过无害测试，但对 Steam 的实际效果未实测 |
| `gocade` 同一候选二进制一条命令自动启动与短采集 | **已验证（短 smoke，候选）** | 见 §7.1 与 `evidence\dynamic-03-medium-candidate-onecommand.log`：位置参数加 `--out`、CWD 为 `%TEMP%`，退出码 0，289 条消息、272 帧、清单 SHA-256 `26105976...`、`result.ok=true,end_rule=smoke_duration` |
| 候选采集的内置 `verify` 与 `decode` | **部分通过（verify 57 通过 / 2 失败 / 0 警告；decode 拒绝）** | 两项失败是 `preflight_strict` 与 `oracle_expected_events` 对自动启动流程的规则假设；无分块、哈希、序号、解码或时间线失败，详见 §7.3。需要适配后重跑，不能写成全部通过 |
| 冻结版 Medium 副本 `--engine attach --skip-load --max-duration 5s` | **已验证** | `evidence\dynamic-06-frozen-attach.log`、`dynamic-07-frozen-attach-verify.log`：capture 退出码 0，冻结版 `verify` 43 通过 / 0 失败 / 0 警告；清单 SHA-256 `83450e9f...` |
| 候选 `--engine restart` 的完整“先停止再启动”闭环 | **未验证** | 本次分两步验证了 Low 纯 Go 停止与候选自动启动，未在同一条命令中触发 `--engine restart` |
| 候选 Medium 副本的纯 Go 停止 | **未单独验证** | Low 工作区原型已终止真实引擎；候选的 `StopGameProcesses` 未在 Medium 下单独执行，仅编译与静态检查 |
| 候选完整 DONE-drain 回放与加速路径 | **未验证** | 本次按 Lead 要求只做 `--smoke-seconds 8`、`--speed none` 短测；完整回放与 `SetGameSpeed` 路径沿用冻结版历史证据，候选构建未重跑 |
| 冻结 `client\bin\gocade.exe` 的纯 Go 启动 | **未实现/不适用** | 冻结版仍为旧 `cmd start`/`tasklist`/`taskkill`；本报告未修改它 |
| 回放结束后不重启再次 `LoadGame` | **未验证** | `client\ACCEPTANCE.md:222`、`client\README.md:337`；影响“已有引擎则附着”的旧引擎状态处理 |
| Steam 未运行、未登录或需要更新时的启动 | **未验证** | 依赖外部 Steam 客户端；ShellExecuteExW 可能自启 Steam，但无法保证登录/更新时序 |
| 非本机 `--engine-addr` 的附着/启动 | **未验证（仅设计）** | 推荐非 loopback 只允许附着 |
| 长时间/多实例/不同用户或提权 Steam 场景 | **未验证** | 需权限、会话与错误提示设计覆盖 |

## 9. 是否值得替换当前“宿主启动 + attach”

如果目标只是让冻结版在本次 DSH 子代理环境里完成采集与签收，继续使用宿主 PowerShell 启动加 `--engine attach` 是已验证、成本最低的路径；替换没有收益，而且从 Low 工作区原位运行任何二进制都无法靠代码解决 Steam IPC 限制。

如果目标是用户在产品定义中要求的“一个 Go 命令自行判断引擎并在需要时启动、随后完成全量回放采集”，纯 Go 引擎驱动值得做，而且应当替换当前依赖 `tasklist`、`netstat`、`taskkill`、`cmd.exe`、`rundll32.exe` 的实现。理由是：同一套 Win32 API 已经覆盖全部外部辅助程序的功能；Low 工作区下纯 Go 停止真实引擎已验证成功；Medium 目录下候选二进制用一条命令自动启动并完成短采集也已验证成功，退出码为 0；进程可见性不再是启动成功判据；外部辅助进程会引入额外的令牌与错误归因问题。

替换与交付还有四个明确的后续项。第一，把 overlay 的改动合入 `client\` 源码并重新构建发布二进制；冻结版仍是旧实现，本次没有动它。第二，发布二进制必须从普通 Medium 完整性目录运行，不能从 Low 标签工作区原位运行。第三，按 §7.3 适配 `verify` 对自动启动流程的两条规则（`preflight_strict` 与 `oracle_expected_events`），再重跑候选的 `verify` 与 `decode`。第四，补做候选的二选一：用冻结后的新构建跑一次完整 DONE-drain 回放，至少覆盖 `--engine auto` 自动启动与 `--engine restart`；此外，`steam.exe -applaunch` 回退、Steam 未运行、非默认 `--engine-addr` 仍未验证。在这些完成前，对用户的准确表述是“Medium 部署下候选二进制的一条命令自动启动与短采集已验证，冻结交付二进制仍需合入改动后才能具备该能力”。

如果产品交付仍把二进制放在 `E:\dsh_home\workspaces\aoe` 内，建议在安装说明中强制要求复制到普通目录再运行，并在程序启动时打印完整性级别；这一步比继续修补 Go 启动代码更能决定实际成败。

## 10. 证据索引

| 证据 | 绝对路径 |
|---|---|
| 根因对照汇总 | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\host-vs-sandbox-counts.txt` |
| 工作区 Low 完整枚举与令牌 | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\enum-7-workspace-final.json` |
| `%TEMP%` Medium 完整枚举与令牌 | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\enum-8-temp-final.json` |
| Low 下对引擎、Steam、Explorer 的 OpenProcess 探测 | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\enum-5-lowil-probes.json` |
| Low 标签因果实验 | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\tmp-low-before.json`、`tmp-low-after.json` |
| icacls 标签证据 | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\icacls-labels.txt` |
| 原型自检（工作区 Low） | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\selftest-2-workspace-lowil.json` |
| 原型单元测试与 vet | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\go-test.log`、`go-vet.log` |
| 端口查询与 4341 归属 | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\port-1.json`、`owners-1.json` |
| Steam 路径解析 | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\resolve-1.json` |
| 候选集成测试 | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\candidate-go-test.log` |
| 候选 Low 下 `ps` | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\candidate-ps-workspace-lowil.json` |
| 候选改动对比 | `E:\dsh_home\workspaces\aoe\research\go-launch\integration\candidate-vs-client.diff` |
| 候选重建脚本 | `E:\dsh_home\workspaces\aoe\research\go-launch\integration\scripts\build-candidate.ps1` |
| 最终原型与候选二进制 | `E:\dsh_home\workspaces\aoe\research\go-launch\bin\golaunch.exe`（SHA-256 `AF92B41DE355407C18C9F20A6D6D11742FFD6236C5073B8D7AFC3915A4532305`）、`E:\dsh_home\workspaces\aoe\research\go-launch\bin\gocade-candidate-purego.exe`（SHA-256 `1CC320B0490FF94D6E7EBBF9E6BFAFF193606078257CC0BDF680CCB8054A94B1`） |
| 动态测试原始输出 | `E:\dsh_home\workspaces\aoe\research\go-launch\evidence\dynamic-01-low-stop.json`、`dynamic-01b-low-stop-listener-pid.json`、`dynamic-02-low-launch-shell.json`、`dynamic-03-medium-candidate-onecommand.log`、`dynamic-04-candidate-verify.log`、`dynamic-05-candidate-decode.log`、`dynamic-06-frozen-attach.log`、`dynamic-07-frozen-attach-verify.log`、`dynamic-08-final-state.txt` |
| 候选自动启动短采集输出 | `E:\dsh_home\workspaces\aoe\.tmp\go-launch\dynamic-auto-smoke\manifest.json`（SHA-256 `26105976df058092d36dcfbafb1a8be5d699eabb9cb7ecd083fc6a1bea561311`）及其 `verify-report.json` |
| 冻结版 Medium 附着短采集输出 | `E:\dsh_home\workspaces\aoe\.tmp\go-launch\dynamic-frozen-attach\manifest.json`（SHA-256 `83450e9f0efa3cc3ddbd79c486f8dee23cad6877fa398a72f94fd2c506898fcc`）及其 `verify-report.json` |
| 既有失败与 A/B 证据 | `E:\dsh_home\workspaces\aoe\verification\acceptance.md:186-203`、`verification\host-cmd-start-ab-test.log`、`verification\evidence-environment.txt:43-49`、`E:\Steam\logs\console_log.txt:4591-4660` |
| 直接启动崩溃证据 | `E:\dsh_home\workspaces\aoe\capture-baseline\baseline.md:30,208`、`capture-baseline\state\launch.log:2` |
| 冻结版验收与未验证项 | `E:\dsh_home\workspaces\aoe\verification\acceptance-5.md:236-248`、`client\ACCEPTANCE.md:222`、`client\README.md:337` |

动态测试结果见第 7 节；本报告只把第 7 节与第 8 节列出的动态结果写成已验证，其余仍标为未验证。最终引擎 PID 为 360740，监听 4341，Steam 主进程 569980 未变，Capture Age 未运行。
