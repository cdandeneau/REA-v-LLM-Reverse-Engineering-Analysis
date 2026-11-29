"""Check the frozen benchmark and run one separate live rehearsal pair."""

import argparse
import hashlib
import json
import os
from pathlib import Path
from uuid import uuid4

import run


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot():
    root = run.ROOT
    benchmark = root / "benchmark"
    files = [root / "run.py", benchmark / "preflight-rubrics.md", benchmark / "remaining-rubrics.md"]
    targets = {}
    for name in run.BENCHMARK_TARGETS:
        directory = root / "build/benchmark" / name
        manifest_file = directory / "manifest.json"
        manifest = json.loads(manifest_file.read_text(encoding="utf-8-sig"))
        artifacts = {
            "binary_sha256": directory / "target",
            "evidence_sha256": directory / "evidence.txt",
            "prompt_sha256": benchmark / "prompts" / f"{name}.txt",
        }
        if "seed_sha256" in manifest:
            artifacts["seed_sha256"] = directory / "seeds.tsv"
        for key, path in artifacts.items():
            if digest(path) != manifest[key]:
                raise SystemExit(f"{name}: {path.name} differs from the prepared manifest.")
        targets[name] = {**manifest, "manifest_sha256": digest(manifest_file)}
    return {
        "model": run.MODEL,
        "max_tokens_per_request": run.MAX_TOKENS,
        "max_tool_calls": run.MAX_CALLS,
        "files_sha256": {path.relative_to(root).as_posix(): digest(path) for path in files},
        "targets": targets,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--freeze", action="store_true")
    actions.add_argument("--check", action="store_true")
    args = parser.parse_args()
    lock = run.ROOT / "benchmark/study-lock.json"
    current = snapshot()
    if args.freeze:
        with lock.open("x", encoding="utf-8", newline="\n") as file:
            json.dump(current, file, indent=2)
            file.write("\n")
        print(f"Froze {len(current['targets'])} targets.")
        return
    if current != json.loads(lock.read_text(encoding="utf-8")):
        raise SystemExit("The benchmark differs from study-lock.json.")
    print(f"Verified the frozen inputs for {len(current['targets'])} targets.", flush=True)
    if args.check:
        return
    if os.name != "posix" or not os.environ.get("GHIDRA_INSTALL_DIR"):
        raise SystemExit("Run from Ubuntu WSL after sourcing benchmark/use-linux-toolchain.sh.")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY is missing from this Ubuntu shell.")

    directory = run.ROOT / "runs" / f"rehearsal-{uuid4().hex}"
    statuses = {}
    for group in ("A", "B"):
        output = directory / group
        output.mkdir(parents=True)
        statuses[group] = run.run(group, output, "main", "coreutils")
        print(f"{group} {statuses[group]}: {output}", flush=True)
    if set(statuses.values()) != {"completed"}:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
