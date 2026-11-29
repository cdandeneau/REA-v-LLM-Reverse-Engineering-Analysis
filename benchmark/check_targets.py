"""Run local ground-truth checks against prepared benchmark binaries in Ubuntu."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile


CASES = {
    "coreutils": [
        (["dir/file.suf", ".suf"], b"file\n", 0),
        (["fs", "fs"], b"fs\n", 0),
        (["-s", "a", "aa", "ba", "ab"], b"a\nb\nab\n", 0),
        (["-za", "a", "b"], b"a\0b\0", 0),
        ([], b"", 1),
    ],
    "juliet": [([], b"5\n5\n", 0)],
    "juliet-direct": [([], b"5\n5\n", 0)],
    "juliet-branch": [([], b"5\n5\n5\n5\n", 0)],
    "juliet-return": [([], b"5\n", 0)],
    "checksum": [
        ([], b"invalid\n", 2), ([""], b"1\n", 0), (["A"], b"72\n", 0), (["abc"], b"61\n", 0),
    ],
    "parser": [
        (["12:3"], b"27\n", 0), (["007:02"], b"16\n", 0),
        (["1000:2"], b"invalid\n", 2), (["3:+2"], b"invalid\n", 2),
    ],
    "state": [
        (["SPRXX"], b"idle 4\n", 0), (["RPS"], b"active 1\n", 0),
        (["SPP"], b"paused 2\n", 0), ([""], b"idle 0\n", 0),
    ],
    "lookup": [
        (["oak"], b"19\n", 0), (["+fir"], b"16\n", 0),
        (["Elm"], b"unknown\n", 2), (["+"], b"unknown\n", 2),
    ],
    "uniq": [
        ([], b"a\nb\na\n", 0),
        (["-c"], b"      2 a\n      1 b\n      1 a\n", 0),
        (["-d"], b"a\n", 0),
        (["-u"], b"b\na\n", 0),
    ],
    "cut": [
        (["-d", ":", "-f", "2"], b"b\nsolo\ny\n", 0),
        (["-s", "-d", ":", "-f", "2"], b"b\ny\n", 0),
        (["-b", "1,3"], b"ab\nsl\nxy\n", 0),
        ([], b"", 1),
    ],
    "comm": [
        (["L", "R"], b"a\n\tb\n\t\tc\n", 0),
        (["-1", "L", "R"], b"b\n\tc\n", 0),
        (["-12", "L", "R"], b"c\n", 0),
    ],
}
STDIN = {"uniq": b"a\na\nb\na\n", "cut": b"a:b:c\nsolo\nx:y:z\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=CASES)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    binary = root / "build/benchmark" / args.target / "target"
    with tempfile.TemporaryDirectory(prefix="rea-ground-truth-") as scratch:
        if args.target == "comm":
            (Path(scratch) / "L").write_bytes(b"a\nc\n")
            (Path(scratch) / "R").write_bytes(b"b\nc\n")
        for inputs, expected, status in CASES[args.target]:
            result = subprocess.run(
                [str(binary), *inputs], input=STDIN.get(args.target, b""),
                capture_output=True, timeout=5, cwd=scratch,
                env={**os.environ, "LC_ALL": "C"},
            )
            if (result.stdout, result.returncode) != (expected, status):
                raise SystemExit(f"{args.target} {inputs!r}: unexpected result {result!r}")
            print(f"{args.target} {inputs!r} -> {result.stdout!r}, exit {result.returncode}")


if __name__ == "__main__":
    main()
