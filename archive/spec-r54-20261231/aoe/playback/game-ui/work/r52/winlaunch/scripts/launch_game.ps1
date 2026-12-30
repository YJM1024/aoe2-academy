param(
  [string]$OutDir = 'E:\dsh_home\workspaces\aoe\.tmp\r52launch-shots',
  [string]$ReplayPath = 'E:\dsh_home\workspaces\aoe\replay\short\SP-Replay-20261217-223536.aoe2record',
  [string]$SteamExe = 'E:\Steam\steam.exe',
  [string]$GameExe = 'E:\Steam\steamapps\common\AoE2DE\AoE2DE_s.exe',
  [string]$Mode = 'steam',       # steam | direct | both
  [int]$RunSeconds = 150,
  [int]$ShotEvery = 15
)
$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Text;
public class WinList {
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr lParam);
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder sb, int max);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr hWnd, StringBuilder sb, int max);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  public static string Dump(uint pid) {
    var sb = new StringBuilder();
    EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p); if (p == pid) { var t = new StringBuilder(256); GetWindowText(h, t, 256); var c = new StringBuilder(256); GetClassName(h, c, 256); RECT r; GetWindowRect(h, out r); sb.AppendFormat("hwnd={0} vis={1} title='{2}' class='{3}' rect={4},{5},{6},{7}\n", h, IsWindowVisible(h), t, c, r.L, r.T, r.R, r.B); } return true; }, IntPtr.Zero);
    return sb.ToString();
  }
}
"@
if (-not (Test-Path -LiteralPath $OutDir)) { New-Item -ItemType Directory -Path $OutDir -Force | Out-Null }
$log = Join-Path $OutDir 'run.log'
function Log([string]$m) { $line = ('[' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '] ' + $m); Add-Content -LiteralPath $log -Value $line -Encoding UTF8; Write-Output $line }
function Shot([string]$tag) {
  $name = 'shot-{0}-{1}.png' -f (Get-Date -Format 'HHmmss'), $tag
  $p = Join-Path $OutDir $name
  try {
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
    $g.Dispose(); $bmp.Save($p, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
    Log ("SHOT $name bytes=" + (Get-Item -LiteralPath $p).Length)
  } catch { Log ("SHOT_ERR " + $_.Exception.Message) }
}
function Info([string]$tag) {
  $os = Get-CimInstance Win32_OperatingSystem
  $procs = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^(steam|steamwebhelper|gameoverlayui|AoE2DE|AoE2DE_s|AoE2DE_s\.exe)$' -or $_.Name -match 'AoE2' }
  $s = @()
  foreach ($p in $procs) { $s += ("{0}#{1}(sid{2},mem{3}MB,wnd='{4}',hwnd={5},start={6})" -f $p.Name, $p.Id, $p.SessionId, [int]($p.WorkingSet64/1MB), $p.MainWindowTitle, $p.MainWindowHandle, $p.StartTime.ToString('HH:mm:ss')) }
  Log ("INFO[$tag] procs=" + ($s -join ' ') + " freeMB=" + [int]($os.FreePhysicalMemory/1024))
  $all = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -ne '' } | ForEach-Object { ("{0}#{1}:{2}" -f $_.Name, $_.Id, $_.MainWindowTitle) }
  Log ("WINDOWS[$tag] " + ($all -join ' | '))
}
Log "=== launch_game.ps1 start user=$env:USERNAME interactive=$([Environment]::UserInteractive) pid=$PID mode=$Mode"
# list steam process windows
foreach ($p in (Get-Process -Name steam -ErrorAction SilentlyContinue)) { Log ("STEAMWIN pid=" + $p.Id + "\n" + [WinList]::Dump([uint32]$p.Id)) }
Info 'before'
$replayExists = Test-Path -LiteralPath $ReplayPath
Log "replayExists=$replayExists path=$ReplayPath"
if ($Mode -eq 'steam' -or $Mode -eq 'both') {
  try {
    $a = '-applaunch 813780 -replay "' + $ReplayPath + '"'
    Log "launching steam applaunch: $a"
    $sp = Start-Process -FilePath $SteamExe -ArgumentList $a -WorkingDirectory (Split-Path -Parent $SteamExe) -PassThru
    Log ("steam -applaunch returned pid=" + $sp.Id)
  } catch { Log ("STEAM_APPLAUNCH_ERR " + $_.Exception.Message) }
}
if ($Mode -eq 'direct' -or $Mode -eq 'both') {
  try {
    Log "launching game direct: $GameExe -replay $ReplayPath"
    $gp = Start-Process -FilePath $GameExe -ArgumentList ('-replay "' + $ReplayPath + '"') -WorkingDirectory (Split-Path -Parent $GameExe) -PassThru
    Log ("direct Start-Process returned pid=" + $gp.Id)
  } catch { Log ("DIRECT_ERR " + $_.Exception.Message) }
}
# If mode both: direct only after brief wait
$t0 = Get-Date; $next = 0
while (((Get-Date) - $t0).TotalSeconds -lt $RunSeconds) {
  $el = [int]((Get-Date) - $t0).TotalSeconds
  if ($el -ge $next) {
    Info ('t' + $el)
    Shot ('game-t' + $el)
    if ($el -eq 0) { foreach ($p in (Get-Process -Name steam -ErrorAction SilentlyContinue)) { Log ("STEAMWIN-t0 pid=" + $p.Id + "\n" + [WinList]::Dump([uint32]$p.Id)) } }
    $next += $ShotEvery
  }
  Start-Sleep -Seconds 1
}
Shot 'game-end'
Info 'end'
Log '=== launch_game.ps1 end'
