"""Record hashes for a checked benchmark target, evidence excerpt, and prompt."""

import argparse
import hashlib
import json
from pathlib import Path


parser = argparse.ArgumentParser(description=__doc__)
sources = {
    **dict.fromkeys(("coreutils", "uniq", "cut", "comm"), "GNU Coreutils 9.11"),
    "juliet": "NIST SARD Juliet C/C++ 1.3, CWE457 int_64 good paths",
    "juliet-direct": "NIST SARD Juliet C/C++ 1.3, CWE457 int_01 good paths",
    "juliet-branch": "NIST SARD Juliet C/C++ 1.3, CWE457 int_08 good paths",
    "juliet-return": "NIST SARD Juliet C/C++ 1.3, CWE401 int_malloc_61 heap-allocation/free path",
    **{name: f"Original C fixture, {name}.c" for name in ("checksum", "parser", "state", "lookup")},
}
parser.add_argument("target", choices=sources)
parser.add_argument("main", help="Main address used when exporting the Ghidra excerpt.")
args = parser.parse_args()
root = Path(__file__).resolve().parent.parent
directory = root / "build" / "benchmark" / args.target
binary = (directory / "target").read_bytes()
evidence = (directory / "evidence.txt").read_bytes()
prompt = (root / "benchmark" / "prompts" / f"{args.target}.txt").read_bytes()
address = int(args.main, 16)
first_line = evidence.decode("utf-8").strip().splitlines()[0]
if not binary.startswith(b"\x7fELF") or int(first_line.split(" @ ")[1].split()[0], 16) != address:
    raise SystemExit("Expected an ELF binary and a main excerpt at the specified address.")
manifest = {
    "source": sources[args.target],
    "binary_sha256": hashlib.sha256(binary).hexdigest(),
    "evidence_sha256": hashlib.sha256(evidence).hexdigest(),
    "prompt_sha256": hashlib.sha256(prompt).hexdigest(),
    "format": "ELF",
    "architecture": "x86_64",
    "ghidra": "12.2",
    "main_address": hex(address),
}
seed = directory / "seeds.tsv"
if seed.is_file():
    manifest["seed_sha256"] = hashlib.sha256(seed.read_bytes()).hexdigest()
(directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
print(f"{args.target}: {manifest['binary_sha256']}")
