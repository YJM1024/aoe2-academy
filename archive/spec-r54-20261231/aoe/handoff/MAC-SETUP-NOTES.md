# Mac 迁移校验与环境准备记录（2026-12-20）

迁移完成：工作区已从 `E:\dsh_home\workspaces\aoe` 复制到 `/Users/yangjunmin/dsh-workspaces/aoe`。原 Windows 目录保持不变。

## 传输与完整性

传输包放在 `/Users/yangjunmin/dsh-workspaces/_incoming/`（约 23GB，未删除，用户可自行决定去留）：

| 包 | 字节 | SHA-256（Windows 与 Mac 两端一致） |
|---|---|---|
| t-playback.tar（playback/ 全部） | 13,213,563,392 | `c6cdc5077902a6f4f8766a8ba01da01db8fb13334a23047406279ae97b520788` |
| t-rest.tar（其余顶层目录与文档） | 9,626,695,680 | `36a37e1203adc06fbfa9055b74f17cbc64a98a2c7ac435969d0bed9a36692f3f` |
| t-capture-short.tar | 355,973,632 | `2ceef6502a95f22173e71aae55b42393e045c9a58f68dbd45d561b7f7f0fa84c` |
| t-incidents.tar | 698,880 | `4fea7edc8432ed377d3a46dbdb0bf3c6573878402874e570ba4fb89b8b2d6886` |
| t-docs.tar（6 个中文文件名文档） | 204,800 | `37445f028cb5f515222b21cb348726a6c8a43dcb9afb901f7b43ba2b92a769a1` |

生成过程备注：Windows 自带 `tar.exe` 在归档中文文件名时崩溃（0xC0000005），所以 6 个中文名根文档改用 Python `tarfile` 生成 t-docs.tar；大 `t-rest.tar` 在 `_incidents/ghidra-oom-20261217/replay_pid106376.log` 处因 tar 的访问冲突中断，该文件尾部截断，随后用 `t-incidents.tar` 覆盖补齐，其余条目不受影响。t-rest.tar 的 scp 第一次中途被连接重置，用 sftp `reput` 从断点续传完成，两端 SHA-256 一致。

解压后逐文件比较（排除 `.venv-mac` 与缓存目录）：Windows 105,986 个文件、23,219,824,494 字节；Mac 105,986 个文件、同字节数；**大小不一致 0 个、缺失 0 个**。一开始 Mac 多出的 1 个文件是测试 scp 留下的根目录 `MEMORY-OPTIMIZATION-PLAN.md`，已移到 `_incoming/stray-MEMORY-OPTIMIZATION-PLAN.md`。`playback/` 提取后为 59,859 个文件。

排除未传的目录：`.tmp`、`.pkgs`、`.pylib`、`.pipcache`（本机缓存；`.pylib` 的 Windows 轮子对 Mac 不可用）。

## Mac 环境

- 机型：`yangjunmindeMacBook-Pro.local`，macOS 27.3，arm64，10 核，32GB 内存，工作盘约 140GB 可用（传输前）。
- 已有：Node v26.13.1、npm 11.20.0、pnpm 11.28.5、Python 3.12.16（uv 管理，受 PEP 668 限制，`pip install --user` 被拒）、Google Chrome 159.0.8154.108、`/Applications/DeepSeek Harness.app`（进程在运行）。
- 已建项目虚拟环境：`/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac`（约 61MB，bin/python 为 3.12），已安装 `numpy 2.5.5`、`Pillow 13.0.0`。运行 Python 验证脚本请用 `.venv-mac/bin/python` 或先 `source .venv-mac/bin/activate`。

## 冒烟测试（已通过，服务已停）

在 Mac 上临时执行 `node playback/game-ui/server.mjs --port 18788`：

- `/api/health` → `{"ok":true,...,"frames":9487,...}`。
- `/` → HTTP 200，12,734 字节。
- `/api/frame?i=0` → 387,785 字节。
- `/renderpack/decay-lite-tight/viewer/summary.json` → HTTP 200，20,852 字节。
- 启动日志确认：scene actor blocks `scene.bin` 99,893,009 字节、entity table 84,144、frames=9487（124..773272 ms）、chat=115；无报错。测试后已 kill 该进程，8788 端口留给 Mac 会话自行启动。

## Mac 适配提示（写代码前看）

- `playback/game-ui/server.mjs`、`public/app.js`、`public/index.html` 里没有 `E:\`、`C:\` 或 UNC 路径，路径都从脚本位置推导，可直接运行。
- `playback/game-ui/work/*.mjs` 有 30 个脚本，其中约 21 个含 Windows 路径、`powershell`、`tasklist`、`chrome.exe` 或 `Win32_Process` 字样。典型如 `verify-decay-lite.mjs`：`CHROME` 默认写死 `C:\Program Files\Google\Chrome\Application\chrome.exe`（可用环境变量 `SMOKE_CHROME` 覆盖）、`freeMB()` 调 PowerShell 读 `Win32_OperatingSystem`、`rss()` 调 `tasklist`、`chromeTree()` 调 PowerShell `Get-CimInstance Win32_Process`。在 Mac 上做浏览器 A/B 前，把这些替换成 Mac 等价物：Chrome 路径用 `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`，进程树/内存用 `ps -axo pid,rss,command`，内存用 `vm_stat`/`sysctl hw.memsize`（或直接省略门限）。
- 证据与历史脚本里出现的 `E:\...` 是历史路径记录，不要为迁移批量改写历史证据。
- 待办的第一个任务“接入 decay-lite-tight”的核心改动在 `public/app.js`，属纯静态代码与契约脚本，与平台无关；浏览器 A/B 需要先适配上述启动函数。
