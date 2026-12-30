param([string]$OutDir = 'E:\dsh_home\workspaces\aoe\.tmp')
$sid = [System.Diagnostics.Process]::GetCurrentProcess().SessionId
$admin = (New-Object System.Security.Principal.WindowsPrincipal([System.Security.Principal.WindowsIdentity]::GetCurrent())).IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)
$out = "helper_check sid=$sid user=$([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) admin=$admin time=$(Get-Date -Format o)"
[System.IO.File]::WriteAllText((Join-Path $OutDir 'r52winrt_helper_check.txt'), $out)
Write-Output $out
