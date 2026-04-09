# sample-kit-followup

## Description
Sample kit followup workflow for the procurement agent.

## Configuration
allowed_agents:
  - procurement

## Execution
1. Read task state from `/home/biolastic/hermes/ops/tasks/sample-kit-followup.md`.
2. Use only procurement-approved tools and MCPs.
3. Write the primary artifact to `/home/biolastic/hermes/ops/briefs/sample-kit-followup.md`.
4. Update task state with outcome and next action.
5. Notify the procurement Telegram group and Main when approval or escalation is required.
