$ErrorActionPreference = "Stop"
. "$PSScriptRoot/use-pilot-toolchain.ps1"
$build = Join-Path $PSScriptRoot build
$binary = Join-Path $build pilot.exe
$original = Get-Content -LiteralPath "$build/manifest.json" -Raw | ConvertFrom-Json
$binaryHash = (Get-FileHash -LiteralPath $binary).Hash.ToLowerInvariant()
if ($binaryHash -ne $original.binary_sha256) { throw "The pilot binary differs from the full-evidence preparation." }

$limited = Join-Path $build limited
New-Item -ItemType Directory -Force $limited | Out-Null
$project = "Main-" + [guid]::NewGuid().ToString("N")
$evidence = Join-Path $limited "$project.txt"
$entry = "1400014c3"
$headless = Join-Path $env:GHIDRA_INSTALL_DIR support/analyzeHeadless.bat
& $headless $limited $project -import $binary -scriptPath "$PSScriptRoot/ghidra" -postScript ExportPilot.java $evidence $entry -deleteProject
if ($LASTEXITCODE -or !(Test-Path -LiteralPath $evidence)) { throw "Ghidra did not export main." }
$header = "/* FUN_$entry @ $entry */"
if (!(Select-String -LiteralPath $evidence -SimpleMatch $header -Quiet)) {
    throw "The main excerpt is missing the expected function header."
}
Move-Item -LiteralPath $evidence -Destination "$limited/evidence.txt" -Force
$original.evidence_sha256 = (Get-FileHash -LiteralPath "$limited/evidence.txt").Hash.ToLowerInvariant()
$original.ghidra = "12.2"
$original.java = (javac -version | Select-Object -First 1)
$original | Add-Member -NotePropertyName function_address -NotePropertyValue $entry
$original | ConvertTo-Json | Set-Content -LiteralPath "$limited/manifest.json" -Encoding utf8
$original | ConvertTo-Json
