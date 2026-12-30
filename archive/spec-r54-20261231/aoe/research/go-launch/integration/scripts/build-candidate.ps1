# Build the research candidate gocade with pure-Go engine management.
#
# It copies client/ (without client/bin) into .tmp/go-launch/candidate/gocade,
# overlays the files under integration/overlay/ (pure-Go engine adapter,
# internal/winproc, session launch/readiness changes, one-command CLI changes),
# and builds .tmp/go-launch/candidate/gocade-candidate.exe.
#
# client/ is never modified. The candidate is not the frozen delivery binary;
# it is the research integration build that demonstrates the same gocade
# program doing attach/launch/capture/verify with pure-Go engine handling.
param(
    [string]$CandidateDir = '',
    [string]$Out = ''
)
$ErrorActionPreference = 'Stop'
$root = 'E:\dsh_home\workspaces\aoe'
$src = Join-Path $root 'client'
$ov = Join-Path $root 'research\go-launch\integration\overlay'
$candRoot = Join-Path $root '.tmp\go-launch\candidate'
$cand = if ($CandidateDir) { $CandidateDir } else { Join-Path $candRoot 'gocade' }
$out = if ($Out) { $Out } else { Join-Path $candRoot 'gocade-candidate.exe' }
if (Test-Path $cand) {
    throw "candidate tree already exists: $cand. Move it aside first; this script does not delete directories."
}
New-Item -ItemType Directory -Force -Path $cand, (Join-Path $root '.tmp\go-launch\gocache'), (Join-Path $root '.tmp\go-launch\gotmp') | Out-Null
Get-ChildItem $src -Force | Where-Object { $_.Name -ne 'bin' } | ForEach-Object {
    Copy-Item -Recurse -Force $_.FullName (Join-Path $cand $_.Name)
}
# Overlay every file except go.mod/go.sum: overlay/go.mod only exists so that
# `go vet ./...` in research/go-launch does not treat overlay/ as part of the
# golaunch module.
Get-ChildItem $ov -Recurse -File | Where-Object { $_.Name -notin @('go.mod', 'go.sum') } | ForEach-Object {
    $rel = $_.FullName.Substring($ov.Length + 1)
    $dest = Join-Path $cand $rel
    New-Item -ItemType Directory -Force -Path (Split-Path $dest -Parent) | Out-Null
    Copy-Item -Force $_.FullName $dest
}
$go = Join-Path $root 'tooling\go\bin\go.exe'
# The client module deps are already in .tmp/go-impl/gomodcache; using it
# read-only avoids a network download. Build caches stay under .tmp/go-launch.
$env:GOMODCACHE = Join-Path $root '.tmp\go-impl\gomodcache'
$env:GOCACHE = Join-Path $root '.tmp\go-launch\gocache'
$env:GOTMPDIR = Join-Path $root '.tmp\go-launch\gotmp'
$env:GOPROXY = 'off'
$env:GOFLAGS = '-mod=mod'
$env:GOSUMDB = 'off'
Push-Location $cand
try {
    & $go build -o $out ./cmd/gocade
    if ($LASTEXITCODE -ne 0) { throw "go build failed: $LASTEXITCODE" }
    & $go vet ./...
    if ($LASTEXITCODE -ne 0) { throw "go vet failed: $LASTEXITCODE" }
} finally {
    Pop-Location
}
$h = Get-FileHash -LiteralPath $out -Algorithm SHA256
Write-Output "candidate=$out"
Write-Output "sha256=$($h.Hash.ToLower())"
Write-Output "size=$((Get-Item -LiteralPath $out).Length)"
