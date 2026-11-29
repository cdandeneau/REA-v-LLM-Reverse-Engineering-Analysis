#!/usr/bin/env bash
# Run from the repository root in Ubuntu WSL.
set -euo pipefail

out=build/benchmark
printf '%s\n' 'ada9d7e1c323d283446df3f55bdee0d00bda1fed786785fe98764d58688f38eb  build/juliet-1.3.zip' | sha256sum -c -
python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile

work = Path("build/benchmark/juliet-remaining-source")
work.mkdir(parents=True, exist_ok=True)
case = "CWE457_Use_of_Uninitialized_Variable"
alloc = "CWE401_Memory_Leak"
names = [f"C/testcases/{case}/s01/{case}__int_{v}.c" for v in ("01", "08")]
names += [f"C/testcases/{alloc}/s01/{alloc}__int_malloc_61{v}.c" for v in ("a", "b")]
names += [f"C/testcasesupport/{v}" for v in ("std_testcase.h", "std_testcase_io.h", "io.c")]
with ZipFile("build/juliet-1.3.zip") as archive:
    for name in names:
        (work / Path(name).name).write_bytes(archive.read(name))
PY
src=$out/juliet-remaining-source
for name in checksum parser state lookup juliet-direct juliet-branch juliet-return; do
    dir=$out/$name
    mkdir -p "$dir"
    flags=(-std=gnu11 -O0 -g -fno-pie -no-pie)
    case "$name" in
        juliet-direct|juliet-branch)
            suffix=01
            [[ $name == juliet-direct ]] || suffix=08
            entry=CWE457_Use_of_Uninitialized_Variable__int_${suffix}_good
            printf 'void %s(void);\nint main(void) { %s(); return 0; }\n' "$entry" "$entry" > "$dir/driver.c"
            gcc "${flags[@]}" -DOMITBAD -I "$src" "$dir/driver.c" \
                "$src/CWE457_Use_of_Uninitialized_Variable__int_$suffix.c" "$src/io.c" -o "$dir/unstripped"
            ;;
        juliet-return)
            # Only the heap allocation/free path is reachable and retained by the linker.
            printf '#include "CWE401_Memory_Leak__int_malloc_61a.c"\nint main(void) { goodB2G(); return 0; }\n' > "$dir/driver.c"
            gcc "${flags[@]}" -DOMITBAD -ffunction-sections -fdata-sections -Wl,--gc-sections -I "$src" \
                "$dir/driver.c" "$src/CWE401_Memory_Leak__int_malloc_61b.c" "$src/io.c" -o "$dir/unstripped"
            if nm "$dir/unstripped" | grep 'goodG2B' > /dev/null; then
                printf 'An unselected Juliet path was retained.\n' >&2
                exit 1
            fi
            ;;
        *)
            gcc "${flags[@]}" -Wall -Wextra -Werror "benchmark/fixtures/$name.c" -o "$dir/unstripped"
            ;;
    esac
    strip --strip-all -o "$dir/target" "$dir/unstripped"
    nm "$dir/unstripped" | awk '$3 == "main" { print $1 }' > "$dir/main-address.txt"
    printf '%s main=' "$name"
    cat "$dir/main-address.txt"
    sha256sum "$dir/target"
done
