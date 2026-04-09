# procurement-report

## Description
Procurement report workflow for the procurement agent.

## Configuration
allowed_agents:
  - procurement

## Execution
1. Read task state from `/home/biolastic/hermes/ops/tasks/procurement-report.md`.
2. Use only procurement-approved tools and MCPs.
3. Write the primary artifact to `/home/biolastic/hermes/ops/reports/procurement-report.md`.
4. Update task state with outcome and next action.
5. Notify the procurement Telegram group and Main when approval or escalation is required.
