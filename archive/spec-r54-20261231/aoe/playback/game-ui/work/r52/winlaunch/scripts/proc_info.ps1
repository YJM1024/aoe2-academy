$ErrorActionPreference='Continue'
Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'AoE2DE|^steam\.exe' } | ForEach-Object { "NAME=" + $_.Name + " PID=" + $_.ProcessId + " CMDLINE=" + $_.CommandLine }
$os = Get-CimInstance Win32_OperatingSystem
"FreeMB=" + [int]($os.FreePhysicalMemory/1024)
Get-Process -Name AoE2DE_s -ErrorAction SilentlyContinue | ForEach-Object { "WORKINGSET_MB=" + [int]($_.WorkingSet64/1MB) + " Priv=" + [int]($_.PrivateMemorySize64/1MB) + " hwnd=" + $_.MainWindowHandle + " title=" + $_.MainWindowTitle + " Responding=" + $_.Responding }
