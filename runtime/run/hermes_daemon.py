from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

AGENTS = ["main", "strategist", "ads", "health", "procurement", "community"]


def build_state_payload(root: Path, pid: int) -> dict[str, Any]:
    return {
        "runtime": {
            "name": "biolastic",
            "root": str(root),
            "pid": pid,
            "status": "running",
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
        "agents": AGENTS,
    }


def write_state_file(state_path: Path, payload: dict[str, Any]) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(payload, indent=2) + "\n")


def tail_lines(path: Path, limit: int = 5) -> list[str]:
    if not path.exists():
        return []
    lines = [line.rstrip("\n") for line in path.read_text().splitlines()]
    return lines[-limit:]


def list_recent_names(path: Path, limit: int = 5) -> list[str]:
    if not path.exists():
        return []
    return sorted((item.name for item in path.iterdir() if item.is_file()))[-limit:]


def daemon_iteration(root: Path, pid: int) -> dict[str, Any]:
    payload = build_state_payload(root=root, pid=pid)
    payload["recent_logs"] = tail_lines(root / "ops/logs/runtime.log")
    payload["recent_tasks"] = list_recent_names(root / "ops/tasks")
    payload["recent_reports"] = list_recent_names(root / "ops/reports")
    payload["recent_briefs"] = list_recent_names(root / "ops/briefs")
    payload["memory_files"] = list_recent_names(root / "memory")
    return payload


if __name__ == "__main__":
    root = Path("/home/biolastic/hermes")
    state_path = root / "runtime/run/hermes-state.json"
    payload = daemon_iteration(root=root, pid=0)
    write_state_file(state_path, payload)
