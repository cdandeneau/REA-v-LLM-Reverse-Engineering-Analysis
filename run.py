"""Run one fresh Claude Messages trial against a prepared binary."""

import argparse
from contextlib import nullcontext
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
BINARY = ROOT / "build/pilot.exe"
REA = ROOT / "node_modules/rea-agents/scripts/rea.mjs"
LINUX_REA = ROOT / "build/linux/node_modules/rea-agents/scripts/rea.mjs"
BENCHMARK_TARGETS = (
    "coreutils", "uniq", "cut", "comm", "juliet", "juliet-direct", "juliet-branch",
    "juliet-return", "checksum", "parser", "state", "lookup",
)
MODEL = "claude-opus-5-5"
MAX_TOKENS = 4096
MAX_CALLS = 4
FINAL_HEADING = "## Final analysis"
TOOLS = [
    {
        "name": "inspect_pilot",
        "description": "Get a static inspection summary of the fixed synthetic pilot.",
        "input_schema": {"type": "object", "additionalProperties": False},
    },
    {
        "name": "inspect_function",
        "description": "Inspect one function of the fixed pilot by hexadecimal address.",
        "input_schema": {
            "type": "object",
            "properties": {"address": {"type": "string"}},
            "required": ["address"],
            "additionalProperties": False,
        },
    },
]


def ask(payload, key):
    request = Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01",
            "x-api-key": key,
        },
    )
    try:
        with urlopen(request, timeout=120) as response:
            return json.load(response)
    except HTTPError as error:
        raise RuntimeError(f"Claude API HTTP {error.code}") from error


def rea_call(name, arguments, target, environment, rea=REA):
    if name == "inspect_pilot" and arguments == {}:
        command = ["inspect", str(target), "--format", "json"]
    elif (
        name == "inspect_function"
        and isinstance(arguments, dict)
        and set(arguments) == {"address"}
        and isinstance(arguments["address"], str)
        and re.fullmatch(r"(?:0x)?[0-9a-fA-F]{1,16}", arguments["address"])
    ):
        address = int(arguments["address"], 16)
        command = ["function", str(target), hex(address), "--json"]
    else:
        return {"error": "Invalid pilot tool or arguments"}
    try:
        result = subprocess.run(
            ["node", str(rea), *command, "--provider", "ghidra"],
            cwd=target.parent, env=environment, stdin=subprocess.DEVNULL,
            capture_output=True, encoding="utf-8", errors="replace", timeout=180,
        )
    except subprocess.TimeoutExpired:
        return {"error": "REA timed out after 180 seconds"}
    if result.returncode:
        return {"error": f"REA exited with code {result.returncode}", "stderr": result.stderr[-4000:]}
    try:
        json.loads(result.stdout)
    except ValueError:
        return {"error": "REA did not return valid JSON", "stdout": result.stdout[:4000]}
    return {"output": result.stdout[:24000], "truncated": len(result.stdout) > 24000}


