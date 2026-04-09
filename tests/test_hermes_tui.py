from pathlib import Path
import json
import unittest

from runtime.run.hermes_tui import StateSnapshot, load_state_snapshot, render_lines


class HermesTuiRenderTest(unittest.TestCase):
    def test_render_lines_includes_runtime_agents_and_recent_activity(self) -> None:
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

        self.assertIn("Hermes Runtime: biolastic", lines[0])
        self.assertTrue(any("Status: running" in line for line in lines))
        self.assertTrue(any("Agents: main, strategist" in line for line in lines))
        self.assertTrue(any("Recent task: lead-triage.md" in line for line in lines))


from runtime.run.hermes_tui import load_state_snapshot


class HermesTuiStateLoaderTest(unittest.TestCase):
    def test_load_state_snapshot_reads_runtime_state_file(self) -> None:
        state_path = Path(self._testMethodName + ".json")
        state_path.write_text(json.dumps({
            "runtime": {"name": "biolastic", "status": "running", "pid": 777},
            "agents": ["main", "strategist"],
            "recent_tasks": ["lead-triage.md"],
            "recent_logs": ["runtime started"],
            "recent_reports": ["daily.md"],
            "recent_briefs": ["lead.md"],
        }))

        try:
            snapshot = load_state_snapshot(state_path)
            self.assertEqual(snapshot.runtime_name, "biolastic")
            self.assertEqual(snapshot.runtime_status, "running")
            self.assertEqual(snapshot.runtime_pid, 777)
            self.assertEqual(snapshot.agents, ["main", "strategist"])
        finally:
            if state_path.exists():
                state_path.unlink()
