# Benchmark plan

The main study will use 12 distinct stripped binaries and three paired repeats
per binary. Each pair consists of two fresh model runs. That gives 36 pairs
and 72 runs. The synthetic scoring pilot is separate from this benchmark.

| Source | Count | Initial selection |
| --- | ---: | --- |
| GNU Coreutils | 4 | basename, uniq, cut, and comm from 9.11 |
| NIST SARD Juliet | 4 | CWE457 int_64, int_01, int_08, and the CWE401 int_malloc_61 allocation/free path |
| Original C programs | 4 | Checksum, parser, state machine, and lookup table |

Preflight starts with Coreutils basename and the good-only Juliet C/C++ 1.3
case `CWE457_Use_of_Uninitialized_Variable__int_64`. Both are built as x86-64
Linux ELF files under Ubuntu WSL. The Juliet driver calls the upstream safe
entry point, with `OMITBAD` excluding the other variant. The benchmark uses
behavior and data-flow questions for these targets.

## Reproduce the preflight

The recorded environment uses Ubuntu 26.04 x86-64 in WSL, GCC 15.2.0,
GNU Binutils 2.46, Ghidra 12.2, Temurin JDK 25.0.5.1, Node.js 24.22.1,
and REA 6.10.1. The runner uses Python 3 and its standard library.
The activation scripts reference a workspace-local toolchain under
`build/`. Check their paths when installing the tools on a new machine.
The Windows Ghidra export uses `use-pilot-toolchain.ps1`. The Linux REA
queries use `benchmark/use-linux-toolchain.sh`.

Install the pinned REA package for Linux from the Ubuntu shell after placing
the Node archive contents where the activation script expects them:

```bash
source benchmark/use-linux-toolchain.sh
npm --prefix build/linux install --no-save --package-lock=false rea-agents@6.10.1
node "$benchmark_rea" doctor --provider ghidra --json
```

The seeded Windows export for comm reads the Ghidra seed script from a local
copy of the same REA package. If needed, install it from PowerShell with
`npm.cmd install --no-save --package-lock=false rea-agents@6.10.1` using
the pinned Windows Node runtime.

