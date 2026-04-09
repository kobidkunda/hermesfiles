import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from bin.hermes import default_command, ensure_service_running, run_default_command


class HermesCliTest(unittest.TestCase):
    @patch("bin.hermes.is_interactive_terminal", return_value=False)
    @patch("bin.hermes.render_status_output", return_value="runtime: running")
    def test_default_command_uses_status_output_for_non_interactive_shells(self, render_status_output, _interactive):
        result = default_command()
        self.assertEqual(result.mode, "status")
        self.assertEqual(result.output, "runtime: running")


class HermesServiceTest(unittest.TestCase):
    @patch("bin.hermes.service_is_active", return_value=False)
    @patch("bin.hermes.run_systemctl")
    def test_ensure_service_running_starts_service_when_inactive(self, run_systemctl, _active):
        ensure_service_running()
        run_systemctl.assert_called_once_with("start", "hermes.service")


class HermesDefaultCommandTest(unittest.TestCase):
    @patch("bin.hermes.launch_tui", return_value=0)
    @patch("bin.hermes.ensure_service_running")
    @patch("bin.hermes.is_interactive_terminal", return_value=True)
    def test_run_default_command_starts_service_then_launches_tui(self, _interactive, ensure_service_running, launch_tui):
        exit_code = run_default_command()
        self.assertEqual(exit_code, 0)
        ensure_service_running.assert_called_once_with()
        launch_tui.assert_called_once_with()

    @patch("bin.hermes.is_interactive_terminal", return_value=False)
    @patch("bin.hermes.render_status_output", return_value="runtime: running")
    def test_run_default_command_prints_status_for_non_interactive_shells(self, render_status_output, _interactive):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            exit_code = run_default_command()
        self.assertEqual(exit_code, 0)
        self.assertEqual(buffer.getvalue().strip(), "runtime: running")


class HermesWrapperCommandTest(unittest.TestCase):
    @patch("bin.hermes.run_systemctl")
    def test_wrapper_command_restart_delegates_to_systemctl_restart(self, run_systemctl):
        from bin.hermes import wrapper_command

        wrapper_command("restart")
        run_systemctl.assert_called_once_with("restart", "hermes.service")

    @patch("bin.hermes.service_is_active", return_value=True)
    @patch("bin.hermes.render_status_output", return_value="runtime: running")
    def test_wrapper_command_health_check_returns_zero_when_service_is_active(self, render_status_output, _active):
        from bin.hermes import wrapper_command

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            exit_code = wrapper_command("health-check")
        self.assertEqual(exit_code, 0)
        self.assertEqual(buffer.getvalue().strip(), "runtime: running")


from bin.hermes import wrapper_command
