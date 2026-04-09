# ga4-anomaly-review

## Description
Ga4 anomaly review workflow for the strategist agent.

## Configuration
allowed_agents:
  - strategist

## Execution
1. Read task state from `/home/biolastic/hermes/ops/tasks/ga4-anomaly-review.md`.
2. Use only strategist-approved tools and MCPs.
3. Write the primary artifact to `/home/biolastic/hermes/ops/reports/ga4-anomaly-review.md`.
4. Update task state with outcome and next action.
5. Notify the strategist Telegram group and Main when approval or escalation is required.
