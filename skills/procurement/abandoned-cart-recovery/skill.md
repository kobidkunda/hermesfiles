# abandoned-cart-recovery

## Description
Triggers recovery workflows for abandoned shopping carts.

## Configuration
allowed_agents:
  - procurement

## Execution
1. Fetch abandoned carts from Order API.
2. Draft recovery emails based on cart contents.
3. Write brief to ops/briefs/cart-recovery.md.
4. Notify Procurements Telegram group.
