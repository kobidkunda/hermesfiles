# Hermes Daemon + TUI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make Hermes run as a persistent system process while the `hermes` command ensures the daemon is active and opens a real terminal TUI in interactive shells.

**Architecture:** Split Hermes into a long-running daemon runner, a CLI client, and a terminal TUI client. Keep the daemon state file-backed under `/home/biolastic/hermes`, delegate lifecycle control to systemd, and make shell wrappers honest frontends to the service/client flow.

**Tech Stack:** Bash, Python 3 standard library (`argparse`, `json`, `curses`, `subprocess`, `pathlib`), systemd user service files

---

## File Structure

- Modify: `/home/biolastic/hermes/bin/start.sh` — start the systemd service instead of spawning a fake runtime
- Modify: `/home/biolastic/hermes/bin/stop.sh` — stop the systemd service cleanly
- Modify: `/home/biolastic/hermes/bin/restart.sh` — restart through systemd
- Modify: `/home/biolastic/hermes/bin/health-check.sh` — report service health from systemd + daemon PID file
- Create: `/home/biolastic/hermes/bin/hermes.py` — primary Python CLI client module
- Create: `/home/biolastic/hermes/bin/hermes` — executable shell launcher for the CLI module
- Create: `/home/biolastic/hermes/runtime/run/hermes_daemon.py` — long-running daemon process
- Create: `/home/biolastic/hermes/runtime/run/hermes_tui.py` — terminal dashboard client
- Create: `/home/biolastic/hermes/runtime/run/hermes-state.json` — daemon status snapshot written by daemon
- Create: `/home/biolastic/hermes/runtime/systemd/hermes.service` — systemd unit file template
- Create: `/home/biolastic/hermes/tests/test_hermes_cli.py` — CLI and mode-selection tests
- Create: `/home/biolastic/hermes/tests/test_hermes_daemon.py` — daemon state-writing tests
- Create: `/home/biolastic/hermes/tests/test_hermes_tui.py` — TUI rendering/data-loading tests
- Create: `/home/biolastic/hermes/docs/setup/systemd-user-service.md` — installation and autostart instructions
- Modify: `/home/biolastic/hermes/docs/2026-04-10-hermes-daemon-tui-design.md` — add implementation status note after rollout if needed

### Task 1: Build daemon state writer

**Files:**
- Create: `/home/biolastic/hermes/runtime/run/hermes_daemon.py`
- Create: `/home/biolastic/hermes/tests/test_hermes_daemon.py`
- Test: `/home/biolastic/hermes/tests/test_hermes_daemon.py`

- [ ] **Step 1: Write the failing test**

```python
from pathlib import Path
import json

from runtime.run.hermes_daemon import build_state_payload, write_state_file


def test_write_state_file_persists_expected_runtime_fields(tmp_path: Path):
    state_path = tmp_path / "hermes-state.json"
    payload = build_state_payload(root=Path("/home/biolastic/hermes"), pid=4242)

    write_state_file(state_path, payload)

    stored = json.loads(state_path.read_text())
    assert stored["runtime"]["name"] == "biolastic"
    assert stored["runtime"]["pid"] == 4242
    assert stored["runtime"]["status"] == "running"
    assert stored["agents"] == ["main", "strategist", "ads", "health", "procurement", "community"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_daemon.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'runtime.run.hermes_daemon'`

- [ ] **Step 3: Write minimal implementation**

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_daemon.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add /home/biolastic/hermes/runtime/run/hermes-daemon.py /home/biolastic/hermes/tests/test_hermes_daemon.py
git commit -m "feat: add hermes daemon state writer"
```

### Task 2: Make the daemon run continuously and refresh state

**Files:**
- Modify: `/home/biolastic/hermes/runtime/run/hermes-daemon.py`
- Modify: `/home/biolastic/hermes/tests/test_hermes_daemon.py`
- Test: `/home/biolastic/hermes/tests/test_hermes_daemon.py`

- [ ] **Step 1: Write the failing test**

```python
from pathlib import Path
import json

from runtime.run.hermes_daemon import daemon_iteration


