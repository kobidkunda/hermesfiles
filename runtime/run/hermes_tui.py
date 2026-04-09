from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path


@dataclass
class StateSnapshot:
    runtime_name: str
    runtime_status: str
    runtime_pid: int
    agents: list[str]
    recent_tasks: list[str]
    recent_logs: list[str]
    recent_reports: list[str]
    recent_briefs: list[str]


def load_state_snapshot(state_path: Path) -> StateSnapshot:
    payload = json.loads(state_path.read_text())
    runtime = payload["runtime"]
    return StateSnapshot(
        runtime_name=runtime["name"],
        runtime_status=runtime["status"],
        runtime_pid=runtime["pid"],
        agents=payload.get("agents", []),
        recent_tasks=payload.get("recent_tasks", []),
        recent_logs=payload.get("recent_logs", []),
        recent_reports=payload.get("recent_reports", []),
        recent_briefs=payload.get("recent_briefs", []),
    )


def render_lines(snapshot: StateSnapshot) -> list[str]:
    lines = [
        f"Hermes Runtime: {snapshot.runtime_name}",
        f"Status: {snapshot.runtime_status}",
        f"PID: {snapshot.runtime_pid}",
        f"Agents: {', '.join(snapshot.agents)}",
        "",
    ]
    if snapshot.recent_tasks:
        lines.append(f"Recent task: {snapshot.recent_tasks[0]}")
    if snapshot.recent_reports:
        lines.append(f"Recent report: {snapshot.recent_reports[0]}")
    if snapshot.recent_briefs:
        lines.append(f"Recent brief: {snapshot.recent_briefs[0]}")
    if snapshot.recent_logs:
        lines.append(f"Recent log: {snapshot.recent_logs[0]}")
    return lines


if __name__ == "__main__":
    snapshot = load_state_snapshot(Path("/home/biolastic/hermes/runtime/run/hermes-state.json"))
    print("\n".join(render_lines(snapshot)))
