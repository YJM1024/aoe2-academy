$ErrorActionPreference='SilentlyContinue'
Write-Output "=== whoami"
whoami
Write-Output "=== sessions"
& query session
Write-Output "=== relevant processes"
Get-Process | Where-Object { $_.ProcessName -match 'steam|AoE|Capture|x64dbg|explorer|RenderDoc' } | Select-Object ProcessName,Id,SessionId | Format-Table -AutoSize | Out-String
Write-Output "=== steam install"
Test-Path 'E:\Steam\steam.exe'
Test-Path 'E:\Steam\steamapps\common\AoE2DE\AoE2DE_s.exe'
Write-Output "=== recent mac status"
Get-ChildItem 'E:\dsh_home\workspaces\aoe\.mac-status' | Select-Object Name,LastWriteTime
