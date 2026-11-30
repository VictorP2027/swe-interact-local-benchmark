#!/usr/bin/env python3
"""Record the target source after each call to the benchmark MCP terminal."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import task_terminal


def capture(container, source, directory):
    contents = subprocess.check_output(["docker", "exec", container, "cat", source],
                                       stderr=subprocess.DEVNULL, timeout=20)
    digest = sha256(contents).hexdigest()
    path = directory / f"{digest}.ts"
    if not path.exists():
        path.write_bytes(contents)
    return digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--container", required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--snapshots", type=Path, required=True)
    args = parser.parse_args()
    args.snapshots.mkdir(exist_ok=True)
    timeline = args.snapshots / "timeline.jsonl"
    for line in sys.stdin:
        request = json.loads(line)
        if "id" not in request:
            continue
        try:
            result = task_terminal.response(request, args.container, args.repository, args.log)
            reply = {"jsonrpc": "2.0", "id": request["id"], "result": result}
        except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
            reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32602, "message": str(error)}}
        if request.get("method") == "tools/call":
            command = request.get("params", {}).get("arguments", {}).get("command", "")
            observation = {"command_sha256": sha256(str(command).encode()).hexdigest(),
                           "observed_at": datetime.now(timezone.utc).isoformat(), "snapshot_sha256": None}
            try:
                observation["snapshot_sha256"] = capture(args.container, args.source, args.snapshots)
            except (OSError, subprocess.SubprocessError) as error:
                observation["capture_error"] = str(error)
            with timeline.open("a") as stream:
                stream.write(json.dumps(observation) + "\n")
                stream.flush()
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
