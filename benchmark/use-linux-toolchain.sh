# Source this in Ubuntu WSL from a Bash shell.
benchmark_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export GHIDRA_INSTALL_DIR="$benchmark_root/build/ghidra_12.2_PUBLIC"
export JAVA_HOME="$benchmark_root/build/linux/jdk-25.0.5.1+2"
export PATH="$benchmark_root/build/linux/node-v24.22.1-linux-x64/bin:$JAVA_HOME/bin:$PATH"
benchmark_rea="$benchmark_root/build/linux/node_modules/rea-agents/scripts/rea.mjs"
