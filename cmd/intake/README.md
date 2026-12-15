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

## V0.3 的历史、校时和分块查询

沿用同一组账户、令牌和材料号。原件和状态表分别导入。下例的 A、B 是两份原件，EXPORT 是独立导入的状态表。使用自己的材料时，请替换构建、存档码及游戏毫秒。

```sh
./intake history -build 188329 -save 0x44e666 A
./intake -json history -build 158041 -save 0x429999 B
./intake replay B
./intake sync EXPORT
./intake pack EXPORT
./intake verify EXPORT
./intake history EXPORT
./intake seek EXPORT 1009008
./intake events EXPORT 1008202 1009022
```

- `history` 接受与 `support` 相同的精确条件。188329 与 158041 及旧组 107882 / 0x3d8000 各自核对。160062 也可能使用 0x429999，此时仅核对录像头。未核实的模式与规则包不能匹配指定值。`history MATERIAL [REFERENCE]` 只允许同一份已授权材料，省略第二个参数会复读本库保存的原件。对照给出实读范围、未识别数、首差、遗漏、误差与失效轨。若 `history.status` 为 `different`，先查 `first` 的时间、字节范围或行号，再判断仍能使用的证据。没有获准游戏引擎，`equal` 只证明标明的转录范围。
- `sync EXPORT [REFERENCE]` 用同份导出的施工事件和实体创建时刻校时。时间偏差容差为 0 ms，至少三个不同时点。参考不合或时钟漂移会拒绝。请按错误原因复查表格和授权，勿平移另一局拼接。
- `pack` 仅所有者可用，会从私有快照生成受控包。状态表的 `history` 同时给出独立转录对照 `alignment` 和包内证据对照，缺包时标记未核验。`verify` 校验所有块。遇到损坏，保留错误中的 `block.id`、时段与原因。从已复核的同源快照重新 `pack` 可替换受损的同版本包。不要修改受控库来消除首差。
- `seek` 返回不晚于目标的最近观测和目标毫秒命中的事件。首窗前窗口为 -1。间隙内不推算移动或动作。`events` 查询区间含起点、不含终点。例中三条不同来源的记录分别表明动工、下令取消与移除。查撤单原因仍须核对归属、对象代次与原序。每次最多 65536 条事件，单个响应最多 64 MiB，超过时缩短区间。

## 播放和受限分享

```sh
./intake -json play EXPORT '[{"op":"seek","ms":1008201},{"op":"next"},{"op":"prev"}]'
./intake play EXPORT -
./intake share-view -player 2 -until 260338 EXPORT NAME
./intake view LINK 259337
./intake revoke-view EXPORT NAME
```

`play` 的第二个参数可传 JSON 数组，也可用 `-` 从键盘逐行输入单个命令，最后按 Ctrl+D 结束。限 64 KiB、256 步。下列命令先定位，再以 2 倍速推进 450 毫秒播放时间，最后暂停。

```jsonl
{"op":"seek","ms":1008085}
{"op":"speed","rate":2}
{"op":"play"}
{"op":"tick","ms":450}
{"op":"pause"}
```

可用倍率有 0.25、0.5、1、2、4、8，支持数字或规范十进制字符串。暂停时 `tick` 不推进。用 `next`、`prev` 按事件前后移动。脚本加 `-json` 时每步一行，查看 `play.ms`、同刻游标 `ordinal`、实际窗口 `frame` 和经过的 `events`。同刻尚有后续事件时，快照只取此前的实测值。调用方须逐行确认完整性，并检查最终退出码。

受限分享须在建包后由所有者发起，收件人使用独立会话。玩家 1 或 2 的 `v_` 受限链接仅可运行 `view` 和 `play`。相同材料对同一收件人不能同时持有 `s_` 全权链接。切换授权、玩家或截止前先撤销原链接。受限输出只含双证可见的实体及此前已知的旧值。`remembered=true` 时按 `last_seen_ms` 解释位置，不能推断当前状态。受限播放不开放全局事件，游标不因隐藏事件移动。撤权、登出、过期或删除会停止后续读取和输出。中途失败时丢弃不完整的响应。

## 独立副本与旧包迁移

```sh
./intake export EXPORT "FILE"
./intake -json offline "FILE"
./intake offline "FILE" 1008085
./intake offline "FILE" events 1008085 1009086
./intake offline "FILE" play '[{"op":"seek","ms":1008202},{"op":"next"}]'
./intake migrate -sha256 OLD_FILE_SHA256 "OLD" "NEW"
```

1. 受信操作员先核对授权用途、接收方和保留期限。仅所有者能导出。使用私有库外同一文件系统的全新普通路径，避免链接及 `.intake-` 保留前缀。程序先在私有库完成复制和逐块校验，再复核会话与授权并原子发布。目标已存在、父目录被替换、不同卷或不支持硬链接时拒绝。跨卷传送可先在同一卷的私有目录完成导出，再由获准操作员安全转移并核验副本。不要公开包内原始数据。
2. 独立副本不需要账户库、网络、原表或游戏运行时。用同版本程序执行 `offline FILE` 校验所有块。核对 `offline.protocol`、`manifest.source_sha256`、`manifest.root_sha256` 和 `header.report` 中的轨道与缺口。摘要必须和独立保管的记录比对。已交付的外部文件不能远程撤回，许可到期后应停止使用并重新核准。
3. `migrate` 仅接受操作员核准的 SAGEOBS1。旧件整文件 SHA-256 取自独立授权清单，使用 64 位小写十六进制，不采用包内自报来源。写入新路径后双读核对，旧件保持原样。旧包只含有限的实体观测与地形，缺失代次、视野、动作与事件仍未知。查看 `missing_tracks`，事件查询和逐事件播放会报 `missing_track`。回退时将旧程序重新指向保留的旧件。
4. 若受控导出意外中止，重新打开原库会清理无活跃锁的已登记暂存。若目标已存在，请先使用 `offline` 核查并比对受信摘要，不能盲目重试覆盖。迁移在目标目录写临时文件，异常断电后由操作员在停写状态下核查残留，丢弃未经双读核对的临时文件。

## 受控库升级与回退

停写并关闭所有终端后，保留旧程序和一致的私有库整目录备份，包括 SQLite 辅助文件、原快照和任务。用副本试运行新版 `whoami`、`list`、`status` 和旧链接，核对账户、权限、删除及在途任务。新表由首次打开自动加入，原有材料号和解析修订保持不变。验证后统一切换程序与库路径，禁止两套库同时受写。若首次试运行失败且没有新写入，可重新使用未切换的旧库。

已产生新写入时，先隔离新旧服务。优先用旧版程序配合保留最新授权的兼容库回退。旧程序不识别受限链接，库内互斥约束仍会拒绝同一收件人的冲突分享。核实旧链接、会话注销、删除后重导及其他收件人权限。确需从旧备份恢复时，在重新开放前核对并重放最新撤销、删除、会话失效和受限授权，无法证明一致就保持关闭。详见[版本契约](../../docs/versions/v0.3/plan.md)和[授权实件复验要求](../../docs/versions/v0.3/samples.md)。
