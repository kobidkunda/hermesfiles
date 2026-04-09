# Decisions

- date: 2026-04-10
  decision: single runtime only
  reason: simpler deployment and maintenance

- date: 2026-04-10
  decision: agent-specific skill ownership
  reason: lower confusion and tighter control

- date: 2026-04-10
  decision: all root-required actions must use wrapper scripts under bin/root-bridge/
  reason: preserve auditability while keeping the runtime owned by biolastic
