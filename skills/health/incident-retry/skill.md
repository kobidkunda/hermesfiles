# incident-retry

## Description
Incident retry workflow for the health agent.

## Configuration
allowed_agents:
  - health

## Execution
1. Read task state from `/home/biolastic/hermes/ops/tasks/incident-retry.md`.
2. Use only health-approved tools and MCPs.
3. Write the primary artifact to `/home/biolastic/hermes/ops/logs/incident-retry.log`.
4. Update task state with outcome and next action.
5. Notify the health Telegram group and Main when approval or escalation is required.
