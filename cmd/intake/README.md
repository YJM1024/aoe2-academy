# 本机接入命令手册

从仓库根目录使用 [go.mod](../../go.mod) 指定的 Go 工具链构建。下例适用于 macOS 或 Linux 的交互式 shell。输入大写占位符时，换成当前命令返回的编号、账户名或已获准的路径。

```sh
umask 077
go build -o ./intake ./cmd/intake
./intake help
```

命令格式为 `./intake [-home DIR] [-json] COMMAND [选项] 参数`。默认库位于 Go 的用户配置目录下的 `aoe2-academy/intake`。指定 `-home` 时，所有终端的每条命令都要带相同的目录。首次运行创建新库，已有目录请使用权限 0700。旧版的 `academy.sqlite` 保持独立。

只有受信操作员可选择目录、提供获准入站文件及接触宿主机文件。请勿把操作员的 shell、数据目录或任意路径选择权交给应用账户。程序会拒绝从本库快照路径重新导入。在同一宿主机权限下，应用登录无法阻止操作者直接读磁盘。请参阅[账户和材料访问](../../internal/access/README.md)。

## 登录

```sh
./intake register NAME
INTAKE_TOKEN="$(./intake login NAME)" && export INTAKE_TOKEN && ./intake whoami
```

首次注册和每次登录分别从标准输入读一行口令，终端输入不回显。口令至少 12 个字符，最多 1024 字节。请关闭命令跟踪，不在参数或日志里写口令和令牌。登录成功时标准输出仅含会话令牌，示例将它直接存入环境变量。登录失败请先清空变量再重试。会话有效期 24 小时，各终端可独立登录。

## 导入和恢复

```sh
./intake import -queue PATH
./intake run JOB
./intake status JOB
./intake list
```

- 接受普通 `.aoe2record`、仅含这一份录像的 ZIP、SAGE 状态表目录或平铺表格 ZIP。录像上限 64 MiB，状态表合计上限 2 GiB，ZIP 最多 128 项。避免链接、子目录、重名和加密项。
- 省略 `-queue` 即刻运行。排队时先核对内容，领取时重新检查，请保留输入。替换材料后用 `import` 重新登记。一个账户最多排队 128 项、同时运行 8 项。
- 用另一终端以同一账户执行 `./intake status JOB` 或 `./intake cancel JOB`。交互运行时任务号会先显示在标准错误流里。正常取消、超时或异常退出后，重新查询状态，再用 `./intake retry -timeout 180s JOB` 增加一次尝试。运行默认限时 120 秒，排队预检单独限时。可加 `-queue` 延后领取。
- 请区分任务号和材料号。成功后从任务详情或 `list` 取材料号。相同账户重导同内容、同解析版本会复用材料。已发布的可回看范围仅含已读证据，待分析表示后续分析尚未完成。

## 核对原件与状态表

```sh
./intake inspect MATERIAL
./intake support -build 188329 -save 0x44e666 MATERIAL
./intake row MATERIAL commands 1
./intake replay MATERIAL
./intake -json support EXPORT
./intake row EXPORT players 1
./intake align EXPORT
```

前四条以已知构建的录像为例。用 `inspect` 分开核对封装、原件与清单摘要。用 `support` 查询实测能力，附加选项按实测组合精确匹配。无获准重演引擎时 `replay` 返回 `unsupported`，仍可查询指令包。目标坐标只说明下令位置。

后三条中 `EXPORT` 是已导入的状态表材料号。`row` 可查 `world players commands events entities map fow`，物理行从 1 开始，窗口从 0 开始，游戏时钟用毫秒。各表保留原序。缺测字段和空数组分别为 `null` 和 `[]`。`support` 的文本显示首处缺口，JSON 给出各段和全部已识别缺口。离散时刻之间的状态仍未知。

`align EXPORT [REFERENCE]` 重新读取同一清单下的原表。可选参考也必须是有权读取的材料号或链接。查看状态、首差与逐轨计数。即使结果为 `matched`，也只确认该份导出的所选字段与转录相符。原件重演尚未验证。

## 分享、撤销与退出

1. 收件人先独立注册。所有者执行 `./intake share MATERIAL NAME`，只向该收件人提供返回的链接。
2. 收件人登录后执行 `./intake open LINK`，也可在只读查询中用链接代替材料号。`list` 仅列出本人材料。
3. 所有者执行 `./intake revoke MATERIAL NAME` 后该链接失效。重新分享取得新链接。已经交付的外部副本无法收回。
4. 确需删除时，所有者执行 `./intake delete MATERIAL`。这会撤回所有链接，清理库内快照、报告和关联任务，保留库外原件。若提示清理未完成，请检查私有目录权限后重新打开库。
5. 各终端执行 `./intake logout` 并 `unset INTAKE_TOKEN`。登出只撤销当前会话。

脚本把 `-json` 放在命令前。成功退出码为 0，失败为 1。输出中途被撤权时可能仅收到前缀，请丢弃非零退出或不完整的响应。查询成功后仍须检查 `job.state`、`replay.status` 或 `alignment.status`。出现错误时按 `error.code` 和 `error.message` 核对授权、输入和失败阶段，切勿公开原始输出。

迁移、备份与回退见[接入设计第 4 节](../../docs/versions/v0.2/plan.md)。在[四项授权材料](../../docs/versions/v0.2/samples.md)齐备后，运行 `go test -count=1 -v ./cmd/intake ./internal/intake`。缺少材料时相应测试会跳过，不能记为通过。
