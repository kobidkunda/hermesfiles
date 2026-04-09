# browser-health-check

## Description
Browser health check workflow for the health agent.

## Configuration
allowed_agents:
  - health

## Execution
1. Read task state from `/home/biolastic/hermes/ops/tasks/browser-health-check.md`.
2. Use only health-approved tools and MCPs.
3. Write the primary artifact to `/home/biolastic/hermes/ops/logs/browser-health-check.log`.
4. Update task state with outcome and next action.
5. Notify the health Telegram group and Main when approval or escalation is required.
