"""Run trusted experiment commands and retain their evidence locally."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone
from uuid import uuid4


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def git(cwd, *args):
    try:
        result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
        return result.stdout.strip() if result.returncode == 0 else None
    except OSError:
        return None


def run(spec_path, output):
    spec_path = Path(spec_path).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    command = spec.get("command")
    if not isinstance(command, list) or not command or not all(isinstance(x, str) for x in command):
        raise ValueError("command must be a nonempty array of strings")
    cwd = (spec_path.parent / spec.get("cwd", ".")).resolve()
    if not cwd.is_dir():
        raise ValueError(f"Working directory does not exist: {cwd}")
    command = [sys.executable if x == "{python}" else x for x in command]
    now = datetime.now(timezone.utc)
    folder = Path(output).resolve() / (now.strftime("%Y%m%dT%H%M%S") + "-" + uuid4().hex[:8])
    folder.mkdir(parents=True)
    save(folder / "spec.json", spec)
    record = {"name": spec.get("name", spec_path.stem), "started_at": now.isoformat(),
              "cwd": str(cwd), "command": command, "commit": git(cwd, "rev-parse", "HEAD"),
              "git_status": git(cwd, "status", "--porcelain"), "status": "running"}
    save(folder / "run.json", record)
    env = os.environ.copy()
    env["IDEA_RUN_DIR"] = str(folder)
    code = 1
    try:
        with (folder / "stdout.log").open("w", encoding="utf-8") as stdout, (folder / "stderr.log").open("w", encoding="utf-8") as stderr:
            process = subprocess.Popen(command, cwd=cwd, env=env, stdout=stdout, stderr=stderr)
            try:
                code = process.wait()
            except KeyboardInterrupt:
                process.terminate()
                process.wait()
                record["status"] = "cancelled"
                code = 130
        if record["status"] != "cancelled":
            record["status"] = "succeeded" if code == 0 else "failed"
    except OSError as exc:
        record.update(status="failed", error=str(exc))
    record.update(exit_code=code, finished_at=datetime.now(timezone.utc).isoformat())
    save(folder / "run.json", record)
    print(folder)
    return code


def metrics(folder):
    record = json.loads((Path(folder) / "run.json").read_text(encoding="utf-8"))
    if record["status"] != "succeeded":
        raise ValueError(f"Cannot compare unsuccessful run: {folder}")
    values = json.loads((Path(folder) / "metrics.json").read_text(encoding="utf-8"))
    if not isinstance(values, dict) or not all(isinstance(k, str) and type(v) in (int, float) and math.isfinite(v) for k, v in values.items()):
        raise ValueError("metrics.json must contain finite numeric values")
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    execute = sub.add_parser("run", help="Execute a trusted JSON experiment specification")
    execute.add_argument("spec")
    execute.add_argument("--output", default="runs")
    compare = sub.add_parser("compare", help="Compare metrics; delta is not a significance test")
    compare.add_argument("baseline")
    compare.add_argument("variant")
    args = parser.parse_args()
    try:
        if args.action == "run":
            return run(args.spec, args.output)
        a, b = metrics(args.baseline), metrics(args.variant)
        print(f"Baseline: {args.baseline}\nVariant: {args.variant}\n")
        print("| Metric | Baseline | Variant | Delta |\n|---|---:|---:|---:|")
        for key in sorted(a.keys() | b.keys()):
            delta = b[key] - a[key] if key in a and key in b else "n/a"
            print(f"| {key} | {a.get(key, 'n/a')} | {b.get(key, 'n/a')} | {delta} |")
        return 0
    except (ValueError, OSError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
