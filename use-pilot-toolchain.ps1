# Activate the workspace-local Windows toolchain in the current shell.
$env:GHIDRA_INSTALL_DIR = (Resolve-Path "$PSScriptRoot/build/ghidra_12.2_PUBLIC" -ErrorAction Stop).Path
$env:JAVA_HOME = (Resolve-Path "$PSScriptRoot/build/jdk-25.0.5.1+2" -ErrorAction Stop).Path
$pilotNode = (Resolve-Path "$PSScriptRoot/build/node-v24.22.1-win-x64" -ErrorAction Stop).Path
$env:Path = "$pilotNode;$env:JAVA_HOME/bin;$env:Path"
