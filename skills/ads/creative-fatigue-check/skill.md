# creative-fatigue-check

## Description
Creative fatigue check workflow for the ads agent.

## Configuration
allowed_agents:
  - ads

## Execution
1. Read task state from `/home/biolastic/hermes/ops/tasks/creative-fatigue-check.md`.
2. Use only ads-approved tools and MCPs.
3. Write the primary artifact to `/home/biolastic/hermes/ops/reports/creative-fatigue-check.md`.
4. Update task state with outcome and next action.
5. Notify the ads Telegram group and Main when approval or escalation is required.
