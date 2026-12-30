$ErrorActionPreference = 'Continue'
Write-Output "== elevated task run info"
$f = Get-Item -LiteralPath 'E:\dsh_home\workspaces\aoe\.tmp\r52winrt_interactive2_result.txt' -ErrorAction SilentlyContinue
if ($f) { "result file LastWriteTime=" + $f.LastWriteTime.ToString('o') + " Length=" + $f.Length }
$t = Get-ScheduledTask -TaskName 'R52-WinRT-ProbeElev' -ErrorAction SilentlyContinue
if ($t) {
  "principal LogonType=" + $t.Principal.LogonType + " RunLevel=" + $t.Principal.RunLevel + " State=" + $t.State
  $i = Get-ScheduledTaskInfo -TaskName 'R52-WinRT-ProbeElev'
  "LastRunTime=" + $i.LastRunTime.ToString('o') + " LastTaskResult=" + $i.LastTaskResult
} else { "task R52-WinRT-ProbeElev not found" }
Write-Output "== file head (first 8 lines)"
if ($f) { Get-Content -LiteralPath $f.FullName -TotalCount 8 | ForEach-Object { $_ } }
Write-Output "== cleanup: notepad? / task state"
Get-Process -Name Notepad -ErrorAction SilentlyContinue | Select-Object Id,SessionId | Format-Table | Out-String
Get-ScheduledTask -TaskName 'R52-WinRT-Probe' -ErrorAction SilentlyContinue | Select-Object TaskName,State | Format-Table | Out-String
