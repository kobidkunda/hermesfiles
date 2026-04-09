# Hermes Daemon + TUI Design

## Goal
Make Hermes run as a persistent system process by default, while the `hermes` command acts as a client that ensures the daemon is running and opens a terminal TUI in interactive shells.

## Decisions
- Hermes runs as a system service under the `biolastic` user.
- The service owns the long-running runtime process.
- The `hermes` CLI becomes a client entrypoint.
- Plain `hermes` ensures the service is active, then opens a TUI client.
- In non-interactive shells, plain `hermes` behaves like `hermes status`.
- Existing file-backed runtime state under `/home/biolastic/hermes` remains the source of truth.

## Components

### 1. Service layer
- Add a real long-running runner script under `runtime/run/`.
- Add a systemd user or system service unit for Hermes.
- Update startup flow so PID tracking reflects the actual daemon process rather than a short-lived shell.
- Ensure service restart behavior is delegated to systemd.

### 2. CLI layer
- `hermes` with no subcommand:
  - if interactive terminal: ensure service is running, then launch TUI client
  - if non-interactive: print status instead
- `hermes status`: show service state, PID, and key runtime paths
- `hermes start|stop|restart`: manage the system service
- `hermes tui`: attach to the TUI client only
- `hermes logs`: tail runtime logs

### 3. TUI layer
- Terminal dashboard only, not the daemon itself.
- Reads file-backed state from:
  - `ops/tasks/`
  - `ops/logs/`
  - `ops/reports/`
  - `ops/briefs/`
  - `memory/`
- Shows at minimum:
  - runtime status
  - agent list
  - recent tasks
  - recent logs
  - recent reports/briefs
- Quick actions can shell out to CLI subcommands rather than embedding daemon logic.

### 4. Compatibility wrappers
- `bin/start.sh`, `bin/stop.sh`, `bin/restart.sh`, and `bin/health-check.sh` become honest wrappers around the service.
- Remove the fake banner-only behavior from start path.
- Keep paths and naming aligned with current Hermes layout.

## Data flow
1. User types `hermes`.
2. CLI checks whether stdout/stdin are interactive.
3. CLI checks Hermes service state.
4. If stopped, CLI starts the service.
5. CLI launches TUI client in the current terminal.
6. TUI reads runtime state from file-backed artifacts and refreshes periodically.

## Error handling
- If service start fails, print the service error and do not fake a TUI.
- If TUI is requested in a non-interactive shell, fail clearly or redirect to `status` depending on command.
- If state directories are missing, TUI surfaces that as an error panel instead of crashing silently.

## Testing
- Verify service starts successfully.
- Verify service can be stopped and restarted.
- Verify plain `hermes` starts service and opens TUI in an interactive shell.
- Verify plain `hermes` returns status in non-interactive mode.
- Verify `hermes tui` fails clearly when service is unavailable.
- Verify logs/status commands work without opening the TUI.

## Scope limits
- No web UI.
- No hidden state store beyond the existing file-backed layout.
- No fake TUI banners.
