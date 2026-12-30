$ErrorActionPreference='SilentlyContinue'
Write-Output "=== quser"
quser 2>&1 | Out-String
Write-Output "=== qwinsta"
qwinsta 2>&1 | Out-String
Write-Output "=== explorer session"
Get-Process explorer | Select-Object Id,SessionId | Format-Table | Out-String
Write-Output "=== current session"
[System.Diagnostics.Process]::GetCurrentProcess().SessionId
Write-Output "=== tools present"
foreach ($p in @('E:\Steam\steam.exe','E:\dsh_home\workspaces\aoe\tooling\x64dbg','C:\Program Files\RenderDoc','C:\Program Files\RenderDoc\qrenderdoc.exe','E:\dsh_home\workspaces\aoe\tooling\x64dbg\x64dbg.exe','E:\dsh_home\workspaces\aoe\tooling\x64dbg\x64dbg.exe','E:\dsh_home\workspaces\aoe\tooling\x64dbg\release\x64\x64dbg.exe')) { "$p => $(Test-Path $p)" }
Write-Output "=== x64dbg dir"
Get-ChildItem 'E:\dsh_home\workspaces\aoe\tooling\x64dbg' -ErrorAction SilentlyContinue | Select-Object -First 12 Name | Out-String
Write-Output "=== recent .mac-status final"
Get-ChildItem 'E:\dsh_home\workspaces\aoe\.mac-status' | Sort-Object LastWriteTime -Descending | Select-Object -First 5 Name,LastWriteTime | Out-String
Write-Output "=== desktop screenshot tool?"
Get-Command nircmd,ffmpeg,magick -ErrorAction SilentlyContinue | Select-Object Name,Source | Out-String
