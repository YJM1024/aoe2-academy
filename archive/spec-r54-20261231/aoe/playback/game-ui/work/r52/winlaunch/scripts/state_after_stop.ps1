$ErrorActionPreference='Continue'
try { Unregister-ScheduledTask -TaskName 'R52-WinLaunch-Game' -Confirm:$false -ErrorAction Stop; 'TASK_DELETED R52-WinLaunch-Game' } catch { 'TASK_DEL_ERR ' + $_.Exception.Message }
$t = Get-ScheduledTask | Where-Object { $_.TaskName -like 'R52-WinLaunch*' }
if ($t) { $t | Select-Object TaskName,State | Format-Table -Auto | Out-String } else { 'NO_R52_WINLAUNCH_TASKS' }
Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'AoE2DE|^steam\.exe$' } | ForEach-Object { $_.Name + ' PID=' + $_.ProcessId + ' CMD=' + $_.CommandLine }
Get-Process -Name AoE2DE_s -ErrorAction SilentlyContinue | ForEach-Object { 'GAME hwnd=' + $_.MainWindowHandle + ' title=' + $_.MainWindowTitle + ' memMB=' + [int]($_.WorkingSet64/1MB) + ' responding=' + $_.Responding }
$os = Get-CimInstance Win32_OperatingSystem
'FreeMB=' + [int]($os.FreePhysicalMemory/1024)
(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + ' sampled'
