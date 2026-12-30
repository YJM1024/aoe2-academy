# R52 winrt reusable helper: run a PowerShell script in the interactive desktop session (Session 1)
# from an SSH session (Session 0), with the user's elevated interactive token, then clean up.
# Usage (from Mac):
#   ssh aoe-win 'powershell -NoProfile -ExecutionPolicy Bypass -File E:\dsh_home\workspaces\aoe\.tmp\r52winrt_run_session1.ps1 -ScriptPath E:\...\foo.ps1 -ScriptArgs "-OutDir E:\...\x" -WaitSeconds 20'
# The task is registered with LogonType=Interactive and RunLevel=Highest (verified: no password prompt
# because the user is logged on interactively and has admin rights). Only works while the desktop session
# is logged on/unlocked; the script runs as Medium integrity unless RunLevel Highest is used.
param(
  [Parameter(Mandatory=$true)][string]$ScriptPath,
  [string]$ScriptArgs = '',
  [string]$TaskName = '',
  [int]$WaitSeconds = 30,
  [switch]$KeepTask
)
$ErrorActionPreference = 'Continue'
if (-not (Test-Path -LiteralPath $ScriptPath)) { Write-Output "ERR: ScriptPath not found: $ScriptPath"; exit 2 }
if (-not $TaskName) { $TaskName = 'R52-WinRT-Task-' + (Get-Date -Format 'HHmmss') }
try { Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue } catch {}
$arg = "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$ScriptPath`" $ScriptArgs"
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument $arg
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddYears(1)
$principal = New-ScheduledTaskPrincipal -UserId 'YJM1024\yjm1024' -LogonType Interactive -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force -ErrorAction Stop | Out-Null
Write-Output "REGISTERED task=$TaskName"
Start-ScheduledTask -TaskName $TaskName -ErrorAction Stop
$deadline = (Get-Date).AddSeconds($WaitSeconds)
do {
  Start-Sleep -Milliseconds 700
  $t = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
  $state = if ($t) { [string]$t.State } else { '' }
} while ((Get-Date) -lt $deadline -and $state -eq 'Running')
Write-Output "TASK_STATE_AFTER_WAIT=$state"
try { $info = Get-ScheduledTaskInfo -TaskName $TaskName; "LastTaskResult=" + $info.LastTaskResult } catch {}
if (-not $KeepTask) {
  try { Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction Stop; Write-Output "TASK_DELETED=$TaskName" } catch { Write-Output ("DELETE_ERR " + $_.Exception.Message) }
}
