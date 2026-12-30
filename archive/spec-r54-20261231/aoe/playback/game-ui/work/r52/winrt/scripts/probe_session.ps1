# R52 winrt interactive-session probe (read-only).
# Records: session id, window station, desktop, visible windows, screen bounds, DPI,
# and tries a GDI screen capture via System.Windows.Forms.CopyFromScreen.
# Output dir is passed as first arg (default E:\dsh_home\workspaces\aoe\.tmp).
param(
  [string]$OutDir = 'E:\dsh_home\workspaces\aoe\.tmp',
  [string]$Tag = 'probe'
)
$ErrorActionPreference = 'Continue'
try { $OutDir = [System.IO.Path]::GetFullPath($OutDir) } catch {}
if (-not (Test-Path -LiteralPath $OutDir)) { New-Item -ItemType Directory -Path $OutDir -Force | Out-Null }
$log = Join-Path $OutDir ("r52winrt_" + $Tag + "_result.txt")
$png = Join-Path $OutDir ("r52winrt_" + $Tag + "_screen.png")
$lines = New-Object System.Collections.Generic.List[string]
function L($s) { $lines.Add([string]$s); Write-Output $s }
function Save() { try { [System.IO.File]::WriteAllLines($log, $lines) } catch { Write-Output ("SAVE-ERR: " + $_.Exception.Message) } }

