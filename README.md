# Does interactive REA access improve LLM binary analysis?

University of Florida EEL5935 semester project. This repository contains the
experiment code, grading criteria, and results from 72 trials on 12 stripped
x86-64 Linux executables.

## Start here

| To see | Go to |
| --- | --- |
| Main findings and the per-target breakdown | [Study results](results/README.md) |
| Answers, grades, and metrics for any A/B pair | [Browse all 36 pairs](results/trials.md) |
| The eight scoring criteria for each target | [Rubric index](grading/README.md) |
| The exact starting Ghidra excerpts and their hashes | [Starting evidence](results/evidence/README.md) |
| Target selection, build instructions, and run protocol | [Benchmark plan](benchmark/PLAN.md) |

## What was compared

Both groups used Claude Opus 5.5 and started with the same prompt and
Ghidra 12.2 decompilation of main. Group A worked from that excerpt. Group B
could also make up to four REA queries against the stripped binary through
Ghidra. The study used three fresh A/B pairs per binary, with four GNU Coreutils
utilities, four Juliet cases, and four original C programs.

| Measure | Group A | Group B |
| --- | ---: | ---: |
| Mean rubric score | 3.64/8 | 7.00/8 |
| Mean time per run | 21.81 s | 302.74 s |
| Estimated API cost across 36 runs | $1.73 | $12.32 |
| Completed runs | 35/36 | 36/36 |

REA helped most on the original C and Juliet targets. The Coreutils scores
mostly tied. The results page includes the incomplete run, a Juliet rubric
qualification, and the comparison after excluding that target.

## Code and reproduction

- [Python runner](run.py) and [batch launcher](benchmark/batch.py) run the two
  conditions and save the output of each trial.
- [Ghidra exporter](ghidra/ExportPilot.java) and [export wrapper](benchmark/export_main.ps1)
  produce the fixed starting excerpts.
- [Build scripts](benchmark/PLAN.md#reproduce-the-preflight),
  [original C fixtures](benchmark/fixtures/), and [behavior checks](benchmark/check_targets.py)
  document target preparation and verify expected outputs.
- [Prompts](benchmark/prompts/), [study lock](benchmark/study-lock.json), and
  [execution schedule](results/schedule.json) record the inputs and run order.

The checked-in results can be inspected without installing REA or using an
API key. Rebuilding or rerunning uses the locally prepared dependencies under
`build/` and the instructions in the benchmark plan. The frozen study lock
checks byte hashes. If a rebuild produces different bytes, record it as a new
preparation.

The results folder contains the study answers, grades, metrics, and starting
excerpts. Full API transcripts, raw tool logs, executables, and downloaded
dependencies are kept in ignored local directories. If the full transcripts are
required for submission, provide them separately. The exploratory
[Windows pilot](docs/pilot.md) and the live rehearsal are outside the 72-run
study.

[REA](https://github.com/morluto/rea) ·
[GNU Coreutils 9.11](https://lists.gnu.org/archive/html/coreutils-announce/2026-04/msg00000.html) ·
[NIST SARD Juliet C/C++ 1.3](https://samate.nist.gov/SARD/test-suites/112)
