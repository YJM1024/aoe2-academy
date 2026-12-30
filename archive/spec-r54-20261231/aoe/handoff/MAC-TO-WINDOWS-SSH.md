# Mac 到 Windows 的 SSH 通道（2026-12-20 修复记录）

Mac 现在可以用预先配置的临时 SSH 服务登录 Windows。Mac 端的 `~/.ssh/config` 已加入别名 `aoe-win`，直接 `ssh aoe-win` 即可。

## 此前为什么连不上

Windows 上 2026-12-16 建有一套名为 "AoE Re06" 的临时 OpenSSH 服务（`C:\Program Files\AoE-Re06-SSH\OpenSSH-Win64\sshd.exe`，服务名 `sshd`，显示名 `OpenSSH Server (AoE Re06 temporary)`），只监听 `192.168.0.102:2222`，公钥登录、禁止密码、禁止端口转发，原本只允许 `192.168.0.103`：

- Windows 防火墙规则 `AoE-Re06-SSH-Mac` 只放行 `192.168.0.103`，`AoE-Re06-SSH-BlockOthers` 封住其余地址；
- `sshd_config` 的 `Match Address *,!192.168.0.103` 只允许 .103；
- `aoe_re06_authorized_keys` 的密钥行带 `from="192.168.0.103"`。

而 Mac 的 Wi-Fi 地址在这次重连后变成了 `192.168.0.105`（en0；另有代理 TUN 198.18.0.175），所以从 Mac 到 `192.168.0.102:2222` 的 TCP 连接全部超时。Windows 到 Mac 的 SSH 不受影响。

## 2026-12-20 18:01 所做的修改（已在两次 UAC 授权后执行）

因为 macOS 的专用 Wi-Fi 地址会重新分配 IP，三处白名单统一放宽到本机 Wi-Fi 局域网 `192.168.0.0/24`（其余限制不变：只有用户 yjm1024、只有一把 ED25519 密钥、从本机局域网、仅公钥、禁止端口转发）：

1. `C:\ProgramData\ssh\sshd_config`：`Match Address *,!192.168.0.103` → `Match Address *,!192.168.0.0/24`；并把 `Subsystem sftp sftp-server.exe` 改为绝对路径 `"C:/Program Files/AoE-Re06-SSH/OpenSSH-Win64/sftp-server.exe"`（原来相对路径导致 SFTP 子系统立即退出）。
2. `C:\ProgramData\ssh\aoe_re06_authorized_keys`：`from="192.168.0.103"` → `from="192.168.0.0/24"`。
3. 防火墙：`AoE-Re06-SSH-Mac` 的 RemoteAddress 改为 `192.168.0.0/24`；`AoE-Re06-SSH-BlockOthers` 的 RemoteAddress 改为 `0.0.0.0-192.167.255.255, 192.168.1.0-255.255.255.255`（仍封住局域网以外的来源）。
4. `Restart-Service sshd`；`sshd -t` 校验通过；监听 `192.168.0.102:2222` 恢复（新 pid 369896）。

备份在 `C:\Program Files\AoE-Re06-SSH\backup-20261220-before-ip-fix\` 与 `...\backup-20261220-before-sftp-fix\`（各存旧 `sshd_config`、`aoe_re06_authorized_keys`）。操作脚本、输出：
`E:\dsh_home\workspaces\aoe\tooling\fix-aoe-ssh-allow.ps1`、`fix-aoe-ssh-sftp.ps1`、`fix-aoe-ssh-*.result.txt`。

## Mac 端配置

- 密钥：`~/.ssh/aoe-re06-bKpkbYby/aoe-re06-temp`（公钥指纹 `SHA256:rOT1TQmC4tz62DxioTqCR53OMKgg2nABZKxo0d1J3E0`，原已授权）。
- 已写入 `~/.ssh/config`：

```
Host aoe-win
    HostName 192.168.0.102
    Port 2222
    User yjm1024
    IdentityFile ~/.ssh/aoe-re06-bKpkbYby/aoe-re06-temp
    IdentitiesOnly yes
    BatchMode yes
```

- 已把 Windows 主机公钥写入 `~/.ssh/known_hosts`：`[192.168.0.102]:2222 ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIIeltMeFjkcCZJ1dGRBIe6Qklt8Pg9y/7ZVajBZvE1bA`，指纹 `SHA256:b8GjVxWwGN5zp88aHex42P9nYdKU+Hb9c0dgcgXEJGs`（与 Windows 的 `ssh_host_ed25519_key` 一致）。

## 已验证可用（在 Mac 上执行）

- `ssh aoe-win "echo aoe_win_ok"` → `aoe_win_ok`。
- `ssh aoe-win 'powershell -NoProfile -Command "whoami; hostname"'` → `yjm1024\yjm1024`、`YJM1024`。
- `sftp aoe-win` 的 `pwd` → `/C:/Users/YJM1024`。
- `scp /tmp/x aoe-win:E:/dsh_home/workspaces/aoe/.tmp/mac-ssh-test2.txt` 成功，Windows 上文件字节一致。

## 使用须知

- Windows 这个 sshd 的默认 shell 是 `cmd.exe`。要跑 PowerShell 用 `ssh aoe-win 'powershell -NoProfile -Command "..."'`；简单命令可直接 `ssh aoe-win "dir E:\..."`。
- 远程路径用正斜杠加盘符：`E:/dsh_home/workspaces/aoe/...`；不加盘符的路径相对于 `/C:/Users/YJM1024`。
- 不能做 SSH 端口转发（`AllowTcpForwarding no`、`DisableForwarding yes`、`PermitOpen none`），也没有密码登录与交互式 shell。
- 反向（Windows → Mac）仍用 `ssh yangjunmin@192.168.0.105` 或经由旧别名；本次未改 Mac 的 sshd。
