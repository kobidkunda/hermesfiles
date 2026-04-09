# custom-print-brief

## Description
Custom print brief workflow for the main agent.

## Configuration
allowed_agents:
  - main

## Execution
1. Read task state from `/home/biolastic/hermes/ops/tasks/custom-print-brief.md`.
2. Use only main-approved tools and MCPs.
3. Write the primary artifact to `/home/biolastic/hermes/ops/briefs/custom-print-brief.md`.
4. Update task state with outcome and next action.
5. Notify the main Telegram group and Main when approval or escalation is required.