$code = @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public static class U32 {
  [DllImport("user32.dll")] public static extern IntPtr GetProcessWindowStation();
  [DllImport("user32.dll")] public static extern IntPtr GetThreadDesktop(uint threadId);
  [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
  [DllImport("user32.dll", CharSet=CharSet.Unicode)]
  public static extern bool GetUserObjectInformationW(IntPtr hObj, int idx, StringBuilder pv, int n, out int needed);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowTextW(IntPtr h, StringBuilder sb, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassNameW(IntPtr h, StringBuilder sb, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern int GetSystemMetrics(int idx);
  [DllImport("user32.dll")] public static extern IntPtr GetDC(IntPtr h);
  [DllImport("user32.dll")] public static extern int ReleaseDC(IntPtr h, IntPtr dc);
  [DllImport("gdi32.dll")] public static extern int GetDeviceCaps(IntPtr dc, int idx);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern IntPtr GetDesktopWindow();
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr p);
  public delegate bool EnumProc(IntPtr h, IntPtr p);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L; public int T; public int R; public int B; }
  public static string ObjName(IntPtr h) {
    var sb = new StringBuilder(256); int n;
    if (!GetUserObjectInformationW(h, 2, sb, 512, out n)) return "ERR:" + Marshal.GetLastWin32Error();
    return sb.ToString();
  }
  public static string ProcName(uint pid) {
    try { return System.Diagnostics.Process.GetProcessById((int)pid).ProcessName; } catch { return "?"; }
  }
  public static string EnumVisibleWindows() {
    var res = new StringBuilder();
    EnumWindows(delegate(IntPtr h, IntPtr p) {
      if (!IsWindowVisible(h)) return true;
      var t = new StringBuilder(256); GetWindowTextW(h, t, 256);
      var c = new StringBuilder(256); GetClassNameW(h, c, 256);
      RECT r; GetWindowRect(h, out r);
      uint pid; GetWindowThreadProcessId(h, out pid);
      if (t.Length > 0 || (r.R - r.L) > 200) {
        res.AppendFormat("hwnd=0x{0:X} pid={1} proc={2} class={3} rect=({4},{5},{6},{7}) title={8}\n", h.ToInt64(), pid, ProcName(pid), c, r.L, r.T, r.R - r.L, r.B - r.T, t);
      }
      return true;
    }, IntPtr.Zero);
    return res.ToString();
  }
}
'@
try { Add-Type -TypeDefinition $code -ErrorAction Stop } catch { L ("Add-Type-ERR: " + $_.Exception.Message) }

try { [U32]::SetProcessDPIAware() | Out-Null } catch {}
L "== probe start: $(Get-Date -Format o)"
L ("user=" + [System.Security.Principal.WindowsIdentity]::GetCurrent().Name)
L ("sessionId=" + [System.Diagnostics.Process]::GetCurrentProcess().SessionId)
L ("is64bitProcess=" + [Environment]::Is64BitProcess)
try { L ("windowStation=" + [U32]::ObjName([U32]::GetProcessWindowStation())) } catch { L ("windowStation-ERR " + $_.Exception.Message) }
try { L ("desktop=" + [U32]::ObjName([U32]::GetThreadDesktop([U32]::GetCurrentThreadId()))) } catch { L ("desktop-ERR " + $_.Exception.Message) }
L ("interactiveSessionFlag=" + [Environment]::UserInteractive)
L ("SM_REMOTESESSION=" + [U32]::GetSystemMetrics(0x1000))
L ("SM_CXSCREEN=" + [U32]::GetSystemMetrics(0) + " SM_CYSCREEN=" + [U32]::GetSystemMetrics(1))
L ("SM_XVIRTUALSCREEN=" + [U32]::GetSystemMetrics(76) + " SM_YVIRTUALSCREEN=" + [U32]::GetSystemMetrics(77) + " SM_CXVIRTUALSCREEN=" + [U32]::GetSystemMetrics(78) + " SM_CYVIRTUALSCREEN=" + [U32]::GetSystemMetrics(79))
try { $dc = [U32]::GetDC([IntPtr]::Zero); L ("LOGPIXELSX=" + [U32]::GetDeviceCaps($dc, 88) + " LOGPIXELSY=" + [U32]::GetDeviceCaps($dc, 90) + " DESKTOPHORZRES=" + [U32]::GetDeviceCaps($dc, 118) + " DESKTOPVERTRES=" + [U32]::GetDeviceCaps($dc, 117) + " HORZRES=" + [U32]::GetDeviceCaps($dc, 8) + " VERTRES=" + [U32]::GetDeviceCaps($dc, 10)); [U32]::ReleaseDC([IntPtr]::Zero, $dc) | Out-Null } catch { L ("gdi-ERR " + $_.Exception.Message) }
try { L ("foregroundHwnd=0x" + ([U32]::GetForegroundWindow().ToInt64()).ToString("X")) } catch {}

L "== visible windows"
try { L ([U32]::EnumVisibleWindows()) } catch { L ("enum-ERR " + $_.Exception.Message) }

L "== screen capture"
$capOk = $false
try {
  Add-Type -AssemblyName System.Windows.Forms -ErrorAction Stop
  Add-Type -AssemblyName System.Drawing -ErrorAction Stop
  $vs = [System.Windows.Forms.SystemInformation]::VirtualScreen
  $scr = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  L ("Screen.PrimaryScreen=" + $scr.X + "," + $scr.Y + "," + $scr.Width + "," + $scr.Height)
  L ("SystemInformation.VirtualScreen=" + $vs.X + "," + $vs.Y + "," + $vs.Width + "," + $vs.Height)
  if ($vs.Width -gt 0 -and $vs.Height -gt 0) {
    $bmp = New-Object System.Drawing.Bitmap $vs.Width, $vs.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($vs.X, $vs.Y, 0, 0, $bmp.Size)
    $g.Dispose()
    $bmp.Save($png, [System.Drawing.Imaging.ImageFormat]::Png)
    # sample a few pixels to detect all-black
    $sum = 0; $n = 0; $nonzero = 0
    for ($y = 0; $y -lt $bmp.Height; $y += [Math]::Max(1, [int]($bmp.Height / 20))) {
      for ($x = 0; $x -lt $bmp.Width; $x += [Math]::Max(1, [int]($bmp.Width / 20))) {
        $px = $bmp.GetPixel($x, $y); $sum += ($px.R + $px.G + $px.B); $n++; if (($px.R + $px.G + $px.B) -gt 0) { $nonzero++ }
      }
    }
    $bmp.Dispose()
    L ("capture=OK file=$png bytes=" + (Get-Item -LiteralPath $png).Length + " sampledPixels=$n nonzeroColorPixels=$nonzero meanChannelSum=" + [math]::Round($sum / [math]::Max(1,$n),2))
    $capOk = $true
  } else { L "capture=SKIP zero virtual screen" }
} catch {
  L ("capture=FAIL " + $_.Exception.GetType().FullName + ": " + $_.Exception.Message)
  if ($_.Exception.InnerException) { L ("capture-inner: " + $_.Exception.InnerException.Message) }
}

L ("== DONE " + $(if ($capOk) { "CAPTURE_OK" } else { "CAPTURE_FAILED" }) + " at " + (Get-Date -Format o))
Save
