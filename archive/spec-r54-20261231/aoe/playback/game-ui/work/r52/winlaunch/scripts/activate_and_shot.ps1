param(
  [string]$OutDir = 'E:\dsh_home\workspaces\aoe\.tmp\r52launch-shots',
  [string]$ProcessNames = 'steam,AoE2DE_s,AoE2DE',
  [string]$OpenUri = '',
  [int]$WaitBeforeShot = 3,
  [string]$Tag = 'act'
)
$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Text;
public class Win32Fg {
  [DllImport("user32.dll")] public static extern bool ShowWindowAsync(IntPtr hWnd, int nCmdShow);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr hWnd);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder sb, int max);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr hWnd, StringBuilder sb, int max);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool attach);
  [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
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
Log "=== activate_and_shot start user=$env:USERNAME interactive=$([Environment]::UserInteractive) pid=$PID tag=$Tag"
$names = $ProcessNames.Split(',') | ForEach-Object { $_.Trim() }
$hit = $false
$procs = Get-Process -ErrorAction SilentlyContinue | Where-Object { $names -contains $_.Name }
foreach ($p in $procs) {
  Log ("proc {0}#{1} sid={2} wnd='{3}' handle={4}" -f $p.Name, $p.Id, $p.SessionId, $p.MainWindowTitle, $p.MainWindowHandle)
  if ($p.MainWindowHandle -ne [IntPtr]::Zero) {
    $h = $p.MainWindowHandle
    $iconic = [Win32Fg]::IsIconic($h)
    if ($iconic) { [Win32Fg]::ShowWindowAsync($h, 9) | Out-Null; Start-Sleep -Milliseconds 500 }
    # enumerate owned visible top-level windows of that pid too
    $fg = [Win32Fg]::GetForegroundWindow()
    $thr = [Win32Fg]::GetWindowThreadProcessId($fg, [ref]([uint32]0))
    [Win32Fg]::AttachThreadInput([Win32Fg]::GetCurrentThreadId(), $thr, $true) | Out-Null
    [Win32Fg]::BringWindowToTop($h) | Out-Null
    [Win32Fg]::SetForegroundWindow($h) | Out-Null
    [Win32Fg]::AttachThreadInput([Win32Fg]::GetCurrentThreadId(), $thr, $false) | Out-Null
    $hit = $true
    Log ("activated {0}#{1} iconic={2} ok={3}" -f $p.Name, $p.Id, $iconic, ([Win32Fg]::GetForegroundWindow() -eq $h))
  }
}
if ($OpenUri -ne '') { try { Start-Process $OpenUri; Log "started uri $OpenUri" } catch { Log ("URI_ERR " + $_.Exception.Message) } }
Start-Sleep -Seconds $WaitBeforeShot
Shot $Tag
$fg2 = [Win32Fg]::GetForegroundWindow()
$sb = New-Object System.Text.StringBuilder 256; [Win32Fg]::GetWindowText($fg2, $sb, 256) | Out-Null
$cb = New-Object System.Text.StringBuilder 256; [Win32Fg]::GetClassName($fg2, $cb, 256) | Out-Null
$fgpid = [uint32]0; [Win32Fg]::GetWindowThreadProcessId($fg2, [ref]$fgpid) | Out-Null
Log ("FOREGROUND title='{0}' class='{1}' pid={2}" -f $sb.ToString(), $cb.ToString(), $fgpid)
Log '=== activate_and_shot end'