[Ghidra release](https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.2_build) ·
[Node.js release](https://nodejs.org/en/blog/release/v24.22.1) ·
[Temurin 25 releases](https://github.com/adoptium/temurin25-binaries/releases)

Place the upstream release archives in `build/` as `coreutils-9.11.tar.xz`
and `juliet-1.3.zip`. The build script validates their published hashes.
From the workspace root in Ubuntu WSL, run:

```bash
bash benchmark/prepare_preflight.sh coreutils
bash benchmark/prepare_preflight.sh juliet
bash benchmark/prepare_preflight.sh coreutils-suite
bash benchmark/prepare_remaining.sh
```

The checks use the stripped binaries. The unstripped copies are retained
locally to identify main before selecting the evidence. The current Ghidra
12.2 main addresses are `0x103152` for the Coreutils PIE and `0x401236` for
Juliet. Recheck the addresses after rebuilding. The main-only exports,
hash manifests, and REA smoke outputs are in `build/benchmark/`. The
benchmark runner must supply only the selected evidence and prompt to the
model, and make only the stripped target available to the REA subprocess.

For the Linux REA smoke command, source `benchmark/use-linux-toolchain.sh`,
then run:

```bash
node "$benchmark_rea" function "$PWD/build/benchmark/coreutils/target" 0x10302c --provider ghidra --json
node "$benchmark_rea" function "$PWD/build/benchmark/juliet/target" 0x4012cd --provider ghidra --json
```

The Coreutils export contains the utility name. The benchmark rubric scores
specific behavior and data flow. Report possible prior familiarity with
public targets as a limitation.

The stripped `comm` startup code passes address `0x10410b` to
`__libc_start_main`, but Ghidra did not automatically create a function there.
The checked-in seed marks that address as a function without naming it or
adding behavioral facts. The static export and interactive provider use the
same seed. Its hash is part of the target manifest.

Target prompts and candidate grading rules are in `benchmark/prompts/` and
`benchmark/preflight-rubrics.md` and `benchmark/remaining-rubrics.md`. Run the checked Linux runner from Ubuntu
WSL after sourcing `benchmark/use-linux-toolchain.sh`. Each selected target
requires a manifest recording the binary, prompt, and main-only export hashes.
The same option works for both groups, for example:

```bash
source benchmark/use-linux-toolchain.sh
python3 run.py A --benchmark coreutils
python3 run.py B --benchmark coreutils
```

These commands call the model API and require `ANTHROPIC_API_KEY` in the
Ubuntu shell. Prepare and freeze the roster before collecting study trials.

## Remaining target build

The original fixtures live in `benchmark/fixtures/`. The additional Juliet
targets use the checked Juliet 1.3 archive. `juliet-direct` runs the int_01
straight-line variant. `juliet-branch` runs the int_08 constant-predicate
variant. `juliet-return` runs only the path that allocates on the heap,
returns the pointer, and frees it in the caller. The linker discards the
unselected alternative, and preparation checks that its symbols are absent.
All builds disable the suite's bad paths with `OMITBAD` where applicable.

These seven use x86-64 ELF, GCC 15.2.0 with `-O0 -g -fno-pie -no-pie`, and
GNU Binutils 2.46 with `strip --strip-all`. Verify fixtures using `benchmark/check_targets.py`
from Ubuntu. From PowerShell, run `benchmark/export_main.ps1` with the
target name and the eight-digit address from its `main-address.txt`.
The REA smoke test uses addresses from the same linked ELF and keeps
the unstripped copy outside the runner's model inputs.

## Protocol

`benchmark/study-lock.json` records the 12 prepared binaries, main excerpts,
prompts, optional seed, grading files, and runner settings. The rehearsal
checks these hashes before sending either request. From the project root in
Ubuntu WSL, run:

```bash
source benchmark/use-linux-toolchain.sh
python3 -m benchmark.rehearse
```

Set `ANTHROPIC_API_KEY` in the Ubuntu shell first. This runs one
Coreutils `basename` pair. It saves the A and B records under one
`runs/rehearsal-.../` directory, outside the study data. Review both
answers, completion, the tool log, timing, tokens, and cost before
launching the main comparison.

## Run the 72-trial batch

From the Ubuntu shell with the key set, run:

```bash
source benchmark/use-linux-toolchain.sh
python3 -m benchmark.batch
```

Use `python3 -m benchmark.batch --check` to preview the schedule without API
calls. The batch checks the freeze, runs sequentially, and prints progress
after each trial. It saves the schedule and all outputs under `runs/study-72/`.
Re-running the command resumes at the first unstarted trial. Attempted trials
remain on record, including failed or interrupted attempts. Keep both groups'
results and the separate rehearsal when reporting the study.

Before sending a target to either model, freeze the upstream release or source
hash, build flags, binary hash, main-only excerpt, prompts, and grading rules.
Verify expected behavior from the source and from local execution. Verify an
actual Ghidra-backed REA query against the same stripped file. Resolve build
and evidence-export failures before choosing the final roster. Keep source,
upstream tests, and grading material outside the model inputs.

Use the same Claude model, starting evidence, output cap, and task instructions
within each pair. Group B receives the bounded read-only REA interface. Alternate
which group goes first across scheduled pairs. Record scope, provider versions,
request and evidence hashes, final status, rubric item scores, wall time,
input and output tokens, tool calls, and estimated API cost. Preserve incomplete
and failed runs and report their incidence by group.

Compare the three within-target score differences per binary, then report
the target-level mean differences, wins, ties, and losses. Report latency and
estimated cost alongside accuracy. Treat repeats as observations within a
target and separate the pilot from the main benchmark.

Sources: [Coreutils 9.11 release](https://lists.gnu.org/archive/html/coreutils-announce/2026-04/msg00000.html)
and [NIST SARD Juliet C/C++ 1.3](https://samate.nist.gov/SARD/test-suites/112).
