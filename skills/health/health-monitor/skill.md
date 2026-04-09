# health-monitor

## Description
Monitors internal service health and runtime status.

## Configuration
allowed_agents:
  - health

## Execution
1. Check runtime process (hermes.pid).
2. Check MCP server status.
3. Check browser session persistence.
4. Log to ops/logs/health.log.
5. Notify Health Telegram group on failure.