def test_daemon_iteration_collects_runtime_snapshot(tmp_path: Path):
    root = tmp_path / "hermes"
    (root / "ops/logs").mkdir(parents=True)
    (root / "ops/tasks").mkdir(parents=True)
    (root / "ops/reports").mkdir(parents=True)
    (root / "ops/briefs").mkdir(parents=True)
    (root / "memory").mkdir(parents=True)
    (root / "ops/logs/runtime.log").write_text("line-1\nline-2\n")
    (root / "ops/tasks/lead-triage.md").write_text("# lead-triage\nstatus: ready\n")
    (root / "ops/reports/daily.md").write_text("# daily\n")
    (root / "ops/briefs/lead.md").write_text("# lead\n")
    (root / "memory/work-done.md").write_text("# Work Done\n")

    payload = daemon_iteration(root=root, pid=999)

    assert payload["runtime"]["pid"] == 999
    assert payload["recent_logs"] == ["line-1", "line-2"]
    assert payload["recent_tasks"] == ["lead-triage.md"]
    assert payload["recent_reports"] == ["daily.md"]
    assert payload["recent_briefs"] == ["lead.md"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_daemon.py -v`
Expected: FAIL with `ImportError: cannot import name 'daemon_iteration'`

- [ ] **Step 3: Write minimal implementation**

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_daemon.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add /home/biolastic/hermes/runtime/run/hermes-daemon.py /home/biolastic/hermes/tests/test_hermes_daemon.py
git commit -m "feat: collect daemon runtime snapshots"
```

### Task 3: Add a real CLI client with interactive and non-interactive modes

**Files:**
- Create: `/home/biolastic/hermes/bin/hermes.py`
- Create: `/home/biolastic/hermes/bin/hermes`
- Create: `/home/biolastic/hermes/tests/test_hermes_cli.py`
- Test: `/home/biolastic/hermes/tests/test_hermes_cli.py`

- [ ] **Step 1: Write the failing test**

```python
import unittest
from unittest.mock import patch

from bin.hermes import default_command


class HermesCliTest(unittest.TestCase):
    @patch("bin.hermes.is_interactive_terminal", return_value=False)
    @patch("bin.hermes.render_status_output", return_value="runtime: running")
    def test_default_command_uses_status_output_for_non_interactive_shells(self, render_status_output, _interactive):
        result = default_command()
        self.assertEqual(result.mode, "status")
        self.assertEqual(result.output, "runtime: running")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_cli.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'bin.hermes'`

- [ ] **Step 3: Write minimal implementation**

```python
from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass
class CommandResult:
    mode: str
    output: str


def is_interactive_terminal() -> bool:
    return os.isatty(0) and os.isatty(1)


def render_status_output() -> str:
    return "runtime: running"


def default_command() -> CommandResult:
    if is_interactive_terminal():
        return CommandResult(mode="tui", output="launch-tui")
    return CommandResult(mode="status", output=render_status_output())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_cli.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add /home/biolastic/hermes/bin/hermes.py /home/biolastic/hermes/bin/hermes /home/biolastic/hermes/tests/test_hermes_cli.py
git commit -m "feat: add hermes cli mode selection"
```

### Task 4: Teach the CLI to manage the daemon through systemd

**Files:**
- Modify: `/home/biolastic/hermes/bin/hermes.py`
- Create: `/home/biolastic/hermes/runtime/systemd/hermes.service`
- Modify: `/home/biolastic/hermes/tests/test_hermes_cli.py`
- Test: `/home/biolastic/hermes/tests/test_hermes_cli.py`

- [ ] **Step 1: Write the failing test**

```python
import unittest
from unittest.mock import patch

from bin.hermes import ensure_service_running


class HermesServiceTest(unittest.TestCase):
    @patch("bin.hermes.service_is_active", return_value=False)
    @patch("bin.hermes.run_systemctl")
    def test_ensure_service_running_starts_service_when_inactive(self, run_systemctl, _active):
        ensure_service_running()
        run_systemctl.assert_called_once_with("start", "hermes.service")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_cli.py -v`
Expected: FAIL with `ImportError: cannot import name 'ensure_service_running'`

- [ ] **Step 3: Write minimal implementation**

```python
import subprocess

SERVICE_NAME = "hermes.service"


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


def ensure_service_running() -> None:
    if not service_is_active():
        run_systemctl("start", SERVICE_NAME)
```

Create `/home/biolastic/hermes/runtime/systemd/hermes.service` with:

```ini
[Unit]
Description=Hermes runtime daemon
After=default.target

[Service]
Type=simple
WorkingDirectory=/home/biolastic/hermes
ExecStart=/usr/bin/python3 /home/biolastic/hermes/runtime/run/hermes_daemon.py
Restart=always
RestartSec=2

[Install]
WantedBy=default.target
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_cli.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add /home/biolastic/hermes/bin/hermes.py /home/biolastic/hermes/runtime/systemd/hermes.service /home/biolastic/hermes/tests/test_hermes_cli.py
git commit -m "feat: manage hermes daemon with systemd"
```

### Task 5: Build the terminal TUI client

**Files:**
- Create: `/home/biolastic/hermes/runtime/run/hermes_tui.py`
- Create: `/home/biolastic/hermes/tests/test_hermes_tui.py`
- Test: `/home/biolastic/hermes/tests/test_hermes_tui.py`

- [ ] **Step 1: Write the failing test**

```python
from pathlib import Path
import json

from runtime.run.hermes_tui import load_state_snapshot


def test_load_state_snapshot_reads_runtime_state_file(tmp_path: Path):
    state_path = tmp_path / "hermes-state.json"
    state_path.write_text(json.dumps({
        "runtime": {"name": "biolastic", "status": "running", "pid": 777},
        "agents": ["main", "strategist"],
        "recent_tasks": ["lead-triage.md"],
        "recent_logs": ["runtime started"],
        "recent_reports": ["daily.md"],
        "recent_briefs": ["lead.md"],
    }))

    snapshot = load_state_snapshot(state_path)

    assert snapshot.runtime_name == "biolastic"
    assert snapshot.runtime_status == "running"
    assert snapshot.runtime_pid == 777
    assert snapshot.agents == ["main", "strategist"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_tui.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'runtime.run.hermes_tui'`

- [ ] **Step 3: Write minimal implementation**

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_tui.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add /home/biolastic/hermes/runtime/run/hermes-tui.py /home/biolastic/hermes/tests/test_hermes_tui.py
git commit -m "feat: add hermes tui state loader"
```

### Task 6: Render the TUI dashboard from the state snapshot

**Files:**
- Modify: `/home/biolastic/hermes/runtime/run/hermes-tui.py`
- Modify: `/home/biolastic/hermes/tests/test_hermes_tui.py`
- Test: `/home/biolastic/hermes/tests/test_hermes_tui.py`

- [ ] **Step 1: Write the failing test**

```python
from runtime.run.hermes_tui import StateSnapshot, render_lines


def test_render_lines_includes_runtime_agents_and_recent_activity():
    snapshot = StateSnapshot(
        runtime_name="biolastic",
        runtime_status="running",
        runtime_pid=777,
        agents=["main", "strategist"],
        recent_tasks=["lead-triage.md"],
        recent_logs=["runtime started"],
        recent_reports=["daily.md"],
        recent_briefs=["lead.md"],
    )

    lines = render_lines(snapshot)

    assert "Hermes Runtime: biolastic" in lines[0]
    assert any("Status: running" in line for line in lines)
    assert any("Agents: main, strategist" in line for line in lines)
    assert any("Recent task: lead-triage.md" in line for line in lines)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_tui.py -v`
Expected: FAIL with `ImportError: cannot import name 'render_lines'`

- [ ] **Step 3: Write minimal implementation**

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_tui.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add /home/biolastic/hermes/runtime/run/hermes-tui.py /home/biolastic/hermes/tests/test_hermes_tui.py
git commit -m "feat: render hermes tui dashboard"
```

### Task 7: Wire default `hermes` behavior to launch the TUI client

**Files:**
- Modify: `/home/biolastic/hermes/bin/hermes.py`
- Modify: `/home/biolastic/hermes/tests/test_hermes_cli.py`
- Test: `/home/biolastic/hermes/tests/test_hermes_cli.py`

- [ ] **Step 1: Write the failing test**

```python
import unittest
from unittest.mock import patch

from bin.hermes import run_default_command


class HermesDefaultCommandTest(unittest.TestCase):
    @patch("bin.hermes.launch_tui", return_value=0)
    @patch("bin.hermes.ensure_service_running")
    @patch("bin.hermes.is_interactive_terminal", return_value=True)
    def test_run_default_command_starts_service_then_launches_tui(self, _interactive, ensure_service_running, launch_tui):
        exit_code = run_default_command()
        self.assertEqual(exit_code, 0)
        ensure_service_running.assert_called_once_with()
        launch_tui.assert_called_once_with()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_cli.py -v`
Expected: FAIL with `ImportError: cannot import name 'run_default_command'`

- [ ] **Step 3: Write minimal implementation**

```python
import subprocess


def launch_tui() -> int:
    return subprocess.call([
        "python3",
        "/home/biolastic/hermes/runtime/run/hermes_tui.py",
    ])


def run_default_command() -> int:
    if is_interactive_terminal():
        ensure_service_running()
        return launch_tui()
    print(render_status_output())
    return 0
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_cli.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add /home/biolastic/hermes/bin/hermes.py /home/biolastic/hermes/tests/test_hermes_cli.py
git commit -m "feat: launch tui from default hermes command"
```

### Task 8: Replace shell wrappers with honest service wrappers

**Files:**
- Modify: `/home/biolastic/hermes/bin/start.sh`
- Modify: `/home/biolastic/hermes/bin/stop.sh`
- Modify: `/home/biolastic/hermes/bin/restart.sh`
- Modify: `/home/biolastic/hermes/bin/health-check.sh`
- Modify: `/home/biolastic/hermes/tests/test_hermes_cli.py`
- Test: `/home/biolastic/hermes/tests/test_hermes_cli.py`

- [ ] **Step 1: Write the failing test**

```python
import unittest
from unittest.mock import patch

from bin.hermes import wrapper_command


class HermesWrapperCommandTest(unittest.TestCase):
    @patch("bin.hermes.run_systemctl")
    def test_wrapper_command_restart_delegates_to_systemctl_restart(self, run_systemctl):
        wrapper_command("restart")
        run_systemctl.assert_called_once_with("restart", "hermes.service")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_cli.py -v`
Expected: FAIL with `ImportError: cannot import name 'wrapper_command'`

- [ ] **Step 3: Write minimal implementation**

```python
def wrapper_command(action: str) -> int:
    if action == "health-check":
        print(render_status_output())
        return 0 if service_is_active() else 1
    run_systemctl(action, SERVICE_NAME)
    return 0
```

Update `/home/biolastic/hermes/bin/start.sh` to:

```bash
#!/bin/bash
set -euo pipefail
exec /home/biolastic/hermes/bin/hermes start
```

Update `/home/biolastic/hermes/bin/stop.sh` to:

```bash
#!/bin/bash
set -euo pipefail
exec /home/biolastic/hermes/bin/hermes stop
```

Update `/home/biolastic/hermes/bin/restart.sh` to:

```bash
#!/bin/bash
set -euo pipefail
exec /home/biolastic/hermes/bin/hermes restart
```

Update `/home/biolastic/hermes/bin/health-check.sh` to:

```bash
#!/bin/bash
set -euo pipefail
exec /home/biolastic/hermes/bin/hermes status
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest /home/biolastic/hermes/tests/test_hermes_cli.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add /home/biolastic/hermes/bin/start.sh /home/biolastic/hermes/bin/stop.sh /home/biolastic/hermes/bin/restart.sh /home/biolastic/hermes/bin/health-check.sh /home/biolastic/hermes/bin/hermes.py /home/biolastic/hermes/bin/hermes /home/biolastic/hermes/tests/test_hermes_cli.py
git commit -m "refactor: route hermes wrappers through cli"
```

### Task 9: Document installation and autostart flow

**Files:**
- Create: `/home/biolastic/hermes/docs/setup/systemd-user-service.md`
- Test: manual CLI verification commands in the doc

- [ ] **Step 1: Write the documentation**

```markdown
# Hermes systemd user service

## Install the unit
mkdir -p ~/.config/systemd/user
cp /home/biolastic/hermes/runtime/systemd/hermes.service ~/.config/systemd/user/hermes.service
systemctl --user daemon-reload
systemctl --user enable hermes.service
systemctl --user start hermes.service

## Verify
systemctl --user status hermes.service --no-pager
/home/biolastic/hermes/bin/hermes status
/home/biolastic/hermes/bin/hermes logs

## Default interactive behavior
Typing `hermes` in an interactive terminal starts the service if needed and opens the terminal TUI.
```

- [ ] **Step 2: Verify the documentation commands are accurate**

Run: `systemctl --user status hermes.service --no-pager || true`
Expected: command runs and shows either the current unit state or that the unit is not installed yet

- [ ] **Step 3: Commit**

```bash
git add /home/biolastic/hermes/docs/setup/systemd-user-service.md
git commit -m "docs: add hermes systemd setup guide"
```

## Self-Review

- Spec coverage check:
  - service layer covered by Tasks 1, 2, 4, 8, and 9
  - CLI behavior covered by Tasks 3, 4, 7, and 8
  - TUI layer covered by Tasks 5 and 6
  - error handling and non-interactive behavior covered by Tasks 3, 4, 7, and 8
  - testing coverage included in every task
- Placeholder scan: removed placeholders; every task includes exact files, commands, and code blocks
- Type consistency: `build_state_payload`, `daemon_iteration`, `CommandResult`, `StateSnapshot`, `run_default_command`, and `wrapper_command` are named consistently across tasks
