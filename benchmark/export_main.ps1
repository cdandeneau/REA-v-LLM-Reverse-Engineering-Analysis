param(
    [Parameter(Mandatory)] [ValidatePattern('^[a-z]+(-[a-z]+)?$')] [string] $Target,
    [Parameter(Mandatory)] [ValidatePattern('^[0-9a-fA-F]{8,16}$')] [string] $Address
)
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
. "$root/use-pilot-toolchain.ps1"
$targetDir = (Resolve-Path "$root/build/benchmark/$Target").Path
$project = "Benchmark-" + [guid]::NewGuid().ToString("N")
$output = Join-Path $targetDir "$project.txt"
$scriptPath = "$root/ghidra"
$seedArguments = @()
$trackedSeed = "$PSScriptRoot/seeds/$Target.tsv"
if (Test-Path -LiteralPath $trackedSeed) {
    Copy-Item -LiteralPath $trackedSeed -Destination "$targetDir/seeds.tsv" -Force
}
if (Test-Path -LiteralPath "$targetDir/seeds.tsv") {
    $scriptPath = Join-Path $targetDir scripts
    New-Item -ItemType Directory -Force $scriptPath | Out-Null
    Copy-Item -LiteralPath "$root/ghidra/ExportPilot.java" -Destination $scriptPath
    Copy-Item -LiteralPath "$root/node_modules/rea-agents/bridge/ghidra/ReaGhidraApplySeeds.java" -Destination $scriptPath
    $seedArguments = @("-preScript", "ReaGhidraApplySeeds.java", "$targetDir/seeds.tsv")
}
$arguments = @($targetDir, $project, "-import", "$targetDir/target", "-scriptPath", $scriptPath)
$arguments += $seedArguments
$arguments += @("-postScript", "ExportPilot.java", $output, $Address, "-deleteProject")
& "$env:GHIDRA_INSTALL_DIR/support/analyzeHeadless.bat" @arguments *> "$targetDir/ghidra.log"
if ($LASTEXITCODE -or !(Test-Path -LiteralPath $output) -or !(Select-String -LiteralPath $output -SimpleMatch "@ $Address */" -Quiet)) {
    throw "Ghidra did not export the requested main function. See $targetDir/ghidra.log."
}
Move-Item -LiteralPath $output -Destination "$targetDir/evidence.txt" -Force
python "$PSScriptRoot/record_manifest.py" $Target $Address
if ($LASTEXITCODE) { throw "Could not record the benchmark manifest." }