def run(group, output, evidence_scope="full", benchmark=None):
    metrics = {
        "group": group, "model": MODEL, "max_tokens_per_request": MAX_TOKENS,
        "evidence_scope": evidence_scope, "protocol_version": 2,
        "status": "started", "accuracy": None, "tool_calls": 0,
        "api_requests": 0, "usage": {}, "estimated_api_cost_usd": None,
        "started_utc": datetime.now(timezone.utc).isoformat(),
    }
    started = time.perf_counter()
    try:
        binary_path = BINARY
        prompt_path = ROOT / "prompt.txt"
        rea = REA
        tools = TOOLS
        seed_bytes = None
        evidence_dir = ROOT / "build"
        if benchmark:
            if benchmark not in BENCHMARK_TARGETS or os.name != "posix":
                raise RuntimeError("Run prepared benchmark targets under Ubuntu WSL.")
            metrics["benchmark_target"] = benchmark
            evidence_dir /= f"benchmark/{benchmark}"
            binary_path = evidence_dir / "target"
            prompt_path = ROOT / f"benchmark/prompts/{benchmark}.txt"
            rea = LINUX_REA
            tools = [
                {**tool, "description": tool["description"].replace("synthetic pilot", "benchmark binary").replace("fixed pilot", "fixed benchmark binary")}
                for tool in TOOLS
            ]
        elif evidence_scope == "main":
            evidence_dir /= "limited"
        binary = binary_path.read_bytes()
        evidence = (evidence_dir / "evidence.txt").read_bytes()
        prompt_bytes = prompt_path.read_bytes()
        metrics["binary_sha256"] = hashlib.sha256(binary).hexdigest()
        metrics["evidence_sha256"] = hashlib.sha256(evidence).hexdigest()
        prepared = json.loads((evidence_dir / "manifest.json").read_text(encoding="utf-8-sig"))
        for field in ("binary_sha256", "evidence_sha256"):
            if prepared[field] != metrics[field]:
                raise RuntimeError("Prepared artifact changed. Regenerate the selected evidence.")
        if benchmark:
            metrics["prompt_sha256"] = hashlib.sha256(prompt_bytes).hexdigest()
            if prepared.get("prompt_sha256") != metrics["prompt_sha256"]:
                raise RuntimeError("The benchmark prompt differs from the prepared manifest.")
            if "seed_sha256" in prepared:
                seed_bytes = (evidence_dir / "seeds.tsv").read_bytes()
                if hashlib.sha256(seed_bytes).hexdigest() != prepared["seed_sha256"]:
                    raise RuntimeError("The benchmark Ghidra seed differs from the prepared manifest.")
        metrics["preparation"] = prepared
        prompt = prompt_bytes.decode("utf-8").replace("\r\n", "\n")
        initial = prompt + "\n--- Ghidra evidence ---\n" + evidence.decode("utf-8")
        (output / "initial_prompt.txt").write_bytes(initial.encode("utf-8"))
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError("ANTHROPIC_API_KEY is missing from this process.")

        messages = [{"role": "user", "content": initial}]
        if group == "B" and (not rea.is_file() or not os.environ.get("GHIDRA_INSTALL_DIR")):
            raise RuntimeError("Group B requires the local REA package and GHIDRA_INSTALL_DIR.")
        if group == "B":
            package = json.loads((rea.parents[1] / "package.json").read_text(encoding="utf-8"))
            metrics["rea_version"] = package["version"]
            if metrics["rea_version"] != "6.10.1":
                raise RuntimeError("Group B requires the pinned REA 6.10.1 package.")
            metrics["node_version"] = subprocess.check_output(["node", "--version"], text=True).strip()
            if benchmark:
                properties = Path(os.environ["GHIDRA_INSTALL_DIR"]) / "Ghidra/application.properties"
                expected = f"application.version={prepared['ghidra']}"
                if expected not in properties.read_text(encoding="utf-8").splitlines():
                    raise RuntimeError("Group B's Ghidra version differs from the evidence manifest.")
        # Pass only runtime paths and OS settings to the local tool process.
        environment = {
            name: os.environ[name]
            for name in ("PATH", "SystemRoot", "WINDIR", "COMSPEC", "PATHEXT", "JAVA_HOME",
                         "GHIDRA_INSTALL_DIR", "LOCALAPPDATA", "APPDATA", "USERPROFILE", "HOME")
            if name in os.environ
        }
        scratch_directory = tempfile.TemporaryDirectory(prefix="rea-pilot-") if group == "B" else nullcontext()
        with scratch_directory as scratch:
            target = None
            if group == "B":
                target = Path(scratch) / ("target" if benchmark else "pilot.exe")
                target.write_bytes(binary)
                environment.update(TEMP=scratch, TMP=scratch, REA_ANALYSIS_PROVIDER="ghidra")
                if seed_bytes is not None:
                    seed = Path(scratch) / "seeds.tsv"
                    seed.write_bytes(seed_bytes)
                    environment["REA_GHIDRA_SEED_FILE"] = str(seed)
            for turn in range(1, MAX_CALLS + 2):
                payload = {"model": MODEL, "max_tokens": MAX_TOKENS, "messages": messages}
                if group == "B":
                    payload["tools"] = tools
                    mode = "auto" if metrics["tool_calls"] < MAX_CALLS else "none"
                    payload["tool_choice"] = {"type": mode}
                (output / f"request-{turn}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
                metrics["api_requests"] += 1
                response = ask(payload, key)
                (output / f"response-{turn}.json").write_text(json.dumps(response, indent=2), encoding="utf-8")
                for name, count in response.get("usage", {}).items():
                    if isinstance(count, int):
                        metrics["usage"][name] = metrics["usage"].get(name, 0) + count
                metrics["returned_model"] = response.get("model")
                content = response["content"]
                reason = response["stop_reason"]
                if reason != "tool_use":
                    answer = "\n".join(block["text"] for block in content if block["type"] == "text")
                    (output / "answer.txt").write_text(answer, encoding="utf-8")
                    metrics["stop_reason"] = reason
                    if reason == "end_turn":
                        heading, separator, body = answer.strip().partition("\n")
                        metrics["status"] = (
                            "completed" if heading.strip() == FINAL_HEADING and separator and body.strip()
                            else "incomplete_final_answer"
                        )
                    else:
                        metrics["status"] = reason or "incomplete"
                    break
                if group == "A":
                    raise RuntimeError("Unexpected tool request in Group A.")
                messages.append({"role": "assistant", "content": content})
                results = []
                for block in content:
                    if block["type"] != "tool_use":
                        continue
                    tool_started = time.perf_counter()
                    if metrics["tool_calls"] >= MAX_CALLS:
                        result = {"error": "Tool budget exhausted"}
                    else:
                        metrics["tool_calls"] += 1
                        result = rea_call(block["name"], block["input"], target, environment, rea)
                    record = {"call": block, "result": result, "seconds": time.perf_counter() - tool_started}
                    with (output / "tools.jsonl").open("a", encoding="utf-8") as log:
                        log.write(json.dumps(record) + "\n")
                    results.append({"type": "tool_result", "tool_use_id": block["id"],
                                    "content": json.dumps(result), "is_error": "error" in result})
                if not results:
                    raise RuntimeError("Tool-use response contained no tool calls.")
                if metrics["tool_calls"] >= MAX_CALLS:
                    results.append({
                        "type": "text",
                        "text": (
                            "The tool budget is exhausted. Use the evidence already returned "
                            "and write your final answer now. Begin with ## Final analysis, "
                            "answer each part of the original task, and flag unresolved findings."
                        ),
                    })
                messages.append({"role": "user", "content": results})
            else:
                metrics["status"] = "turn_limit"
    except Exception as error:
        metrics["status"] = "failed"
        metrics["error"] = str(error)
    finally:
        usage = metrics["usage"]
        if "input_tokens" in usage and "output_tokens" in usage:
            metrics["estimated_api_cost_usd"] = (
                4 * usage["input_tokens"] + 20 * usage["output_tokens"]
                + 5 * usage.get("cache_creation_input_tokens", 0)
                + 0.20 * usage.get("cache_read_input_tokens", 0)
            ) / 1_000_000
        metrics["elapsed_seconds"] = time.perf_counter() - started
        (output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    return metrics["status"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=["A", "B"])
    target_options = parser.add_mutually_exclusive_group()
    target_options.add_argument("--evidence", choices=["full", "main"], default="full")
    target_options.add_argument("--benchmark", choices=BENCHMARK_TARGETS, help="Use the named prepared main-only ELF.")
    args = parser.parse_args()
    prefix = args.group if args.evidence == "full" else f"{args.group}-main"
    if args.benchmark:
        prefix = f"{args.group}-benchmark-{args.benchmark}"
    directory = ROOT / "runs" / f"{prefix}-{uuid4().hex}"
    directory.mkdir(parents=True)
    scope = "main" if args.benchmark else args.evidence
    status = run(args.group, directory, scope, args.benchmark)
    print(f"{status}: {directory}")
    raise SystemExit(0 if status == "completed" else 1)
