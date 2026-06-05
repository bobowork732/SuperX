$ErrorActionPreference = "Continue"

Write-Host "SuperX environment check"
Write-Host "------------------------"

function Check-Command($Name) {
    $cmd = Get-Command $Name -ErrorAction SilentlyContinue
    if ($cmd) {
        Write-Host "[OK] $Name -> $($cmd.Source)"
    } else {
        Write-Host "[Missing] $Name"
    }
}

Check-Command blender
Check-Command cmake
Check-Command cl
Check-Command nvcc
Check-Command nvidia-smi

$blenderRoots = @(
    "C:\Program Files\Blender Foundation",
    "$env:APPDATA\Blender Foundation\Blender"
)

foreach ($root in $blenderRoots) {
    if (Test-Path $root) {
        Write-Host "[Found] $root"
        Get-ChildItem $root -ErrorAction SilentlyContinue | Select-Object Name, FullName
    }
}
