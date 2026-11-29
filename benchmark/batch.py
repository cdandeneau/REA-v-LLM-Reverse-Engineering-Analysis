"""Run the frozen 72-trial benchmark sequentially with resumable output."""

import argparse
import json
import os
from pathlib import Path
import shutil

import run
from benchmark.rehearse import snapshot


def schedule(targets):
    pairs = []
    for repeat in range(1, 4):
        offset = (repeat - 1) * 4
        for target in targets[offset:] + targets[:offset]:
            order = ("A", "B") if (len(pairs) + repeat - 1) % 2 == 0 else ("B", "A")
            pairs.append((repeat, target, order))
    return [
        {"pair": pair, "repeat": repeat, "target": target, "group": group}
        for pair, (repeat, target, groups) in enumerate(pairs, 1)
        for group in groups
    ]


def execute(root, trials):
    for index, trial in enumerate(trials, 1):
        group, target = trial["group"], trial["target"]
        directory = root / f"{trial['pair']:02d}-{target}" / group
        record = directory / "metrics.json"
        if directory.exists():
            status = json.loads(record.read_text())["status"] if record.is_file() else "interrupted"
            if status == "started":
                status = "interrupted"
            print(f"[{index}/{len(trials)}] {target} {group}: preserved {status}", flush=True)
            continue
        directory.mkdir(parents=True)
        print(f"[{index}/{len(trials)}] {target} {group}: running", flush=True)
        status = run.run(group, directory, "main", target)
        metrics = json.loads(record.read_text())
        print(f"[{index}/{len(trials)}] {target} {group}: {status} "
              f"({metrics['elapsed_seconds']:.1f}s)", flush=True)
        if metrics.get("error") in {f"Claude API HTTP {code}" for code in (400, 401, 403, 429)}:
            raise SystemExit(f"Batch paused after {metrics['error']}. Resolve it before resuming.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate inputs and print the schedule without calling Claude.")
    args = parser.parse_args()
    study_lock = run.ROOT / "benchmark/study-lock.json"
    frozen = json.loads(study_lock.read_text(encoding="utf-8"))
    if snapshot() != frozen:
        raise SystemExit("The benchmark differs from study-lock.json.")
    trials = schedule(list(frozen["targets"]))
    print(f"Verified {len(frozen['targets'])} targets and {len(trials)} scheduled runs.", flush=True)
    if args.check:
        for trial in trials:
            print(f"{trial['pair']:02d}  repeat {trial['repeat']}  {trial['target']}  {trial['group']}")
        return
    if os.name != "posix" or not os.environ.get("GHIDRA_INSTALL_DIR") or not shutil.which("node") or not run.LINUX_REA.is_file():
        raise SystemExit("Run from Ubuntu WSL after sourcing benchmark/use-linux-toolchain.sh.")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY is missing from this Ubuntu shell.")

    import fcntl

    root = run.ROOT / "runs/study-72"
    root.mkdir(parents=True, exist_ok=True)
    # A crashed process releases the lock, and prior attempt folders remain intact.
    with (root / ".batch.lock").open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("The study batch is already running.")
        path = root / "schedule.json"
        if path.exists() and json.loads(path.read_text(encoding="utf-8")) != trials:
            raise SystemExit("The existing study schedule differs from the frozen run order.")
        if not path.exists():
            path.write_text(json.dumps(trials, indent=2) + "\n", encoding="utf-8")
        execute(root, trials)
    print(f"Reached the end of the study schedule: {root}", flush=True)


if __name__ == "__main__":
    main()
