$ErrorActionPreference = "Stop"

$root = Resolve-Path (Join-Path $PSScriptRoot "..")
$zipPath = Join-Path $root "SuperX-v0.3-addon.zip"
if (Test-Path $zipPath) {
    Remove-Item $zipPath
}
Compress-Archive -Path (Join-Path $root "superx_blender") -DestinationPath $zipPath
Write-Host "Created $zipPath"
