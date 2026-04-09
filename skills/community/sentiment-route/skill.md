# sentiment-route

## Description
Sentiment route workflow for the community agent.

## Configuration
allowed_agents:
  - community

## Execution
1. Read task state from `/home/biolastic/hermes/ops/tasks/sentiment-route.md`.
2. Use only community-approved tools and MCPs.
3. Write the primary artifact to `/home/biolastic/hermes/ops/reports/sentiment-route.md`.
4. Update task state with outcome and next action.
5. Notify the community Telegram group and Main when approval or escalation is required.
