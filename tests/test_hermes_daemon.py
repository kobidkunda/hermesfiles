from pathlib import Path
import json
import unittest

from runtime.run.hermes_daemon import build_state_payload, daemon_iteration, write_state_file


class HermesDaemonSnapshotTest(unittest.TestCase):
    def test_daemon_iteration_collects_runtime_snapshot(self) -> None:
        root = Path(self._testMethodName + "_root")
        if root.exists():
            for path in sorted(root.rglob("*"), reverse=True):
                if path.is_file():
                    path.unlink()
                elif path.is_dir():
                    path.rmdir()
            root.rmdir()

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

        try:
            payload = daemon_iteration(root=root, pid=999)

            self.assertEqual(payload["runtime"]["pid"], 999)
            self.assertEqual(payload["recent_logs"], ["line-1", "line-2"])
            self.assertEqual(payload["recent_tasks"], ["lead-triage.md"])
            self.assertEqual(payload["recent_reports"], ["daily.md"])
            self.assertEqual(payload["recent_briefs"], ["lead.md"])
        finally:
            for path in sorted(root.rglob("*"), reverse=True):
                if path.is_file():
                    path.unlink()
                elif path.is_dir():
                    path.rmdir()
            if root.exists():
                root.rmdir()


from runtime.run.hermes_daemon import build_state_payload, write_state_file


class HermesDaemonStateWriterTest(unittest.TestCase):
    def test_write_state_file_persists_expected_runtime_fields(self) -> None:
        with self.subTest("writes expected payload"):
            temp_dir = Path(self._testMethodName)
            if temp_dir.exists():
                for child in temp_dir.iterdir():
                    child.unlink()
                temp_dir.rmdir()
            temp_dir.mkdir()
            try:
                state_path = temp_dir / "hermes-state.json"
                payload = build_state_payload(root=Path("/home/biolastic/hermes"), pid=4242)

                write_state_file(state_path, payload)

                stored = json.loads(state_path.read_text())
                self.assertEqual(stored["runtime"]["name"], "biolastic")
                self.assertEqual(stored["runtime"]["pid"], 4242)
                self.assertEqual(stored["runtime"]["status"], "running")
                self.assertEqual(stored["agents"], ["main", "strategist", "ads", "health", "procurement", "community"])
            finally:
                if state_path.exists():
                    state_path.unlink()
                temp_dir.rmdir()
