# R52 winrt interactive-session probe 2: confirm GUI window creation + child process session,
# integrity level, GPU / audio / display refresh, and live user-activity evidence.
# Read-only; writes only under OutDir.
param(
  [string]$OutDir = 'E:\dsh_home\workspaces\aoe\.tmp'
)
$ErrorActionPreference = 'Continue'
if (-not (Test-Path -LiteralPath $OutDir)) { New-Item -ItemType Directory -Path $OutDir -Force | Out-Null }
$log = Join-Path $OutDir 'r52winrt_interactive2_result.txt'
$lines = New-Object System.Collections.Generic.List[string]
function L($s) { $lines.Add([string]$s); Write-Output $s }
function Save() { try { [System.IO.File]::WriteAllLines($log, $lines) } catch { Write-Output ("SAVE-ERR: " + $_.Exception.Message) } }

L "== probe2 start: $(Get-Date -Format o)"
L ("sessionId=" + [System.Diagnostics.Process]::GetCurrentProcess().SessionId)
L ("user=" + [System.Security.Principal.WindowsIdentity]::GetCurrent().Name)
try {
  $id = [System.Security.Principal.WindowsIdentity]::GetCurrent()
  $p = New-Object System.Security.Principal.WindowsPrincipal($id)
  L ("isAdminRole=" + $p.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator))
  L ("tokenElevationType=" + $id.ImpersonationLevel)
} catch { L ("id-ERR " + $_.Exception.Message) }
try { L ("integrityLevel=" + (whoami /groups | Select-String -Pattern 'Mandatory Label' | ForEach-Object { $_.Line.Trim() })) } catch {}
L ("commandLine=" + [Environment]::CommandLine)

L "== child process session test"
$cp = Start-Process -FilePath 'powershell.exe' -ArgumentList '-NoProfile','-Command','Start-Sleep -Seconds 8' -WindowStyle Hidden -PassThru
Start-Sleep -Milliseconds 800
try { L ("child pid=" + $cp.Id + " sessionId=" + (Get-Process -Id $cp.Id).SessionId + " path=" + $cp.Path) } catch { L ("child-ERR " + $_.Exception.Message) }
try { Stop-Process -Id $cp.Id -Force -ErrorAction SilentlyContinue } catch {}

L "== GPU / display / audio"
try { Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion, VideoProcessor, CurrentHorizontalResolution, CurrentVerticalResolution, CurrentRefreshRate, Status | Format-List | Out-String | ForEach-Object { L $_.Trim() } } catch { L ("gpu-ERR " + $_.Exception.Message) }
try { Get-CimInstance Win32_SoundDevice | Select-Object Name, Status | Format-Table -AutoSize | Out-String | ForEach-Object { L $_.Trim() } } catch { L ("snd-ERR " + $_.Exception.Message) }
try { Add-Type -AssemblyName System.Windows.Forms; foreach ($s in [System.Windows.Forms.Screen]::AllScreens) { L ("screen " + $s.DeviceName + " primary=" + $s.Primary + " bounds=" + $s.Bounds.Width + "x" + $s.Bounds.Height) } } catch { L ("screen-ERR " + $_.Exception.Message) }
try { $online = Get-CimInstance Win32_Process -Filter "Name='explorer.exe'" | Select-Object ProcessId, SessionId; L ("explorer=" + ($online | Out-String).Trim()) } catch {}

L "== GUI window creation test (WinForms, proves WinSta0\Default desktop accepts windows)"
try {
  Add-Type -AssemblyName System.Windows.Forms -ErrorAction Stop
  Add-Type -AssemblyName System.Drawing -ErrorAction Stop
  $form = New-Object System.Windows.Forms.Form
  $form.Text = 'R52-WinRT-Probe2'
  $form.StartPosition = 'Manual'
  $form.Location = New-Object System.Drawing.Point(-3000, -3000)   # off-screen so the user's desktop is not covered
  $form.Size = New-Object System.Drawing.Size(300, 120)
  $form.ShowInTaskbar = $false
  $form.Show()
  [System.Windows.Forms.Application]::DoEvents()
  $h = $form.Handle
  L ("form handle=0x" + ([int64]$h).ToString('X') + " visible=" + $form.Visible)
  $timer = New-Object System.Windows.Forms.Timer
  $timer.Interval = 1500
  $timer.Add_Tick({ $timer.Stop(); $form.Close() })
  $timer.Start()
  [System.Windows.Forms.Application]::Run($form)
  L "form closed by timer OK"
} catch { L ("form-ERR " + $_.Exception.GetType().FullName + ": " + $_.Exception.Message) }

L "== steam / game file facts (no launch)"
foreach ($p in @('E:\Steam\steam.exe','E:\Steam\steamapps\common\AoE2DE\AoE2DE_s.exe','E:\Steam\steamapps\common\AoE2DE\AoE2DE.exe')) {
  try { $f = Get-Item -LiteralPath $p -ErrorAction Stop; L ("$p size=" + $f.Length + " mtime=" + $f.LastWriteTime.ToString('o')) } catch { L "$p MISSING" }
}
try { $g = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match '^(steam|AoE2DE|AoE2DE_s|x64dbg)$' } | Select-Object ProcessName, Id, SessionId; L ("game/steam processes now: " + $(if ($g) { ($g | Out-String).Trim() } else { 'none' })) } catch {}

L ("== DONE " + (Get-Date -Format o))
Save
