$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$build = Join-Path $root build
$binary = Join-Path $build pilot.exe
$headless = Join-Path $env:GHIDRA_INSTALL_DIR support/analyzeHeadless.bat
if (!(Test-Path -LiteralPath $headless)) { throw "Set GHIDRA_INSTALL_DIR to the Ghidra installation." }
New-Item -ItemType Directory -Force $build | Out-Null
gcc -std=c11 -O0 -Wall -Wextra -Werror '-Wl,--no-insert-timestamp' -o $binary "$root/fixture/pilot.c"
if ($LASTEXITCODE) { throw "GCC failed." }
strip --strip-all $binary
if ($LASTEXITCODE) { throw "Strip failed." }
foreach ($case in @(@('-3','0 low',0),@('5','20 middle',0),@('15','50 high',0),@('99','60 high',0),@('abc','invalid',2))) {
    $output = $case[0] | & $binary
    if ($output -ne $case[1] -or $LASTEXITCODE -ne $case[2]) { throw "Fixture failed for $($case[0])." }
    Write-Output "$($case[0]) -> $output (exit $LASTEXITCODE)"
}

# Stage fresh evidence to avoid treating a stale export as a successful run.
$project = "Pilot-" + [guid]::NewGuid().ToString("N")
$evidence = Join-Path $build "$project.txt"
& $headless $build $project -import $binary -scriptPath "$root/ghidra" -postScript ExportPilot.java $evidence -deleteProject
if ($LASTEXITCODE -or !(Test-Path -LiteralPath $evidence) -or (Get-Item -LiteralPath $evidence).Length -eq 0) {
    throw "Ghidra did not produce decompiler evidence."
}
Move-Item -LiteralPath $evidence -Destination "$build/evidence.txt" -Force
$properties = Get-Content -LiteralPath (Join-Path $env:GHIDRA_INSTALL_DIR Ghidra/application.properties)
$manifest = @{
    binary_sha256 = (Get-FileHash $binary).Hash.ToLowerInvariant()
    evidence_sha256 = (Get-FileHash "$build/evidence.txt").Hash.ToLowerInvariant()
    ghidra = (($properties | Select-String '^application.version=').Line -split '=', 2)[1]
    java = (javac -version | Select-Object -First 1)
    gcc = (gcc -dumpfullversion)
    target = (gcc -dumpmachine)
    strip = (strip --version | Select-Object -First 1)
}
$manifest | ConvertTo-Json | Set-Content -LiteralPath "$build/manifest.json" -Encoding utf8
$manifest | ConvertTo-Json
