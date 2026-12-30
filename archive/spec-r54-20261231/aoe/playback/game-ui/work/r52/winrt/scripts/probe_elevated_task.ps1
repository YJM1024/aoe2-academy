# R52 winrt probe 4: can an interactive Session-1 task run with an elevated (full admin) token
# without being prompted for the account password? Registers via the ScheduledTasks module.
param(
  [string]$OutDir = 'E:\dsh_home\workspaces\aoe\.tmp'
)
$ErrorActionPreference = 'Continue'
$name = 'R52-WinRT-ProbeElev'
# remove any stale task of the same name
try { Unregister-ScheduledTask -TaskName $name -Confirm:$false -ErrorAction SilentlyContinue } catch {}
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ("-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File " + (Join-Path $OutDir 'r52winrt_interactive2.ps1') + " -OutDir " + $OutDir)
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddYears(1)
$principal = New-ScheduledTaskPrincipal -UserId 'YJM1024\yjm1024' -LogonType Interactive -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew
try {
  Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force -ErrorAction Stop | Out-Null
  Write-Output "REGISTER_OK"
} catch { Write-Output ("REGISTER_ERR " + $_.Exception.Message) }
try { Start-ScheduledTask -TaskName $name -ErrorAction Stop; Write-Output "START_OK" } catch { Write-Output ("START_ERR " + $_.Exception.Message) }
