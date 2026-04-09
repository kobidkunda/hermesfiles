# quote-leakage-review

## Description
Quote leakage review workflow for the procurement agent.

## Configuration
allowed_agents:
  - procurement

## Execution
1. Read task state from `/home/biolastic/hermes/ops/tasks/quote-leakage-review.md`.
2. Use only procurement-approved tools and MCPs.
3. Write the primary artifact to `/home/biolastic/hermes/ops/reports/quote-leakage-review.md`.
4. Update task state with outcome and next action.
5. Notify the procurement Telegram group and Main when approval or escalation is required.
