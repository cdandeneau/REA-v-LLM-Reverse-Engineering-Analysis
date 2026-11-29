# REA pilot experiment

The expanded study starts in [the benchmark plan](../benchmark/PLAN.md).

This University of Florida EEL4930 pilot checks whether the paired experiment can
run on one original synthetic binary. A single pair is a workflow check and cannot
establish a performance effect.

## Dependencies

| Component | Observed on this host | Pilot configuration |
| --- | --- | --- |
| Windows, PowerShell, VS Code | Windows x64, PowerShell and VS Code on PATH | Build and run natively on Windows using a local fixed drive |
| GCC and GNU strip | MSYS2 UCRT64 GCC 14.2.0, Binutils 2.43.1 | Use both from the same toolchain |
| Python and Git | Python 3.14.3, Git 2.53.0.windows.1 | Runner uses Python's standard library |
| Ghidra and Java | 12.1.3 and Temurin JDK 21.0.12.1 | Local static export verified. Use Ghidra 12.2 and x64 JDK 25 for both groups in the paired run |
| REA, Node and npm | REA absent, Node 24.14.0, npm 11.9.0 | REA 6.10.1 requires Node 22.x ≥22.23.4, 24.x ≥24.22.1, or ≥26.12.1 per its package metadata |
| Claude API | API key unavailable in the agent process | Claude Opus 5.5, `claude-opus-5-5`, both groups |

Ubuntu 26.04 LTS is installed under WSL 2. Its Python, GCC, strip, and Git
executables were found. Java, Node, and REA were absent from the Ubuntu shell's
PATH. The pilot uses the already working Windows compiler and Ghidra instead.

REA's Windows Ghidra provider is experimental and read-only for native x86/x64
PE files. The pilot uses the documented REA CLI through two Claude client tools.
REA also supports MCP, where a client starts the local server and brokers tool
requests and results. The CLI lets this runner expose only summary and
function-address queries while keeping the same Messages API code for both groups.
Each CLI call can incur provider startup overhead, which is counted in Group B.
[REA setup and provider requirements](https://rea.tools/get-started/) ·
[REA package metadata](https://github.com/morluto/rea/blob/main/package.json) ·
[Claude client tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)

## Prepare and verify

On this workstation, `./use-pilot-toolchain.ps1` activates the local copies
of Node 24.22.1, Temurin JDK 25.0.5.1, and Ghidra 12.2 installed under `build/`.
REA 6.10.1 is installed under `node_modules/`. Run the activation script in
the same PowerShell window as the Group B runner.

From the repository root in PowerShell, set paths to Ghidra 12.2 and JDK 25.
The Ghidra path is the directory containing `ghidraRun.bat`.

```powershell
$env:GHIDRA_INSTALL_DIR = 'C:/path/to/ghidra_12.2_PUBLIC'
$env:JAVA_HOME = 'C:/path/to/jdk-25'
$env:Path = "$env:JAVA_HOME/bin;$env:Path"
./prepare.ps1
nm build/pilot.exe
```

Preparation compiles an unoptimized x64 PE, strips its symbol table, checks all
five fixture cases, and runs Ghidra headlessly. On the stripped PE, `nm` should
report that there are no symbols. Both groups get the same export of all
discovered internal functions. The complete export makes this a deliberately
strong static baseline. Keep its binary and evidence hashes with each run.

Install REA locally, then verify the provider against the prepared binary before
calling the model. Review the doctor output for Ghidra readiness and check that
the function response contains actual Ghidra evidence.

```powershell
npm.cmd install --no-save --package-lock=false rea-agents@6.10.1
$rea = 'node_modules/rea-agents/scripts/rea.mjs'
node $rea doctor --provider ghidra --json
node $rea inspect (Resolve-Path build/pilot.exe).Path --provider ghidra --format json
# Replace the example address with a function address from build/evidence.txt.
node $rea function (Resolve-Path build/pilot.exe).Path 0x140001000 --provider ghidra --json
```

## Run the pair

Provide `ANTHROPIC_API_KEY` in the launching shell's environment using your
preferred secret manager. Both runs use the same model, task text, decompilation,
and per-request output cap. Each run starts with one user message and no history.
Group B alone supplies two client tool schemas and can execute up to four tool
calls. The API includes its tool-use instructions when tools are present, and
subsequent requests include that trial's own tool results.

```powershell
python run.py A
python run.py B
```

The model receives no source, rubric, prior responses, shell, file-reading tool,
or external repository tool. REA receives a temporary byte-for-byte copy of the
same stripped executable. It receives no API key and the model cannot choose a
target path or add CLI flags.

Each run writes its shared initial prompt, per-turn requests and raw successful
API responses, final answer, optional tool log, and metrics to a unique
`runs/` directory. Metrics include elapsed wall time, token totals, tool count,
completion status, build metadata, and estimated API cost when usage is returned.
The cost estimate uses standard Claude API rates and excludes discounts.
Preparation time is outside the trial timer. Use the prewritten rubric in
`grading/rubric.md` to record per-item decisions and fill in the accuracy field
after grading. A missing score is represented as null.
[Claude Opus 5.5 rates](https://platform.claude.com/docs/en/models/opus-5-5/overview)

Compare the initial prompt hashes and artifact hashes across the two output
directories before scoring. Group B is useful as an integration check only if
at least one model-selected tool call returns valid Ghidra evidence. A Group B
run with zero calls can still complete the task. Preserve its metrics as recorded.
Pinned tools, request payloads, and artifact hashes support repeating the procedure.
Hosted model answers and timing can vary between runs.

## Local verification

The stripped executable passed all five behavior checks. Ghidra 12.1.3 exported
the expected application routines. Offline runner checks exercised the shared
prompt, Group B tool-result handoff, and token and cost logging with mocked
responses. Group A then completed a live Claude run and scored 8/8 with this
export. The Ghidra 12.2 provider passed REA's scoped doctor check and returned
a PE inventory and scoring-function pseudocode for the same stripped binary.
The raw smoke test output is in `build/rea-inspect.json` and
`build/rea-function.json`.

The full-evidence pair completed at 8/8 in both groups. Group B made two
successful REA calls. See `runs/pilot-comparison.md` for measured overhead.
That pair used a shared 12.1.3 export and a 12.2 interactive provider.

## Limited-evidence follow-up

The follow-up keeps the original stripped binary, task, model, and eight
scoring criteria. Both groups initially get only the Ghidra 12.2 decompilation
of the application's main routine at `0x1400014c3`. The excerpt is selected
by entry address and includes the calls main makes. Group B can query the
stripped binary through the Ghidra 12.2 provider to inspect the callees.
Preparation writes a separate manifest and evidence file under
`build/limited/`. Limit each run to the existing tool budget and score
completed answers against the existing rubric. Compare these runs within
this condition and report the full-evidence pair separately.

Protocol version 2 gives both groups the same final-answer format. If Group B
uses all four tool calls, its next request disables tools and explicitly asks
for the final analysis using the collected evidence. The runner keeps the API
stop reason and records an end-of-turn reply without the required heading and
body as `incomplete_final_answer`. The heading is a format check. Use the
rubric to assess the substance. Keep version 2 runs separate from the original
limited-evidence pair in `runs/limited-comparison.md`.

```powershell
./prepare-limited.ps1
# In the shell where ANTHROPIC_API_KEY is set
./use-pilot-toolchain.ps1
python run.py A --evidence main
python run.py B --evidence main
```
