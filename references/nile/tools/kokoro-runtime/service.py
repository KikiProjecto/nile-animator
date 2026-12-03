#!/usr/bin/env python3
"""Manually start/stop the owned loopback service; never install an autostart job."""
import argparse
import fcntl
import json
import os
import signal
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "service.json"


def identity(pid):
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().split(") ", 1)[1].split()
        if fields[0] == "Z":
            return None
        command = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
        return {"start_ticks": fields[19], "command": [x.decode() for x in command if x]}
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        return None


def owned():
    if not STATE.exists():
        return None
    state = json.loads(STATE.read_text())
    current = identity(state["pid"])
    if current and current["start_ticks"] == state["start_ticks"]:
        is_server = str(ROOT / "venv/bin/python") in current["command"] and "uvicorn" in current["command"]
        is_launcher = current["command"] == ["bash", str(ROOT / "start.sh")]
        if not is_server and not is_launcher:
            raise RuntimeError("Stored process identity does not match the owned server")
        return state
    return None


def healthy():
    try:
        with urllib.request.urlopen("http://127.0.0.1:8880/health", timeout=2) as response:
            return response.status == 200 and json.load(response) == {"status": "healthy"}
    except Exception:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["start", "stop", "status"])
    args = parser.parse_args()
    with (ROOT / ".service.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = owned()
        if args.action == "start" and not state:
            with socket.socket() as check:
                check.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                check.bind(("127.0.0.1", 8880))
            subprocess.run([str(ROOT / "venv/bin/python"), str(ROOT / "verify_install.py")], check=True)
            with (ROOT / "server.log").open("ab", buffering=0) as log:
                process = subprocess.Popen(["bash", str(ROOT / "start.sh")], cwd=ROOT,
                                           stdout=log, stderr=log, start_new_session=True)
            # start.sh verifies hashes before exec; PID is retained across exec.
            current = identity(process.pid)
            if not current:
                raise RuntimeError("Server process exited before its identity was saved")
            state = {"pid": process.pid, "start_ticks": current["start_ticks"],
                     "url": "http://127.0.0.1:8880", "created_unix": time.time()}
            STATE.write_text(json.dumps(state, indent=2))
            print(json.dumps({"state": "starting", **state}))
            return
        if args.action == "stop" and state:
            os.killpg(state["pid"], signal.SIGTERM)
            for _ in range(100):
                if not identity(state["pid"]):
                    break
                time.sleep(0.1)
            else:
                raise RuntimeError("Server has not exited; preserved state for inspection")
            STATE.unlink(missing_ok=True)
            print(json.dumps({"state": "stopped", "pid": state["pid"]}))
            return
        print(json.dumps({"state": "running" if state else "stopped",
                          "healthy": healthy() if state else False, **(state or {})}))


if __name__ == "__main__":
    main()
