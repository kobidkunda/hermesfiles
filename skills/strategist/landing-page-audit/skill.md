# landing-page-audit

## Description
Landing page audit workflow for the strategist agent.

## Configuration
allowed_agents:
  - strategist

## Execution
1. Read task state from `/home/biolastic/hermes/ops/tasks/landing-page-audit.md`.
2. Use only strategist-approved tools and MCPs.
3. Write the primary artifact to `/home/biolastic/hermes/ops/reports/landing-page-audit.md`.
4. Update task state with outcome and next action.
5. Notify the strategist Telegram group and Main when approval or escalation is required.
