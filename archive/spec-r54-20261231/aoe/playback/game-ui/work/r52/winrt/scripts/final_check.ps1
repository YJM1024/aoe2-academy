$ErrorActionPreference = 'Continue'
Write-Output "== final check $(Get-Date -Format o)"
Write-Output "-- our scheduled tasks (should be none)"
$t = Get-ScheduledTask -ErrorAction SilentlyContinue | Where-Object { $_.TaskName -like 'R52-WinRT*' }
if ($t) { $t | Select-Object TaskName, State | Format-Table -AutoSize | Out-String } else { "none" }
Write-Output "-- notepad / game / steam / x64dbg processes"
$p = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match '^(notepad|steam|AoE2DE|AoE2DE_s|x64dbg)$' }
if ($p) { $p | Select-Object ProcessName, Id, SessionId | Format-Table -AutoSize | Out-String } else { "none" }
Write-Output "-- memory"
$os = Get-CimInstance Win32_OperatingSystem
"TotalGB=" + [math]::Round($os.TotalVisibleMemorySize/1MB,2) + " FreeGB=" + [math]::Round($os.FreePhysicalMemory/1MB,2)
Write-Output "-- interactive session and current logged-on user state"
Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices;
public static class Wts2 {
  [DllImport("wtsapi32.dll", SetLastError=true)] static extern bool WTSQuerySessionInformationW(IntPtr h, int sid, int info, out IntPtr buf, out int bytes);
  [DllImport("wtsapi32.dll")] static extern void WTSFreeMemory(IntPtr p);
  public static string Q(int sid, int info) { IntPtr b; int n; if (!WTSQuerySessionInformationW(IntPtr.Zero, sid, info, out b, out n)) return "ERR:"+Marshal.GetLastWin32Error(); try { return info==8 ? Marshal.ReadInt32(b).ToString() : (Marshal.PtrToStringUni(b) ?? ""); } finally { WTSFreeMemory(b); } }
}
'@ -ErrorAction SilentlyContinue
foreach ($sid in 0,1) { "sid=$sid state=" + [Wts2]::Q($sid,8) + " station=" + [Wts2]::Q($sid,6) + " user=" + [Wts2]::Q($sid,5) }
Write-Output "-- interactive shell/explorer alive?"
Get-Process -Name explorer -ErrorAction SilentlyContinue | Select-Object Id, SessionId | Format-Table -AutoSize | Out-String
Write-Output "-- r52winrt files left in Windows .tmp"
Get-ChildItem 'E:\dsh_home\workspaces\aoe\.tmp' -Filter 'r52winrt*' -ErrorAction SilentlyContinue | Select-Object Name, Length | Format-Table -AutoSize | Out-String
Get-ChildItem 'E:\dsh_home\workspaces\aoe\.tmp' -Filter 'probe_helper_check.ps1' -ErrorAction SilentlyContinue | Select-Object Name, Length | Format-Table -AutoSize | Out-String
