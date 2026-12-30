# R52 winrt baseline probe (read-only). Run from SSH (Session 0).
$ErrorActionPreference = 'Continue'
function Section($t) { Write-Output ""; Write-Output "===== $t =====" }

Section "whoami / groups"
whoami
whoami /groups | Select-String -Pattern 'Mandatory Label|Administrators|Users' | ForEach-Object { $_.Line.Trim() }

Section "current process session"
[System.Diagnostics.Process]::GetCurrentProcess().SessionId

Section "sessions (query session)"
cmd /c "query session" 2>&1 | Out-String

Section "processes explorer/winlogon/logonui/dwm/steam/game"
Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match '^(explorer|winlogon|LogonUI|dwm|steam|steamwebhelper|AoE2DE|AoE2DE_s|x64dbg|qrenderdoc|RenderDoc|TextInputHost|ShellExperienceHost|StartMenuExperienceHost)$' } |
  Sort-Object SessionId, ProcessName | Select-Object ProcessName, Id, SessionId, MainWindowTitle | Format-Table -AutoSize | Out-String -Width 200

Section "os / memory / uptime"
Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber, OSArchitecture, TotalVisibleMemorySize, FreePhysicalMemory, LastBootUpTime | Format-List | Out-String
(Get-CimInstance Win32_ComputerSystem | Select-Object NumberOfLogicalProcessors, TotalPhysicalMemory | Format-List | Out-String)

Section "disks"
Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{n='UsedGB';e={[math]::Round($_.Used/1GB,1)}}, @{n='FreeGB';e={[math]::Round($_.Free/1GB,1)}}, Root | Format-Table -AutoSize | Out-String

Section "session state via WTS (P/Invoke)"
$code = @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class WtsProbe {
  [DllImport("kernel32.dll")] public static extern int WTSGetActiveConsoleSessionId();
  [DllImport("wtsapi32.dll", SetLastError=true)] static extern bool WTSQuerySessionInformationW(IntPtr h, int sid, int info, out IntPtr buf, out int bytes);
  [DllImport("wtsapi32.dll")] static extern void WTSFreeMemory(IntPtr p);
  public static string Query(int sid, int info) {
    IntPtr buf; int bytes;
    if (!WTSQuerySessionInformationW(IntPtr.Zero, sid, info, out buf, out bytes)) return "ERR:" + Marshal.GetLastWin32Error();
    try {
      if (info == 1 || info == 0 || info == 2 || info == 4 || info == 5 || info == 6 || info == 8 || info == 10) {
        return Marshal.PtrToStringUni(buf) ?? "";
      }
      return BitConverter.ToString(Encoding.UTF8.GetBytes("")); // placeholder
    } finally { WTSFreeMemory(buf); }
  }
  public static int State(int sid) {
    IntPtr buf; int bytes;
    if (!WTSQuerySessionInformationW(IntPtr.Zero, sid, 8, out buf, out bytes)) return -1;
    try { return Marshal.ReadInt32(buf); } finally { WTSFreeMemory(buf); }
  }
}
'@
Add-Type -TypeDefinition $code -ErrorAction SilentlyContinue
"Active console session id: " + [WtsProbe]::WTSGetActiveConsoleSessionId()
foreach ($sid in 0,1,2) {
  $st = [WtsProbe]::State($sid)
  $names = @{ 0='WTSActive'; 1='WTSConnected'; 2='WTSConnectQuery'; 3='WTSShadow'; 4='WTSDisconnected'; 5='WTSIdle'; 6='WTSListen'; 7='WTSReset'; 8='WTSDown'; 9='WTSInit' }
  $stName = if ($names.ContainsKey($st)) { $names[$st] } else { "unknown($st)" }
  "session $sid state=$st ($stName) station=$([WtsProbe]::Query($sid,6)) user=$([WtsProbe]::Query($sid,5)) domain=$([WtsProbe]::Query($sid,7))"
}

Section "schtasks query (our tasks / sample of all)"
schtasks /Query /FO LIST 2>&1 | Select-String -Pattern 'TaskName|Status|Next Run|Logon Mode' | Select-Object -First 40 | ForEach-Object { $_.Line }
"--- our candidate tasks"
schtasks /Query /FO LIST 2>&1 | Select-String -Pattern 'R52|AoE|winrt' | ForEach-Object { $_.Line }
"--- tasks owned by current user"
Get-ScheduledTask -ErrorAction SilentlyContinue | Where-Object { $_.Principal.UserId -match 'yjm1024' } | Select-Object TaskName, TaskPath, State, @{n='LogonType';e={$_.Principal.LogonType}}, @{n='RunLevel';e={$_.Principal.RunLevel}} | Format-Table -AutoSize | Out-String -Width 250

Section "tools"
foreach ($p in @('E:\Steam\steam.exe','E:\Steam\steamapps\common\AoE2DE\AoE2DE_s.exe','E:\dsh_home\workspaces\aoe\tooling\x64dbg\release\x64\x64dbg.exe','E:\dsh_home\workspaces\aoe\.tmp','C:\Program Files\RenderDoc','C:\Windows\System32\PsExec.exe','C:\Windows\System32\schtasks.exe','C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe','C:\Windows\System32\tscon.exe','C:\Windows\System32\query.exe')) { "$p => $(Test-Path -LiteralPath $p)" }
"Get-Command psexec: " + ((Get-Command PsExec, PsExec64, psexec -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source) -join ',')
"Sysinternals paths in workspace:"
Get-ChildItem -Path 'E:\dsh_home\workspaces\aoe\tooling' -Filter '*psexec*' -Recurse -ErrorAction SilentlyContinue | Select-Object -First 10 FullName | ForEach-Object { $_.FullName }
"whoami /priv:"
whoami /priv | Out-String

Section "local users"
cmd /c "net user" 2>&1 | Out-String

Section "workspace .tmp listing (current)"
Get-ChildItem 'E:\dsh_home\workspaces\aoe' -ErrorAction SilentlyContinue | Select-Object -First 5 Name | Out-String
Write-Output "===== BASELINE DONE ====="
