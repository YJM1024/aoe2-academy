# 纯 Go 启动/重启研究证据索引

生成时间（UTC）：2026-12-17T13:32:11Z。

研究根目录：`E:\dsh_home\workspaces\aoe\research\go-launch`。动态测试原始输出在 `evidence\`；候选自动启动与冻结版附着的采集副本在 `evidence\dynamic-auto-smoke\` 与 `evidence\dynamic-frozen-attach\`；最终引擎为 PID 360740（2026-12-17T13:27:52.3265665Z 启动），监听 4341，Steam 主进程 569980 未变，Capture Age 未运行。

## 1. 报告与源码

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `cmd/golaunch/main.go` | 32691 | `dc8e342d627e65322ed84fa78a270982eb9ffe29b6a807d238cc2e4e3f1c277c` |
| `integration/candidate-vs-client.diff` | 26183 | `f44d19e55ce54b5c506f0cbc7f6e348eadeec092e9ee02bba0ad77d73a9f5402` |
| `integration/overlay/cmd/gocade/main.go` | 21035 | `65b95de73b9e8ca3955e958bd43121472c905ef3b5351a151ad9ca75113df7ed` |
| `integration/overlay/go.mod` | 38 | `d19d8c0684c324fad5c239c946881cefaf952fe2af709c34433454c78da93ca5` |
| `integration/overlay/internal/engine/engine.go` | 11816 | `d4a8a4e247d7f8211562684aed05827b6b6213f535f4493e649ed343ab592ed4` |
| `integration/overlay/internal/session/session.go` | 78950 | `ed8cf8fc44205182f6c6e3d4246c2a9d03655abaa09e7ca27115e19fa88dc224` |
| `integration/overlay/internal/winproc/diag.go` | 4126 | `0987fe733c252006808a9dde7d10777c714e129d7cf08839fd429afa49f9b3be` |
| `integration/overlay/internal/winproc/launch.go` | 18382 | `95861f8656679871be9cc0e65f503494c208fd2f6025117994d819730c333126` |
| `integration/overlay/internal/winproc/ports.go` | 4677 | `a578275872fa549fbab439df80059907f8522dcc71d21f6ef74de472868a63bc` |
| `integration/overlay/internal/winproc/ports_test.go` | 1278 | `5c421b28571bc7fd19aaa71df0f43880094c8a1f8132dac22d4eca0dbc6bda4d` |
| `integration/overlay/internal/winproc/process.go` | 10063 | `5d19d940f44e0a105b594e5146748a668f1339f1d134491bed078f255b4585a3` |
| `integration/overlay/internal/winproc/process_test.go` | 1858 | `b98a634ae5368139317849f3d4fb74f986d02299697fe270e48df0900f313391` |
| `integration/scripts/build-candidate.ps1` | 2839 | `f82293f4075cf4a88f7ac4bd015b47c4bfe4867c997d152efa4d2b6f8823c6bb` |
| `internal/winproc/diag.go` | 4126 | `0987fe733c252006808a9dde7d10777c714e129d7cf08839fd429afa49f9b3be` |
| `internal/winproc/launch.go` | 18382 | `95861f8656679871be9cc0e65f503494c208fd2f6025117994d819730c333126` |
| `internal/winproc/ports.go` | 4677 | `a578275872fa549fbab439df80059907f8522dcc71d21f6ef74de472868a63bc` |
| `internal/winproc/ports_test.go` | 1278 | `5c421b28571bc7fd19aaa71df0f43880094c8a1f8132dac22d4eca0dbc6bda4d` |
| `internal/winproc/process.go` | 11138 | `c40c792766f131cdee8760569d91edf7b6fe295a6de0c03f269c1c0ce31721d4` |
| `internal/winproc/process_test.go` | 1858 | `b98a634ae5368139317849f3d4fb74f986d02299697fe270e48df0900f313391` |
| `README.md` | 67262 | `8691bae590e6d34f0b44961a23def0f8cf24a3fec7f323983cec9a6b300054e1` |

## 2. 最终二进制

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `bin/gocade-candidate-purego.exe` | 20473344 | `1cc320b0490ff94d6e7ebbf9e6bfaff193606078257cc0bdf680ccb8054a94b1` |
| `bin/golaunch.exe` | 5660672 | `af92b41de355407c18c9f20a6d6d11742ffd6236c5073b8d7afc3915a4532305` |

## 3. 证据文件与动态采集副本

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `evidence/candidate-go-test.log` | 254 | `ddba72752198171eb54e3945cfca201d5ef998131ba77409c4e9e97cd86faf50` |
| `evidence/candidate-ps-workspace-lowil.json` | 888 | `17112bf40ad93bd32281528459f191ce22c419a6d44a6a0aaeca4bce83c3c1ba` |
| `evidence/dynamic-01-low-stop.json` | 14896 | `8b816adfaddc5be440e2bed3732a7cee4cda4d328f7e94dd9e345d2880d0506f` |
| `evidence/dynamic-01b-low-stop-listener-pid.json` | 3238 | `e62e6e53a6e907a4d92d556e15aebd4584db52709dcda7733d44d77472b8a64b` |
| `evidence/dynamic-02-low-launch-shell.json` | 3518 | `4166bc83a9c6030513dadfcbe247c2007fc86145506a9fd3b36af2e198f83455` |
| `evidence/dynamic-03-medium-candidate-onecommand.log` | 18970 | `93e3fc84c89460922c07b2d650c50090984ea7d81e83a763c168febb34812f98` |
| `evidence/dynamic-04-candidate-verify.log` | 3078 | `3c3848e2e2c6c0f2a70b885ccc95b6bf07a2616f3b876d874deeb46af6a1fa22` |
| `evidence/dynamic-05-candidate-decode.log` | 972 | `d42e22df360f216884301eb2a8f0a654bbabebb675c6e54703bee66e338f4b1b` |
| `evidence/dynamic-06-frozen-attach.log` | 9128 | `bd2a1f1d6bee5d59e2917fa624d9073c99e348e7f99f91773331f283530a2613` |
| `evidence/dynamic-07-frozen-attach-verify.log` | 4238 | `85e9bd308b4d6ab4de8d3f52f3c6084c11e81d41610071e54385e97ecfc81360` |
| `evidence/dynamic-08-final-state.txt` | 563 | `f703294b83f4247d801b539e55b50c023951b1a796a40e442e30e9226c6b1412` |
| `evidence/dynamic-auto-smoke/chunks/c2s-0001.bin` | 142 | `0e9778a398bceb8b5e89fd4b311af3da8c562ca4243093bcc2ea64df40560939` |
| `evidence/dynamic-auto-smoke/chunks/s2c-0001.bin` | 10949850 | `47e8c7019d359724a0f33f8626cc9d70effc2b5019469b79c66815deac22fda0` |
| `evidence/dynamic-auto-smoke/chunks/SHA256SUMS` | 172 | `6ca198db829c37e5b9803ddb9becb4877bf31744b105c2c305fd9ac867d473eb` |
| `evidence/dynamic-auto-smoke/manifest.json` | 31212 | `26105976df058092d36dcfbafb1a8be5d699eabb9cb7ecd083fc6a1bea561311` |
| `evidence/dynamic-auto-smoke/manifest.sha256` | 80 | `9165197bf064c68336bc3bdb2448201780d131fd8773909437289a28cc61ef1a` |
| `evidence/dynamic-auto-smoke/messages.jsonl` | 142634 | `696057bc465e914a4a356e862ccee4433ddcfbf98a77b2ac7b578fab41223456` |
| `evidence/dynamic-auto-smoke/session.log` | 9355 | `75550a2dfcd18c9dae3d66d9bfa44085824d16dadd5198cbe27b0cbd205a6081` |
| `evidence/dynamic-auto-smoke/verify-report.json` | 44242 | `2bd85033299c2840d2286c77fe8f505d1d8c2276b37f5e47adeddb461660604f` |
| `evidence/dynamic-frozen-attach/chunks/c2s-0001.bin` | 17 | `1722dd8cdb0857f74d179857a0ce5d920fa06d6c4201c6cd0ad6361d6a944c40` |
| `evidence/dynamic-frozen-attach/chunks/s2c-0001.bin` | 2040 | `3ff96967133fca8aad76bbca2cf0deaf0c39e85eefe9d53b85f254cd597f208d` |
| `evidence/dynamic-frozen-attach/chunks/SHA256SUMS` | 172 | `c770a5a2681f3500cb92d523ba8569716bd41d570ae4064e9e2d36e237d99204` |
| `evidence/dynamic-frozen-attach/manifest.json` | 25991 | `83450e9f0efa3cc3ddbd79c486f8dee23cad6877fa398a72f94fd2c506898fcc` |
| `evidence/dynamic-frozen-attach/manifest.sha256` | 80 | `a2e1aeaa01cfdeeb20c3d1073d11985e77bf7b0d86065404138679d32691ffcd` |
| `evidence/dynamic-frozen-attach/messages.jsonl` | 5719 | `31ed9c7052c51c01ac0482c86317e2b6daf0e762872fbf77b6a7a4cb340fa404` |
| `evidence/dynamic-frozen-attach/session.log` | 4456 | `906fdb5b5e475dab08aef93470bd286a8676c7f356d67158ebba19a2ac9dbb52` |
| `evidence/dynamic-frozen-attach/verify-report.json` | 34207 | `7b76a64bf00ef95b4e00985a9e5abf9bbac389b7028cdb65a4ec877a2d8da605` |
| `evidence/enum-1.json` | 8060 | `02ac7ea70b167de7299ea120012430cf6f99014e8f18bbc9a78555b3da05cebb` |
| `evidence/enum-2-temp-copy.json` | 7018 | `77ea6763ab153159e4d380fe3c997a1f59a56ee1f560cba4c5e9e0a1fa0e8d69` |
| `evidence/enum-3-workspace-tokenjob.json` | 3433 | `829c4d84393a175f5abce6a51dde0e4148608250e5eb5ad1d2564f5d09417baa` |
| `evidence/enum-4-temp-tokenjob.json` | 10279 | `68c4fa2792d9632811557a603efa181d7bdb6252fd42d3c80f21277d1548e871` |
| `evidence/enum-5-lowil-probes.json` | 9356 | `60ea5923a86a81c6c9ebc9724a5619e5a62e41e020be1ed64dd8dfb069f78c3b` |
| `evidence/enum-6-temp-final.json` | 20768 | `8d27359db71ccc41e37c658225e472cc640b353d9a237a12fe77f7c002dc0b3f` |
| `evidence/enum-7-workspace-final.json` | 3433 | `66485593a28bd151450ba61ddffae40e1e572700220e9f7d107e154b2c9e3e87` |
| `evidence/enum-8-temp-final.json` | 10265 | `6ca3dcc5d0f3a85cf8b1c165fb2721f1e4debf07e2dd90e2d1247f8245d7033a` |
| `evidence/go-test.log` | 1384 | `a9291743c08c93410c80aca4b5365f65919a66ed03f144302e1dd9d9d74e6566` |
| `evidence/go-vet.log` | 7270 | `29c9c5989559c9e81933901f731bf1b9bba05fbee84c2555998ecdaa47c650c5` |
| `evidence/host-vs-sandbox-counts.txt` | 1239 | `d5d60c8dff96eaf88706270c3c95d50b2da3d3e0c61ac83249bbff5c3be53fde` |
| `evidence/icacls-labels.txt` | 4972 | `4910b6fc9517c142d2e81a4f28c46abc3098875dd3b928ddc17f173d99a7ed69` |
| `evidence/owners-1.json` | 1018 | `71a73a925476b16ca60d0632e2b14e40ddbde06b10f2a0ee838659e08b56e95b` |
| `evidence/port-1.json` | 624 | `aeb5e2de967b2a7481bdf57dcb3dfbd2b5edc08070b46b82bad76a8c722dde3c` |
| `evidence/resolve-1.json` | 708 | `cdabdb6d666abd3a92d85e82a82abc3089b230e677648e85d52fa059d46e1988` |
| `evidence/selftest-1.json` | 3018 | `a0c51ada2be18643a5152e5cf03b73c52f1531c105d5a59d37a8a9c135bd9566` |
| `evidence/selftest-2-workspace-lowil.json` | 3800 | `d2e630a643144fb725dced49fb267e4e8eb1f1567d532cc41a7df3f589209597` |
| `evidence/tmp-a.json` | 1998 | `5011440e899e8d7c3be825e167d2e927a9314fff6361c23de98059cef76492e9` |
| `evidence/tmp-b.json` | 1998 | `79504a5015f83720841b463541cc673f579218705687dee2d8bf0f0d6bf069d4` |
| `evidence/tmp-c.json` | 1998 | `6e3a2e8d6afb1fb32d55bb706b38812ffd8fafce13b69b46873f952aec156e1b` |
| `evidence/tmp-d.json` | 8893 | `21f234182c8e6915a1be428bed3dd672d0e02e8a471d7efb85c1262d48299375` |
| `evidence/tmp-low-after.json` | 3450 | `a46ceec96c1b151aa55296198037bc7a7dc744c407dfa7bb2c6f50bb6cd767f9` |
| `evidence/tmp-low-before.json` | 10347 | `2f3292b78af462427e7f3645e7751585da1d3acc4a027da981538292358cc0d1` |

## 4. 关键外部证据（不在本次可写范围，只读引用）

| 证据 | 位置 |
|---|---|
| 既有启动/重启失败与 A/B | `E:\dsh_home\workspaces\aoe\verification\acceptance.md:186-203`、`host-cmd-start-ab-test.log`、`evidence-environment.txt:43-49` |
| Steam 日志 17:03–17:19 与 21:26–21:27 | `E:\Steam\logs\console_log.txt:4591-4660` 与 21:26–21:27 的 `ExecuteSteamURL` / `Game process added` 行 |
| 直接启动崩溃基线 | `E:\dsh_home\workspaces\aoe\capture-baseline\baseline.md:30,208`、`capture-baseline\state\launch.log:2` |
| 冻结版最终验收 | `E:\dsh_home\workspaces\aoe\verification\acceptance-5.md:236-248` |

## 5. 运行期临时副本（位于 `%TEMP%`，为 Medium 完整性运行所需）

| 路径 | 说明 |
|---|---|
| `%TEMP%\golaunch-test\golaunch.exe` | 原型 Medium 副本，SHA-256 `AF92B41DE355407C18C9F20A6D6D11742FFD6236C5073B8D7AFC3915A4532305` |
| `%TEMP%\gocade-candidate\gocade.exe` | 候选 Medium 副本，SHA-256 `1CC320B0490FF94D6E7EBBF9E6BFAFF193606078257CC0BDF680CCB8054A94B1` |
| `%TEMP%\gocade-frozen\gocade.exe` | 冻结版 Medium 副本，SHA-256 `3E01CD8395A683DB0307AF12A983322F548C0DE52CFC2EBA8B051F5FC16CB7A7` |
| `E:\dsh_home\workspaces\aoe\.tmp\go-launch\candidate-rebuild\gocade-candidate.exe` | 用重建脚本从 overlay 生成的验证产物，SHA-256 `F2FB661364E84855DFFB4C61933F11DEFD09A45F4F33E1DAAE24827B2E4E307A`；与实测候选 `1CC320...` 因构建路径不同而字节不同 |
| `E:\dsh_home\workspaces\aoe\.tmp\go-launch\dynamic-auto-smoke\`、`.tmp\go-launch\dynamic-frozen-attach\` | 动态采集原始输出目录；副本已复制到 `evidence\dynamic-auto-smoke\` 与 `evidence\dynamic-frozen-attach\` |

这些副本由工作区二进制复制到 `%TEMP%` 得到，复制后不带 Low 标签。工作区原件 `client\bin\gocade.exe` 与 `research\go-launch\bin\*.exe` 仍继承 Low 标签。

