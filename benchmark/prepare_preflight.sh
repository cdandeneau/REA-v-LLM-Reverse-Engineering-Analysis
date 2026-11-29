#!/usr/bin/env bash
# Run from the project root in Ubuntu WSL after acquiring both source archives.
set -euo pipefail

root=$PWD
case "${1:-}" in
    coreutils|coreutils-suite)
        printf '%s\n' '394024eda0a5955217ceda9cd1201e65dc8fa3aa29c2951135a49521d57c3cc3  build/coreutils-9.11.tar.xz' | sha256sum -c -
        work=$(mktemp -d /tmp/rea-coreutils.XXXXXXXX)
        out=$root/build/benchmark/coreutils
        mkdir -p "$out"
        tar -xJf build/coreutils-9.11.tar.xz -C "$work"
        cd "$work/coreutils-9.11"
        ./configure --disable-nls CFLAGS="-O0 -g" > "$out/configure.log" 2>&1
        make -j4 all > "$out/make.log" 2>&1
        if [[ $1 == coreutils-suite ]]; then
            for name in uniq cut comm; do
                member=$root/build/benchmark/$name
                mkdir -p "$member"
                cp "src/$name" "$member/unstripped"
                strip --strip-all -o "$member/target" "src/$name"
                python3 "$root/benchmark/check_targets.py" "$name"
                nm "$member/unstripped" | awk '$3 == "main" { print "main symbol:", $1 }'
                sha256sum "$member/target"
            done
            exit
        fi
        cp src/basename "$out/unstripped"
        cd "$root"
        ;;
    juliet)
        printf '%s\n' 'ada9d7e1c323d283446df3f55bdee0d00bda1fed786785fe98764d58688f38eb  build/juliet-1.3.zip' | sha256sum -c -
        src=$root/build/benchmark/juliet-source
        out=$root/build/benchmark/juliet
        mkdir -p "$src" "$out"
        python3 - "$src" <<'PY'
from pathlib import Path
import sys
from zipfile import ZipFile

destination = Path(sys.argv[1])
case = "CWE457_Use_of_Uninitialized_Variable"
names = [f"C/testcases/{case}/s01/{case}__int_64{part}.c" for part in "ab"]
names += [f"C/testcasesupport/{name}" for name in ("std_testcase.h", "std_testcase_io.h", "io.c")]
with ZipFile("build/juliet-1.3.zip") as archive:
    for name in names:
        (destination / Path(name).name).write_bytes(archive.read(name))
PY
        gcc -std=gnu11 -O0 -g -no-pie -DOMITBAD -I "$src" benchmark/juliet_driver.c \
            "$src"/CWE457_Use_of_Uninitialized_Variable__int_64{a,b}.c "$src/io.c" -o "$out/unstripped"
        ;;
    *)
        printf 'Usage: bash benchmark/prepare_preflight.sh {coreutils|coreutils-suite|juliet}\n' >&2
        exit 2
        ;;
esac

strip --strip-all -o "$out/target" "$out/unstripped"
python3 benchmark/check_targets.py "$1"
nm "$out/unstripped" | awk '$3 == "main" { print "main symbol:", $1 }'
sha256sum "$out/target"
