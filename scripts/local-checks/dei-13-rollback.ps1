param(
    [switch]$InjectCandidateSmokeFailure
)

$ErrorActionPreference = 'Stop'
$scriptPath = (Resolve-Path (Join-Path $PSScriptRoot 'dei-13-rollback-wsl.sh')).Path
$wslScript = & wsl.exe -d Ubuntu -- wslpath -u ($scriptPath -replace '\\', '/')
if ($LASTEXITCODE -ne 0 -or -not $wslScript) {
    throw 'Could not resolve the authoritative WSL2 rollback script'
}
$wslScript = $wslScript.Trim()

if ($InjectCandidateSmokeFailure) {
    & wsl.exe -d Ubuntu -- env DEI13_INJECT_CANDIDATE_SMOKE_FAILURE=1 bash $wslScript
} else {
    & wsl.exe -d Ubuntu -- bash $wslScript
}
exit $LASTEXITCODE
