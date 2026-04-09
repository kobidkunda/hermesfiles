from __future__ import annotations

from dataclasses import dataclass
import argparse
import os
from pathlib import Path
import subprocess

SERVICE_NAME = "hermes.service"
ROOT = Path("/home/biolastic/hermes")
STATE_PATH = ROOT / "runtime/run/hermes-state.json"
TUI_PATH = ROOT / "runtime/run/hermes_tui.py"


@dataclass
class CommandResult:
    mode: str
    output: str


def is_interactive_terminal() -> bool:
    return os.isatty(0) and os.isatty(1)


def run_systemctl(action: str, service_name: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["systemctl", "--user", action, service_name],
        check=True,
        text=True,
        capture_output=True,
    )


def service_is_active() -> bool:
    result = subprocess.run(
        ["systemctl", "--user", "is-active", SERVICE_NAME],
        check=False,
        text=True,
        capture_output=True,
    )
    return result.stdout.strip() == "active"


def read_runtime_pid() -> str:
    if not STATE_PATH.exists():
        return "unknown"
    try:
        import json
        payload = json.loads(STATE_PATH.read_text())
        return str(payload.get("runtime", {}).get("pid", "unknown"))
    except Exception:
        return "unknown"


def render_status_output() -> str:
    status = "running" if service_is_active() else "stopped"
    pid = read_runtime_pid()
    return f"runtime: {status} (service={SERVICE_NAME}, pid={pid})"


def ensure_service_running() -> None:
    if not service_is_active():
        run_systemctl("start", SERVICE_NAME)


def default_command() -> CommandResult:
    if is_interactive_terminal():
        return CommandResult(mode="tui", output="launch-tui")
    return CommandResult(mode="status", output=render_status_output())


def launch_tui() -> int:
    return subprocess.call(["python3", str(TUI_PATH)])


def run_default_command() -> int:
    if is_interactive_terminal():
        ensure_service_running()
        return launch_tui()
    print(render_status_output())
    return 0


def wrapper_command(action: str) -> int:
    if action == "health-check":
        print(render_status_output())
        return 0 if service_is_active() else 1
    run_systemctl(action, SERVICE_NAME)
    return 0


def logs_command() -> int:
    return subprocess.call(["tail", "-n", "20", str(ROOT / "ops/logs/runtime.log")])


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="hermes")
    parser.add_argument("command", nargs="?", default="default")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    command = args.command
    if command == "default":
        return run_default_command()
    if command == "status":
        print(render_status_output())
        return 0
    if command in {"start", "stop", "restart"}:
        return wrapper_command(command)
    if command == "health-check":
        return wrapper_command("health-check")
    if command == "tui":
        return launch_tui()
    if command == "logs":
        return logs_command()
    raise SystemExit(f"unknown command: {command}")


if __name__ == "__main__":
    raise SystemExit(main())
