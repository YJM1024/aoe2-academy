# R52 winrt probe 3: (a) record the interactive-task environment that Steam/game would inherit;
# (b) verify that a GUI process launched from the interactive task survives the task's exit,
#     staying in Session 1.  Uses only notepad.exe (harmless built-in app), never Steam/game.
param(
  [string]$OutDir = 'E:\dsh_home\workspaces\aoe\.tmp'
)
$ErrorActionPreference = 'Continue'
if (-not (Test-Path -LiteralPath $OutDir)) { New-Item -ItemType Directory -Path $OutDir -Force | Out-Null }
$log = Join-Path $OutDir 'r52winrt_launch_result.txt'
$lines = New-Object System.Collections.Generic.List[string]
function L($s) { $lines.Add([string]$s); Write-Output $s }
function Save() { try { [System.IO.File]::WriteAllLines($log, $lines) } catch {} }

L "== launch probe start: $(Get-Date -Format o)"
L ("sessionId=" + [System.Diagnostics.Process]::GetCurrentProcess().SessionId)
L ("user=" + [System.Security.Principal.WindowsIdentity]::GetCurrent().Name)
foreach ($n in 'USERPROFILE','APPDATA','LOCALAPPDATA','TEMP','TMP','USERNAME','USERDOMAIN','HOMEDRIVE','HOMEPATH','SystemRoot','PROGRAMFILES','PROGRAMFILES(X86)','COMPUTERNAME','SESSIONNAME','PATH') {
  L ("env." + $n + "=" + [Environment]::GetEnvironmentVariable($n))
}
try { L ("whoami_groups=" + ((whoami /groups | Select-String -Pattern 'Mandatory Label') | ForEach-Object { $_.Line.Trim() })) } catch {}
try { L ("isAdminRole=" + (New-Object System.Security.Principal.WindowsPrincipal([System.Security.Principal.WindowsIdentity]::GetCurrent())).IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)) } catch {}
try { L ("cwd=" + [Environment]::CurrentDirectory) } catch {}

L "== launch notepad.exe as a detached child and exit the task immediately"
$exe = 'C:\Windows\System32\notepad.exe'
if (-not (Test-Path -LiteralPath $exe)) { $exe = 'C:\Windows\notepad.exe' }
L ("exe=" + $exe + " exists=" + (Test-Path -LiteralPath $exe))
try {
  $p = Start-Process -FilePath $exe -PassThru -WindowStyle Minimized
  L ("started pid=" + $p.Id + " sessionId=" + (Get-Process -Id $p.Id -ErrorAction SilentlyContinue).SessionId)
  # write pid so the follow-up check can identify it
  [System.IO.File]::WriteAllText((Join-Path $OutDir 'r52winrt_notepad_pid.txt'), [string]$p.Id)
} catch { L ("start-ERR " + $_.Exception.Message) }
L ("== launching script exiting at " + (Get-Date -Format o))
Save
