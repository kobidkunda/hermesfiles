# task-rerun

## Description
Task rerun workflow for the main agent.

## Configuration
allowed_agents:
  - main

## Execution
1. Read task state from `/home/biolastic/hermes/ops/tasks/task-rerun.md`.
2. Use only main-approved tools and MCPs.
3. Write the primary artifact to `/home/biolastic/hermes/ops/reports/task-rerun.md`.
4. Update task state with outcome and next action.
5. Notify the main Telegram group and Main when approval or escalation is required.
