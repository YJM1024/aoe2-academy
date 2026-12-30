param(
  [string]$OutDir = 'E:\dsh_home\workspaces\aoe\.tmp\r52launch-shots',
  [string]$SteamExe = 'E:\Steam\steam.exe',
  [int]$RunSeconds = 75
)
$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
if (-not (Test-Path -LiteralPath $OutDir)) { New-Item -ItemType Directory -Path $OutDir -Force | Out-Null }
$log = Join-Path $OutDir 'run.log'
function Log([string]$m) {
  $line = ('[' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '] ' + $m)
  Add-Content -LiteralPath $log -Value $line -Encoding UTF8
  Write-Output $line
}
$script:n = 0
function Shot([string]$tag) {
  $script:n++
  $name = 'shot-{0:D3}-{1}.png' -f $script:n, $tag
  $p = Join-Path $OutDir $name
  try {
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
    $g.Dispose()
    $bmp.Save($p, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    $len = (Get-Item -LiteralPath $p).Length
    Log ("SHOT $name bytes=$len")
  } catch {
    Log ("SHOT_ERR $name " + $_.Exception.Message)
  }
}
function SnapInfo([string]$tag) {
  $procs = Get-Process -Name steam,steamwebhelper,AoE2DE_s,AoE2DE,gameoverlayui,steamservice -ErrorAction SilentlyContinue
  $s = @()
  foreach ($p in $procs) { $s += ("{0}#{1}(sid{2},mem{3}MB,wnd='{4}')" -f $p.Name, $p.Id, $p.SessionId, [int]($p.WorkingSet64/1MB), $p.MainWindowTitle) }
  $os = Get-CimInstance Win32_OperatingSystem
  Log ("INFO[$tag] procs=" + ($s -join ' ') + " freeMB=" + [int]($os.FreePhysicalMemory/1024))
  $all = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -ne '' } | ForEach-Object { ("{0}#{1}:{2}" -f $_.Name, $_.Id, $_.MainWindowTitle) }
  Log ("WINDOWS[$tag] " + ($all -join ' | '))
}
Log "=== launch_steam.ps1 start user=$env:USERNAME interactive=$([Environment]::UserInteractive) pid=$PID"
SnapInfo 'before'
$steamRunning = @(Get-Process -Name steam -ErrorAction SilentlyContinue).Count -gt 0
if (-not $steamRunning) {
  Log "starting steam: $SteamExe"
  try {
    $sp = Start-Process -FilePath $SteamExe -WorkingDirectory (Split-Path -Parent $SteamExe) -PassThru
    Log ("Start-Process returned pid=" + $sp.Id)
  } catch { Log ("START_STEAM_ERR " + $_.Exception.Message) }
} else { Log "steam already running" }
$t0 = Get-Date
$next = 0
while (((Get-Date) - $t0).TotalSeconds -lt $RunSeconds) {
  $el = [int]((Get-Date) - $t0).TotalSeconds
  if ($el -ge $next) {
    Shot ('steam-t' + $el)
    SnapInfo ('t' + $el)
    $next += 15
  }
  Start-Sleep -Seconds 1
}
Shot 'steam-end'
SnapInfo 'end'
Log '=== launch_steam.ps1 end'
